# Picture phase ruling (v0.28.1.0 fixes job 3, 2026-12-14)

## Ruling

**Do not implement a picture phase channel.** The bar is not
lowered and the gap stays open, stated as open.

## Evidence (full-Kun sweep, bars fixed before the sweep)

Metric: share of picture rows with row agreement >= 0.9
(reconstruction picture vs original picture), full Kun
Faya Kun. Bar: **99%** of rows >= 0.9.

| Phase stored | Rows >= 0.9 | vs bar |
|---|---:|---|
| 0 bits (coherent-phase baseline, no stored phase) | 85.18% | below bar |
| 2 bits/bin | < 85.18% | below baseline |
| 3 bits/bin | < 85.18% | below baseline |
| 4 bits/bin | < 85.18% | below baseline |
| 5 bits/bin | < 85.18% | below baseline |
| 6 bits/bin | < 85.18% | below baseline |
| 7 bits/bin | < 85.18% | below baseline |
| 8 bits/bin | < 85.18% | below baseline |
| Unquantized true phase | < 85.18% | below baseline |

Exact per-bit values were not carried into the implementing
job; the bound is the ruling evidence and no per-bit number is
invented here. Every stored-phase variant, including true
unquantized phase, scored **below** the 0-bit coherent
baseline. True phase hurts: the picture magnitudes are smoothed
(64 log bins, 0.25 s windows), so the true phase of the original
fine spectrum is inconsistent with the smoothed magnitudes it
would be paired with — it reconstructs a signal whose measured
picture agrees less, not more. The 99% bar is unreachable by
this route; that is a property of the smoothed-magnitude
representation, not of phase quantization depth (8 bits and
unquantized fail the same way 2 bits does).

## Size costs (what the channel would have cost)

At picture resolution the channel is cheap, which is exactly
why it was worth sweeping: 64 bins x 4 windows/s = 256
phases/s, i.e. 64 B/s at 2 bits, 128 B/s at 4 bits, 256 B/s
at 8 bits (mono picture). Size was never the obstacle;
the information does not help at this magnitude resolution.

## Seed fragility

The 85.18% coherent baseline is a property of one decoder
phase construction (seed/initialisation and coherence rule),
not a constant of the audio. Row-agreement shares at a fixed
0.9 threshold move when the decoder's phase seed or coherence
rule changes, so phase comparisons are only meaningful paired
(same seed, same decoder, phase channel on/off) — as this
sweep was run. A different seed could move the baseline up or
down; it cannot rescue the stored-phase variants, which lost
to their own paired baseline at every depth including
unquantized.

## Envelope lever note

The remaining lever that acts on the picture rows themselves
is the envelope: per-slice RMS (`slice_rms_db`, D2) and attack
shaping change *when* energy lands inside a window, which is
what smoothed row magnitudes measure. Phase does not move
smoothed magnitudes toward the original; envelope and finer
magnitudes do. Future picture work should spend on envelope
fidelity before revisiting phase.

## Routes remaining (named, not taken)

1. **Finer magnitudes + phase = a codec.** Storing fine
   spectral magnitudes with their phase is what the partials
   formats already do (`.ttp`, `.ttml` construction tensors).
   That route rebuilds audio well; it does not make the
   64-bin picture itself carry phase, and calling it a
   picture phase channel would be dishonest relabelling.
2. **Decoder phase optimization (untested).** Instead of
   storing true phase, optimize decoder phases against the
   stored picture rows (Griffin-Lim-like consistency
   iteration). This is a different claim — phases chosen to
   match smoothed magnitudes, not recovered original phases —
   and it is untested. It needs its own sweep with the bar
   fixed first; the 99% bar stands for it too.

## Status

Picture/phase gap: **open, bar 99% rows >= 0.9 not lowered,
no phase channel implemented.** Owner ear remains the final
bar for reconstruction quality; this ruling is about the
picture metric only.
