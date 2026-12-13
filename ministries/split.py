"""Split ministry: holding/hitting separation (HPSS), pure Python.

Owner direction (2026-12-12): turn the past harmonic/percussive
split method into a part of TinyTunes itself. One job: split
audio into holding (sustained, harmonic) and hitting
(transient, percussive) layers by time-frequency behaviour.

Method: STFT (1024 Hann, hop 512, 16 kHz), median along time
(17 frames) enhances holding, median along frequency (17 bins)
enhances hitting, soft Wiener masks applied to the complex
STFT, inverse STFT overlap-add. The two layers sum back to the
original (masks sum to 1). Stdlib only: own radix-2 FFT and
medians, no numpy. Split by behaviour, not instrument identity:
a voice consonant leaks into hitting, a drum resonance into
holding. That is expected and honest.
"""
from __future__ import annotations

import math
import statistics
import struct
import subprocess
from pathlib import Path

from ministries.core import SAMPLE_RATE

SPLIT_WIN = 1024
SPLIT_HOP = 512
SPLIT_MED = 17
_BLOCK_SEC = 30
_CONTEXT_SEC = 1


_FFT_PLANS: dict = {}


def _fft_plan(n: int, invert: bool):
    """Cached bit-reversal order + twiddle table per size.

    Step 3 speed work (2026-12-13): the FFT was 57% of adaptive
    partials runtime; recomputing twiddles by repeated
    multiplication every call was waste. Same arithmetic result
    (twiddles now exact cos/sin per step instead of accumulated
    products, which is also more accurate).
    """
    key = (n, invert)
    plan = _FFT_PLANS.get(key)
    if plan is None:
        rev = [0] * n
        bits = n.bit_length() - 1
        for i in range(n):
            r = 0
            v = i
            for _ in range(bits):
                r = (r << 1) | (v & 1)
                v >>= 1
            rev[i] = r
        stages = []
        length = 2
        while length <= n:
            half = length // 2
            sign = 1 if invert else -1
            twiddles = [complex(math.cos(sign * 2 * math.pi * k / length),
                                math.sin(sign * 2 * math.pi * k / length))
                        for k in range(half)]
            stages.append((length, half, twiddles))
            length <<= 1
        plan = (rev, stages)
        _FFT_PLANS[key] = plan
    return plan


def _fft(a: list[complex], invert: bool = False) -> list[complex]:
    n = len(a)
    rev, stages = _fft_plan(n, invert)
    a = [a[rev[i]] for i in range(n)]
    for length, half, twiddles in stages:
        for i in range(0, n, length):
            for k in range(half):
                u = a[i + k]
                v = a[i + k + half] * twiddles[k]
                a[i + k] = u + v
                a[i + k + half] = u - v
    if invert:
        inv_n = 1.0 / n
        a = [v * inv_n for v in a]
    return a


def split_samples(samples: list[float]) -> tuple[list[float], list[float]]:
    """Split mono 16 kHz samples into (holding, hitting)."""
    win = SPLIT_WIN
    hop = SPLIT_HOP
    window = [0.5 - 0.5 * math.cos(2 * math.pi * i / (win - 1)) for i in range(win)]
    starts = list(range(0, max(0, len(samples) - win), hop))
    if not starts:
        return list(samples), [0.0] * len(samples)
    frames = []
    for s in starts:
        seg = [complex(samples[s + i] * window[i], 0.0) for i in range(win)]
        frames.append(_fft(seg))
    bins = win // 2 + 1
    mag = [[abs(frames[f][b]) for b in range(bins)] for f in range(len(frames))]
    half = SPLIT_MED // 2
    nf = len(frames)
    hold = [[0.0] * bins for _ in range(nf)]
    hit = [[0.0] * bins for _ in range(nf)]
    for f in range(nf):
        lo, hi = max(0, f - half), min(nf, f + half + 1)
        for b in range(bins):
            hold[f][b] = statistics.median(mag[g][b] for g in range(lo, hi))
    for f in range(nf):
        row = mag[f]
        for b in range(bins):
            lo, hi = max(0, b - half), min(bins, b + half + 1)
            hit[f][b] = statistics.median(row[lo:hi])
    outs = [[0.0] * (len(samples) + win) for _ in range(2)]
    wsum = [0.0] * (len(samples) + win)
    for f, s in enumerate(starts):
        for li in range(2):
            spec = [0j] * win
            for b in range(bins):
                h2 = hold[f][b] ** 2
                p2 = hit[f][b] ** 2
                mask = (h2 if li == 0 else p2) / (h2 + p2 + 1e-18)
                spec[b] = frames[f][b] * mask
                if 0 < b < win // 2:
                    spec[win - b] = spec[b].conjugate()
            seg = _fft(spec, invert=True)
            for i in range(win):
                outs[li][s + i] += seg[i].real * window[i]
        for i in range(win):
            wsum[s + i] += window[i] ** 2
    result = []
    for li in range(2):
        result.append([
            outs[li][i] / wsum[i] if wsum[i] > 1e-8 else 0.0
            for i in range(len(samples))
        ])
    return result[0], result[1]


