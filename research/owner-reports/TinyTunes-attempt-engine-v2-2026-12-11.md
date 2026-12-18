# Attempt engine v2: wider genes, gate-bar score (2026-12-11)

Owner order: widen the engine. Ten genes now (per-band harmonic
blend, soft-harmonic width, phase drift, separation use,
crossfade, plus v1's five). Score parts as v1 with D8 bars as
penalty constraints. 8 generations, population 12, 96 attempts
on the 60 s Kun segment, about 18 minutes.

## Result

A random attempt beat all hand recipes in generation 0, and
evolution reached score 5.046 by generation 7. Winner genes:
alpha 0.253, alpha_bass 0.572, alpha_treble 0.749,
harm_width 0.0038, gamma 1.053, envelope 0.591,
phase_drift 0.339, sep_use 1.181, fade 21.6 ms.

Winner on full Kun: picture 37.5%, flatness 0.0362 (original
0.0382), YIN 353 (518), bands 0.390/0.548/0.056 (all pass),
onsets 404 (474), tempo 91.

## Honest reading: the score is the teacher

The engine did exactly what the score told it. Six equal parts
let it sacrifice picture (37.5%, worse than v1 winner's 59.0%
and coherent's 76.4%) to buy bands, flatness, and segment
onsets. The D8 ruling holds picture at 99% as the hard bar;
my score did not encode that priority, so the engine did not
respect it. This is the central lesson of v2: an attempt engine
is only as wise as its score, and the score must carry the
owner's rulings, not equal weights invented by the builder.

Also: segment onsets matched while full-song onsets fell to
404. One segment cannot judge the whole song.

What the engine did discover: per-band blend below 1 in bass
and treble, mild spectral sharpening, longer crossfade, and
partial phase drift all help the non-picture channels together.
Bands pass on full Kun for the first time in a harmonic-blend
recipe.

## Next, if ordered

Score v3: picture weighted as the held bar (heavy penalty below
a rising threshold), evaluation on multiple segments plus a
second kind of audio, and channel on/off genes so the engine
reports which stored information carries the replication.
