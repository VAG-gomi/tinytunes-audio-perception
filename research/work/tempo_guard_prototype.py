#!/usr/bin/env python3
"""Prototype the tempo-honesty guard (fix 1).

Diagnosis: TEMPO_MIN_GAPS=5 and support fraction 0.5 let 6 kept
gaps clustered in 7 s of a 60 s window invent 110 BPM on a solo
voice. Variants tested against every known case: the two songs
(must keep 91 and 60), the seven gate kinds (adhan must become
unknown; solo melody keeps 60; noise/silence/pad/stereo stay
unknown; fast rhythm keeps its known half-rate 91).
"""
import json
import os
import statistics
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                                "tinytunes-audio-perception"))
from audio_perception import _fold_tempo

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YOUR = os.path.join(BASE, "your_files")
TESTS = os.path.join(BASE, "tinytunes-work", "gate-tests")

CASES = [
    ("Kun", os.path.join(YOUR, "kun-faya-kun-tinytunes-analysis-timbre.json"), 91),
    ("Weight of Reason", os.path.join(YOUR, "weight-of-reason-tinytunes-analysis-timbre.json"), 60),
    ("solo voice", os.path.join(TESTS, "gate-solo-voice-analysis.json"), None),
    ("solo melody", os.path.join(TESTS, "gate-solo-melody-analysis.json"), 60),
    ("white noise", os.path.join(TESTS, "gate-white-noise-analysis.json"), None),
    ("silence+events", os.path.join(TESTS, "gate-silence-event-analysis.json"), None),
    ("beatless pad", os.path.join(TESTS, "gate-beatless-pad-analysis.json"), None),
    ("fast rhythm", os.path.join(TESTS, "gate-fast-rhythm-analysis.json"), 91),
    ("stereo", os.path.join(TESTS, "gate-stereo-analysis.json"), None),
]


def estimate(beats, duration, min_gaps, support_frac, coverage_frac):
    if duration <= 60.0:
        windows = [(0.0, duration)]
    else:
        windows = []
        start = 0.0
        while start < duration:
            end = min(start + 60.0, duration)
            if end - start >= 10.0:
                windows.append((start, end))
            start += 10.0
    supporting = []
    for start, end in windows:
        in_win = [b for b in beats if start <= b < end]
        gaps = [b - a for a, b in zip(beats, beats[1:])
                if start <= a and b < end and 0.27 <= b - a <= 1.5]
        if len(gaps) < min_gaps:
            continue
        if coverage_frac > 0 and in_win:
            span = in_win[-1] - in_win[0]
            if span < coverage_frac * (end - start):
                continue
        median = statistics.median(gaps)
        within = sum(1 for g in gaps if abs(g - median) <= 0.10 * median)
        if within / len(gaps) < support_frac:
            continue
        supporting.append(_fold_tempo(round(60.0 / median)))
    if not supporting:
        return None
    if max(supporting) - min(supporting) > 10:
        return None
    return round(statistics.median(supporting))


data = []
for label, path, expected in CASES:
    d = json.load(open(path))
    data.append((label, d["beats_sec"], d["source"]["duration_sec"], expected))

VARIANTS = [
    ("current (5 gaps, 0.5 support)", 5, 0.5, 0.0),
    ("10 gaps", 10, 0.5, 0.0),
    ("12 gaps", 12, 0.5, 0.0),
    ("8 gaps + 0.6 support", 8, 0.6, 0.0),
    ("5 gaps + 0.5 coverage", 5, 0.5, 0.5),
    ("8 gaps + 0.5 coverage", 8, 0.5, 0.5),
    ("10 gaps + 0.5 coverage", 10, 0.5, 0.5),
    ("8 gaps + 0.6 support + 0.5 coverage", 8, 0.6, 0.5),
]

for name, mg, sf, cf in VARIANTS:
    row = []
    ok_all = True
    for label, beats, duration, expected in data:
        got = estimate(beats, duration, mg, sf, cf)
        ok = got == expected
        ok_all &= ok
        row.append(f"{label}={got}{'' if ok else ' (want ' + str(expected) + ')'}")
    print(f"{'ALL OK ' if ok_all else '       '}{name}: " + ", ".join(row))
