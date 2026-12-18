# Naming routing — scored route competition (2026-12-15)

Single-source description of how the naming ministry decides a
texture name. Code: `ministries/naming.py` (`route_scores`,
`_compete`, `name_from_features`) on shared measurement from
`ministries/measure.py`; Rust mirror in
`rust/tinytunes-core/src/step6.rs`. If this document and the code
disagree, the code is the measurement and this document is the bug.

## Why competition replaced the ordered gate chain

The corpus-blind seed-7 test (24 ESC-50 clips, predictions sealed
before truth) scored 5/24 strict at the v0.28.2.0 router, zero
identity claims. Diagnosis: the ordered texture chain
(sparse → noise → percussive → voice → pad → bass → layered →
mixed) made families steal territory by position. Percussive ran
before voice and both voice routes required low onset rate, so
repeated pitched calls were structurally unreachable as
voice-like; noise ran before percussive, so hit trains read as
beds; a steady motor hum satisfied the voice gates better than
real voices in 5 s clips. Widening one route inside an ordered
chain moves the theft to a neighbour. Competition removes
position from the decision: every texture route scores the same
measured features and the highest score wins, with the runner-up
and margin reported in the evidence string.

## Hard gates (unchanged, before competition)

Silence/below audibility, too-short, quiet-RMS, DC offset,
ultrasonic, antiphase stereo (whole-file), and the core-bound
gate keep their labels and base confidences. High-frequency
labels (`high-frequency tonal/noise-like sound above core
bound`) are emitted **only** by the core-bound hard gate; the
competition has no high-frequency route and the label vocabulary
is unchanged. One stated exception: isolated loud peaks in
silence (quiet fraction ≥0.9, active-span quiet ≥0.9, crest >15)
skip the core-bound gate and compete as sparse events, however
broadband each peak is — the core bound names sounding beds
above the bound, not duty-cycle-tiny impulses.

## Shared measurement (`ministries/measure.py`)

One measurement pass feeds naming and the evidence channels
(no circular import; evidence behaviour unchanged). Beyond the
pre-existing features (bands, centroid, flatness, partial/
residual fraction, envelope variation, quiet fraction, bed
level, onset rate, crest, median pitch + confidence, level/DC/
ultrasonic/core-bound shares), the competition consumes:

- `pitch_presence` — pitched 0.25 s frames / attempted frames
  (attempted = frame RMS ≥ −50 dBFS, the quiet threshold).
- `pitch_bin_share` — of 0.25 s bins containing an envelope
  onset, the share whose pitch frame tracked (confidence >0.3);
  with no onset bins it is the presence itself (vacuous case,
  stated). Coarse by construction; denser pitch tracking is a
  named bound, not implemented here.
- `pitch_movement_cents` — pitch spread around the median.
- `active_quiet_fraction` — quiet share inside the first-to-last
  loud envelope span, so clip padding alone cannot read sparse.
- `relative_quiet_fraction` — quiet share below
  max(−50 dBFS, peak envelope −40 dB).
- `onset_regularity` — 1 − CV of inter-onset intervals
  (0 with fewer than 3 onsets).
- `syllabic_share` — envelope-spectrum power 2–8 Hz over
  0.5–20 Hz (articulation vs steady beds).
- `hf_tonal_share` — power share 4–8 kHz. Feature only; it
  discounts hit evidence for chirp texture and never emits a
  high-frequency label.
- Voice terms `vt_pitch`, `vt_formant`, `vt_movement`,
  `vt_syllabic`, `vt_breath`, `vt_richness` — the Rust-parity
  subset (pitch, formant peakiness/envelope rise over harmonics
  H1–H10 of the accumulated naming spectrum, movement, syllabic
  envelope, breath residual, harmonic richness). Melody-input
  terms are excluded from naming in both languages; the evidence
  channel may keep them separately. Naming `vt_pitch` range is
  wider than the evidence channel's human 70–400 Hz (full
  70–650 Hz, half 50–70 / 650–800 Hz): the label is voice-like
  texture, not human identity, and animal calls track at
  400–700 Hz. Blend/alias-suspect pitch zeroes pitch, formant,
  and movement terms, as in the evidence channel.

## Route scoring (A5 parity spec)

