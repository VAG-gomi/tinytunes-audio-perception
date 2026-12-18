#!/usr/bin/env python3
"""Tracked partials prototype (2026-12-12).

Owner ear: isolated partials beep (peep peep). Fix: shorter hop
(50 ms), Hann overlap-add, amplitude interpolation between
frames, phase continuity per track key.
"""
import math
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from attempt_engine import write_wav, BASE
from phase_oracle import load_segment_samples

FRAME = 4096
HOP = 800  # 50 ms
TOP_K = 96


def main():
    samples = load_segment_samples()
    window = np.hanning(FRAME)
    out = np.zeros(len(samples) + FRAME)
    norm = np.zeros(len(samples) + FRAME)
    phases = {}
    rng = np.random.default_rng(0)
    t = np.arange(FRAME) / 16000.0
    for start in range(0, len(samples) - FRAME, HOP):
        seg = samples[start:start + FRAME]
        spec = np.fft.rfft(seg * window)
        mag = np.abs(spec) * 2.0 / window.sum()
        peaks = []
        for j in range(2, len(mag) - 2):
            if mag[j] > mag[j - 1] and mag[j] >= mag[j + 1] and mag[j] > 0.0005:
                a, b, c = mag[j - 1], mag[j], mag[j + 1]
                denom = a - 2 * b + c
                shift = 0.5 * (a - c) / denom if denom != 0 else 0.0
                freq = (j + shift) * 16000 / FRAME
                amp = b - 0.25 * (a - c) * shift
                if 40 <= freq <= 8000:
                    peaks.append((float(freq), float(amp)))
        peaks.sort(key=lambda p: -p[1])
        sig = np.zeros(FRAME)
        for freq, amp in peaks[:TOP_K]:
            key = round(freq / 4.0)
            phase = phases.get(key, rng.uniform(0, 2 * math.pi))
            sig += amp * np.sin(2 * math.pi * freq * t + phase)
            phases[key] = phase + 2 * math.pi * freq * HOP / 16000.0
        # residual shaped noise, quiet
        noise = rng.standard_normal(FRAME)
        rms = math.sqrt(float((seg ** 2).mean()))
        noise *= 0.08 * rms / max(math.sqrt(float((noise ** 2).mean())), 1e-12)
        sig = (sig + noise) * window
        out[start:start + FRAME] += sig
        norm[start:start + FRAME] += window
    out = out[:len(samples)]
    norm = norm[:len(samples)]
    ok = norm > 0.2
    out[ok] /= np.maximum(norm[ok], 0.2)
    peak = float(np.max(np.abs(out)))
    if peak > 0:
        out = out / peak * 0.8
    wav = os.path.join(BASE, "tinytunes-work", "kun-segment-tracked-partials-v2.wav")
    write_wav(wav, out)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav,
                    os.path.join(BASE, "your_files", "kun-segment-tracked-partials-v2.mp3")],
                   check=True)
    print("built tracked partials segment")


if __name__ == "__main__":
    main()
