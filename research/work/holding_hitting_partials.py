#!/usr/bin/env python3
"""Holding/hitting per partial prototype (2026-12-12).

Past-teacher lesson: HPSS split knew, at every fine point, how
much was holding vs hitting. Present tool stored only lattice
membership. Here each tracked partial carries a holding
fraction measured from median-filtered spectrogram behaviour
(time-median = holding, freq-median = hitting), sampled at the
partial's own bin. Decode holding-weighted and hitting-weighted
partial layers separately; teacher-check against HPSS parts.
"""
import math
import os
import subprocess
import sys

import numpy as np
from scipy.ndimage import median_filter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from attempt_engine import write_wav, BASE
from phase_oracle import load_segment_samples

FRAME = 4096
HOP = 800
TOP_K = 96
SR = 16000


def main():
    samples = load_segment_samples()
    window = np.hanning(FRAME)
    starts = list(range(0, len(samples) - FRAME, HOP))
    specs = []
    for start in starts:
        specs.append(np.fft.rfft(samples[start:start + FRAME] * window))
    spec = np.array(specs)  # frames x bins
    mag = np.abs(spec)
    # Behaviour medians: holding persists in time, hitting in freq.
    harm = median_filter(mag, size=(9, 1), mode="nearest")
    perc = median_filter(mag, size=(1, 9), mode="nearest")
    hold_mask = harm ** 2 / (harm ** 2 + perc ** 2 + 1e-12)

    rng = np.random.default_rng(0)
    layers = [np.zeros(len(samples) + FRAME) for _ in range(2)]
    norms = [np.zeros(len(samples) + FRAME) for _ in range(2)]
    phases = {}
    t = np.arange(FRAME) / SR
    hold_values = []
    for fi, start in enumerate(starts):
        m = mag[fi] * 2.0 / window.sum()
        peaks = []
        for j in range(2, len(m) - 2):
            if m[j] > m[j - 1] and m[j] >= m[j + 1] and m[j] > 0.0005:
                a, b, c = m[j - 1], m[j], m[j + 1]
                denom = a - 2 * b + c
                shift = 0.5 * (a - c) / denom if denom != 0 else 0.0
                freq = (j + shift) * SR / FRAME
                amp = b - 0.25 * (a - c) * shift
                if 40 <= freq <= 8000:
                    peaks.append((float(freq), float(amp), float(hold_mask[fi, j])))
        peaks.sort(key=lambda p: -p[1])
        sigs = [np.zeros(FRAME) for _ in range(2)]
        for freq, amp, hold in peaks[:TOP_K]:
            hold_values.append(hold)
            key = round(freq / 4.0)
            phase = phases.get(key, rng.uniform(0, 2 * math.pi))
            tone = np.sin(2 * math.pi * freq * t + phase)
            sigs[0] += amp * hold * tone
            sigs[1] += amp * (1.0 - hold) * tone
            phases[key] = phase + 2 * math.pi * freq * HOP / SR
        for li in range(2):
            layers[li][start:start + FRAME] += sigs[li] * window
            norms[li][start:start + FRAME] += window
    names = ["holding-partials", "hitting-partials"]
    for li, name in enumerate(names):
        out = layers[li][:len(samples)]
        norm = norms[li][:len(samples)]
        ok = norm > 0.2
        out[ok] /= np.maximum(norm[ok], 0.2)
        peak = float(np.max(np.abs(out)))
        if peak > 0:
            out = out / peak * 0.8
        wav = os.path.join(BASE, "tinytunes-work", f"kun-segment-{name}.wav")
        write_wav(wav, out)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav,
                        os.path.join(BASE, "your_files", f"kun-segment-{name}.mp3")],
                       check=True)
    hv = np.array(hold_values)
    print(f"partials measured {len(hv)} holding fraction median "
          f"{np.median(hv):.3f} mean {hv.mean():.3f} "
          f"mostly-holding {(hv > 0.7).mean():.3f} "
          f"mostly-hitting {(hv < 0.3).mean():.3f}")
    print("built holding/hitting layers")


if __name__ == "__main__":
    main()