Eight post-gate routes: sparse, noise, percussive, voice-like,
voice-like-range, pad, bass-heavy, tonal layered. Every route
score is `clamp01(Σ wᵢ·tᵢ)`, each term a normalized feature in
[0,1] with anchors stated in code; at most 6 terms per route,
weights multiples of 0.05 summing to ≤1.00 per route (46 terms
counting both voice routes). Composite terms (sparse quiet
evidence and event texture, percussive inverse evidence, voice
pitch-presence) are normalized averages stated in code. Gate
multipliers are part of a term's definition. Features are
rounded to 6 dp (round-half-even) before scoring, terms summed
in the order written in `route_scores`, scores rounded to 6 dp,
confidence to 2 dp round-half-even. Python and Rust implement
the same order and rounding; parity is exact label + confidence
including near-tie cases.

Winner is the highest rounded score; exact ties break by fixed
priority: voice-like, voice-like-range, percussive, sparse,
noise, bass-heavy, tonal layered, pad. If the top-2 margin is
<0.02 the call is contested: winner still by score/priority,
confidence capped at 0.60, evidence names both routes. If the
best score is <0.35 the label is generic
`mixed sound, texture only` at fixed confidence 0.50. The mixed
floor is a swept-on-fixtures constant, not per-clip adjusted.

Weights and the mechanism each serves (anchors in code):

| Route | Terms (weight → mechanism) |
|---|---|
| sparse | 0.50 quiet-evidence composite (quiet + relative quiet + active-span quiet) · event-texture side terms 0.15 low onset + 0.10 bursty envelope + 0.10 non-flat spectrum + 0.15 residual band-pass, gated by quiet evidence and, for broadband material, onset rate (a regular syllabic hit train is percussive, however quiet between hits; tonal sparse bursts keep side evidence; regularity+syllabic discount applied directly) |
| noise | 0.25 flat spectrum + 0.15 residual + 0.10 low pitch confidence + 0.15 sounding continuity + 0.10 steady envelope + 0.25 extreme residual, gated by spectral evidence (harmonic kinds must not accumulate noise from continuity alone), bed continuity, not bass-dominated, and discounted when a flat-spectrum bed bursts at hit rate (boom/crackle event texture, not a steady bed) |
| percussive | 0.20 onset rate (HF-discounted) + 0.15 envelope variation in the hit band (calls/sparse burst harder, beds steadier) + 0.15 inverse-evidence composite (low pitch presence, partials not near-pure, non-flat) + 0.15 syllabic articulation (HF- and envelope-gated) + 0.15 onset regularity + 0.20 hit composite = max(hit-train: onsets + quiet between hits + bursty envelope + low presence; fast-hit: onset 4–7/s + envelope 0.45–0.75, discounted when bass-dominated so snore/thunder bursts are not hits; rhythmic-bass: onset 2.5–4.5/s + envelope 0.45–0.65 + bass-dominated pulse train (pitched-decay drum)); FIX3 counter-terms −0.10 pitched harmonic body without bass, −0.05 core-band pitched train (centroid-gated) |
| voice-like / voice-like-range | 0.25 `vt_pitch` + common evidence 0.20 `vt_formant` + 0.15 pitch-presence composite (presence + pitch-bin share) + 0.30 partial×pitch-confidence conjunction + 0.05 `vt_movement` + 0.05 low treble share; common evidence gated by bass share (bass-dominated pitched decay is not voice texture; pure-tone exception stated in code). Both voice routes scale by a mixture factor: sung voice over a rhythmic mixture (onsets 0.8–2+/s, steady-ish envelope) is mixture texture, discounted up to 0.80, while bursty envelope (env >0.9, pitched calls) keeps full evidence; solo sustained voice (few onsets, not bass-dominated) is boosted 0.15 so a steady pitched source beats a nearby pad bed, and bass-dominated motor hum cannot take the boost. Voice-like additionally scales by a low-pitch factor (full ≤220 Hz, fading to 420 Hz) times pitch-confidence and near-pure-partial gates, so a high beep cannot tie the two labels and win on priority and the low label claims only confident low pitch. Harmonic richness is **not** a route term: on real audio it measured as alias artefact. |
| pad | 0.30 near-pure partials with few onsets and non-flat spectrum + side terms 0.20 no voice-range pitch + 0.15 low onset + 0.10 not bass-dominated + 0.15 non-flat + 0.10 HF share, gated by partial strength, bass+mid mixture with steady envelope (layered music is not a single bed), active-span quiet (sparse tonal events are sparse texture), and a pitched-source discount (confident pitch present through the window is voice texture, not a pad bed, unless the envelope bursts as in a horn or treble dominates as in chirps); FIX3 +0.10 sustained pitched train without bass |
| bass-heavy | 0.35 bass share with a sharp anchor at the layered/bass boundary (bass share 0.33–0.38) gated by partial strength (bass share without harmonic body — fan bed, chirp alias — is not bass-heavy tonal material), envelope steadiness, and an onset/envelope factor (solo voice over bass with few onsets is discounted; steady hum/rumble is not) + side terms 0.15 partial strength (onset gated) + 0.20 low centroid + 0.15 steady envelope + 0.10 sounding continuity + 0.05 low onset, gated by bass share, flatness (a flat fan bed with bass share is noise), and a narrow pure-tone pitch factor around 220 Hz only (music pitch at 280–350 Hz over bass material and ceiling-alias pitches do not fade bass evidence) |
| tonal layered | 0.35 partial strength (anchor 0.85–0.95: layered music partials sit there, not only near-pure) + 0.15 bass-and-mid mixture + side terms 0.10 rhythmic layer (envelope-gated: burst onsets with huge envelope swing are events, not a rhythmic layer) + 0.20 non-flat spectrum + 0.20 no single-voice evidence, side terms gated by mixture and partial strength (a single mid tone, alarm beep, or chirp is not layered), whole route fading as bass share passes the layered/bass boundary (0.32–0.45: bass-dominated material is bass texture) |

