"""Partials ministry: tracked sinusoidal partials, pure Python.

Owner direction (2026-12-12): industry sinusoidal lesson done
our way. Measure top partial peaks per frame, rebuild with
phase continuity and overlap-add so tones flow instead of
beeping. One job: partial measurement and reconstruction.
"""
from __future__ import annotations

import math
import struct
import subprocess
from pathlib import Path

from ministries.core import SAMPLE_RATE
from ministries.split import _fft, _write_float_wav

FRAME = 4096
HOP = 800
TOP_K = 96


def _peaks(samples, starts, window):
    frames = []
    for s in starts:
        seg = [complex(samples[s + i] * window[i], 0.0) for i in range(FRAME)]
        frames.append(_fft(seg))
    bins = FRAME // 2 + 1
    all_peaks = []
    for fr in frames:
        mag = [abs(fr[b]) * 2.0 / sum(window) for b in range(bins)]
        peaks = []
        for j in range(2, bins - 2):
            if mag[j] > mag[j - 1] and mag[j] >= mag[j + 1] and mag[j] > 0.0005:
                a, b, c = mag[j - 1], mag[j], mag[j + 1]
                denom = a - 2 * b + c
                shift = 0.5 * (a - c) / denom if denom else 0.0
                freq = (j + shift) * SAMPLE_RATE / FRAME
                amp = b - 0.25 * (a - c) * shift
                if 40 <= freq <= 8000:
                    peaks.append((float(freq), float(amp), j))
        peaks.sort(key=lambda p: -p[1])
        all_peaks.append(peaks[:TOP_K])
    return all_peaks


def partials_reconstruct(samples: list[float]) -> tuple[list[float], dict]:
    window = [0.5 - 0.5 * math.cos(2 * math.pi * i / (FRAME - 1))
              for i in range(FRAME)]
    starts = list(range(0, max(0, len(samples) - FRAME), HOP))
    if not starts:
        return list(samples), {"frames": 0, "mean_partials": 0.0}
    all_peaks = _peaks(samples, starts, window)
    from ministries.split import _fft
    out = [0.0] * (len(samples) + FRAME)
    norm = [0.0] * (len(samples) + FRAME)
    phases: dict[int, float] = {}
    wsum = sum(window)
    for fi, s in enumerate(starts):
        spec = [0j] * FRAME
        for freq, amp, b in all_peaks[fi]:
            key = round(freq / 4.0)
            phase = phases.get(key, 0.0)
            spec[b] += amp * wsum / 2 * complex(math.cos(phase), math.sin(phase))
            if 0 < b < FRAME // 2:
                spec[FRAME - b] = spec[b].conjugate()
            phases[key] = phase + 2 * math.pi * freq * HOP / SAMPLE_RATE
        seg = _fft(spec, invert=True)
        for i in range(FRAME):
            out[s + i] += seg[i].real * window[i]
            norm[s + i] += window[i]
    result = [out[i] / norm[i] if norm[i] > 0.2 else 0.0
              for i in range(len(samples))]
    mean_p = sum(len(p) for p in all_peaks) / len(all_peaks)
    return result, {"frames": len(starts), "mean_partials": round(mean_p, 1)}


def _decode(path: Path, max_seconds: float | None) -> list[float]:
    command = ["ffmpeg", "-v", "error", "-i", str(path)]
    if max_seconds is not None:
        command += ["-t", f"{max_seconds:.3f}"]
    command += ["-ac", "1", "-ar", str(SAMPLE_RATE), "-f", "f32le", "pipe:1"]
    proc = subprocess.run(command, capture_output=True, check=False)
    if proc.returncode != 0:
        raise ValueError("ffmpeg could not decode the audio: "
                         + proc.stderr.decode("utf-8", errors="replace").strip()[-400:])
    count = len(proc.stdout) // 4
    return list(struct.unpack(f"<{count}f", proc.stdout[:count * 4]))


def partials_audio_file(audio_path: str, out_prefix: str,
                        max_seconds: float | None = None) -> dict:
    path = Path(audio_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")
    samples = _decode(path, max_seconds)
    block = 30 * SAMPLE_RATE
    context = FRAME
    out: list[float] = []
    stats = []
    for start in range(0, len(samples), block):
        lo = max(0, start - context)
        hi = min(len(samples), start + block + context)
        rec, st = partials_reconstruct(samples[lo:hi])
        stats.append(st)
        keep_lo = start - lo
        out.extend(rec[keep_lo:keep_lo + min(block, len(samples) - start)])
    wav = Path(f"{out_prefix}-partials.wav")
    _write_float_wav(wav, out)
    return {
        "method": "tracked partials ministry: top-96 peaks/frame, "
                  "50 ms hop, Hann overlap-add, phase continuity, pure Python",
        "partials_wav": str(wav),
        "duration_sec": round(len(samples) / SAMPLE_RATE, 3),
        "mean_partials": round(
            sum(s["mean_partials"] for s in stats) / len(stats), 1) if stats else None,
    }
