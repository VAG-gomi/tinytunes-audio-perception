"""Validate the pitch track against the tool's picture (2026-12-10).

The tool's picture measures the spectrum per 0.25 s window. The
pitch is the fundamental. If the pitch is right, the picture's peak
bin should be near the pitch itself or near one of its harmonics
(2x, 3x, 4x the pitch) — because the spectrum's strongest bin is
usually the fundamental or a strong harmonic, not a random
frequency. If the pitch were wrong (an octave error, or a harmonic
mistaken for the fundamental), the picture peak would sit at an
unrelated frequency.

Method: for each 0.25 s window, take the median pitch over the
five 0.05 s-hop pitch frames inside it, and the picture's peak bin
frequency. Report the fraction where the picture peak is within
one semitone of the pitch, of 2x the pitch, of 3x, of 4x, or of
none of these. Also report the fraction where the picture peak is
within one semitone of HALF the pitch (an octave-below error in
the pitch estimate).

Run: python3 validate_pitch.py
"""

import json
import math

import numpy as np

KUN_JSON = "/home/hatch/workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json"
PITCH_JSON = "/home/hatch/workspace/your_files/kun-pitch-track.json"


def nearest_semitone(freq, ref):
    return 12.0 * math.log2(freq / ref)


def main():
    with open(KUN_JSON) as fh:
        result = json.load(fh)
    with open(PITCH_JSON) as fh:
        pitch = json.load(fh)
    freqs = np.array(result["picture"]["frequencies_hz"])
    rows = result["picture"]["windows_db"]
    p = np.array([v if v is not None else np.nan for v in pitch["pitch_hz"]])
    conf = np.array(pitch["confidence"])
    hop = pitch["hop_sec"]
    # Pitch frames per 0.25 s window: 0.25 / 0.05 = 5.
    per_win = int(round(0.25 / hop))
    n_win = len(rows)
    counts = {"pitch": 0, "x2": 0, "x3": 0, "x4": 0, "half": 0, "none": 0}
    total = 0
    conf_pitch = []
    for i in range(n_win):
        seg = p[i * per_win:(i + 1) * per_win]
        seg = seg[~np.isnan(seg)]
        if seg.size == 0:
            continue
        med = float(np.median(seg))
        row = np.array(rows[i])
        peak_bin = int(np.argmax(row))
        peak_freq = float(freqs[peak_bin])
        total += 1
        # Distance in semitones from the peak to the pitch and its harmonics.
        def within(ref):
            return abs(nearest_semitone(peak_freq, ref)) <= 1.0
        if within(med):
            counts["pitch"] += 1
            conf_pitch.append(float(np.median(conf[i * per_win:(i + 1) * per_win])))
        elif within(2 * med):
            counts["x2"] += 1
        elif within(3 * med):
            counts["x3"] += 1
        elif within(4 * med):
            counts["x4"] += 1
        elif within(med / 2):
            counts["half"] += 1
        else:
            counts["none"] += 1
    print(f"windows compared: {total} of {n_win}")
    for k in ("pitch", "x2", "x3", "x4", "half", "none"):
        print(f"  picture peak within 1 semitone of {k}: {counts[k]} "
              f"({100.0 * counts[k] / total:.1f}%)")
    harm = counts["pitch"] + counts["x2"] + counts["x3"] + counts["x4"]
    print(f"  picture peak at the pitch or a harmonic: {harm} ({100.0 * harm / total:.1f}%)")
    if conf_pitch:
        print(f"  median confidence where the peak is the pitch: {float(np.median(conf_pitch)):.3f}")


if __name__ == "__main__":
    main()
