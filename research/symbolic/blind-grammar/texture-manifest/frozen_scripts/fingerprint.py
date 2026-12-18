#!/usr/bin/env python3
"""fp-landmark-v1, pinned algorithm (A3). Extracted verbatim in
behaviour from blind-grammar/pre-seed/build_pre_seed_gates.py
landmarks()/offset_score()/load_wav()/resample(), where the
0.10 threshold was fitted on burned sparse controls
(48/48 transforms fire min 0.136; 0/120 distinct false-fire
max 0.050). This file is the pinned algorithm; its sha256 is in
MANIFEST.json pinned_source_files_sha256. Any change = amended
hash + fresh controls. Manifest stage only: main() refuses.
Algorithm unchanged in v6 (X5 pins controls/selection/counting
only; threshold never refit).
"""
import collections
import sys
import wave

import numpy as np

THRESHOLD = 0.10


def load_wav(p):
    w = wave.open(str(p))
    n, sr, ch, sw = (w.getnframes(), w.getframerate(),
                     w.getnchannels(), w.getsampwidth())
    raw = w.readframes(n)
    dt = {1: np.uint8, 2: np.int16, 4: np.int32}[sw]
    x = np.frombuffer(raw, dtype=dt).astype(np.float64)
    x = (x - 128) / 128 if sw == 1 else x / 2 ** (8 * sw - 1)
    if ch > 1:
        x = x.reshape(-1, ch).mean(1)
    return x, sr


def resample(x, sr, tgt=16000):
    if sr == tgt:
        return x
    n = int(len(x) * tgt / sr)
    return np.interp(np.linspace(0, len(x) - 1, n),
                     np.arange(len(x)), x)


def landmarks(x, sr):
    """fp-landmark-v1: 16k mono, STFT 1024/512 Hann, top-4 peaks
    >4x median, quarter-semitone q, pairs dt=1..3 frames."""
    x = resample(x, sr)
    x = x / (np.sqrt(np.mean(x * x)) + 1e-12)
    N, HOP = 1024, 512
    win = np.hanning(N)
    peaks = []
    for i in range(0, max(1, len(x) - N + 1), HOP):
        seg = x[i:i + N]
        if len(seg) < N:
            seg = np.pad(seg, (0, N - len(seg)))
        mag = np.abs(np.fft.rfft(seg * win))
        lo, hi = 3, int(7500 / 16000 * N)
        cand = [b for b in range(lo, hi)
                if mag[b] > mag[b - 1] and mag[b] >= mag[b + 1]]
        cand.sort(key=lambda b: -mag[b])
        top = []
        for b in cand:
            if all(abs(b - t) > 2 for t in top):
                top.append(b)
            if len(top) >= 4:
                break
        thresh = np.median(mag[lo:hi]) * 4
        peaks.append(sorted({int(round(24 * np.log2(
            (b * 16000 / N) / 55))) for b in top if mag[b] > thresh}))
    lm = collections.defaultdict(list)
    for t, qs in enumerate(peaks):
        for dt in range(1, 4):
            if t + dt < len(peaks):
                for a in qs:
                    for b in peaks[t + dt]:
                        lm[(a, b, dt)].append(t)
    return lm


def offset_score(A, B):
    votes = collections.Counter()
    for tok, ts in A.items():
        if tok in B:
            for t1 in ts:
                for t2 in B[tok]:
                    votes[t2 - t1] += 1
    best = max(votes.values()) if votes else 0
    denom = min(sum(len(v) for v in A.values()),
                sum(len(v) for v in B.values()))
    return best / max(1, denom)


def collides(score):
    return score >= THRESHOLD


if __name__ == "__main__":
    print("STOP: fingerprint pinned algorithm only; no pool audio "
          "authorized at manifest stage.")
    sys.exit(2)


