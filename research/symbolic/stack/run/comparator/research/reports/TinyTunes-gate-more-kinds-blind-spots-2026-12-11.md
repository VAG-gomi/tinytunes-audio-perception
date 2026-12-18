# TinyTunes — Gate on more kinds of audio: blind-spot hunt (2026-12-11)

Owner order (option 3, after doubting blind spots in the framing):
test the gate on kinds of audio it has never seen. Seven kinds,
each analysed, reconstructed with the accepted decoder, and gated
against the proposed D8 bars. Test files and analyses in
`workspace/tinytunes-work/gate-tests/`; driver
`run_gate_kinds.py`. The doubt was justified: the hunt found real
blind spots.

## Results per kind

| Kind | Bars | Tool's own reading |
|---|---:|---|
| Solo voice (adhan, real, 60s) | 2/6 | tempo 110 BPM from 8 onsets; harmonic 0.868; YIN 980/1199 |
| Solo melody (piano-like) | 5/6 | tempo 60 (correct), harmonic 0.981, flatness 0.0076 |
| White noise | 4/6 | tempo unknown, 0 onsets, harmonic 0.524, flatness 0.559 — honest |
| Silence with events | 3/6 | tempo unknown, 5 onsets (correct), 7 sections |
| Beatless pad | 3/6 | tempo unknown, but 12 onsets and 8 sections invented |
| Fast rhythm 180 BPM | 3/6 | tempo 91 (known half-rate limit), 45 onsets of 90 |
| Stereo, different channels | 4/6 | tempo unknown (honest), 14 onsets, 1 section |

## Blind spots found

**1. Sparse audio invents a tempo (tool).** The adhan's 8 onsets
all fall in the first 7.25 s of 60 s, yet the tool reports
110 BPM. The honest-unknown tempo design has a hole at very low
onset counts: a voice phrase opening is not a tempo. The
reconstruction then reports a different invented tempo, 120 BPM.

**2. Smooth swells invent onsets and sections (tool).** The
beatless pad, slow chords with no attacks, reads as 12 onsets and
8 sections including 'peak' labels. The onset detector and the
3 dB section rule fire on slow swells.

**3. The decoder's spectral balance is content-dependent
(decoder).** The bands bar passed on both songs but fails here:
the voice reconstruction gains treble (0.019 → 0.125, mid
0.847 → 0.697), the pad loses bass (0.471 → 0.230), stereo just
fails (bass difference 0.052 against the 0.05 bar). The spread
decoder preserves band balance only for some spectra.

**4. Silence is filled, and silence statistics mislead (decoder +
conventions).** The envelope leaves silent slices unscaled, so
spread noise leaks into gaps: silence-with-events sections merge
7 → 3 in the reconstruction, and fast-rhythm windows read ~1.7 dB
loud (510 of 960 slices modulated). On the original side, timbre
medians over a mostly-silent file describe the noise floor
(centroid 1474 Hz, flatness 0.555), and the average-bands
convention breaks (shares sum to 0.22, dragged by silent 0/0/0
windows).

**5. Bar-design flaws (the proposed bars themselves).** White
noise fails the onsets bar at 0 vs 0 onsets: agreement on nothing
is counted as failure. The sections tail difference (Weight of
Reason) and the arc-change sensitivity (adhan: boundaries
identical, arc change differs 3.10 dB) are the same class: the
bars as coded measure artefacts beside the thing they mean.

**6. The picture bar fails on every kind but one.** Solo melody
44.2%, voice 64.2%, pad 85.8%, stereo 75.0%, noise 0.0%, silence
2.5%. The exception proves the mechanism: fast rhythm passes at
100% because every window has the identical spectrum, so random
phase cannot change the row shape. The phase loss is
content-independent, as theorised.

**What held up:** white noise and stereo read honestly (unknown
tempo, no invented beat); the solo melody gates 5/6 like the
songs; onsets and tempo survive the round trip wherever the
original reading was sound; nothing crashed on any kind.

## What this changes

"Any audio" is not yet true, and now the gaps are named: tempo
honesty at low onset counts, swell rejection, decoder band
balance by content, silence handling, and bar design. None of
these were visible from two songs. The owner's doubt found them
before the bars were ruled or the phase attacked, which is the
order working as intended. Fixes are proposals for owner ruling,
not authorised work: a minimum-onset rule for tempo, a swell
guard for onsets/sections, decoder band correction, silent-slice
scaling, and bar repairs (0/0 onsets, section tail).
