"""Naming ministry: what is sounding, evidence-labelled.

Owner ruling (2026-12-11): Muse is the namer first; the tool
measures, names are labelled OBSERVED / INFERRED / UNKNOWN,
noises first. Built into the tool 2026-12-13 (owner order)
after the partials evidence existed: transparent rules on
measured features (partial energy fraction, residual, pitch
confidence, onset rate, envelope variation, crest factor,
band shares). Texture names only; instrument identity and
words stay UNKNOWN unless evidence separates them. Rules were
tuned on the kinds/songs cases in the naming report, so they
are a stated starting point, not blind proof. Pure Python.
"""
from __future__ import annotations

import heapq
import math
import statistics
from operator import mul
from pathlib import Path

from ministries.decoder import decode_audio
from ministries.discards import encoder_shaped_note
from ministries.proof_state import (NAMING_CONFIDENCE_PROOF_DETAIL,
                                     NAMING_CONFIDENCE_PROOF_STATE,
                                     NAMING_PROOF_DETAIL,
                                     NAMING_PROOF_STATE,
                                     UNKNOWN_PROOF_DETAIL,
                                     confidence_level)
from ministries.split import _fft

NAMING_SR = 44100
FRAME = 4096
HOP = 2048
TOP_K = 128
# Audibility gate (bug hunt B4/B5, 2026-12-14): naming must
# not name what cannot be heard as if it were sounding.
# Peak at/below -60 dBFS (the tool's silence threshold) is
# silence/below-gate, however tonal its shape; power mostly
# above 16 kHz is ultrasonic content, not an audible sound;
# a constant offset is DC, not noise. Bounds are stated in
# the evidence, and what sits under the gate stays UNKNOWN.
AUDIBILITY_PEAK_DB = -60.0
ULTRASONIC_HZ = 16000
ULTRASONIC_SHARE = 0.9
DC_SHARE = 0.99
DC_MIN_OFFSET = 1e-3
# Core bound (glitch hunt G3, 2026-12-14): naming hears
# 44.1 kHz, the core hears mono 16 kHz (Nyquist 8 kHz). A
# 12 kHz tone's autocorrelation pitch (324 Hz, conf 0.97)
# named it "voice-like range" while the core measured only
# alias/discarded residue (-105 dB). When most power sits
# above the core Nyquist, or the centroid does, no
# voice-like/layered name may fire; the bound is surfaced
# as core_bound instead of feeding alias evidence onward.
CORE_NYQUIST_HZ = 8000
ABOVE_CORE_SHARE = 0.5
# Too-short bound (B7, 2026-12-14): below one FFT frame
# (4096 samples, ~0.093 s) naming has no spectral frame at
# all; a 0.01 s tone fell through to "noise-like". Such
# input is explicit too-short, content UNKNOWN (empty input
# still reads silence via the peak gate first).
NAMING_MIN_SEC = FRAME / NAMING_SR
# Quiet bound (G5, 2026-12-14): core band shares are
# zeroed at RMS <= -60 dB, but naming's peak gate let a
# tone at RMS -61 dB / peak -58 dB be named tonal while
# its bands read 0.0. Sound at/below -60 dB RMS is below
# the gate like silence, except sparse loud peaks
# (crest > 15, the sparse-events rule), which are events
# in silence and still named as such.
QUIET_RMS_DB = -60.0
QUIET_MAX_CREST = 15.0
# Duty-cycle bound (blind pilot fix, 2026-12-14): crest factor
# measures peak-vs-average, not sparseness. Rain on tin and
# frying fish tripped the sparse rule at 0.9 confidence because
# poppy continuous noise has high crest over a sounding bed.
# quiet_fraction = share of 10 ms envelope frames whose RMS is
# below -50 dBFS; bed_level_db = 10th-percentile envelope RMS
# in dBFS (floored at the tool's -140 dB silence floor). True
# sparse events sit in actual quiet between events (high
# quiet_fraction); eventful noise does not (pilot rain/frying
# measured 0.014/0.015). Sparse naming requires both.
QUIET_ENV_DB = -50.0
SPARSE_MIN_QUIET_FRACTION = 0.5
# B12 performance (2026-12-14, measured): naming_features on
# 10 s took ~5.5 s; profile: _fft 75% (frame FFTs 4096 +
# pitch autocorrelation FFTs 16384), the rest per-bin/per-
# sample Python loops. Optimisations below keep the same
# arithmetic and rounded features (regression-compared):
# pitch FFT 16384 -> 8192 (lags searched are 55..734 and
# 8192-4410=3782 > 734, so circular wrap cannot reach a
# searched lag; autocorrelation values are the same),
# precomputed window/frequency/band-bin tables, C-speed
# sum/map slice reductions instead of per-bin loops, and
# nlargest(TOP_K) instead of sorting every peak. Bound
# that remains: pure-Python FFT per 2048-hop frame plus
# whole-file + timeline double computation in
# naming_audio_file; Rust naming is the fast path.
_WINDOW = [0.5 - 0.5 * math.cos(2 * math.pi * i / (FRAME - 1))
           for i in range(FRAME)]
_BINS = FRAME // 2 + 1
_BIN_FREQS = [b * NAMING_SR / FRAME for b in range(_BINS)]


def _bin_range(lo_hz: float, hi_hz: float) -> tuple[int, int]:
    lo = next(b for b in range(_BINS) if _BIN_FREQS[b] >= lo_hz)
    hi = next((b for b in range(lo, _BINS)
               if _BIN_FREQS[b] >= hi_hz), _BINS)
    return lo, hi


