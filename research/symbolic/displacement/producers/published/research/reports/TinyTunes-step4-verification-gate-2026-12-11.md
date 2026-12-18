# TinyTunes — Step 4: the verification gate, run whole (2026-12-11)

The last step of settling the past. The gate: original → tool →
reconstruction → tool must return the same hearing and the same
naming, and the owner must hear no loss. Run whole on Kun Faya Kun,
and for the first time on a second song, Weight of Reason (rebuilt
from its own analysis with the accepted spread+envelope decoder,
gain −5.47 dB; listening copy
`weight-of-reason-reconstruction-spread-envelope.mp3`).

The bars below are the proposed D8 bars. They are **proposals
awaiting the owner's ruling**; this report measures against them as
written and does not rule on them. Computed by
`workspace/tinytunes-work/verification_gate.py` from current-tool
analyses of the originals and the reconstructions.

## Kun Faya Kun — measurable bars 5/6

| Bar | Result | Evidence |
|---|---|---|
| Loudness | PASS | 1878/1882 windows within 0.5 dB (99.8%, bar 99%) |
| Sections | PASS | 7 vs 7, boundaries identical, max arc-change difference 0.07 dB (bar 0.1) |
| Bands | PASS | 0.371/0.573/0.051 vs 0.370/0.549/0.075 (bar 0.05 per share) |
| Picture | FAIL | 988/1882 rows correlate ≥0.9 (52.5%, bar 99%) |
| Onsets | PASS | 477 vs 477, 100% of beats within 0.25 s |
| Tempo | PASS | 91 BPM both, same window |

Naming: texture-level names match in all 7 sections; tonality and
pitch cleanliness do not (flatness median 0.0475 vs 0.0382, YIN
frames 518 → 58). Owner's ear: OPEN (the reconstruction was heard
as still raw; "almost identical" was the separation audio, a
different thing).

## Weight of Reason — measurable bars 4/6 as coded

| Bar | Result | Evidence |
|---|---|---|
| Loudness | PASS | 714/715 windows within 0.5 dB (99.9%) |
| Sections | FAIL as coded | 5 vs 5, all boundaries and labels identical; only the final end differs, 178.678s (the file's exact end) vs 178.75s (715 whole windows). A tail-duration difference of 0.07s, not a structure difference. Whether the bar counts this is the owner's D8 ruling. |
| Bands | PASS | 0.505/0.451/0.040 vs 0.473/0.487/0.036 |
| Picture | FAIL | 497/715 rows correlate ≥0.9 (69.5%, bar 99%) |
| Onsets | PASS | 174 vs 174, 100% of beats within 0.25 s |
| Tempo | PASS | 60 BPM both |

Naming: same pattern as Kun. Section textures match (dark held
opening, bass drop, breakdown, full body, fading tail); flatness
higher in every section (median 0.0252 vs 0.0169), YIN frames
252 → 100. Owner's ear: OPEN (the reconstruction mp3 is attached
for listening; no verdict yet).

## The gate's honest verdict

The gate does **not** pass whole, on either song. What passes is
the shape of hearing: loudness, sections, bands, onsets, tempo,
and texture-level naming all survive the round trip, on two
different songs, one acoustic and one electronic. What fails is
one mechanism seen three ways: the picture bar (52.5% and 69.5%
against a 99% bar), the naming's tonality and pitch cleanliness,
and the owner's ear. The tool stores magnitudes without phases;
the decoder invents phases; the invention costs cleanness while
preserving shape.

Settling the past is now complete: separation built, timbre built,
namer ruled and exercised, gate run whole on two songs. Everything
prototyped is in the tool and on GitHub, and the one open failure
is named, measured, and mechanised. What remains is not the past
but the future, and it is the owner's to rule:

1. **D8: rule on the bars.** Are these the right bars, including
   whether a 0.07s tail difference fails sections, and whether
   the picture bar stands at 99%?
2. **The picture/phase problem.** Accept it as the stated limit
   (D1 already accepted the decoder and trade-off), or attack it:
   store phase information, redefine the picture bar, or a
   phase-recovery decoder. Each was named before; none is
   authorised.
3. **The namer's next form.** Muse-first has measured the gap;
   a local recognition model is the path that names instruments
   and words, at the cost of the stdlib-only boundary.
4. **Shipping.** Private or public, license, and the owner running
   the tool himself.
