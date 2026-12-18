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
from ministries.proof_state import (NAMING_PROOF_DETAIL,
                                     NAMING_PROOF_STATE)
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


def name_from_features(f: dict) -> dict:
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
    # Confidence calibrated on known-truth fixtures 2026-12-14
    # (research/tools/confidence_calibration.py); texture only.
    # Margin-aware since the blind-pilot fix: the per-name base
    # is adjusted by distance from the deciding boundary, so a
    # call sitting on a threshold cannot report the full base.
    # Sparse confidence is earned by quiet fraction (duty-cycle
    # confirmation in evidence); mixed stays at 0.50.
    conf_value = {
        "silence / below audibility gate": 0.95,
        "too short to name, content UNKNOWN": 0.95,
        "DC offset, no audible oscillation": 0.95,
        "ultrasonic content above audibility gate": 0.90,
        "antiphase stereo, mono content UNKNOWN": 0.95,
        "sparse events in silence": 0.90,
        "noise-like sound, no stable pitch": 0.90,
        "percussive / rhythmic hits": 0.85,
        "sustained pitched source, voice-like": 0.95,
        "sustained tonal bed / pad, no single pitch": 0.85,
        "sustained pitched source, voice-like range": 0.90,
        "dense bass-heavy sound": 0.75,
        "tonal layered sound with rhythmic layer": 0.80,
        "mixed sound, texture only": 0.50,
        "high-frequency tonal sound above core bound": 0.85,
        "high-frequency noise-like sound above core bound": 0.80,
    }.get(name, 0.50)
    margin_note = "base rule confidence"
    if name == "sparse events in silence":
        qf = f.get("quiet_fraction", 0.0)
        conf_value = round(0.65 + 0.30 * min(
            1.0, max(0.0, (qf - SPARSE_MIN_QUIET_FRACTION) / 0.4)), 2)
        margin_note = f"quiet fraction {qf} margin over duty-cycle gate"
    elif name == "noise-like sound, no stable pitch":
        flat = f.get("flatness") or 0.0
        conf_value = round(0.72 + 0.18 * min(
            1.0, max(0.0, (flat - 0.30) / 0.30)), 2)
        margin_note = f"flatness {flat} margin over noise gate"
    elif name == "percussive / rhythmic hits":
        conf_value = round(0.68 + 0.17 * min(
            1.0, max(0.0, (f["env_cv"] - 0.62) / 0.38)), 2)
        margin_note = f"envelope variation {f['env_cv']} margin"
    elif name == "dense bass-heavy sound":
        bass = f["bands"]["bass"]
        conf_value = round(0.65 + 0.20 * min(
            1.0, max(0.0, (bass - 0.35) / 0.50)), 2)
        margin_note = f"bass share {bass} margin"
    elif name == "mixed sound, texture only":
        conf_value = 0.50
        margin_note = "generic bucket; no specific texture claimed"
    result = {
        "confidence": {"confidence": conf_value,
                       "level": "high" if conf_value >= 0.75 else "medium" if conf_value >= 0.4 else "low",
                       "basis": ("margin-aware rule evidence strength ("
                                 + margin_note + "); calibrated-on-"
                                 "fixtures 2026-12-14, blind test owed"),
                       "proof_state": "calibrated-on-fixtures"},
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
                    window_sec: float = 5.0) -> dict:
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
        named = name_from_features(naming_features(segment))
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
    result = name_from_features(naming_features(samples))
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
        result["confidence"] = {
            "confidence": 0.95, "level": "high",
            "basis": "measured channel correlation near -1 with "
                     "both channels sounding; mono bound, not a "
                     "texture guess",
            "proof_state": "calibrated-on-fixtures"}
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
    result["timeline"] = naming_timeline(samples)
    if antiphase is not None:
        # Whole-file bound: every timeline window heard the
        # same cancelled mono, so no window keeps a texture
        # name for residue.
        for win in result["timeline"]["windows"]:
            win["name"] = result["name"]
            win["evidence"] = antiphase["detail"]
            win["unknown"] = result["unknown"]
            win["confidence"] = result["confidence"]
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
