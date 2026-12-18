"""Harmonic fingerprint ministry.

Information-gap 4 (owner, 2026-12-13): naming had texture
evidence but nothing about the body of a pitched source.
This ministry provides instrument-evidence fields: median
pitch, harmonics H1-H10 relative to the fundamental,
odd/even power ratio, upper-harmonic brightness, formant
peak (300-3500 Hz), and pitch movement. Evidence for the
namer, not instrument identification: on mixtures the
fingerprint is a blend and harmonics can exceed 1.0 when
the tracked pitch is not a single true fundamental.
Pure Python, mono 44.1 kHz.
"""
from __future__ import annotations

import math
import statistics
from pathlib import Path

from ministries.naming import NAMING_SR, _decode_mono
from ministries.split import _fft

FRAME = 8192
HOP = 4096


def _pitch_track(samples) -> list[float]:
    pitches = []
    pf, ph = 4410, 11025
    fft_size = 16384
    for s in range(0, max(0, len(samples) - pf), ph):
        seg = samples[s:s + pf]
        rms = math.sqrt(sum(v * v for v in seg) / pf)
        if rms < 1e-4:
            continue
        mean = sum(seg) / pf
        spec = _fft([complex(seg[i] - mean, 0.0) for i in range(pf)]
                    + [0j] * (fft_size - pf))
        ac = _fft([complex(v.real * v.real + v.imag * v.imag, 0.0)
                   for v in spec], invert=True)
        lo, hi = NAMING_SR // 800, NAMING_SR // 60
        lag = max(range(lo, hi), key=lambda i: ac[i].real)
        conf = ac[lag].real / (ac[0].real + 1e-18)
        if conf > 0.5:
            pitches.append(NAMING_SR / lag)
    return pitches


def fingerprint(samples) -> dict:
    pitches = _pitch_track(samples)
    if not pitches:
        return {"pitch_hz": None,
                "unknown": "no stable pitch; fingerprint not applicable",
                "unknown_label": "UNKNOWN"}
    f0 = statistics.median(pitches)
    movement = statistics.pstdev(
        [1200 * math.log2(p / f0) for p in pitches]) if len(pitches) > 1 else 0.0
    window = [0.5 - 0.5 * math.cos(2 * math.pi * i / (FRAME - 1))
              for i in range(FRAME)]
    bins = FRAME // 2 + 1
    power = [0.0] * bins
    for s in range(0, len(samples) - FRAME + 1, HOP):
        spec = _fft([complex(samples[s + i] * window[i], 0.0)
                     for i in range(FRAME)])
        for b in range(bins):
            power[b] += abs(spec[b]) ** 2
    harmonics = []
    for k in range(1, 11):
        target = k * f0
        if target > 16000:
            harmonics.append(0.0)
            continue
        band = [power[b] for b in range(bins)
                if target * 0.94 < b * NAMING_SR / FRAME < target * 1.06]
        harmonics.append(math.sqrt(max(band)) if band else 0.0)
    base = harmonics[0] + 1e-18
    harmonics = [h / base for h in harmonics]
    odd = sum(h * h for h in harmonics[0::2])
    even = sum(h * h for h in harmonics[1::2])
    formant_bins = [b for b in range(bins)
                    if 300 < b * NAMING_SR / FRAME < 3500]
    formant = max(formant_bins, key=lambda b: power[b]) * NAMING_SR / FRAME
    return {
        "pitch_hz": round(f0),
        "pitch_frames": len(pitches),
        "pitch_movement_cents_std": round(movement, 1),
        "harmonics_rel": [round(h, 3) for h in harmonics],
        "h2_h1": round(harmonics[1], 3),
        "odd_even_power_ratio": round(odd / (even + 1e-18), 2),
        "brightness_h5plus": round(sum(h * h for h in harmonics[4:]), 3),
        "formant_peak_hz": round(formant),
        "evidence_label": "OBSERVED",
        "unknown": "exact instrument/voice identity; mixture "
                   "fingerprint is a blend",
        "unknown_label": "UNKNOWN",
    }


def fingerprint_audio_file(audio_path: str,
                           max_seconds: float | None = None) -> dict:
    path = Path(audio_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")
    samples = _decode_mono(path, max_seconds)
    result = fingerprint(samples)
    result["method"] = ("fingerprint ministry: harmonic profile of "
                        "the pitched source, evidence for naming, "
                        "pure Python")
    result["duration_sec"] = round(len(samples) / NAMING_SR, 3)
    return result
