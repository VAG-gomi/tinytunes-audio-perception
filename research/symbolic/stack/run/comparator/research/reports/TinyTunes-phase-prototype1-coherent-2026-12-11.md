# Phase prototype 1: coherent-phase decoder (2026-12-11)

Owner order: attack the phase problem, harmonic-coherent route
first. First prototype tests the cleanest mechanism: phase
continuity alone.

## Mechanism

The accepted spread decoder draws fresh random phases every
0.25 s window. On the 4 Hz FFT grid every sub-sine completes an
integer number of cycles per window, so holding each frequency's
phase fixed across windows is exactly phase-continuous synthesis:
the same oscillators keep sounding, only amplitudes follow the
picture. Everything else identical (density spread, RMS rescale,
crossfade, slice envelope with fix 3).

## Results on Kun

| Measure | Original | Random per window | Coherent (fixed random) |
|---|---:|---:|---:|
| Picture rows ≥0.9 | — | 52.5% | **76.4%** |
| Measurable bars | — | 5/6 | 5/6 |
| Bands | 0.371/0.573/0.051 | pass | pass (0.364/0.552/0.077) |
| Flatness median | 0.0382 | 0.0475 | 0.0467 |
| YIN frames | 518 | 58 | 69 |
| Harmonic fraction | 0.690 | 0.639 | 0.757 |
| Onsets / tempo | 474 / 91 | 474 / 91 | 474 / 91 |

Phase continuity moves the picture bar substantially (52.5% →
76.4%) because the interference pattern at each bin becomes
systematic instead of re-randomised. It barely moves tonality:
flatness and YIN stay far from the original. Within a window,
~2000 sub-sines with random relative phases still sum to a
noise-like, non-periodic waveform.

## Variants refuted

- Zero phase (all aligned): picture 0.6%, bands fail, 3/6.
- Linear phase (align at window centre): picture 6.2%, bands
  fail, 3/6, flatness overshoots below original.
Aligned phases concentrate energy into an impulse; the envelope
and rescaling then distort the spectrum.

## Verdict

Coherent phase is a real improvement to the decoder (picture
progress, nothing else lost) but does not restore tonality.
Tonality needs harmonic structure: phases locked to the tracked
melody's fundamental, so the waveform itself becomes periodic.
That is the next prototype on this route. The owner's ear on
`kun-reconstruction-coherent.mp3` is the other judge.