_BASS_BINS = _bin_range(20, 250)
_MID_BINS = _bin_range(250, 4000)
_TREBLE_BINS = _bin_range(4000, 18000)
_ULTRASONIC_BIN = _bin_range(ULTRASONIC_HZ, NAMING_SR)[0]
_ABOVE_CORE_BIN = _bin_range(CORE_NYQUIST_HZ, NAMING_SR)[0]


def _decode_mono(path: Path, max_seconds: float | None) -> list[float]:
    """Mono 44.1 kHz via the shared decoder contract (owned WAV
    first, FFmpeg fallback)."""
    samples, _report = decode_audio(path, NAMING_SR, 1, max_seconds)
    return samples


def _decode_mono_report(path: Path,
                        max_seconds: float | None):
    samples, report = decode_audio(path, NAMING_SR, 1, max_seconds)
    return samples, report


def naming_features(samples: list[float]) -> dict:
    # Defence in depth (B2/B8): decoder sanitises, but a
    # direct caller must not crash pstdev or read 600 dB.
    # B12: C-speed clean check (sum catches NaN/Inf, min/max
    # catch magnitude) instead of a per-sample generator.
    sample_sum = sum(samples)
    if samples and not (math.isfinite(sample_sum)
                        and -4.0 <= min(samples)
                        and max(samples) <= 4.0):
        samples = [0.0 if not math.isfinite(v)
                   else max(-4.0, min(4.0, v)) for v in samples]
        sample_sum = sum(samples)
    window = _WINDOW
    bins = _BINS
    band_power = {"bass": 0.0, "mid": 0.0, "treble": 0.0}
    ultrasonic_power = 0.0
    above_core_power = 0.0
    total_power = 0.0
    keep_power = 0.0
    centroid_num = 0.0
    flatness_values = []
    starts = list(range(0, max(0, len(samples) - FRAME + 1), HOP))
    for s in starts:
        spec = _fft([complex(v * w, 0.0) for v, w in
                     zip(samples[s:s + FRAME], window)])
        mag = list(map(abs, spec[:bins]))
        power = list(map(mul, mag, mag))
        total_power += sum(power)
        centroid_num += sum(map(mul, power, _BIN_FREQS))
        ultrasonic_power += sum(power[_ULTRASONIC_BIN:])
        above_core_power += sum(power[_ABOVE_CORE_BIN:])
        band_power["bass"] += sum(power[slice(*_BASS_BINS)])
        band_power["mid"] += sum(power[slice(*_MID_BINS)])
        band_power["treble"] += sum(power[slice(*_TREBLE_BINS)])
        peaks = [b for b in range(4, bins - 1)
                 if mag[b] > mag[b - 1] and mag[b] >= mag[b + 1]]
        keep: set[int] = set()
        for b in heapq.nlargest(TOP_K, peaks, key=mag.__getitem__):
            keep.add(b)
            if b > 0:
                keep.add(b - 1)
            if b < bins - 1:
                keep.add(b + 1)
        keep_power += sum(power[b] for b in sorted(keep))
        mean_mag = sum(mag) / bins
        if mean_mag > 0:
            geo = math.exp(
                sum(map(math.log, [m + 1e-12 for m in mag])) / bins)
            flatness_values.append(geo / mean_mag)
    bands = {k: round(v / total_power, 3) if total_power else 0.0
             for k, v in band_power.items()}
    partial_frac = keep_power / total_power if total_power else 0.0
    # Envelope / onsets / crest.
    w = 441
    env = []
    for s in range(0, len(samples) - w + 1, w):
        seg = samples[s:s + w]
        env.append(math.sqrt(sum(map(mul, seg, seg)) / w + 1e-18))
    env_mean = statistics.mean(env) if env else 0.0
    env_cv = (statistics.pstdev(env) / env_mean) if env_mean else 0.0
    # Duty cycle: how much of the time is actually quiet, and
    # how loud the bed under the events is (see QUIET_ENV_DB).
    quiet_thr = 10 ** (QUIET_ENV_DB / 20.0)
    quiet_fraction = (sum(1 for e in env if e < quiet_thr)
                      / len(env)) if env else 0.0
    if env:
        env_sorted = sorted(env)
        bed = env_sorted[min(len(env_sorted) - 1,
                             int(0.10 * len(env_sorted)))]
        bed_level_db = max(-140.0, 20.0 * math.log10(max(bed, 1e-9)))
    else:
        bed_level_db = -140.0
    jumps = [math.log(env[i + 1] + 1e-9) - math.log(env[i] + 1e-9)
             for i in range(len(env) - 1)]
    duration = len(samples) / NAMING_SR
    onset_rate = sum(1 for j in jumps if j > 0.5) / duration if duration else 0.0
    rms = (math.sqrt(sum(map(mul, samples, samples)) / len(samples))
           if samples else 0.0)
    peak = max(map(abs, samples), default=0.0)
    crest = peak / (rms + 1e-12)
    # Level / DC evidence for the audibility gate (B4/B5).
    dc_offset = sample_sum / len(samples) if samples else 0.0
    mean_sq = rms * rms
    dc_share = (dc_offset * dc_offset / mean_sq) if mean_sq else 0.0
    rms_db = 20.0 * math.log10(max(rms, 1e-7))
    peak_db = 20.0 * math.log10(max(peak, 1e-7))
    # Pitch by FFT autocorrelation every 0.25 s, 60-800 Hz.
    pitches, confs = [], []
    pf, ph = 4410, 11025
    # B12: 8192 suffices (see table note above); was 16384.
    fft_size = 8192
    for s in range(0, max(0, len(samples) - pf), ph):
        seg = samples[s:s + pf]
        seg_rms = math.sqrt(sum(map(mul, seg, seg)) / pf)
        if seg_rms < 1e-4:
            continue
        mean = sum(seg) / pf
        spec = _fft([complex(v - mean, 0.0) for v in seg]
                    + [0j] * (fft_size - pf))
        ac = _fft([complex(v.real * v.real + v.imag * v.imag, 0.0)
                   for v in spec], invert=True)
        lo, hi = NAMING_SR // 800, NAMING_SR // 60
        lag = max(range(lo, hi), key=lambda i: ac[i].real)
        conf = ac[lag].real / (ac[0].real + 1e-18)
        if conf > 0.3:
            pitches.append(NAMING_SR / lag)
            confs.append(conf)
    return {
        "bands": bands,
        "centroid_hz": round(centroid_num / total_power) if total_power else None,
        "flatness": round(statistics.median(flatness_values), 4)
        if flatness_values else None,
        "partial_frac": round(partial_frac, 3),
        "residual_frac": round(1 - partial_frac, 3),
        "env_cv": round(env_cv, 3),
        "quiet_fraction": round(quiet_fraction, 3),
        "bed_level_db": round(bed_level_db, 2),
        "onset_rate_per_sec": round(onset_rate, 2),
        "crest": round(crest, 2),
        "pitch_median_hz": round(statistics.median(pitches)) if pitches else None,
        "pitch_confidence": round(statistics.median(confs), 3) if confs else 0.0,
        "rms_db": round(rms_db, 2),
        "peak_db": round(peak_db, 2),
        "dc_offset": round(dc_offset, 6),
        "dc_share": round(dc_share, 4),
        "ultrasonic_share": round(
            ultrasonic_power / total_power, 4) if total_power else 0.0,
        "above_core_share": round(
            above_core_power / total_power, 4) if total_power else 0.0,
        "duration_sec": round(len(samples) / NAMING_SR, 3),
    }


