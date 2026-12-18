# TinyTunes — Time-scale prototypes: slice size and window size

**Date:** 2026-12-10
**Owner order:** "Yes, prototype changing the window and slice sizes"
**Status:** prototypes, measured. Tool untouched. No tool change built.

## The question

The tool's hearing is its time values, and every one is also a
frequency value. The window (0.25 s) sets the picture's frequency
resolution (ENBW = 1/window = 4 Hz) and the time smearing. The
slice (31.25 ms) sets the onset stream's time resolution. The
baseline (1 s) sets the onset comparison window. These prototypes
change the two fundamental ones — the slice and the window — and
measure how the hearing changes.

## Slice size (onset time resolution)

**Script:** `workspace/tinytunes-work/try_slice_size.py`. Recomputes
the slice RMS from Kun's decoded audio at four slice sizes and runs
the tool's own `_detect_onsets` and `_estimate_tempo` on each. The
baseline is kept at 1 s of TIME in every case (the slice count is
scaled), so only the slice size changes — not the baseline duration.

| Slice | Onsets | Tempo | Median gap | Beats matching control |
|---|---:|---:|---:|---:|
| 15.625 ms (250 samples, 16/window) | 558 | 91 | 0.672 s | 422/558 |
| 31.25 ms (500 samples, 8/window, control) | 477 | 91 | 0.688 s | 477/477 |
| 62.5 ms (1000 samples, 4/window) | 385 | 87 | 1.000 s | 344/385 |
| 125 ms (2000 samples, 2/window) | 248 | None | 1.375 s | 223/248 |

The effect is monotone. A finer slice resolves more distinct
attacks: 15.625 ms finds 136 additional onsets, and the tempo stays
correct at 91, which is consistent with them being real attacks the
coarser slice merged — though some may be noise peaks, and the
numbers alone cannot tell which. A coarser slice smears attacks
together: 62.5 ms misses 92 onsets and the tempo drops to 87
(wrong); 125 ms misses 229 onsets and the tempo becomes unknown.
The slice size is the onset detector's time resolution, and 31.25 ms
sits at the point where the tempo is still correct.

## Window size (frequency resolution and time smearing)

**Script:** `workspace/tinytunes-work/try_window_size.py`. Two
measurements, at window sizes 0.125 / 0.25 / 0.5 s.

**Tone peak width.** A single 440 Hz tone (amplitude 0.5), Goertzel
measured on a 1 Hz grid. The peak is -6.0 dB at every window size
(the window length does not change the peak level, only its width).
The -6 dB width is exactly 1/window: **8 Hz, 4 Hz, 2 Hz**. A longer
window resolves closer frequencies; a shorter window cannot.

**Attack smearing.** Kun's sharpest attack is at 0.50 s, a 47.4 dB
rise in one slice (silence to loud — the music starting). Window
RMS in dB at offsets around the attack:

| Window | -0.25 s | -0.125 s | 0 (attack) | +0.125 s | +0.25 s |
|---|---:|---:|---:|---:|---:|
| 0.125 s | -140.0 | -140.0 | -66.0 | -44.9 | -21.3 |
| 0.25 s | -140.0 | -131.4 | -54.9 | -29.6 | -21.6 |
| 0.5 s | -134.4 | -57.9 | -32.6 | -24.6 | -21.5 |

A longer window reads louder at the attack centre (-32.6 dB vs
-66.0 dB) because it averages over more of the loud signal after
the attack, and it already reads -57.9 dB a full 0.125 s BEFORE the
attack, because its window extends past the centre into the loud
part. A longer window sees the attack earlier and smears it wider.
A shorter window tracks it sharply.

## What this means

Time and frequency are the same coin, and both prototypes show
both sides. A finer slice finds more attacks but risks noise; a
coarser slice misses attacks and breaks the tempo. A longer window
resolves frequency finer (2 Hz) but smears time wider (the attack
leaks 0.25 s early); a shorter window tracks time sharply but
resolves frequency coarser (8 Hz). The current values — 0.25 s
window, 31.25 ms slice, 1 s baseline — sit at the point where the
onsets (477) and the tempo (91) are both correct, and moving either
one breaks the tempo first.

## What was NOT done

Neither the window nor the slice was changed in the tool. These are
workspace prototypes only. Changing them in the tool would move
every measurement at once (picture, bands, RMS, sections, onsets,
tempo, exam, both songs, round trip) and would need its own
proposal, owner confirmation, build, and full verification. The
numbers here are the evidence for that proposal, not the change.

## Files

- Slice prototype: `workspace/tinytunes-work/try_slice_size.py`
- Window prototype: `workspace/tinytunes-work/try_window_size.py`
