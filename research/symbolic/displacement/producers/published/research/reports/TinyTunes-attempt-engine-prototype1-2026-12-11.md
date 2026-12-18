# Attempt engine prototype 1 (2026-12-11)

Owner proposal: TinyTunes makes many attempts itself, scores
them, keeps winners, and from winning attempts produces the
rebuild information. Algorithm and neural network as one part;
no external training; replaces manual one-by-one decoder design.

## What was built

`tinytunes-work/attempt_engine.py`. A population of decoder
recipes (genes: harmonic blend alpha, spectral sharpening gamma,
envelope strength, phase coherence, phase seed), seeded with our
three hand-built recipes plus random attempts. Each attempt
rebuilds a 60 s Kun segment (30–90 s) from stored measurements
only, the tool re-measures it, and the attempt is scored on six
channels at once: picture, bands, flatness, YIN, onsets,
loudness. Winners breed the next generation. 6 generations,
population 10, 60 attempts, about 8 minutes.

## Result

Generation 0 best was our hand-built harmonic recipe (score
4.777). Evolution improved it to 4.902: alpha 0.285, gamma
1.024, envelope 0.656, coherence 1.0. The engine independently
kept coherence at maximum and alpha near 0.3, confirming the
manual findings, and discovered weakening the envelope helps
picture and flatness.

Winner verified on full Kun: picture 59.0% (hand harmonic
49.8%, coherent 76.4%), flatness 0.0338 (original 0.0382),
YIN 506 (original 518), bands 0.420/0.517/0.056 (mid fails),
onsets 406 vs 474, tempo 91. Picture and tonality both better
than the hand recipe, paid for with onsets the score
under-weighted on the segment.

## Honest reading

The engine works mechanically and found a balance we had not
tried, but gains are small: five genes is a narrow search space
and the score landscape is flat near the hand recipe. This does
not yet prove the owner's full idea; it proves the loop runs.
What would strengthen it, in order:

1. Wider genes: soft-harmonic width, per-band blend, phase
   interpolation between windows, separation use.
2. Score as ruled gate bars (constraints) plus tonality, so
   onsets cannot be traded away silently.
3. More generations and multiple segments/kinds, so the winner
   generalises instead of fitting one segment.
4. The channel question: attempts that include or exclude whole
   measurement channels, so the engine reports which stored
   information actually carries the replication — the owner's
   original "which winner results give enough information".

Owner's ear: `kun-reconstruction-attempt-winner.mp3`.
