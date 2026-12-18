# Phase prototype 2: harmonic locking (2026-12-11)

Owner order: prototype harmonic locking to the melody.
Two-layer decoder: harmonic oscillators at k*f0 (f0 = tracked
melody, amplitude from picture density, phase continuous) scaled
by sqrt(alpha * harmonic_fraction), plus coherent spread residual
scaled by sqrt(1 - alpha * harmonic_fraction). Alpha swept.

## Sweep on Kun (original: flatness 0.0382, YIN 518, bands 0.371/0.573/0.051)

| alpha | Picture rows | Flatness | YIN | Bands |
|---:|---:|---:|---:|---|
| 0 (coherent) | 76.4% | 0.0467 | 69 | pass |
| 0.3 | 49.8% | 0.0391 | 465 | pass |
| 0.5 | 35.3% | 0.0346 | 805 | bass fail |
| 0.7 | 24.8% | 0.0294 | 1238 | bass fail |
| 1.0 | 11.6% | 0.0212 | 2683 | bass fail |

At alpha 0.3 the tonality measures match the original almost
exactly (flatness 0.0391 vs 0.0382, YIN 465 vs 518) and the gate
reads 5/6 — but picture rows fall back to 49.8%. No alpha gives
both: picture smoothness and harmonic concentration trade off
directly. Concentrating energy on harmonic lines makes the
re-measured picture a comb; spreading it makes the waveform
non-periodic.

## Insight

Real harmonics have width: vibrato, chorus, several sources,
room. Energy sits NEAR k*f0, not only on it. The next prototype
on this route is soft harmonics: each harmonic spread over a
small bandwidth around k*f0 (detuned oscillator cluster), aiming
to keep periodicity for YIN/ear while smoothing the picture row.

Owner's ear: `kun-reconstruction-harmonic-a0.3.mp3` (tonality
matched) against `kun-reconstruction-coherent.mp3` (picture
76.4%). Which sounds less raw decides what the numbers cannot.
