"""Prototype: change the SLICE size (onset time resolution) (2026-12-10).

Owner order: "Yes, prototype changing the window and slice sizes."
This is a prototype only. The tool is untouched.

The slice is the onset stream's time step: 31.25 ms (500 samples),
8 per 0.25 s window. This script recomputes the slice RMS from
Kun's decoded audio at different slice sizes and runs the tool's
own _detect_onsets and _estimate_tempo on each, to see how the
onsets and tempo change when the onset time resolution changes.

The baseline is kept at 1 s of TIME in every case (the slice count
is scaled: 1 s / slice size), so the only thing changing is the
slice size itself — not the baseline duration. That isolates the
slice-size effect from the baseline effect measured earlier.

Cases:
  15.625 ms (250 samples, 16 per window) — finer time resolution
  31.25 ms  (500 samples, 8 per window)  — control
  62.5 ms   (1000 samples, 4 per window) — coarser
  125 ms    (2000 samples, 2 per window) — coarsest

Prediction (to be tested, not assumed): a finer slice resolves
attacks more sharply, so the detector should find onsets closer
to their true times, but each slice's RMS is noisier (fewer
samples), so marginal onsets may appear or vanish. A coarser
slice smears attacks across the slice, so sharp attacks are
blunted and some onsets are missed.

Run: python3 try_slice_size.py
"""

import json
import sys

import numpy as np

sys.path.insert(0, "/home/hatch/workspace/tinytunes-audio-perception")
import audio_perception as ap

KUN_F32 = "/home/hatch/workspace/tinytunes-work/kun-original-16k.f32"
KUN_JSON = "/home/hatch/workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json"
SAMPLE_RATE = 16000
WINDOW_SEC = 0.25
N = int(SAMPLE_RATE * WINDOW_SEC)  # 4000 samples per window


def slice_rms(samples, slice_samples):
    n_win = len(samples) // N
    s = samples[:n_win * N]
    n_slices = N // slice_samples
    s = s.reshape(n_win, n_slices, slice_samples)
    return np.sqrt((s ** 2).mean(axis=2))  # (n_win, n_slices)


def main():
    orig = np.fromfile(KUN_F32, dtype="<f4").astype(np.float64)
    with open(KUN_JSON) as fh:
        result = json.load(fh)
    control_beats = result["beats_sec"]
    duration = result["timeline"][-1]["end_sec"]
    print(f"Kun: duration {duration} s")
    print(f"control (31.25 ms slices, 1 s baseline): "
          f"{result['summary']['onset_count']} onsets, "
          f"tempo {result['summary']['estimated_tempo_bpm']} BPM")
    print()
    for label, slice_samples in [
        ("15.625 ms (250 samples, 16/window)", 250),
        ("31.25 ms  (500 samples, 8/window, control)", 500),
        ("62.5 ms   (1000 samples, 4/window)", 1000),
        ("125 ms    (2000 samples, 2/window)", 2000),
    ]:
        slice_sec = slice_samples / SAMPLE_RATE
        n_slices = N // slice_samples
        rms = slice_rms(orig, slice_samples)
        sub_energies = [tuple(float(v) for v in row) for row in rms]
        starts = [i * WINDOW_SEC for i in range(len(sub_energies))]
        # Keep the baseline at 1 s of time.
        ap.ONSET_SLICE_BASELINE = max(1, round(1.0 / slice_sec))
        beats, _ = ap._detect_onsets(sub_energies, starts)
        tempo, _ = ap._estimate_tempo(beats, duration)
        if beats:
            gaps = sorted(b - a for a, b in zip(beats, beats[1:]))
            median_gap = round(gaps[len(gaps) // 2], 3)
            matched = sum(1 for b in beats if any(abs(b - o) <= 0.25 for o in control_beats))
        else:
            median_gap = None
            matched = 0
        print(f"{label}: baseline {ap.ONSET_SLICE_BASELINE} slices "
              f"(= {ap.ONSET_SLICE_BASELINE * slice_sec:.3f} s); "
              f"onsets {len(beats)}, tempo {tempo}, median gap {median_gap} s, "
              f"matched {matched}/{len(beats) if beats else 0}")


if __name__ == "__main__":
    main()
