#!/usr/bin/env python3
"""fp-identity-v2: two-stage same-recording verifier (manifest stage).

Stage 1 is fp-landmark-v1 retrieval only (threshold 0.10): a landmark
collision is a SUSPECT, never identity and never quarantine by itself.
Stage 2 verifies same underlying recording content with IDF-weighted
landmark votes plus aligned waveform / per-frequency-centred spectral
correlation. Exact mathematics are frozen here; any change = amended
manifest hash + fresh controls. main() refuses: controls gate is a
separate owner-authorized stage, not run at manifest stage.

Identity definition: same underlying recording content, including
excerpt/crop, gain, polarity, MP3-64k codec, 4 kHz lowpass, uint8
quantize, and combinations. Alternate take / re-render of same musical
material is NOT verified identity (content-similar suspect at most);
uploader/session disjointness rules govern that leakage path.
"""
import collections
import math
import sys

import numpy as np

RETRIEVAL_THRESHOLD = 0.10
WEIGHTED_MIN = 0.30
WEIGHTED_STRONG = 0.50
WAVE_MIN = 0.60
SPEC_CENTERED_MIN = 0.60
SPEC_WAVE_PATH_MIN = 0.35
COVERAGE_MIN = 0.50
MIN_OVERLAP_SAMPLES = 16000
TOP_OFFSETS = 20
OFFSET_SEARCH_SAMPLES = 512
OFFSET_STEP = 16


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


def offset_votes(a, b, idf, n):
    votes = collections.Counter()
    for tok, ts in a.items():
        if tok in b:
            w = _w(idf, n, tok)
            for t1 in ts:
                for t2 in b[tok]:
                    votes[t2 - t1] += w
    return votes


def weighted_score(a, b, idf, n):
    votes = offset_votes(a, b, idf, n)
    denom = min(
        sum(_w(idf, n, t) * len(v) for t, v in a.items()),
        sum(_w(idf, n, t) * len(v) for t, v in b.items()))
    return (max(votes.values()) / denom) if votes and denom else 0.0


def _corr(a, b):
    a = np.asarray(a, dtype=np.float64).ravel()
    b = np.asarray(b, dtype=np.float64).ravel()
    a = a - a.mean(); b = b - b.mean()
    d = math.sqrt(float((a * a).sum() * (b * b).sum()))
    return float((a * b).sum() / d) if d > 0 else 0.0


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


def verify(x, y, lm_x, lm_y, landmark_score, idf, n):
    """Return dict verdict in {distinct, suspect, verified} + scores.

    Alignment search is restricted to top-20 landmark-implied frame
    offsets, +/-512 samples in 16-sample steps (codec delay bound);
    no free best-offset search. Coverage = overlap/min length, with
    absolute overlap >=16000 samples (1 s at 16 kHz). Waveform uses
    absolute correlation (polarity flip is same recording). Spectral
    correlation is per-frequency mean-centred (temporal modulation,
    not generic chord shape) at the best waveform offset's frame lag.
    """
    if landmark_score < RETRIEVAL_THRESHOLD:
        return {"verdict": "distinct", "landmark": landmark_score,
                "weighted": 0.0, "wave": 0.0, "spec_centered": 0.0,
                "coverage": 0.0}
    w = weighted_score(lm_x, lm_y, idf, n)
    votes = offset_votes(lm_x, lm_y, idf, n)
    best_wave, best_cov, best_lag, best_s = 0.0, 0.0, 0, 0
    for lag_frames, _ in votes.most_common(TOP_OFFSETS):
        for dl in range(-OFFSET_SEARCH_SAMPLES,
                        OFFSET_SEARCH_SAMPLES + 1, OFFSET_STEP):
            s = lag_frames * 512 + dl  # y index - x index
            a0, b0 = max(0, -s), max(0, s)
            length = min(len(x) - a0, len(y) - b0)
            if length < MIN_OVERLAP_SAMPLES:
                continue
            c = abs(_corr(x[a0:a0 + length], y[b0:b0 + length]))
            if c > best_wave:
                best_wave = c
                best_cov = length / min(len(x), len(y))
                best_lag = lag_frames; best_s = s
    fx, fy = _frames(x), _frames(y)
    best_lag = round(best_s / 512)
    a0, b0 = max(0, -best_lag), max(0, best_lag)
    length = min(len(fx) - a0, len(fy) - b0)
    if length >= 16:
        xx = fx[a0:a0 + length]; yy = fy[b0:b0 + length]
        spec = _corr(xx - xx.mean(0), yy - yy.mean(0))
    else:
        spec = 0.0
    verified = (
        best_cov >= COVERAGE_MIN and (
            (w >= WEIGHTED_MIN and best_wave >= WAVE_MIN and spec >= SPEC_WAVE_PATH_MIN) or
            (w >= WEIGHTED_STRONG and spec >= SPEC_CENTERED_MIN)))
    return {"verdict": "verified" if verified else "suspect",
            "landmark": landmark_score, "weighted": w,
            "wave": best_wave, "spec_centered": spec,
            "coverage": best_cov}


CONTROL_BARS = {
    "fresh_clips_per_texture": 16,
    "textures": ["sustained_tonal_bed_pad",
                 "noise_like_no_stable_pitch", "sparse_events"],
    "transform_variants_per_clip": 7,
    "transform_note": "v6 six (crop middle70, gain-12, gain+6, "
                      "mp3-64k, lowpass4k, uint8) + combined "
                      "crop+mp3-64k+gain-12",
    "transform_pairs_per_texture": 112,
    "transform_verified_min_per_texture": 107,  # ceil(.95*112)
    "transform_verified_min_per_variant": 14,   # of 16, no hiding
    "within_distinct_pairs_per_texture": 120,
    "verified_false_max_per_texture": 0,
    "suspect_false_max_pad": 12,
    "cross_distinct_pairs": 768,
    "verified_false_max_cross": 0,
    "hard_negative_pad_min_landmark_positive": 8,
    "hard_negative_rule": "pad controls stratified same-root/chord "
                          "or same-preset-family metadata where "
                          "available; if <8 landmark-positive pad "
                          "distinct pairs, gate is UNDERPOWERED "
                          "STOP, not pass",
    "freshness": "clips/uploaders disjoint from v6 controls, pool "
                 "selectable, burned; one run, burned regardless; "
                 "failure STOP no refit on fresh set",
    "suspect_disposition": "suspect pairs quarantine both (validity "
                           "over pool cost), max 3 rounds, minima "
                           "41cap2/21 or STOP; verified vs burned "
                           "excludes drawn; suspect vs burned "
                           "excludes drawn; hub degree>4 STOP",
}

if __name__ == "__main__":
    print("STOP: fp-identity-v2 manifest stage; fresh-controls gate "
          "not authorized/run here.")
    sys.exit(2)
