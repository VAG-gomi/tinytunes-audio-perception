# Job 2: separation given a real decoder role (2026-12-12)

Design: holding share synthesized with coherent fixed phase,
hitting share with fresh random phase per window, split per
window by measured harmonic fraction. Paired ON vs OFF across
20 seeds, Kun quiet segment, shield-accounted.

## Result vs constant h=0.5

Picture harvest +0.144, positive in 20/20 pairs. Flatness
-0.036. Everything else near zero.

## Control (the honest check)

Mean measured h on the segment is 0.827, far above the 0.5
control, so most of the gain could be simply more coherent
energy, not the measurement. Control run with constant
h=0.827: picture +0.018 (13 positive, 4 negative), flatness
-0.015.

## Verdict

Separation's decoder role is mostly a coherence-share knob:
raising the coherent share raises picture, which we already
knew from the coherent decoder. The measured per-window
variation itself adds a small real gain, +0.018 picture,
at a small flatness cost. Separation is not decoration, but
it is a minor channel for reconstruction. Its main value
remains naming and texture.

Next job: phase oracle ceiling test.