# Stage-2 naming margin law (2026-12-17): every name's
# confidence is margin-aware -- at the deciding threshold
# (edge) it is <= 0.75, and a decisive margin earns at least
# edge + 0.10 after 2-dp rounding. No 0.95 from a constant
# alone. Basis names the route that actually fired and
# admits own-threshold-only margin (precedence/rival margin
# is not scored). Gate names (silence/too-short/DC/
# ultrasonic/antiphase) carry gate confidence beside a
# null/unknown content_confidence: no borrowed high gate
# number for UNKNOWN content.
#
# Fixture-expansion recalibration (2026-12-17, plan hashed
# before fitting): NAMING_EDGE_SHIFT is the single fitted
# parameter, chosen on the fit half only by the predeclared
# rule in FIXTURE-EXPANSION-PLAN.md section 3 (smallest
# delta in {0.00..0.05} with fit stated mean >= fit measured
# - 0.10). It shifts every scaled() edge and cap (cap
# capped at 0.95; mixed-generic fixed 0.50 unchanged), so
# edge <= 0.75 and decisive gap >= 0.10 hold for any
# delta <= 0.05. Score rows were not used to choose it.
# Fitted 2026-12-17: fit n=45, measured 0.9778, stated
# 0.7669 at delta 0; no delta reached measured-0.10, cap
# bound at 0.05 (fit stated 0.8160, still outside +-0.15).
NAMING_EDGE_SHIFT = 0.05
_CONTENT_UNKNOWN_NAMES = {
    "silence / below audibility gate",
    "too short to name, content UNKNOWN",
    "DC offset, no audible oscillation",
    "ultrasonic content above audibility gate",
    "antiphase stereo, mono content UNKNOWN",
}
_HF_NAMES = {
    "ultrasonic content above audibility gate",
    "high-frequency tonal sound above core bound",
    "high-frequency noise-like sound above core bound",
}


def _clamp01(value: float) -> float:
    return min(1.0, max(0.0, value))