def _write_float_wav(path: Path, samples: list[float]) -> None:
    data = struct.pack("<%df" % len(samples), *samples)
    header = struct.pack(
        "<4sI4s4sIHHIIHHH4sI", b"RIFF", 36 + len(data) + 2,
        b"WAVE", b"fmt ", 18, 3, 1, SAMPLE_RATE, SAMPLE_RATE * 4,
        4, 32, 0, b"data", len(data),
    )
    with open(path, "wb") as fh:
        fh.write(header)
        fh.write(data)


def split_audio_file(audio_path: str, out_prefix: str,
                     max_seconds: float | None = None) -> dict:
    """Decode a file and write holding/hitting WAV layers.

    Processes in blocks with context so long files are not held
    whole in memory. Layers keep original level; they sum back
    to the decoded original (within block-edge context).
    """
    path = Path(audio_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")
    command = ["ffmpeg", "-v", "error", "-i", str(path)]
    if max_seconds is not None:
        command += ["-t", f"{max_seconds:.3f}"]
    command += ["-ac", "1", "-ar", str(SAMPLE_RATE), "-f", "f32le", "pipe:1"]
    proc = subprocess.run(command, capture_output=True, check=False)
    if proc.returncode != 0:
        raise ValueError(
            "ffmpeg could not decode the audio: "
            + proc.stderr.decode("utf-8", errors="replace").strip()[-400:])
    count = len(proc.stdout) // 4
    samples = list(struct.unpack(f"<{count}f", proc.stdout[:count * 4]))
    block = _BLOCK_SEC * SAMPLE_RATE
    context = _CONTEXT_SEC * SAMPLE_RATE
    holding: list[float] = []
    hitting: list[float] = []
    for start in range(0, len(samples), block):
        lo = max(0, start - context)
        hi = min(len(samples), start + block + context)
        h, p = split_samples(samples[lo:hi])
        keep_lo = start - lo
        keep_hi = keep_lo + min(block, len(samples) - start)
        holding.extend(h[keep_lo:keep_hi])
        hitting.extend(p[keep_lo:keep_hi])
    holding_path = Path(f"{out_prefix}-holding.wav")
    hitting_path = Path(f"{out_prefix}-hitting.wav")
    _write_float_wav(holding_path, holding)
    _write_float_wav(hitting_path, hitting)
    e_hold = sum(v * v for v in holding)
    e_hit = sum(v * v for v in hitting)
    total = e_hold + e_hit
    return {
        "method": "HPSS split ministry: STFT 1024/512, time-median holding, "
                  "freq-median hitting, soft Wiener masks, pure Python; "
                  "layers sum to the original; split by behaviour, not instrument",
        "holding_wav": str(holding_path),
        "hitting_wav": str(hitting_path),
        "duration_sec": round(len(samples) / SAMPLE_RATE, 3),
        "holding_energy_fraction": round(e_hold / total, 3) if total > 0 else None,
    }
