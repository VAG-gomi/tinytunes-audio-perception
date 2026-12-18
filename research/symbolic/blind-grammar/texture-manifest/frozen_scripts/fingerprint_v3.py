#!/usr/bin/env python3
"""fp-waveform-v3: waveform-primary same-recording verifier.

Manifest stage only: main() refuses. Fresh controls are a separate
owner-authorized gate; no controls/seed/draw are run here.

Why v3: v7 fp-identity-v2 made landmark votes a gate. Fresh controls
failed crop/combined (7-10/16) although excerpt identity was
waveform-evident: landmark frame phase does not survive crop, and
alignment was restricted to landmark-implied offsets. v3 therefore
searches waveform alignment for every compared pair (no landmark
retrieval ceiling) and uses landmark/IDF only as supporting evidence
in two of three verified paths.

Identity definition unchanged: same underlying recording content,
including excerpt/crop, gain, polarity, MP3-64k, 4 kHz lowpass,
uint8 quantize, and combinations. Alternate take / re-render is NOT
verified identity by definition; a waveform-near-identical distinct
pair still counts as verified-false in controls unless predeclared
metadata identity evidence (same source/session) was recorded before
scoring. The verifier itself never adjudicates its own denominator.

Exact alignment: mono 16 kHz float input, global mean removed.
Coarse stage box-average decimates by 8 to 2 kHz and computes FFT
normalized cross-correlation at every offset with overlap >=1 s;
best absolute coarse correlation wins. Full-rate refinement searches
coarse_offset*8 + [-16..16], top-20 separated peaks samples. Coverage = full-rate overlap /
min length. Spectral score is per-frequency-mean-centred log-spectral
correlation (1024 FFT, 512 hop, Hann) at the refined frame lag.

Verified iff coverage >=0.90 and overlap >=1 s and any path:
  A wave>=0.60 and centred-spec>=0.35 and (envelope>=0.35 or spec>=0.65)
  B wave>=0.95 and IDF-weighted-landmark>=0.10 and (envelope>=0.35 or spec>=0.65)
  C weighted>=0.50 and centred-spec>=0.60 and envelope>=0.35
Envelope = centred log-RMS frame correlation (512 hop); periodic
same-chord re-renders have flat envelope and centred-spec <0.65 in
synthetic counterexample, excerpts preserve envelope modulation.
Suspect iff not verified and ((wave>=0.50 and spec>=0.20) or
weighted>=0.30). Suspect quarantines both within-drawn clips.
Thresholds were chosen after burned v6/v7 diagnostics -- disclosed;
fresh controls are the only unbiased evidence, spent once, no refit.
Attainability NOT ESTABLISHED.
"""
import collections
import math
import sys

import numpy as np

SR = 16000
DECIMATE = 8
MIN_OVERLAP_SAMPLES = 16000
COVERAGE_MIN = 0.90
SUSPECT_COVERAGE_MIN = 0.50
WAVE_A_MIN = 0.60
SPEC_A_MIN = 0.35
WAVE_B_MIN = 0.95
WEIGHTED_B_MIN = 0.10
WEIGHTED_C_MIN = 0.50
SPEC_C_MIN = 0.60
SUSPECT_WAVE_MIN = 0.50
SUSPECT_SPEC_MIN = 0.20
SUSPECT_WEIGHTED_MIN = 0.30
REFINE_SAMPLES = 16


def _corr(a, b):
    a = np.asarray(a, dtype=np.float64).ravel()
    b = np.asarray(b, dtype=np.float64).ravel()
    a = a - a.mean(); b = b - b.mean()
    d = math.sqrt(float((a * a).sum() * (b * b).sum()))
    return float((a * b).sum() / d) if d > 0 else 0.0