def _margin_confidence(name: str, f: dict):
    """(value, basis_token, margin_note) for a decided name.

    Margin 0 = sitting on the deciding threshold, 1 =
    decisive. Value = edge + (cap - edge) * margin, with
    cap - edge >= 0.10 for every name except the generic
    mixed bucket (fixed 0.50, no texture claimed).
    """
    def scaled(edge, cap, margin, token, note):
        edge = edge + NAMING_EDGE_SHIFT
        cap = min(cap + NAMING_EDGE_SHIFT, 0.95)
        value = round(edge + (cap - edge) * _clamp01(margin), 2)
        return value, token, note

    peak_db = f.get("peak_db")
    rms_db = f.get("rms_db")
    if name == "silence / below audibility gate":
        if peak_db is not None and peak_db <= AUDIBILITY_PEAK_DB:
            return scaled(
                0.70, 0.95, (AUDIBILITY_PEAK_DB - peak_db) / 40.0,
                "margin:silence-peak-gate",
                f"peak-gate route: peak {peak_db} dBFS margin "
                f"below {AUDIBILITY_PEAK_DB:.0f} dBFS gate")
        return scaled(
            0.70, 0.95,
            ((QUIET_RMS_DB - rms_db) / 40.0 if rms_db is not None
             else 0.0),
            "margin:silence-rms-gate",
            f"RMS-gate route: RMS {rms_db} dBFS margin below "
            f"{QUIET_RMS_DB:.0f} dBFS gate, crest {f.get('crest')}")
    if name == "too short to name, content UNKNOWN":
        duration = f.get("duration_sec") or 0.0
        return scaled(
            0.70, 0.95, (NAMING_MIN_SEC - duration) / NAMING_MIN_SEC,
            "margin:too-short",
            f"duration {duration} s reversed-distance margin "
            f"under one naming frame ({NAMING_MIN_SEC:.3f} s)")
    if name == "DC offset, no audible oscillation":
        share01 = _clamp01((f.get("dc_share", 0.0) - DC_SHARE)
                           / (1.0 - DC_SHARE))
        offset = abs(f.get("dc_offset", 0.0))
        offset01 = _clamp01(
            math.log10(offset / DC_MIN_OFFSET) / 2.0
            if offset > 0 else 0.0)
        return scaled(
            0.70, 0.95, min(share01, offset01), "margin:dc-dual",
            f"DC dual margin: dc_share {f.get('dc_share')} over "
            f"{DC_SHARE} and |dc_offset| {offset} over "
            f"{DC_MIN_OFFSET}")
    if name == "ultrasonic content above audibility gate":
        share = f.get("ultrasonic_share", 0.0)
        return scaled(
            0.70, 0.90, (share - ULTRASONIC_SHARE)
            / (1.0 - ULTRASONIC_SHARE),
            "margin:ultrasonic-share",
            f"ultrasonic share {share} margin over "
            f"{ULTRASONIC_SHARE} gate")
    if name == "sparse events in silence":
        qf = f.get("quiet_fraction", 0.0)
        margin = min(
            _clamp01((qf - SPARSE_MIN_QUIET_FRACTION) / 0.4),
            _clamp01((3.0 - f["onset_rate_per_sec"]) / 3.0),
            _clamp01((f["env_cv"] - 1.0) / 1.0))
        return scaled(
            0.70, 0.90, margin, "margin:sparse-duty-cycle",
            f"quiet fraction {qf} margin over duty-cycle gate, "
            f"onset rate {f['onset_rate_per_sec']}/s, envelope "
            f"variation {f['env_cv']}")
    if name in ("high-frequency tonal sound above core bound",
                "high-frequency noise-like sound above core bound"):
        share = f.get("above_core_share", 0.0)
        centroid = f.get("centroid_hz") or 0
        routes = []
        margins = []
        if share >= ABOVE_CORE_SHARE:
            routes.append(f"above-core share {share:.1%}")
            margins.append(_clamp01(
                (share - ABOVE_CORE_SHARE) / (1.0 - ABOVE_CORE_SHARE)))
        if centroid >= CORE_NYQUIST_HZ:
            routes.append(f"centroid {centroid} Hz")
            margins.append(_clamp01(
                (centroid - CORE_NYQUIST_HZ) / CORE_NYQUIST_HZ))
        tonal = name.startswith("high-frequency tonal")
        partial = f["partial_frac"]
        partial01 = (_clamp01((partial - 0.88) / 0.12) if tonal
                     else _clamp01((0.88 - partial) / 0.88))
        cap = 0.85 if tonal else 0.80
        return scaled(
            0.70, cap,
            min(max(margins) if margins else 0.0, partial01),
            "margin:hf-core-bound",
            "core-bound route(s) fired: " + ", ".join(routes)
            + f"; partial fraction {partial} "
            + ("over" if tonal else "at/under") + " 0.88 tonal split")
    if name == "noise-like sound, no stable pitch":
        flat = f.get("flatness") or 0.0
        routes = []
        margins = []
        if f["partial_frac"] < 0.82 and f["pitch_confidence"] < 0.5:
            routes.append(
                f"partial route (partials {f['partial_frac']} "
                f"under 0.82, pitch confidence "
                f"{f['pitch_confidence']} under 0.5)")
            margins.append(min(
                _clamp01((0.82 - f["partial_frac"]) / 0.82),
                _clamp01((0.5 - f["pitch_confidence"]) / 0.5)))
        if flat >= 0.30 and f["pitch_confidence"] <= 0.75:
            routes.append(
                f"flatness route (flatness {flat} over 0.30, "
                f"pitch confidence {f['pitch_confidence']} "
                "at/under 0.75)")
            margins.append(min(
                _clamp01((flat - 0.30) / 0.30),
                _clamp01((0.75 - f["pitch_confidence"]) / 0.75)))
        return scaled(
            0.70, 0.90, max(margins) if margins else 0.0,
            "margin:noise-route",
            "noise route(s) fired: " + "; ".join(routes))
    if name == "percussive / rhythmic hits":
        legs = []
        margins = []
        if f["onset_rate_per_sec"] >= 2.5 and f["env_cv"] > 0.8:
            legs.append("leg 1 (onset >= 2.5/s, env_cv > 0.8)")
            margins.append(min(
                _clamp01((f["onset_rate_per_sec"] - 2.5) / 2.5),
                _clamp01((f["env_cv"] - 0.8) / 0.4)))
        if f["onset_rate_per_sec"] >= 4.0 and f["env_cv"] >= 0.62:
            legs.append("leg 2 (onset >= 4/s, env_cv >= 0.62)")
            margins.append(min(
                _clamp01((f["onset_rate_per_sec"] - 4.0) / 4.0),
                _clamp01((f["env_cv"] - 0.62) / 0.38)))
        return scaled(
            0.70, 0.85, max(margins) if margins else 0.0,
            "margin:percussive-legs",
            "percussive " + ", ".join(legs)
            + f" fired: {f['onset_rate_per_sec']} onsets/s, "
            f"envelope variation {f['env_cv']}")
    if name == "sustained pitched source, voice-like":
        margin = min(
            _clamp01((f["pitch_confidence"] - 0.8) / 0.2),
            _clamp01((200 - (f["pitch_median_hz"] or 200)) / 140.0),
            _clamp01((f["partial_frac"] - 0.9) / 0.1),
            _clamp01((2.0 - f["onset_rate_per_sec"]) / 2.0))
        return scaled(
            0.70, 0.95, margin, "margin:voice-like",
            f"pitch {f['pitch_median_hz']} Hz (bound 200), pitch "
            f"confidence {f['pitch_confidence']} over 0.8, "
            f"partials {f['partial_frac']} over 0.9, onsets "
            f"{f['onset_rate_per_sec']}/s under 2")
    if name == "sustained tonal bed / pad, no single pitch":
        margin = min(
            _clamp01((f["partial_frac"] - 0.98) / 0.02),
            _clamp01((0.6 - f["pitch_confidence"]) / 0.6))
        return scaled(
            0.70, 0.85, margin, "margin:tonal-bed",
            f"partials {f['partial_frac']} over 0.98, pitch "
            f"confidence {f['pitch_confidence']} under 0.6")
    if name == "sustained pitched source, voice-like range":
        pitch = f["pitch_median_hz"] or 70
        margin = min(
            _clamp01((f["pitch_confidence"] - 0.6) / 0.4),
            _clamp01(min(pitch - 70, 500 - pitch) / 215.0),
            _clamp01((f["partial_frac"] - 0.9) / 0.1),
            _clamp01((1.0 - f["onset_rate_per_sec"]) / 1.0))
        return scaled(
            0.70, 0.90, margin, "margin:voice-like-range",
            f"pitch {pitch} Hz inside 70-500 bounds, pitch "
            f"confidence {f['pitch_confidence']} over 0.6, "
            f"partials {f['partial_frac']} over 0.9, onsets "
            f"{f['onset_rate_per_sec']}/s under 1")
    if name == "dense bass-heavy sound":
        bass = f["bands"]["bass"]
        margin = min(_clamp01((f["partial_frac"] - 0.88) / 0.10),
                     _clamp01((bass - 0.35) / 0.50))
        return scaled(
            0.65, 0.75, margin, "margin:dense-bass",
            f"bass share {bass} over 0.35, partials "
            f"{f['partial_frac']} over 0.88")
    if name == "tonal layered sound with rhythmic layer":
        return scaled(
            0.70, 0.80, (f["partial_frac"] - 0.88) / 0.10,
            "margin:tonal-layered",
            f"partials {f['partial_frac']} over 0.88")
    # Generic bucket: no specific texture claimed.
    return 0.50, "margin:mixed-generic", \
        "generic bucket; no specific texture claimed"


