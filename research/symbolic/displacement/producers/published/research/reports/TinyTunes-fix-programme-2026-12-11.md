# TinyTunes fix programme — blind spots fixed, gate re-run (2026-12-11)

Owner order 2026-12-11: fix the tool first, D8 ruling paused.
Three fixes, each task-carded and owner-confirmed, in honesty
order. Commits `6795b66` (fix 1) and `a3374a4` (fix 2) local, not
pushed; fix 3 is workspace decoder only.

## Fix 1: tempo honesty guard (commit 6795b66)

A solo voice with 8 onsets clustered in 7 s of a 60 s window
invented 110 BPM under the old 5-gap minimum. A window now
supports a tempo only with at least 8 kept gaps and beats spanning
at least half the window. Raising the support fraction instead
breaks Kun; a 10-gap minimum breaks the exam's correct 60 BPM
reading (9 gaps) — both refuted by prototype before building.

Result: adhan tempo unknown; Kun 91 and "Weight of Reason" 60
unchanged (WoR cited window moved [160,178.68] → [150,178.68]).
Tests 33/33, exam 100/100 rank Z.

## Fix 2: swell guard on onsets (commit a3374a4)

A beatless pad's slow climb fired the onset detector 12 times.
A peak is now an onset only when it stands above the mean level
0.25–0.5 s after it (attacks decay or level; swells keep
climbing) or rose at least 2.5 dB in the 125 ms before it.
Sections unchanged by design: they report sustained loudness,
which the pad honestly has.

Result: pad onsets 12 → 3 (remaining at genuine level
transitions; prototype predicted 0 — deviation: rejecting a peak
admits later peaks under the refractory rule). Kun onsets
477 → 474, tempo still 91. "Weight of Reason" unchanged.
Tests 33/33, exam 100/100 rank Z.

## Fix 3: decoder silence leak (workspace)

The envelope decoder left silent slices unscaled, leaking spread
noise into gaps. Silent target slices are now scaled down to the
stored level; quiet target slices with a silent reconstruction
are scaled up with gain capped at 32× (mirror case found while
re-running the gate kinds).

## Gate re-run after all three fixes

| Kind | Before | After | Remaining failures |
|---|---:|---:|---|
| Solo voice (adhan) | 2/6 | 3/6 | bands (D1), picture, sections arc |
| Solo melody | 5/6 | 5/6 | picture |
| White noise | 4/6 | 4/6 | picture, 0/0 onsets (bar flaw) |
| Silence + events | 3/6 | 5/6 | picture |
| Beatless pad | 3/6 | 4/6 | bands (D1), picture |
| Fast rhythm 180 BPM | 3/6 | **6/6** | — |
| Stereo | 4/6 | 4/6 | bands marginal (D1), picture |
| Kun Faya Kun | 5/6 | 5/6 | picture |
| Weight of Reason | 4/6 | 4/6 | picture, sections tail (bar flaw) |

What remains is no longer tool dishonesty. It is: the picture bar
(phase, every kind), bands on voice/pad/stereo (the D1 trade-off
the owner accepted 2026-12-10, not reopened), and two bar-design
flaws for the D8 ruling (0/0 onsets counted as failure; section
final-end tail 178.678 vs 178.75 s counted as different
boundaries).

Next: resume the D8 ruling, bar by bar, starting with loudness.
Pushing fixes 1–2 to GitHub remains a separate owner decision.
