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

import math
import statistics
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
    window = [0.5 - 0.5 * math.cos(2 * math.pi * i / (FRAME - 1))
              for i in range(FRAME)]
    bins = FRAME // 2 + 1
    band_power = {"bass": 0.0, "mid": 0.0, "treble": 0.0}
    total_power = 0.0
    keep_power = 0.0
    centroid_num = 0.0
    flatness_values = []
    starts = list(range(0, max(0, len(samples) - FRAME + 1), HOP))
    for s in starts:
        spec = _fft([complex(samples[s + i] * window[i], 0.0)
                     for i in range(FRAME)])
        mag = [abs(spec[b]) for b in range(bins)]
        power = [m * m for m in mag]
        total_power += sum(power)
        for b in range(bins):
            freq = b * NAMING_SR / FRAME
            centroid_num += power[b] * freq
            if 20 <= freq < 250:
                band_power["bass"] += power[b]
            elif 250 <= freq < 4000:
                band_power["mid"] += power[b]
            elif 4000 <= freq < 18000:
                band_power["treble"] += power[b]
        peaks = [b for b in range(4, bins - 1)
                 if mag[b] > mag[b - 1] and mag[b] >= mag[b + 1]]
        peaks.sort(key=lambda b: -mag[b])
        keep = bytearray(bins)
        for b in peaks[:TOP_K]:
            keep[b] = 1
            if b > 0:
                keep[b - 1] = 1
            if b < bins - 1:
                keep[b + 1] = 1
        keep_power += sum(power[b] for b in range(bins) if keep[b])
        mean_mag = sum(mag) / bins
        if mean_mag > 0:
            geo = math.exp(sum(math.log(m + 1e-12) for m in mag) / bins)
            flatness_values.append(geo / mean_mag)
    bands = {k: round(v / total_power, 3) if total_power else 0.0
             for k, v in band_power.items()}
    partial_frac = keep_power / total_power if total_power else 0.0
    # Envelope / onsets / crest.
    w = 441
    env = []
    for s in range(0, len(samples) - w + 1, w):
        env.append(math.sqrt(sum(v * v for v in samples[s:s + w]) / w + 1e-18))
    env_mean = statistics.mean(env) if env else 0.0
    env_cv = (statistics.pstdev(env) / env_mean) if env_mean else 0.0
    jumps = [math.log(env[i + 1] + 1e-9) - math.log(env[i] + 1e-9)
             for i in range(len(env) - 1)]
    duration = len(samples) / NAMING_SR
    onset_rate = sum(1 for j in jumps if j > 0.5) / duration if duration else 0.0
    rms = math.sqrt(sum(v * v for v in samples) / len(samples)) if samples else 0.0
    crest = max((abs(v) for v in samples), default=0.0) / (rms + 1e-12)
    # Pitch by FFT autocorrelation every 0.25 s, 60-800 Hz.
    pitches, confs = [], []
    pf, ph = 4410, 11025
    fft_size = 16384
    for s in range(0, max(0, len(samples) - pf), ph):
        seg = samples[s:s + pf]
        seg_rms = math.sqrt(sum(v * v for v in seg) / pf)
        if seg_rms < 1e-4:
            continue
        mean = sum(seg) / pf
        spec = _fft([complex(seg[i] - mean, 0.0) for i in range(pf)]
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
        "onset_rate_per_sec": round(onset_rate, 2),
        "crest": round(crest, 2),
        "pitch_median_hz": round(statistics.median(pitches)) if pitches else None,
        "pitch_confidence": round(statistics.median(confs), 3) if confs else 0.0,
    }


def name_from_features(f: dict) -> dict:
    """Transparent rules; name is INFERRED, evidence OBSERVED."""
    if f["crest"] > 15:
        name, unknown = "sparse events in silence", "what the events are"
        evidence = f"crest factor {f['crest']}, envelope variation {f['env_cv']}"
    elif f["onset_rate_per_sec"] >= 2.5 and f["env_cv"] > 0.8:
        name, unknown = "percussive / rhythmic hits", "which drum/instrument"
        evidence = f"{f['onset_rate_per_sec']} onsets/s, envelope variation {f['env_cv']}"
    elif f["partial_frac"] < 0.82 and f["pitch_confidence"] < 0.5:
        name, unknown = "noise-like sound, no stable pitch", "exact noise source"
        evidence = f"residual {f['residual_frac']}, pitch confidence {f['pitch_confidence']}"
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
        name, unknown = "dense bass-heavy ensemble", \
            "individual instruments/voices, acoustic vs electronic"
        evidence = (f"bass share {f['bands']['bass']}, partials "
                    f"{f['partial_frac']}, centroid {f['centroid_hz']} Hz")
    elif f["partial_frac"] > 0.88:
        name, unknown = "tonal ensemble with rhythmic layer", \
            "individual instruments/voices"
        evidence = (f"partials {f['partial_frac']}, onsets "
                    f"{f['onset_rate_per_sec']}/s, centroid {f['centroid_hz']} Hz")
    else:
        name, unknown = "mixed sound, texture only", "source identity"
        evidence = f"partials {f['partial_frac']}, flatness {f['flatness']}"
    # Confidence calibrated on known-truth fixtures 2026-12-14
    # (research/tools/confidence_calibration.py); texture only.
    conf_value = {
        "sparse events in silence": 0.90,
        "noise-like sound, no stable pitch": 0.90,
        "percussive / rhythmic hits": 0.85,
        "sustained pitched source, voice-like": 0.95,
        "sustained tonal bed / pad, no single pitch": 0.85,
        "sustained pitched source, voice-like range": 0.90,
        "dense bass-heavy ensemble": 0.75,
        "tonal ensemble with rhythmic layer": 0.80,
        "mixed sound, texture only": 0.50,
    }.get(name, 0.50)
    return {
        "confidence": {"confidence": conf_value,
                       "level": "high" if conf_value >= 0.75 else "medium" if conf_value >= 0.4 else "low",
                       "basis": "rule evidence strength; calibrated-on-fixtures 2026-12-14, blind test owed",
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
    return {"window_sec": window_sec, "windows": windows,
            "segments": segments}


def naming_audio_file(audio_path: str,
                      max_seconds: float | None = None) -> dict:
    path = Path(audio_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")
    samples, report = _decode_mono_report(path, max_seconds)
    result = name_from_features(naming_features(samples))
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
    result["method"] = ("naming ministry: transparent rules on partials/"
                        "residual/pitch/onset/band features; texture "
                        "names only, identity UNKNOWN where evidence "
                        "does not separate it; pure Python")
    result["duration_sec"] = round(len(samples) / NAMING_SR, 3)
    return result
