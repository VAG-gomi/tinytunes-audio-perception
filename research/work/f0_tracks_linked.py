#!/usr/bin/env python3
"""Continuous F0 tracks per lattice (2026-12-12)."""
import math
import os
import statistics
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phase_oracle import load_segment_samples
from lattice_grouping import lattice_score

FRAME = 4096
HOP = 800
TOP_K = 96


def main():
    samples = load_segment_samples()
    window = np.hanning(FRAME)
    tracks = [[], []]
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
        # Identity continuity: assign lattices to tracks by nearest
        # log-F0 to each track's last value.
        assigned = [None, None]
        remaining = list(lattices)
        for li in range(2):
            last = next((v for v in reversed(tracks[li]) if v), None)
            if last and remaining:
                best = min(remaining, key=lambda f: abs(math.log2(f / last)))
                if abs(math.log2(best / last)) < 0.25:
                    assigned[li] = best
                    remaining.remove(best)
        for li in range(2):
            if assigned[li] is None and remaining:
                assigned[li] = remaining.pop(0)
            tracks[li].append(assigned[li])
    for li, track in enumerate(tracks):
        vals = [v for v in track if v]
        cents = [1200 * math.log2(vals[i + 1] / vals[i])
                 for i in range(len(vals) - 1)]
        small = [c for c in cents if abs(c) < 100]
        print(f"lattice-{li+1}: frames {len(vals)} median F0 "
              f"{statistics.median(vals):.1f} Hz, sustained-step cents std "
              f"{statistics.pstdev(small):.1f} (n={len(small)}), "
              f"large jumps {sum(1 for c in cents if abs(c) >= 100)}")


if __name__ == "__main__":
    main()