def _confidence_entry(name: str, f: dict,
                      unknown_discards: bool = False) -> dict:
    """Gate confidence entry + content_confidence (scalar).

    content_confidence is null where content is UNKNOWN,
    with the unknown claim spelled out in
    content_confidence_detail; otherwise it equals the
    margin value (texture actually named). Unknown discards
    cap HF/ultrasonic names at 0.75 and other names at 0.85
    (indirect dependence), basis token named.
    """
    value, token, note = _margin_confidence(name, f)
    basis = (f"[{token}] margin-aware rule evidence strength "
             f"({note}); own-threshold margin only, precedence/"
             "rival margin not scored; edge shift "
             f"+{NAMING_EDGE_SHIFT:.2f} fitted on fit half of "
             "fixture-expansion calibration; proof uncalibrated, "
             "blind test owed")
    if unknown_discards:
        cap = 0.75 if name in _HF_NAMES else 0.85
        discard_token = ("unknown-discards-hf-cap"
                         if name in _HF_NAMES
                         else "unknown-discards-indirect")
        if value > cap:
            value = cap
        basis += (f"; [{discard_token}] unknown discards: "
                  f"naming confidence capped at {cap}")
        token = discard_token
    if name in _CONTENT_UNKNOWN_NAMES:
        content_value = None
        content_detail = {
            "confidence": None,
            "level": "unknown",
            "basis": ("[content-unknown] gate certainty is not "
                      "content certainty: what is sounding "
                      "behind this gate is UNKNOWN"),
            "basis_token": "content-unknown",
            "proof_state": "unknown",
            "proof_detail": UNKNOWN_PROOF_DETAIL,
        }
    else:
        content_value = value
        content_detail = {
            "confidence": value,
            "level": confidence_level(value),
            "basis": ("[content-named] texture content named "
                      "from present deciding evidence; identity "
                      "stays UNKNOWN where evidence does not "
                      "separate it"),
            "basis_token": "content-named",
            "proof_state": NAMING_CONFIDENCE_PROOF_STATE,
            "proof_detail": NAMING_CONFIDENCE_PROOF_DETAIL,
        }
    return {
        "confidence": value,
        "level": confidence_level(value),
        "basis": basis,
        "basis_token": token,
        "proof_state": NAMING_CONFIDENCE_PROOF_STATE,
        "proof_detail": NAMING_CONFIDENCE_PROOF_DETAIL,
        "content_confidence": content_value,
        "content_confidence_detail": content_detail,
    }