# --- v6 frozen fresh-control pins (X5) ---
# Control source rule: >=16 independent clips per texture (pad /
# noise / sparse), sourced ONLY from non-selectable material in this
# priority: (1) burned-115 clips whose family matches the texture,
# (2) family candidates excluded only by licence/burned-uploader/
# echo/reverb screen (texture-preserving exclusions; licence/route
# usability verified at HEAD stage, unusable skipped in hash order),
# (3) allocation-lost / cap-overflow reserve clips. Deterministic
# hash-rank selection (texture-control-v6), distinct canonical
# uploaders where the source allows, controls burned after use and
# NEVER selectable. Existence is counted metadata-only before
# acquisition authorization (acquisition-scope recount v6); any
# texture <16 in counted sources = STOP before burn/acquisition,
# threshold never refit, no synthetic substitution. Existing burned
# sparse controls (16 clips, 48/48 transforms, 0/120 distinct) are
# threshold-fitting evidence only and do NOT satisfy fresh controls.
CONTROL_SOURCE_RULE = (
    "non-selectable only, priority burned-family > licence/burned/"
    "echo/reverb-excluded family > allocation-lost/reserve overflow; "
    "hash-rank texture-control-v6; burned after use; counted "
    "metadata-only before acquisition; <16/texture = STOP")
CONTROL_TEXTURES = ("sustained_tonal_bed_pad",
                    "noise_like_no_stable_pitch", "sparse_events")
# Transform variants pinned executable: gain counts as TWO variants
# (-12 dB and +6 dB), so 6 variants/clip. Per texture 16x6=96
# transform pairs, fire floor >=95% => >=92/96. Total 288 pairs.
TRANSFORM_VARIANTS = ("crop", "gain_minus12db", "gain_plus6db",
                      "codec_mp3_64k", "lowpass", "quantize")
CONTROL_TRANSFORMS = {
    "crop": "samples[int(0.15*n):int(0.85*n)] (middle 70%), "
            "minimum 16000 samples retained else control invalid",
    "gain_minus12db": "x*10**(-12/20) float64, clipping logged",
    "gain_plus6db": "x*10**(6/20) float64, clipping logged",
    "codec_mp3_64k": "ffmpeg -v error -i IN.wav -ac 1 -ar 16000 "
                     "-codec:a libmp3lame -b:a 64k TMP.mp3 && "
                     "ffmpeg -v error -i TMP.mp3 -ac 1 -ar 16000 OUT.wav",
    "lowpass": "ffmpeg -v error -i IN.wav -ac 1 -ar 16000 "
               "-af lowpass=f=4000:poles=2 OUT.wav",
    "quantize": "uint8 round-trip: q=round((x+1)*127.5) clip 0..255; "
                "x2=q/127.5-1",
}


def apply_transform(x, variant):
    """Executable crop/gain/quantize; codec/lowpass are pinned
    ffmpeg commands above (return None = run command, X5)."""
    x = np.asarray(x, dtype=np.float64)
    if variant == "crop":
        n = len(x)
        out = x[int(0.15 * n):int(0.85 * n)]
        if len(out) < 16000:
            raise ValueError("crop control invalid: <16000 samples")
        return out
    if variant == "gain_minus12db":
        return x * 10 ** (-12 / 20)
    if variant == "gain_plus6db":
        return x * 10 ** (6 / 20)
    if variant == "quantize":
        q = np.clip(np.round((x + 1) * 127.5), 0, 255)
        return q / 127.5 - 1
    if variant in ("codec_mp3_64k", "lowpass"):
        return None
    raise ValueError(f"unknown transform variant: {variant}")


# Distinct-pair selection (X5): ALL pairs run -- within-texture
# C(16,2)=120 per texture (360) PLUS all cross-texture pairs (768)
# = 1128. Hardest pairs cannot be omitted; per-texture within-pair
# false-fire must be 0 explicitly, and overall false-fire 0.
CONTROL_MINIMA = {
    "independent_control_clips": 48,
    "per_texture_min_clips": {t: 16 for t in CONTROL_TEXTURES},
    "transform_variants_per_clip": 6,
    "same_recording_transform_pairs": 288,
    "per_texture_transform_pairs": 96,
    "per_texture_transform_fire_min": 92,   # ceil(0.95*96)
    "same_recording_fire_rate_min": 0.95,
    "distinct_pairs_all": 1128,
    "per_texture_within_distinct_pairs": 120,
    "cross_texture_distinct_pairs": 768,
    "distinct_false_fire_max": 0,
    "per_texture_within_false_fire_max": 0,
}


