"""Increase the onset detector's baseline beyond 1 s (2026-12-10).

Owner order: "Ok so now let increase the time measurements."

The baseline is ONSET_SLICE_BASELINE = 32 slices of 31.25 ms = 1 s.
This script runs the tool's own _detect_onsets (and _estimate_tempo)
on Kun's slice RMS stream with LONGER baselines, to see how the
onsets and tempo change as the baseline grows.

The baseline is the mean of the previous N slices' levels (in dB).
A longer baseline averages over more of the past, so it tracks the
local level less and the file's overall level more. An attack in a
quiet section is compared to a baseline that still holds the
previous loud section, so it may never rise 2.5 dB above it.

Cases: 1 s (32, control), 2 s (64), 5 s (160), 10 s (320),
30 s (960), 60 s (1920), and the whole file (15056 slices).

Run: python3 try_baseline_long.py
"""

import json
import sys

sys.path.insert(0, "/home/hatch/workspace/tinytunes-audio-perception")
import audio_perception as ap

KUN = "/home/hatch/workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json"


def main():
    with open(KUN) as fh:
        result = json.load(fh)
    frames = result["timeline"]
    sub_energies = [
        tuple(10.0 ** (v / 20.0) for v in f["slice_rms_db"])
        for f in frames
    ]
    starts = [f["start_sec"] for f in frames]
    duration = frames[-1]["end_sec"]
    n_slices = len(frames) * 8
    control_beats = result["beats_sec"]
    print(f"Kun: {len(frames)} windows, {n_slices} slices, duration {duration} s")
    print(f"control (1 s): {result['summary']['onset_count']} onsets, "
          f"tempo {result['summary']['estimated_tempo_bpm']} BPM")
    print()
    cases = [
        ("1 s  (32 slices, current)", 32),
        ("2 s  (64 slices)", 64),
        ("5 s  (160 slices)", 160),
        ("10 s (320 slices)", 320),
        ("30 s (960 slices)", 960),
        ("60 s (1920 slices)", 1920),
        ("whole file (15056 slices)", n_slices),
    ]
    for label, baseline in cases:
        ap.ONSET_SLICE_BASELINE = baseline
        beats, _ = ap._detect_onsets(sub_energies, starts)
        tempo, _ = ap._estimate_tempo(beats, duration)
        if beats:
            gaps = sorted(b - a for a, b in zip(beats, beats[1:]))
            median_gap = round(gaps[len(gaps) // 2], 3)
            # How many of these beats are the control's beats?
            matched = sum(1 for b in beats if any(abs(b - o) <= 0.25 for o in control_beats))
        else:
            median_gap = None
            matched = 0
        print(f"{label}: onsets {len(beats)}, tempo {tempo}, "
              f"median gap {median_gap} s, "
              f"of control's 477 beats matched {matched}/{len(beats) if beats else 0}")


if __name__ == "__main__":
    main()