def name_from_features(f: dict,
                       unknown_discards: bool = False) -> dict:
    """Transparent rules; name is INFERRED, evidence OBSERVED.

    Audibility/DC gates run first (B4/B5): silence, DC offset
    and ultrasonic content are named as what they are, never
    fall through to noise/layered names. Missing gate features
    (older feature dicts) skip the gates, as before."""
    peak_db = f.get("peak_db")
    rms_db = f.get("rms_db")
    if peak_db is not None and peak_db <= AUDIBILITY_PEAK_DB:
        name = "silence / below audibility gate"
        unknown = "any content below the -60 dBFS peak gate"
        evidence = (f"peak {peak_db} dBFS, RMS {f.get('rms_db')} dBFS: "
                    "nothing sounds above the audibility gate")
    elif f.get("duration_sec") is not None \
            and f["duration_sec"] < NAMING_MIN_SEC:
        # B7: no FFT frame exists; do not fall through to noise.
        name = "too short to name, content UNKNOWN"
        unknown = "what the too-short sound is"
        evidence = (f"duration {f['duration_sec']} s is under one "
                    f"naming frame ({NAMING_MIN_SEC:.3f} s); peak "
                    f"{peak_db} dBFS, RMS {rms_db} dBFS measured, "
                    "texture not established")
    elif (rms_db is not None and rms_db <= QUIET_RMS_DB
            and f.get("crest", 0.0) <= QUIET_MAX_CREST):
        # G5: quiet sound; core bands read 0.0 at
        # this RMS, so naming must not claim tonal either.
        name = "silence / below audibility gate"
        unknown = "any content at or below -60 dBFS RMS"
        evidence = (f"RMS {rms_db} dBFS (peak {peak_db} "
                    f"dBFS, crest {f.get('crest')}): at/below the "
                    "-60 dB RMS gate where core band shares read "
                    "0.0; not named tonal")
    elif (f.get("dc_share", 0.0) >= DC_SHARE
            and abs(f.get("dc_offset", 0.0)) >= DC_MIN_OFFSET):
        name = "DC offset, no audible oscillation"
        unknown = "whether any sound sits under the offset"
        evidence = (f"constant offset {f['dc_offset']} carries "
                    f"{f['dc_share']:.1%} of the power; RMS "
                    f"{f.get('rms_db')} dBFS is offset, not sound")
    elif f.get("ultrasonic_share", 0.0) >= ULTRASONIC_SHARE:
        name = "ultrasonic content above audibility gate"
        unknown = "any audible content under the ultrasonic energy"
        evidence = (f"{f['ultrasonic_share']:.1%} of power above "
                    f"{ULTRASONIC_HZ} Hz, centroid "
                    f"{f['centroid_hz']} Hz: above the audibility "
                    "gate, not an audible sound")
    elif (f.get("quiet_fraction", 0.0) >= SPARSE_MIN_QUIET_FRACTION
          and f["onset_rate_per_sec"] <= 3.0 and f["env_cv"] >= 1.0):
        # Duty-cycle sparse (pilot fix): actual quiet between
        # events, confirmed in evidence. Crest alone no longer
        # names sparse; eventful noise routes below instead.
        name, unknown = "sparse events in silence", "what the events are"
        evidence = (f"quiet fraction {f['quiet_fraction']} of 10 ms "
                    f"frames below {QUIET_ENV_DB:.0f} dBFS, bed level "
                    f"{f.get('bed_level_db')} dBFS, crest factor "
                    f"{f['crest']}, envelope variation {f['env_cv']}")
    elif (f.get("above_core_share", 0.0) >= ABOVE_CORE_SHARE
          or (f.get("centroid_hz") or 0) >= CORE_NYQUIST_HZ):
        # G3 centroid/core gate: majority power (or the
        # centroid) above the 8 kHz core Nyquist. The pitch
        # tracker aliases there (12 kHz -> 324 Hz), so no
        # voice-like name; texture above the bound only.
        tonal = f["partial_frac"] > 0.88
        name = ("high-frequency tonal sound above core bound"
                if tonal else
                "high-frequency noise-like sound above core bound")
        unknown = ("source identity; content the 16 kHz mono "
                   "core cannot hear")
        evidence = (f"{f.get('above_core_share', 0.0):.1%} of power "
                    f"above {CORE_NYQUIST_HZ} Hz, centroid "
                    f"{f['centroid_hz']} Hz, partials "
                    f"{f['partial_frac']}: naming hears 44.1 kHz, "
                    "the core hears mono 16 kHz, so core pitch/"
                    "level there is alias/discarded residue, "
                    "not voice evidence")
    elif ((f["partial_frac"] < 0.82 and f["pitch_confidence"] < 0.5)
          or ((f.get("flatness") or 0.0) >= 0.30
              and f["pitch_confidence"] <= 0.75)):
        # Widened noise route (pilot fix, fixture sweep
        # research/tools/naming_fixture_sweep.py): rain/frying/
        # fan carry a flat noise bed even when partial fraction
        # or hum pitch confidence blocked the old gate. Runs
        # before percussive so eventful noise is not hits.
        name, unknown = "noise-like sound, no stable pitch", "exact noise source"
        evidence = (f"flatness {f.get('flatness')}, residual "
                    f"{f['residual_frac']}, pitch confidence "
                    f"{f['pitch_confidence']}, quiet fraction "
                    f"{f.get('quiet_fraction')}, bed level "
                    f"{f.get('bed_level_db')} dBFS")
    elif ((f["onset_rate_per_sec"] >= 2.5 and f["env_cv"] > 0.8)
          or (f["onset_rate_per_sec"] >= 4.0
              and f["env_cv"] >= 0.62)):
        # Second percussive leg (pilot fix): tonal drum hits
        # and scratch bursts onset fast with moderate envelope
        # variation; the old env_cv > 0.8 leg alone dropped
        # them into generic mixed. Onset floor 4/s keeps
        # Kun/Weight (2.26/s) and rickshaw env_cv 0.596 out.
        name, unknown = "percussive / rhythmic hits", "which drum/instrument"
        evidence = f"{f['onset_rate_per_sec']} onsets/s, envelope variation {f['env_cv']}"
    elif (f["pitch_confidence"] >= 0.8 and f["pitch_median_hz"]
          and f["pitch_median_hz"] <= 200 and f["partial_frac"] > 0.9
          and f["onset_rate_per_sec"] < 2.0):
        name, unknown = "sustained pitched source, voice-like", \
            "voice vs instrument, words"
        evidence = (f"pitch {f['pitch_median_hz']} Hz conf "
                    f"{f['pitch_confidence']}, partials {f['partial_frac']}")
    elif f["partial_frac"] > 0.98 and f["pitch_confidence"] < 0.6:
        name, unknown = "sustained tonal bed / pad, no single pitch", \
            "which instrument"
        evidence = (f"partials {f['partial_frac']}, pitch confidence "
                    f"{f['pitch_confidence']}")
    elif (f["pitch_confidence"] >= 0.6 and f["pitch_median_hz"]
          and 70 <= f["pitch_median_hz"] <= 500
          and f["partial_frac"] > 0.9 and f["onset_rate_per_sec"] < 1.0):
        name, unknown = "sustained pitched source, voice-like range", \
            "voice vs instrument, words"
        evidence = (f"pitch {f['pitch_median_hz']} Hz conf "
                    f"{f['pitch_confidence']}, partials {f['partial_frac']}")
    elif f["partial_frac"] > 0.88 and f["bands"]["bass"] > 0.35:
        name, unknown = "dense bass-heavy sound", \
            "individual sources, acoustic vs electronic"
        evidence = (f"bass share {f['bands']['bass']}, partials "
                    f"{f['partial_frac']}, centroid {f['centroid_hz']} Hz")
    elif f["partial_frac"] > 0.88:
        name, unknown = "tonal layered sound with rhythmic layer", \
            "individual sources"
        evidence = (f"partials {f['partial_frac']}, onsets "
                    f"{f['onset_rate_per_sec']}/s, centroid {f['centroid_hz']} Hz")
    else:
        name, unknown = "mixed sound, texture only", "source identity"
        evidence = f"partials {f['partial_frac']}, flatness {f['flatness']}"
    # Stage-2 margin confidence: edge <= 0.75, decisive
    # >= edge + 0.10, route-true basis, content_confidence
    # null/unknown behind gates (see _confidence_entry).
    confidence = _confidence_entry(name, f, unknown_discards)
    result = {
        "confidence": confidence,
        "content_confidence": confidence["content_confidence"],
        "content_confidence_detail":
            confidence["content_confidence_detail"],
        "name": name,
        "name_label": "INFERRED",
        "evidence": evidence,
        "evidence_label": "OBSERVED",
        "unknown": unknown,
        "unknown_label": "UNKNOWN",
        "proof_state": NAMING_PROOF_STATE,
        "proof_detail": NAMING_PROOF_DETAIL,
        "features": f,
    }
    if name.endswith("above core bound"):
        # G3 bound surfacing, like encoder_bound: consumers
        # joining naming to the core report must see that the
        # core did not hear this content.
        result["core_bound"] = (
            f"majority/centroid power above {CORE_NYQUIST_HZ} Hz: "
            "the 16 kHz mono core cannot measure it; any core "
            "pitch or level there is alias/discarded residue")
    return result