def evaluate_controls(transform_scores, distinct_scores):
    """transform_scores: {texture: [scores]} exactly 96/texture.
    distinct_scores: {texture: [within scores 120], "cross": [768]}.
    Returns verdict dict; wrong counts raise (denominators are bars)."""
    per_texture = {}
    for texture in CONTROL_TEXTURES:
        scores = transform_scores.get(texture)
        if not isinstance(scores, list) or len(scores) != 96:
            raise ValueError(f"{texture} transform pairs must be 96")
        within = distinct_scores.get(texture)
        if not isinstance(within, list) or len(within) != 120:
            raise ValueError(f"{texture} within distinct pairs 120")
        fires = sum(1 for s in scores if collides(s))
        false_fires = sum(1 for s in within if collides(s))
        per_texture[texture] = {
            "transform_fires": fires, "transform_pairs": 96,
            "within_false_fires": false_fires,
            "within_pairs": 120,
            "pass": fires >= 92 and false_fires == 0}
    cross = distinct_scores.get("cross")
    if not isinstance(cross, list) or len(cross) != 768:
        raise ValueError("cross-texture distinct pairs must be 768")
    cross_false = sum(1 for s in cross if collides(s))
    passed = all(v["pass"] for v in per_texture.values()) \
        and cross_false == 0
    return {"verdict": "CONTROLS_PASS" if passed else "CONTROLS_FAIL",
            "per_texture": per_texture,
            "cross_false_fires": cross_false, "cross_pairs": 768,
            "distinct_pairs_all": 1128, "transform_pairs_all": 288}


# Pair scale (X5): 0 false in 1128 distinct => rule-of-three upper
# ~3/1128=0.00266/pair. Per quarantine round: within drawn 53,628 +
# drawn-vs-burned 37,720 = 91,348 comparisons (~243 false compatible
# at upper bound). Three rounds cumulative 274,044 comparisons
# (~729 false compatible; rounds correlated, not independent --
# magnitude stated, not a probability claim). Same-uploader
# full-pool quarantine at capped pool size: exact pairs computed at
# freeze as sum_u C(n_u,2) over capped pool (round-robin cap makes
# most strata 1 clip/uploader in capped tranche; pad all-passing
# is the exception); collision
# quarantines both clips pre-draw. Pad interaction: pad capped =
# all passing (67 at v5 recount, cap-2 margin 8 over minima 41);
# each disjoint same-uploader pad collision pair can remove up to
# 2 cap-2-selectable clips, so >=5 disjoint pad collision pairs (or
# generic-chord false quarantine of the same magnitude) can push
# pad below minima = STOP, threshold never refit on pool.
PAIR_SCALE = {
    "distinct_control_pairs": 1128,
    "rule_of_three_upper_per_pair": 3 / 1128,
    "drawn_selectable_clips": 328,
    "within_drawn_pairs": 328 * 327 // 2,
    "drawn_vs_burned_pairs": 328 * 115,
    "comparisons_per_quarantine_round": 328 * 327 // 2 + 328 * 115,
    "quarantine_rounds_max": 3,
    "comparisons_3_rounds_cumulative":
        3 * (328 * 327 // 2 + 328 * 115),
    "false_compatible_at_upper_per_round":
        (328 * 327 // 2 + 328 * 115) * 3 / 1128,
    "false_compatible_at_upper_3_rounds":
        3 * (328 * 327 // 2 + 328 * 115) * 3 / 1128,
    "same_uploader_pairs_formula": "sum_u C(n_u,2) over capped pool "
        "(exact at freeze; round-robin cap)",
    "pad_cap2_margin_v5_recount": 8,
}
BURNED_AUDIO_MISSING = (
    "STOP: any burned clip whose audio cannot be obtained for "
    "fingerprint comparison stops pool freeze; comparison is never "
    "silently skipped (skipping would be a weaker screen)")
QUARANTINE_EXHAUSTION = (
    "collisions remaining after 3 quarantine rounds, or below "
    "41 cap-2-selectable / 21 uploaders after quarantine, = STOP "
    "before prediction; seed burned as draw seed, attempt not "
    "consumed, no manual clip choice")
SAME_UPLOADER_FULL_POOL = (
    "same-uploader pairs in capped frozen pool: collision "
    "quarantines both clips from selectable pool before draw "
    "(logged); cross-uploader capped-pool pairs outside drawn set "
    "are residual bound, not run (pair explosion)")