def _coarse(x):
    x = np.asarray(x, dtype=np.float64).ravel()
    x = x - x.mean()
    n = (len(x) // DECIMATE) * DECIMATE
    if n == 0:
        return np.zeros(0)
    return x[:n].reshape(-1, DECIMATE).mean(axis=1)


def _window_energy(x):
    return np.concatenate(([0.0], np.cumsum(x * x)))


def coarse_best_offset(x, y):
    """Best absolute normalized correlation over all coarse offsets.

    Returns (corr, offset_samples_full_rate, coverage). Offset is
    y_index - x_index. Overlap must be >=1 s at coarse rate.
    """
    a, b = _coarse(x), _coarse(y)
    min_overlap = SR // DECIMATE
    if len(a) < min_overlap or len(b) < min_overlap:
        return 0.0, 0, 0.0
    n_fft = 1 << int(math.ceil(math.log2(len(a) + len(b))))
    fa = np.fft.rfft(a, n_fft)
    fb = np.fft.rfft(b[::-1], n_fft)
    conv = np.fft.irfft(fa * fb, n_fft)
    # conv[k] = sum_i a[i] * b[i - (k-len(b)+1)] -> offset s=k-len(b)+1
    ea, eb = _window_energy(a), _window_energy(b)
    # Vectorized over every offset s = y_index - x_index with
    # overlap >= min_overlap. conv index for offset s is
    # len(b)-1-s under the reversed-b convolution above.
    s_vals = np.arange(-(len(a) - min_overlap),
                       len(b) - min_overlap + 1)
    a0 = np.maximum(0, -s_vals)
    b0 = np.maximum(0, s_vals)
    length = np.minimum(len(a) - a0, len(b) - b0)
    num = conv[len(b) - 1 - s_vals]
    den = np.sqrt(np.maximum(
        0.0, (ea[a0 + length] - ea[a0]) * (eb[b0 + length] - eb[b0])))
    corr = np.where(den > 0, np.abs(num) / np.maximum(den, 1e-30), 0.0)
    k = int(np.argmax(corr))
    return (float(corr[k]), int(s_vals[k] * DECIMATE),
            float(length[k] / min(len(a), len(b))))


def coarse_candidates(x, y, top=20):
    """Top separated coarse offsets (periodic-material ambiguity).

    Greedy by correlation, suppressing +-0.25 s around each chosen
    offset. Returns full-rate offset samples, best first.
    """
    a, b = _coarse(x), _coarse(y)
    min_overlap = SR // DECIMATE
    if len(a) < min_overlap or len(b) < min_overlap:
        return []
    n_fft = 1 << int(math.ceil(math.log2(len(a) + len(b))))
    conv = np.fft.irfft(np.fft.rfft(a, n_fft) *
                        np.fft.rfft(b[::-1], n_fft), n_fft)
    ea, eb = _window_energy(a), _window_energy(b)
    s_vals = np.arange(-(len(a) - min_overlap),
                       len(b) - min_overlap + 1)
    a0 = np.maximum(0, -s_vals); b0 = np.maximum(0, s_vals)
    length = np.minimum(len(a) - a0, len(b) - b0)
    num = conv[len(b) - 1 - s_vals]
    den = np.sqrt(np.maximum(
        0.0, (ea[a0 + length] - ea[a0]) * (eb[b0 + length] - eb[b0])))
    corr = np.where(den > 0, np.abs(num) / np.maximum(den, 1e-30), 0.0)
    cov = length / min(len(a), len(b))
    order = np.lexsort((-cov, -corr))
    chosen = []
    suppress = SR // DECIMATE // 4
    for idx in order:
        s = int(s_vals[idx])
        if all(abs(s - c) > suppress for c in chosen):
            chosen.append(s)
            if len(chosen) >= top:
                break
    if 0 not in chosen:
        chosen = chosen[:top - 1] + [0]
    return [s * DECIMATE for s in chosen]


def _frames(x):
    n_fft, hop = 1024, 512
    win = np.hanning(n_fft)
    out = []
    for i in range(0, max(1, len(x) - n_fft + 1), hop):
        seg = x[i:i + n_fft]
        if len(seg) < n_fft:
            seg = np.pad(seg, (0, n_fft - len(seg)))
        out.append(np.log(np.abs(np.fft.rfft(seg * win)) + 1e-6))
    return np.array(out)


def _envelope(x):
    # 4096-sample RMS window, 512 hop: periodic beating smoothed out,
    # excerpt-scale amplitude modulation preserved.
    win, hop = 4096, 512
    if len(x) < win:
        return np.zeros(1)
    energy = np.concatenate(([0.0], np.cumsum(x * x)))
    starts = np.arange(0, len(x) - win + 1, hop)
    rms = np.sqrt((energy[starts + win] - energy[starts]) / win)
    return np.log(rms + 1e-9)


def idf_table(corpus_landmarks):
    """IDF from frozen pool+burned corpus only (never controls)."""
    df = collections.Counter()
    for lm in corpus_landmarks:
        for tok in lm:
            df[tok] += 1
    n = len(corpus_landmarks)
    return {t: math.log((n + 1) / (c + 0.5)) for t, c in df.items()}, n


def _w(idf, n, tok):
    return idf.get(tok, math.log(n + 1))


def weighted_score(a, b, idf, n):
    votes = collections.Counter()
    for tok, ts in a.items():
        if tok in b:
            w = _w(idf, n, tok)
            for t1 in ts:
                for t2 in b[tok]:
                    votes[t2 - t1] += w
    denom = min(
        sum(_w(idf, n, t) * len(v) for t, v in a.items()),
        sum(_w(idf, n, t) * len(v) for t, v in b.items()))
    return (max(votes.values()) / denom) if votes and denom else 0.0


def verify(x, y, lm_x=None, lm_y=None, idf=None, n=0):
    """Waveform-primary verdict; landmark evidence never gates search."""
    x = np.asarray(x, dtype=np.float64).ravel()
    y = np.asarray(y, dtype=np.float64).ravel()
    weighted = (weighted_score(lm_x, lm_y, idf, n)
                if lm_x is not None and lm_y is not None and idf
                else 0.0)
    fx, fy = _frames(x), _frames(y)
    ex, ey = _envelope(x), _envelope(y)
    best = None
    for coarse_s in coarse_candidates(x, y):
        cand_wave, cand_cov, cand_s = 0.0, 0.0, coarse_s
        for ds in range(-REFINE_SAMPLES, REFINE_SAMPLES + 1):
            s = coarse_s + ds
            a0, b0 = max(0, -s), max(0, s)
            length = min(len(x) - a0, len(y) - b0)
            if length < MIN_OVERLAP_SAMPLES:
                continue
            c = abs(_corr(x[a0:a0 + length], y[b0:b0 + length]))
            if c > cand_wave:
                cand_wave, cand_s = c, s
                cand_cov = length / min(len(x), len(y))
        lag = round(cand_s / 512)
        a0, b0 = max(0, -lag), max(0, lag)
        length = min(len(fx) - a0, len(fy) - b0)
        if length >= 16:
            xx, yy = fx[a0:a0 + length], fy[b0:b0 + length]
            spec = _corr(xx - xx.mean(0), yy - yy.mean(0))
        else:
            spec = 0.0
        ea0, eb0 = max(0, -lag), max(0, lag)
        elen = min(len(ex) - ea0, len(ey) - eb0)
        env = (_corr(ex[ea0:ea0 + elen], ey[eb0:eb0 + elen])
               if elen >= 16 and ex[ea0:ea0 + elen].std() >= 0.005
               and ey[eb0:eb0 + elen].std() >= 0.005 else 0.0)
        micro = env >= 0.35 or spec >= 0.65
        verified = (
            cand_cov >= COVERAGE_MIN and (
                (cand_wave >= WAVE_A_MIN and spec >= SPEC_A_MIN and micro) or
                (cand_wave >= WAVE_B_MIN and
                 weighted >= WEIGHTED_B_MIN and micro) or
                (weighted >= WEIGHTED_C_MIN and spec >= SPEC_C_MIN and env >= 0.35)))
        suspect = (not verified) and cand_cov >= SUSPECT_COVERAGE_MIN and (
            (cand_wave >= SUSPECT_WAVE_MIN and
             spec >= SUSPECT_SPEC_MIN)
            or weighted >= SUSPECT_WEIGHTED_MIN)
        rank = (2 if verified else 1 if suspect else 0,
                cand_wave + max(0.0, spec), cand_cov)
        row = {"verdict": "verified" if verified else
               "suspect" if suspect else "distinct",
               "wave": cand_wave, "spec_centered": spec, "envelope": env,
               "weighted": weighted, "coverage": cand_cov,
               "offset_samples": int(cand_s)}
        if best is None or rank > best[0]:
            best = (rank, row)
    if best is None:
        return {"verdict": "distinct", "wave": 0.0,
                "spec_centered": 0.0, "envelope": 0.0, "weighted": weighted,
                "coverage": 0.0, "offset_samples": 0}
    return best[1]


CONTROL_BARS = {
    "fresh_clips_per_texture": 16,
    "textures": ["sustained_tonal_bed_pad",
                 "noise_like_no_stable_pitch", "sparse_events"],
    "transform_variants_per_clip": 7,
    "transform_note": "crop middle70, gain-12, gain+6, mp3-64k, "
                      "lowpass4k, uint8, combined crop+mp3-64k+gain-12",
    "transform_pairs_per_texture": 112,
    "transform_verified_min_per_texture": 107,
    "transform_verified_min_per_variant": 14,
    "within_distinct_pairs_per_texture": 120,
    "verified_false_max_per_texture": 0,
    "suspect_false_max_pad": 3,
    "suspect_false_max_noise_sparse": 3,
    "suspect_false_max_cross": 12,
    "cross_distinct_pairs": 768,
    "verified_false_max_cross": 0,
    "hard_negative_pad_min_wave_positive": 8,
    "hard_negative_rule": "pad controls metadata-stratified "
                          "same-root/chord or same-preset-family; "
                          "if <8 wave>=0.40 pad distinct pairs, "
                          "gate UNDERPOWERED STOP not pass; selection "
                          "never by verifier score",
    "freshness": "clips/uploaders disjoint from v6+v7 controls, "
                 "pool selectable+reserve, burned; one run burned "
                 "regardless; failure STOP no refit/second set "
                 "without new card/hash/owner ruling",
    "retrieval": "all compared pairs waveform-searched; no landmark "
                 "gate; pair budget 91348/round, compute logged, "
                 "budget STOP if projected >4h/round",
    "suspect_disposition": "suspect within-drawn quarantines both, "
                           "max 3 rounds, minima 41cap2/21 or STOP; "
                           "verified/suspect vs burned excludes drawn; "
                           "hub degree>4 STOP",
}

if __name__ == "__main__":
    print("STOP: fp-waveform-v3 manifest stage; fresh-controls gate "
          "not authorized/run here.")
    sys.exit(2)
