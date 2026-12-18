"""Stereo + full-band ministry.

Information-gap 3 (owner, 2026-12-13): analysis listened in
mono and the picture stopped at 8,000 Hz, so stereo space
and brightness/air were invisible. This ministry provides,
per 5 s window: left/right balance, channel correlation,
width (side-energy share), treble shares above 8/12 kHz,
and full-band centroid. Pure Python, 44.1 kHz stereo decode.
"""
from __future__ import annotations

import math
import statistics
from pathlib import Path

from ministries.partials import STEREO_SR, _decode_stereo
from ministries.split import _fft

WINDOW_SEC = 5.0
FRAME = 4096
HOP = 4096


def stereo_fields(left, right, window_sec: float = WINDOW_SEC) -> dict:
    width = int(window_sec * STEREO_SR)
    window = [0.5 - 0.5 * math.cos(2 * math.pi * i / (FRAME - 1))
              for i in range(FRAME)]
    bins = FRAME // 2 + 1
    rows = []
    for start in range(0, len(left), width):
        seg_l = left[start:start + width]
        seg_r = right[start:start + width]
        if len(seg_l) < STEREO_SR:
            break
        n = len(seg_l)
        rms_l = math.sqrt(sum(v * v for v in seg_l) / n)
        rms_r = math.sqrt(sum(v * v for v in seg_r) / n)
        corr = (sum(a * b for a, b in zip(seg_l, seg_r)) / n
                / (rms_l * rms_r + 1e-18))
        balance = (rms_r - rms_l) / (rms_r + rms_l + 1e-18)
        mid_power = sum(((a + b) / 2) ** 2
                        for a, b in zip(seg_l, seg_r)) / n
        side_power = sum(((a - b) / 2) ** 2
                         for a, b in zip(seg_l, seg_r)) / n
        width_share = side_power / (mid_power + side_power + 1e-18)
        mono = [(a + b) / 2 for a, b in zip(seg_l, seg_r)]
        power = [0.0] * bins
        for s in range(0, n - FRAME + 1, HOP):
            spec = _fft([complex(mono[s + i] * window[i], 0.0)
                         for i in range(FRAME)])
            for b in range(bins):
                power[b] += abs(spec[b]) ** 2
        total = sum(power) + 1e-18

        def share(lo_hz, hi_hz):
            return sum(power[b] for b in range(bins)
                       if lo_hz <= b * STEREO_SR / FRAME < hi_hz) / total

        centroid = sum(power[b] * b * STEREO_SR / FRAME
                       for b in range(bins)) / total
        rows.append({
            "start_sec": round(start / STEREO_SR, 3),
            "end_sec": round((start + n) / STEREO_SR, 3),
            "balance": round(balance, 3),
            "correlation": round(corr, 3),
            "width_side_share": round(width_share, 3),
            "treble_4_8k_share": round(share(4000, 8000), 4),
            "above_8k_share": round(share(8000, STEREO_SR / 2), 4),
            "above_12k_share": round(share(12000, STEREO_SR / 2), 4),
            "centroid_full_hz": round(centroid),
        })
    summary = {}
    if rows:
        for key in ("balance", "correlation", "width_side_share",
                    "above_8k_share", "above_12k_share",
                    "centroid_full_hz"):
            summary[f"median_{key}"] = round(
                statistics.median(row[key] for row in rows), 4)
    return {"window_sec": window_sec, "windows": rows,
            "summary": summary}


def stereo_audio_file(audio_path: str,
                      max_seconds: float | None = None) -> dict:
    path = Path(audio_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")
    left, right = _decode_stereo(path, max_seconds)
    result = stereo_fields(left, right)
    result["method"] = ("stereo ministry: balance/correlation/width "
                        "and full-band treble shares per 5 s window, "
                        "44.1 kHz stereo, pure Python")
    result["duration_sec"] = round(len(left) / STEREO_SR, 3)
    return result
