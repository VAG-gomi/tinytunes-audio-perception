"""Try the onset detector's baseline at ns and ms scales (2026-12-10).

Owner order: "Ok just try ns and ms to satisfy my curocity."

The onset detector's baseline is ONSET_SLICE_BASELINE = 32 slices
of 31.25 ms = 1 s. A slice is an onset when it is a local peak and
rises >= 2.5 dB above the mean of the previous baseline slices.

This script runs the tool's own _detect_onsets (and _estimate_tempo)
on Kun's slice RMS stream with different baseline lengths, to show
what happens when the baseline shrinks below one slice.

A duration D holds floor(D / 31.25 ms) whole slices:
  1 s   -> 32 slices (the current baseline, control)
  1 ms  -> 0 slices (0.032 of a slice)
  1 ns  -> 0 slices (3.2e-8 of a slice)
So 1 ms and 1 ns both map to a 0-slice baseline. The script also
runs the 1-slice baseline (31.25 ms) as the smallest non-zero case,
to show the contrast: a baseline of zero slices collapses the
detector, while a baseline of one slice makes it fire on almost
every rise.

Run: python3 try_baseline.py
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
    # Linear slice RMS per window, from the tool's own slice_rms_db.
    sub_energies = [
        tuple(10.0 ** (v / 20.0) for v in f["slice_rms_db"])
        for f in frames
    ]
    starts = [f["start_sec"] for f in frames]
    duration = frames[-1]["end_sec"]
    print(f"Kun: {len(frames)} windows, {len(frames) * 8} slices, duration {duration} s")
    print(f"control (tool's own run): {result['summary']['onset_count']} onsets, "
          f"tempo {result['summary']['estimated_tempo_bpm']} BPM")
    print()
    cases = [
        ("1 s  (32 slices, current)", 32),
        ("31.25 ms (1 slice, smallest non-zero)", 1),
        ("1 ms (0 slices)", 0),
        ("1 ns (0 slices)", 0),
    ]
    for label, baseline in cases:
        ap.ONSET_SLICE_BASELINE = baseline
        beats, windows = ap._detect_onsets(sub_energies, starts)
        tempo, tempo_window = ap._estimate_tempo(beats, duration)
        if beats:
            gaps = sorted(b - a for a, b in zip(beats, beats[1:]))
            median_gap = gaps[len(gaps) // 2]
        else:
            median_gap = None
        print(f"{label}: onsets {len(beats)}, tempo {tempo}, "
              f"median gap {median_gap if median_gap is None else round(median_gap, 3)} s")


if __name__ == "__main__":
    main()
