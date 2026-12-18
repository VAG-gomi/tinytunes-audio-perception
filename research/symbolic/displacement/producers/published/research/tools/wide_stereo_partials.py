#!/usr/bin/env python3
"""Wide stereo tracked partials prototype (2026-12-12).

Owner ear: clear but low quality, lossy, no speaker vibe.
Mechanism: mono 16 kHz, picture to 8 kHz. Prototype: stereo
44.1 kHz tracked partials to 16 kHz, per channel.
"""
import math
import os
import subprocess
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from attempt_engine import BASE

SR = 44100
FRAME = 8192
HOP = 2205  # 50 ms
TOP_K = 128


def channel_partials(samples, rng):
    window = np.hanning(FRAME)
    out = np.zeros(len(samples) + FRAME)
    norm = np.zeros(len(samples) + FRAME)
    phases = {}
    t = np.arange(FRAME) / SR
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
                freq = (j + shift) * SR / FRAME
                amp = b - 0.25 * (a - c) * shift
                if 40 <= freq <= 16000:
                    peaks.append((float(freq), float(amp)))
        peaks.sort(key=lambda p: -p[1])
        sig = np.zeros(FRAME)
        for freq, amp in peaks[:TOP_K]:
            key = round(freq / 5.0)
            phase = phases.get(key, rng.uniform(0, 2 * math.pi))
            sig += amp * np.sin(2 * math.pi * freq * t + phase)
            phases[key] = phase + 2 * math.pi * freq * HOP / SR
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
    return out


def main():
    raw = np.fromfile(os.path.join(BASE, "tinytunes-work", "kun-segment-stereo.f32"),
                      dtype=np.float32).reshape(-1, 2)
    rng = np.random.default_rng(0)
    left = channel_partials(raw[:, 0].astype(float), rng)
    right = channel_partials(raw[:, 1].astype(float), rng)
    stereo = np.stack([left, right], axis=1)
    peak = float(np.max(np.abs(stereo)))
    if peak > 0:
        stereo = stereo / peak * 0.8
    wav = os.path.join(BASE, "tinytunes-work", "kun-segment-wide-stereo.wav")
    with wave.open(wav, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((stereo * 32767).astype(np.int16).tobytes())
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav,
                    os.path.join(BASE, "your_files", "kun-segment-wide-stereo.mp3")],
                   check=True)
    print("built wide stereo segment")


if __name__ == "__main__":
    main()
