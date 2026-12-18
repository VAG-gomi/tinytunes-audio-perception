#!/usr/bin/env python3
"""Geometric lattice grouping prototype (2026-12-12).

Partials as points in log-frequency space. Voices are harmonic
lattices. Per frame, score candidate fundamentals by harmonic
sum, take top 2 lattices, assign each partial to nearest
lattice point (log distance), decode layers separately.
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
HOP = 800
TOP_K = 96


def lattice_score(peaks, f0):
    score = 0.0
    for freq, amp in peaks:
        k = round(freq / f0)
        if k >= 1:
            dist = abs(math.log2(freq / (k * f0)))
            if dist < 0.03:
                score += amp * (1.0 - dist / 0.03)
    return score


def main():
    samples = load_segment_samples()
    window = np.hanning(FRAME)
    rng = np.random.default_rng(0)
    layers = [np.zeros(len(samples) + FRAME) for _ in range(3)]
    norms = [np.zeros(len(samples) + FRAME) for _ in range(3)]
    phases = {}
    last_lattices = [None, None]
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
        peaks = peaks[:TOP_K]
        candidates = [f for f, a in peaks if 60 <= f <= 600]
        scored = sorted(((lattice_score(peaks, f0), f0) for f0 in candidates),
                        reverse=True)
        lattices = []
        for score, f0 in scored:
            if all(abs(math.log2(f0 / g)) > 0.08 for g in lattices):
                lattices.append(f0)
            if len(lattices) == 2:
                break
        # identity continuity reorder
        if lattices and any(last_lattices):
            ordered = []
            remaining = list(lattices)
            for li in range(2):
                last = last_lattices[li]
                if last and remaining:
                    best = min(remaining, key=lambda f: abs(math.log2(f / last)))
                    if abs(math.log2(best / last)) < 0.25:
                        ordered.append(best); remaining.remove(best); continue
                ordered.append(remaining.pop(0) if remaining else None)
            lattices = [f for f in ordered if f]
        last_lattices = (lattices + [None, None])[:2]
        sigs = [np.zeros(FRAME) for _ in range(3)]
        for freq, amp in peaks:
            best_layer, best_dist = 2, 1.0
            for li, f0 in enumerate(lattices):
                k = round(freq / f0)
                if k >= 1:
                    dist = abs(math.log2(freq / (k * f0)))
                    if dist < best_dist:
                        best_dist, best_layer = dist, li
            layer = best_layer if best_dist < 0.03 else 2
            key = (layer, round(freq / 4.0))
            phase = phases.get(key, rng.uniform(0, 2 * math.pi))
            sigs[layer] += amp * np.sin(2 * math.pi * freq * t + phase)
            phases[key] = phase + 2 * math.pi * freq * HOP / 16000.0
        for li in range(3):
            layers[li][start:start + FRAME] += sigs[li] * window
            norms[li][start:start + FRAME] += window
    names = ["lattice-linked-1", "lattice-linked-2", "lattice-linked-residual"]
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
    print("built lattice layers")


if __name__ == "__main__":
    main()
