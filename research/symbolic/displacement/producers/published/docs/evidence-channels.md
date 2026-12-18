# Evidence channels: instrument family + voice presence — 2026-12-14

Job 4 part A (v0.28.1.0 fixes). Naming gives a texture name and
the fingerprint gives a harmonic profile; neither answers
"what family does this evidence resemble, and is a voice
present?" as ranked, inspectable evidence. `ministries/evidence.py`
adds those two channels on top of the existing measurements
only — `fingerprint()` (pitch, H1–H10 relative harmonics,
odd/even ratio, brightness, formant peak, pitch movement) and
`naming_features()` (bands, centroid, flatness, partial/residual
fractions, envelope variation, onset rate, crest, pitch
confidence, level/DC/ultrasonic gates) — plus optional melody
contested/voiced evidence when the caller passes the core
melody dict. Integrated job 4: CLI `--evidence`, API default
full parity (options naming/stereo/fingerprint/evidence on,
ml_export opt-in), app evidence stage + ML choice, Rust
`evidence` mode (no melody input in the binary contract --
bound: app/Rust voice evidence lacks melody contested term;
CLI/API pass melody). Python/Rust family+voice scores exact
on 8 fixture kinds (bass55 max diff 0.005).

Owner law applies: answers with evidence, pass bar fixed
before running, honest UNKNOWN over false confidence.

## API

```python
from ministries.evidence import (
    instrument_evidence,   # (samples, melody=None) -> dict
    voice_presence,        # (samples, melody=None) -> dict
    evidence_samples,      # both, one measurement pass
    evidence_audio_file,   # (path, max_seconds=None, melody=None)
)
```

Samples are mono 44.1 kHz (the naming/fingerprint rate).
`melody` is the optional core-melody dict (`pitch_hz` /
`contested` / `median_pitch_hz`; Hz values, so the core's
16 kHz origin does not matter).

`instrument_evidence` returns `families`: all eight families
ranked by `score` in [0, 1], each with `evidence` strings
(OBSERVED measurements; the score itself is INFERRED), plus
`top_family` (null when the top score is under 0.2, e.g.
silence), `top_score`, `margin`, `pitch_hz`, `pitch_suspect`,
`blend_fingerprint`, `mixture_suspected`,
`mixture_blend_warning` (always present), `identity:
"UNKNOWN"`, `proof_state: "tuned-on-known"`, and the raw
`fingerprint` / `naming_features` it read.

`voice_presence` returns `presence_score` in [0, 1], `label`
(`present` ≥ 0.55, `absent` ≤ 0.35, `unknown` between —
thresholds stated in the result), `evidence`,
`contested_evidence` (what else explains the same evidence),
mixture warning, `identity: "UNKNOWN"`, `words: "UNKNOWN"`,
`proof_state: "tuned-on-known"`.

Scores are independent evidence strengths from transparent
templates, **not probabilities and not identity claims**; they
do not sum to 1. On a mixture the fingerprint is a blend, so
scores describe the blend, not a separated source — the
warning says so every time, and strengthens when blend,
contested melody, low margin, pitch disagreement, or
tonal-but-untracked pitch is actually measured.

## Family templates (what each score reads)

| family | evidence template |
|---|---|
| pure-tone/flute-like | pitched gate × (harmonic energy beyond H1 near zero + partials carry the power) |
| reed-like odd-harmonic | odd harmonics dominate H2–H10 energy, H3 present, H2 weak |
| brass-like bright harmonic | brightness (H5+ power) high, H2 strong, H4–H8 stay high, decay monotonic |
| string-like saw harmonic | 1/k profile fit, H2 ≈ 0.5, moderate brightness (too bright/strong-H2 discounts: that is brass) |
| percussive | onset rate + envelope variation + crest (onset alone discounted: chord beating and pink noise fake it; sustained sound discounted further) |
| noise | flatness + residual share + no pitch, discounted by envelope variation (burst noise is percussive evidence; this family is a sustained bed) |
| pad/bed | partials carry power × (blend fingerprint / no confident single pitch / contested melody) + sustained + mid-band |
| bass-heavy | low centroid + bass-band share × tonal partials (a 220 Hz sine is pure-tone, not bass; brown-ish noise is not tonal) |

Gates before templates: silence / DC / too-short zero
everything; ultrasonic content zeroes pitch/harmonic/voice
evidence (alias pitch is not a voice); majority power above
the 8 kHz core Nyquist scales pitch/harmonic/voice scores to
0.3. Texture families (noise/percussive/pad/bass) are not
scaled by the core bound — white noise is mostly above 8 kHz
and is still noise. A tracked pitch far above the power
centroid is flagged `pitch_suspect` (a 55 Hz sine's tracker
alias at ~800 Hz) and its harmonic profile discounted. A
harmonic above 10× H1 is a blend fingerprint (chord GCD);
measured chord blends read 30×–100000× while a voice's
formant harmonics legitimately reach ~6× H1, which is where
the 10× line comes from.

## Voice template

