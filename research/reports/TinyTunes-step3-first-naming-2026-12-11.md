# TinyTunes — Step 3: first naming, Muse as namer (2026-12-11)

Owner ruling: Muse is the namer first. The tool measures; Muse
reads the measurements and names the content. Every name below is
labelled: **OBSERVED** (the tool's measurement), **INFERRED** (the
namer's judgement from the measurements), **SOURCE FACT** (published
credits), **UNKNOWN** (the namer cannot name it — a Stage 2 unknown).
Noises first, per the owner's priority; voices after. Evidence per
section aggregated by `workspace/tinytunes-work/naming_evidence.py`
from the full analyses (arc, separation, timbre, melody).

## Kun Faya Kun

Credits (SOURCE FACT, from published records, not measured): a Sufi
qawwali-style song composed by A. R. Rahman, sung by Mohit Chauhan,
Javed Ali and Harshdeep Kaur. The naming below is from the
measurements; where a name comes from the credits or genre knowledge
instead, it says so.

| Section | Evidence (OBSERVED) | Name |
|---|---|---|
| 0–21s quiet | −27.5 dB, mid 0.76, harmonic 0.85, flatness 0.035, melody ~233 Hz, YIN 25% | One held tonal source, fairly clean single pitch (INFERRED). Harmonium or solo voice — measurement cannot separate them (UNKNOWN). |
| 21–29.2s steady | −19.2 dB, treble 0.10, flatness 0.049, centroid 479 (brightest), onsets 58/min, YIN 8% | Brighter, noisier, more attacks: rhythmic layer entering (INFERRED). Which percussion (UNKNOWN). |
| 29.2–75s quiet | −23.7 dB, mid 0.79, harmonic 0.87, flatness 0.032, melody ~175 Hz moving 69–320 Hz | A moving melody over a held bed, sparse hitting (INFERRED: voice over harmonium drone; the instrument names are genre knowledge, not measurement). |
| 75–338.8s steady | −13.8 dB, bass 0.43, onsets 66/min, harmonic 0.73, centroid 225, melody ~113 Hz, YIN 3% | Dense, bassy, rhythmic, polyphonic full ensemble at 91 BPM (INFERRED). Tabla, bass, harmonium, voices, chorus are genre/credit knowledge (SOURCE FACT that singers exist; which is singing when is UNKNOWN). |
| 338.8–344.5s quiet | −25.1 dB, harmonic 0.88, flatness 0.023, melody tight 220–233 Hz, YIN 37% (cleanest) | One clean held note, a breath before the final build (INFERRED). Voice or harmonium (UNKNOWN). |
| 344.5–453s steady | −13.4 dB, bass 0.36, onsets 64/min, flatness 0.044 | Full ensemble again, final build (INFERRED, same limits as the main body). |
| 453–470.5s quiet | −42.6 dB, harmonic 0.93, flatness 0.008, centroid 96, rolloff 103 | A low tonal tail fading out (INFERRED). The melody reading here (807 Hz) is a near-silence artefact, not a pitch (UNKNOWN). |

## Weight of Reason

No credits exist (AI-generated); every name is from measurement and
judgement alone. This is the cleaner test of the namer.

| Section | Evidence (OBSERVED) | Name |
|---|---|---|
| 0–43.8s quiet | −20.1 dB, treble 0.01, flatness 0.006 (extremely tonal), centroid 287, melody ~143 Hz, YIN 17% | Dark, very tonal held sound, almost no treble (INFERRED: synth pad or piano-like tones, electronic or heavily filtered). The instrument itself (UNKNOWN). Whether a voice is present (UNKNOWN). |
| 43.8–90.5s steady | −11.1 dB (loudest), bass 0.58, centroid 146, melody ~69 Hz, YIN 0% | Loud bass-dominant drop, dark and dense (INFERRED: electronic bass/drums). The melody tracker follows the bass here, not a voice (OBSERVED: no YIN-anchored frames). |
| 90.5–112.2s quiet | −19.7 dB, bass 0.62, onsets 88/min (most attacks), flatness 0.010 | Quieter but busy: a rhythmic breakdown (INFERRED). |
| 112.2–174s steady | −12.6 dB, bass 0.51, treble 0.06 (brightest), flatness 0.023 | The full body returns (INFERRED). |
| 174–178.7s quiet | −39.6 dB, onsets 0, harmonic 0.96, flatness 0.006, melody locked 147 Hz | One held tonal note fading (INFERRED). |

## What the namer can and cannot do — the honest verdict

**Can name (INFERRED, well-supported by measurement):** the texture
class of each section — single held source, rhythmic layer entering,
melody over a held bed, dense full ensemble, clean held breath,
bass drop, breakdown, fading tail. The separation, timbre, melody
and arc together carry this. The two songs also name differently
from each other: Kun is mid-heavy and acoustic-bright in its quiet
parts; Weight of Reason is bass-heavy, dark, and far more tonal
(flatness 0.006–0.023 against Kun's 0.023–0.049), which is the
measurement signature of electronic production.

**Cannot name from measurement (Stage 2 unknowns):**
- The specific instrument in any held section (harmonium vs voice
  vs synth pad vs piano). The fingerprint does not identify, as
  step 2 proved.
- Which percussion is hitting (tabla vs clap vs drum machine).
- How many voices, and who is singing when.
- The words. Lyrics need speech recognition, which this namer does
  not have from measurements.
- Whether Weight of Reason has a voice at all: in its loud sections
  the melody tracker follows bass with zero YIN anchors, so a voice
  could be present and unmeasured, or absent.

**What this teaches:** measurement plus judgement names texture
reliably and instruments not at all. The gap between the two is
exactly what a recognition model would fill, and now it is measured:
the Stage 2 unknowns above are its job description. The gate's
"same names on original and reconstruction" is testable at the
texture level today; at the instrument level it waits for a model
or for finer separation that measurement has not yet achieved.
