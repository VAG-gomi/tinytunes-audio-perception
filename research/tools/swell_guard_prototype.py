#!/usr/bin/env python3
"""Prototype the swell guard (fix 2): attack sharpness.

The beatless pad's slow swells fire the onset detector: each local
peak sits >=2.5 dB above the previous 1 s mean during a steady
climb. An attack rises sharply within a few 31.25 ms slices; a
swell rises ~1 dB per slice over seconds. For every detected beat
in the known cases, measure the rise from 2/4/8 slices before the
peak slice to the peak, and see whether a threshold separates pad
swells from real attacks without dropping Kun/WoR beats.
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
    ("silence+events", os.path.join(TESTS, "gate-silence-event-analysis.json")),
]


def slice_stream(data):
    out = []
    for w in data["timeline"]:
        out.extend(w["slice_rms_db"])
    return out


for label, path in CASES:
    d = json.load(open(path))
    slices = slice_stream(d)
    rises = {2: [], 4: [], 8: []}
    for beat in d["beats_sec"]:
        # Peak slice: max within 0.4 s after the reported attack start.
        start = int(beat / SLICE)
        window = slices[start:start + 13]
        if not window:
            continue
        peak_i = start + max(range(len(window)), key=lambda i: window[i])
        for back in rises:
            if peak_i - back >= 0:
                rises[back].append(slices[peak_i] - slices[peak_i - back])
    def stats(vals):
        if not vals:
            return "n/a"
        vals = sorted(vals)
        return (f"min {vals[0]:.1f} p10 {vals[len(vals)//10]:.1f} "
                f"median {statistics.median(vals):.1f}")
    print(f"{label:17s} beats {len(d['beats_sec']):4d}  "
          f"rise/2slices {stats(rises[2])} | rise/4 {stats(rises[4])} | rise/8 {stats(rises[8])}")
