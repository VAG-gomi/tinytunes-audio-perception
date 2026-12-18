#!/usr/bin/env python3
"""Swell guard prototype 2: climb vs attack shape.

Sharpness alone trades pad swells against soft Kun onsets. Two
shape measures instead: (a) climb fraction — of the slice steps in
the 1 s before the peak, how many are rises (a swell climbs
monotonically; music breathes); (b) decay after — peak minus the
mean level 0.25-0.5 s after the peak (an attack decays or levels;
a swell keeps rising, so this goes negative).
"""
import json
import os
import statistics

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YOUR = os.path.join(BASE, "your_files")
TESTS = os.path.join(BASE, "tinytunes-work", "gate-tests")
SLICE = 0.03125

CASES = [
    ("Kun", os.path.join(YOUR, "kun-faya-kun-tinytunes-analysis-timbre.json")),
    ("Weight of Reason", os.path.join(YOUR, "weight-of-reason-tinytunes-analysis-timbre.json")),
    ("solo voice", os.path.join(TESTS, "gate-solo-voice-analysis.json")),
    ("solo melody", os.path.join(TESTS, "gate-solo-melody-analysis.json")),
    ("beatless pad", os.path.join(TESTS, "gate-beatless-pad-analysis.json")),
    ("fast rhythm", os.path.join(TESTS, "gate-fast-rhythm-analysis.json")),
]


def slice_stream(data):
    out = []
    for w in data["timeline"]:
        out.extend(w["slice_rms_db"])
    return out


for label, path in CASES:
    d = json.load(open(path))
    slices = slice_stream(d)
    climbs, decays = [], []
    for beat in d["beats_sec"]:
        start = int(beat / SLICE)
        window = slices[start:start + 13]
        if not window:
            continue
        peak_i = start + max(range(len(window)), key=lambda i: window[i])
        before = slices[max(0, peak_i - 32):peak_i]
        if len(before) > 4:
            steps = [b - a for a, b in zip(before, before[1:])]
            climbs.append(sum(1 for s in steps if s > 0) / len(steps))
        after = slices[peak_i + 8:peak_i + 16]
        if after:
            decays.append(slices[peak_i] - statistics.mean(after))
    def stats(vals, fmt="{:.2f}"):
        if not vals:
            return "n/a"
        vals = sorted(vals)
        return (f"min {fmt.format(vals[0])} p10 {fmt.format(vals[len(vals)//10])} "
                f"median {fmt.format(statistics.median(vals))} max {fmt.format(vals[-1])}")
    print(f"{label:17s} beats {len(d['beats_sec']):4d}  climb {stats(climbs)} | decay {stats(decays, '{:.1f}')}")