def naming_timeline(samples: list[float],
                    window_sec: float = 5.0,
                    unknown_discards: bool = False) -> dict:
    """Name each window; merge neighbours with the same name.

    Information-gap 1 (owner, 2026-12-13): one whole-file name
    hides the song's story. The timeline shows when what is
    sounding changes, each window evidence-labelled.
    """
    width = int(window_sec * NAMING_SR)
    windows = []
    for start in range(0, len(samples), width):
        segment = samples[start:start + width]
        if len(segment) < NAMING_SR:
            break
        named = name_from_features(naming_features(segment),
                                   unknown_discards)
        windows.append({
            "start_sec": round(start / NAMING_SR, 3),
            "end_sec": round((start + len(segment)) / NAMING_SR, 3),
            "name": named["name"],
            "name_label": "INFERRED",
            "evidence": named["evidence"],
            "evidence_label": "OBSERVED",
            "unknown": named["unknown"],
            "unknown_label": "UNKNOWN",
            "proof_state": NAMING_PROOF_STATE,
            "confidence": named["confidence"],
            "content_confidence": named["content_confidence"],
            "content_confidence_detail":
                named["content_confidence_detail"],
            **({"core_bound": named["core_bound"]}
               if "core_bound" in named else {}),
        })
    segments = []
    for win in windows:
        if segments and segments[-1]["name"] == win["name"]:
            segments[-1]["end_sec"] = win["end_sec"]
            segments[-1]["windows"] += 1
        else:
            segments.append({
                "start_sec": win["start_sec"],
                "end_sec": win["end_sec"],
                "name": win["name"],
                "name_label": "INFERRED",
                "windows": 1,
            })
    # B9: say explicitly when no segment could form, so a
    # section story never has to guess "not run".
    return {"window_sec": window_sec, "windows": windows,
            "segments": segments,
            "min_segment_sec": 1.0,
            "too_short": not windows,
            "duration_sec": round(len(samples) / NAMING_SR, 3)}