Weighted sum, weights stated in the result's `method`:
voice-range pitch confidence 0.15, formant evidence 0.25
(harmonic peak above neighbours in 300–3500 Hz, or the
harmonic envelope rising well above H1/H2 into the formant
region — a vowel formant is a broad bump; brass/string/reed
envelopes never exceed H1), pitch movement (vibrato/phrase,
frozen pitch scores ~0) 0.20, syllabic envelope modulation
(envelope variation **with** syllable onsets; a smooth swell
does not count) 0.15, breath-band residual 0.15, harmonic
richness 0.10. No voice-range pitch evidence caps the score
at 0.2 (absent) — except a tonal mixture with breath-band
residual and syllable-rate envelope whose pitch does not
track, which floors at 0.4 (`unknown`): that is exactly where
a buried voice hides, and "absent" would overclaim.

## Bars (fixed before running)

- Solo instrument-family top-1 **≥ 80%** (audit A1 aims at
  90% solo separation; report against both).
- Voice presence **≥ 85%** on decisive fixtures (expected
  present/absent; `unknown` there counts wrong).
- Silence and noise read voice `absent`.

Contested fixtures (steady vowel, vibrato flute, voice+pad
mixture) are reported separately, outside both denominators:
there the honest answer is `unknown` or a mixture warning,
and counting them as decisive would punish the honesty the
channels exist for. Stated here before results, in the
calibration script header too.

## Fixtures

`research/tools/evidence_calibration.py`, deterministic
syntheses, 1.5 s each, truth by construction: 24 solo family
fixtures (3 per family: sines/flutes, clarinets/square,
brasses incl. swell, saws incl. lowpass/bright, clicks/kick/
woodblock, white/pink-ish/hiss noise, chord/detuned-saw/
swell pads, 55/65/82 Hz basses), 6 voice-like positives
(f0 100–300 Hz, two-formant vowels, vibrato, syllabic
envelope, breath noise, one glide), silence, and the 3
contested fixtures. Voice fixtures are not family-scored
(voice is not a family); their family ranking is printed for
inspection.

## Measured results (final run, after the tuning log below)

| bar | measured | verdict |
|---|---|---|
| solo family top-1 | **24/24 = 100%** | pass (≥80%; also above the 90% A1 aim, on synth fixtures only) |
| voice presence, decisive | **27/31 = 87.1%** | pass (≥85%) |
| silence/noise voice absent | both `absent` (0.00 / 0.01) | pass |

Voice misses are all honest `unknown`, none confidently
wrong: clarinet220 (0.38), square174 (0.42), clarinet147
(0.43) — odd-harmonic formant-like peaks with frozen pitch,
which the contested evidence names as reed-explained — and
brass294-swell (0.39). All 6 voice positives read `present`
(0.68–0.86). Contested fixtures: steady vowel `unknown`
0.53 (just under present; no vibrato/envelope/breath to
separate it from a reed), flute-vibrato `absent` 0.23,
voice+pad mixture `unknown` 0.40 with `mixture_suspected`
true. Family margins are mostly wide (top 0.58–1.00);
narrowest are pad-swell 0.58 vs percussive 0.48 and
bass82-triangle 1.00 vs pure-tone 0.94 (a triangle bass *is*
pure-tone-like; the low-margin mixture warning fires there —
a warning, not a claim). Voice fixtures' family ranking is
mostly brass-like bright harmonic (0.65–0.86): the family
channel is not voice-aware, so read both channels together —
voice `present` beside brass-like evidence means "bright
harmonic body, voice evidence present", not "a brass
instrument". Calibration runtime ~50 s for 34 fixtures
(~1.4 s compute per 1.5 s fixture: one fingerprint + one
naming pass); `tests/test_evidence.py` runs 8 tests in
~12 s.

## Tuning log (transparent; templates only, fixtures unchanged)

1. First run: family 24/24, voice 22/31 = 71% — **fail**.
   Diagnosis: blend threshold 2× H1 classified every
   formant-dominant voice as a chord blend and zeroed its
   pitch/formant/movement terms; the core-bound gate also
   scaled white-noise/hiss family scores to 0.3, and any
   unpitched sound scored pad 0.4.
2. Blend line moved to the measured separation (10×; chords
   30×+, voices ≤ ~6×); formant evidence gained the
   envelope-rise term; texture families exempted from the
   core-bound scaling; pad requires tonal partials;
   percussive reweighted so onset artefacts alone cannot
   win; syllabic envelope requires onsets (smooth brass
   swell). Voice 27/31 = 87.1%.
3. Voice+pad mixture read voice `absent` 0.12 with no
   mixture warning — an overclaim. Added the buried-voice
   `unknown` floor and the tonal-but-untracked-pitch
   mixture reason (pad alone measures residual ≤ 0.013 and
   no syllabic onsets, so pads stay `absent`). Final run
   above; no fixture was changed or removed at any step.

## Bounds

- Synthetic fixtures only: proof_state `tuned-on-known`.
  Real instruments/voices, real mixtures, and the blind
  protocol are the owed test; 100% family top-1 here is a
  statement about these syntheses, not about recordings.
- One whole-file reading per call; no timeline. A song whose
  family/voice changes over time needs windowed calls (the
  naming timeline's 5 s windows are the obvious geometry).
- Octave/fifth chords whose GCD is a real note produce a
  plausible single-source fingerprint; blend detection
  cannot see them. The standing mixture warning covers this.
- Voice range used is 70–400 Hz (partial credit 50–600);
  child/falsetto/soprano fundamentals above that lose the
  pitch term and must win on formant/movement/envelope.
- Cost is pure-Python fingerprint + naming (~1 s per second
  of audio); long files should pass `max_seconds` or window.
