# TinyTunes — Naming check on the reconstruction (2026-12-11)

Owner order: before step 4 (the verification gate), name the
reconstruction the same way as the original and check whether the
names match, section by section. This is the gate's naming bar
tested at the texture level, where naming works today.

Method: the current tool (with melody, separation, timbre) run on
the accepted spread+envelope reconstruction
(`kun-reconstruction-spread-envelope2.wav`, gain −7.26 dB, so
loudness is lower by that amount; shapes are compared, not absolute
levels). Per-section evidence aggregated the same way as the first
naming. Honest limit: the namer knew the original's names, so this
naming is not blind; the evidence numbers are the check.

## Section-by-section comparison

| Section | Original evidence | Reconstruction evidence | Names match? |
|---|---|---|---|
| 0–21s quiet | mid 0.76, harmonic 0.85, flatness 0.035, centroid 428, melody 233 Hz, YIN 25% | mid 0.74, harmonic 0.80, flatness 0.049, centroid 410, melody 240 Hz, YIN 1% | Texture yes: quiet held mid source. "Clean single pitch" no: YIN collapses 25% → 1%. |
| 21–29.2s steady | treble 0.10, flatness 0.049, centroid 479, onsets 58/min | treble 0.14, flatness 0.065, centroid 448, onsets 58/min | Yes: brighter, noisier, rhythmic layer entering. |
| 29.2–75s quiet | mid 0.79, harmonic 0.87, flatness 0.032, melody 175 Hz, YIN 11% | mid 0.76, harmonic 0.82, flatness 0.045, melody 262 Hz, YIN 2% | Partly: held bed yes; the melody's pitch and cleanliness do not survive. |
| 75–338.8s steady | bass 0.43, onsets 66/min, harmonic 0.73, centroid 225, flatness 0.039 | bass 0.43, onsets 66/min, harmonic 0.69, centroid 225, flatness 0.047 | Yes, closely: dense bassy rhythmic ensemble. Bands and centroid identical. |
| 338.8–344.5s quiet | harmonic 0.88, flatness 0.023, melody tight 220–233 Hz, YIN 37% | harmonic 0.84, flatness 0.042, melody tight 226–233 Hz, YIN 5% | Pitch tightness survives; tonality does not. The original's cleanest section shows the loss most clearly. |
| 344.5–453s steady | bass 0.36, onsets 64/min, flatness 0.044 | bass 0.36, onsets 64/min, flatness 0.051 | Yes: full ensemble, final build. |
| 453–470.5s quiet | harmonic 0.93, flatness 0.008, centroid 96 | harmonic 0.89, flatness 0.025, centroid 98 | Yes as a low tail; flatness three times higher. |

## Verdict

**At the texture level, the names match in all seven sections.**
Held source, rhythmic layer, melody over a bed, full ensemble,
held breath, final build, fading tail: the reconstruction names
the same as the original. Section boundaries, bands, onset rates,
centroids and harmonic fractions (0.639 overall against 0.690)
carry this.

**At the finer level, they do not match, in two systematic ways:**
1. **Tonality is lost.** Flatness is higher in every section
   (median 0.0475 against 0.0382). The spread decoder rebuilds
   each bin from random-phase sub-sines, which is noise-like
   texture. The reconstruction is a noisier version of the same
   shape.
2. **Pitch cleanliness is lost.** YIN-anchored melody frames fall
   from 518 to 58. The reconstruction has almost no clean
   periodicity for YIN to anchor on, so "one clean held note"
   names become "held note, noisy texture".

This is the same loss the picture bar measures (random-phase
fluctuation) and the same loss the owner's ear reported (the
reconstruction still raw). Three witnesses, one mechanism: the
representation stores magnitudes without phases, and the decoder
must invent phases, which costs tonality and pitch cleanliness
while preserving shape, rhythm and texture class.

**For the gate:** the naming bar passes at the texture level today
and fails at the instrument/cleanliness level. Step 4, the
verification gate, can now be run whole: six measurable bars (5/6,
picture failing), naming at texture level (matching), naming at
instrument level (Stage 2 unknown), and the owner's ear (open).