## Confidence

Texture-route confidence is margin + counter-evidence cap
strength (FIX2): `0.50 + 0.43·ramp(margin, 0, 0.20)`, floored
at 0.60, capped at 0.95, capped at 0.60 on near-ties
(margin <0.02), mixed fixed at 0.50. Hard-gate confidence is evidence-scaled
(FIX3): core-bound labels `0.60 + 0.14·gate_margin` capped
≤0.74 (gate margin = max of above-core-share and centroid
ramps, sparse-duty proximity cap ≤0.65), ultrasonic the same
form on ultrasonic share; silence/DC/too-short/antiphase keep
0.95. Basis names gate margin and path. Separation saturates at margin 0.20 so strong fixture
wins do not pile at the 0.95 clamp while real-audio margins
earn full separation evidence. Eight counter-evidence caps
name contradictions the margin cannot see, and fired caps are
named in the evidence string: percussive with formant +
syllabic + presence call evidence ≤0.62; percussive on a
bass-dominated low-centroid bed ≤0.60; percussive on a
continuous steady bed ≤0.60; percussive with a pitched
harmonic body and no bass body (chirp texture) ≤0.62; pad with
onset rate >2/s ≤0.60; voice routes at burst onset rate >8/s
≤0.60; layered with bursty pitched-call texture (envelope
bursts + quiet between calls + pitch present, FIX3 L1
replacing the sample-unreachable bass cap) ≤0.70; sparse with regular syllabic hit-train evidence ≤0.62.
Confidence proof_state stays `calibrated-on-fixtures`; it is
evidence strength, not a blind-tested probability.

## Fixture protocol and proof bound

Weights were swept on synthetic fixture families
(`research/tools/naming_route_fixtures.py`, 12 families × 8
variants, sweep variants 0–3; holdout variants 4–7 scored only
at final scoring; manifest ranges hashed before sweep,
`research/tools/naming_route_sweep.py`). The FIX2 clap/confidence
repair was swept on a fresh 12×8 suite (owner-visible ranges,
owner seed, sweep half only; holdout generated and scored once
at the end, including slow regular clap trains at onset
1.4–1.8/s and boom/crackle at envelope variation ≥1.5). Counterexample shapes
sit at equal weight inside families: short bark/caw and
frog-like croak calls, pitched-decay drum, motor hum vs
sustained voice, low-partial rhythmic residue, tonal
alarm/bell/horn, padded noise bed, quiet eventful noise, true
mixed. Burned corpus clips and pilot clips are known regression
only, never sole tuning evidence and never blind proof.

Proof honesty is unchanged: naming proof_state stays
`tuned-on-known`, confidence `calibrated-on-fixtures`. No
`corpus-blind` or `blind-tested` claim is earned by this fix; a
fresh blind test under its own owner ruling is still owed, and
CORA learning still waits for answers reality confirms. Known
bounds that remain: texture only (identity/instrument/words
UNKNOWN), pitch-bin share coarse at 0.25 s, absolute −50 dBFS
quiet floor inside the duty-cycle features, whole-file median
features can still describe two kinds alike — competition
decides between routes, it does not create information the
measurement discarded.