def naming_audio_file(audio_path: str,
                      max_seconds: float | None = None) -> dict:
    path = Path(audio_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")
    samples, report = _decode_mono_report(path, max_seconds)
    # Unknown discards (FFmpeg fallback / owned-decoder
    # fallback): naming is indirect evidence, capped 0.85;
    # HF/ultrasonic names capped 0.75 (stage-2 plan §2).
    unknown_discards = bool(
        report.get("discards") is None
        or report.get("decoder") == "ffmpeg"
        or any(d.get("kind") == "owned-decoder-fallback"
               for d in (report.get("discards") or [])))
    result = name_from_features(naming_features(samples),
                                unknown_discards)
    # B4/G8: antiphase stereo cancels in this mono decode.
    # The decoder names the bound in its discards; naming
    # must surface it as UNKNOWN content, not name the
    # cancelled mono residue as noise/silence.
    antiphase = next(
        (d for d in (report.get("discards") or [])
         if d.get("kind") == "stereo-cancellation"), None)
    if antiphase is not None:
        result["name"] = "antiphase stereo, mono content UNKNOWN"
        result["evidence"] = antiphase["detail"]
        result["unknown"] = ("what is sounding in either channel; "
                             "mono hearing cancels it")
        # Gate margin from measured correlation: -0.9 is the
        # edge (0.70 + fitted edge shift), -1.0 decisive
        # (0.95). Content stays null/unknown; no borrowed
        # gate number.
        corr = antiphase.get("correlation")
        margin = (_clamp01((-corr - 0.9) / 0.1)
                  if isinstance(corr, (int, float)) else 0.0)
        edge = 0.70 + NAMING_EDGE_SHIFT
        value = round(edge + (0.95 - edge) * margin, 2)
        if unknown_discards:
            value = min(value, 0.85)
        result["confidence"] = {
            "confidence": value,
            "level": confidence_level(value),
            "basis": ("[margin:antiphase-correlation] measured "
                      f"channel correlation {corr} with both "
                      "channels sounding; mono bound, not a "
                      "texture guess; own-threshold margin only"
                      + ("; [unknown-discards-indirect] unknown "
                         "discards: capped at 0.85"
                         if unknown_discards else "")),
            "basis_token": ("unknown-discards-indirect"
                            if unknown_discards
                            else "margin:antiphase-correlation"),
            "proof_state": NAMING_CONFIDENCE_PROOF_STATE,
            "proof_detail": NAMING_CONFIDENCE_PROOF_DETAIL,
            "content_confidence": None,
            "content_confidence_detail": {
                "confidence": None,
                "level": "unknown",
                "basis": ("[content-unknown] antiphase stereo: "
                          "mono content UNKNOWN"),
                "basis_token": "content-unknown",
                "proof_state": "unknown",
                "proof_detail": UNKNOWN_PROOF_DETAIL,
            }}
        result["content_confidence"] = None
        result["content_confidence_detail"] = \
            result["confidence"]["content_confidence_detail"]
        result["stereo_cancellation"] = antiphase
    # REPORT integration: name unchanged; evidence carries the
    # encoder-shaped bound when discards say it applies.
    note = encoder_shaped_note(
        {"decoder": report.get("decoder"),
         "discards": report.get("discards"),
         "decoder_report": report})
    if note:
        result["evidence"] = result["evidence"] + "; " + note
        result["encoder_bound"] = note
    result["timeline"] = naming_timeline(samples,
                                         unknown_discards=unknown_discards)
    if antiphase is not None:
        # Whole-file bound: every timeline window heard the
        # same cancelled mono, so no window keeps a texture
        # name for residue.
        for win in result["timeline"]["windows"]:
            win["name"] = result["name"]
            win["evidence"] = antiphase["detail"]
            win["unknown"] = result["unknown"]
            win["confidence"] = result["confidence"]
            win["content_confidence"] = None
            win["content_confidence_detail"] = \
                result["content_confidence_detail"]
        for seg in result["timeline"]["segments"]:
            seg["name"] = result["name"]
    result["method"] = ("naming ministry: transparent rules on partials/"
                        "residual/pitch/onset/band features; texture "
                        "names only, identity UNKNOWN where evidence "
                        "does not separate it; pure Python (B12 bound: "
                        "~0.35 s per second of audio for whole-file "
                        "features plus the same again for the 5 s "
                        "timeline windows, measured 2026-12-14; the "
                        "Rust naming path is the fast path)")
    result["duration_sec"] = round(len(samples) / NAMING_SR, 3)
    return result
