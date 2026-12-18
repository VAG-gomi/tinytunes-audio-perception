# Fix task card — adversarial stress test (2026-12-15)

Card under test: `FIX-TASK-CARD.md` sha256
`b608e41d4cc8baf187375739951a1e9aed9efe2d920b6deb306038de98450507`
(verified unchanged). Repo `fdf622f`, tree clean. No code changed,
card not edited. Method: try to refute every claim; PASS only where
refutation failed. Labels OBSERVED / INFERRED / UNKNOWN throughout.

## Scores

| Category | Score | One-line justification |
|---|---:|---|
| Diagnosis | 7/10 | Gate order and voice caps code-exact; "harmonic-rich mixed" overgeneralizes (helicopter partials 0.264, crickets 0.479) |
| Scope | 5/10 | Competition addresses order-theft but renames tuning into route weights; evidence-consumption architecture unspecified and circular as written |
| Acceptance bars | 4/10 | Fixture arithmetic internally inconsistent; stratum floors sum to exactly the bar and demand identity-like crow/dog-vs-voice discrimination; confidence bar gameable by fixture dilution |
| Anti-overfit | 5/10 | Burned-24 discipline stated, but features, fixture families, and an 18/24 regression bar all derive from the burned set; weight degrees of freedom unbounded |
| Feasibility / parity | 5/10 | Rust evidence exists but without melody input; pitch sampling too coarse for pitched-onset share as specified; float-tie parity unspecified |
| Stop conditions | 5/10 | Right instincts, no numeric separability threshold; effort estimate optimistic for the parity + timeline surface |
| **Total** | **31/60** | **CONFIRM WITH AMENDMENTS** (must-change list at end) |

## 1. Diagnosis correctness

**Gate order — OBSERVED, refutation failed.** Card's order matches
`ministries/naming.py:308-391` exactly: sparse (quiet_fraction ≥0.5,
onset ≤3.0, env_cv ≥1.0) → core-bound (above_core ≥0.5 or centroid
≥8000) → noise (partials <0.82 & pitch_conf <0.5, or flatness ≥0.30 &
pitch_conf ≤0.75) → percussive (onset ≥2.5 & env_cv >0.8, or onset
≥4.0 & env_cv ≥0.62) → voice-like (pitch_conf ≥0.8, pitch ≤200,
partials >0.9, onset <2.0) → pad → voice-like-range (onset <1.0) →
bass (partials >0.88, bass >0.35) → layered (partials >0.88) → mixed.

**Structural unreachability — OBSERVED with a narrowing.** Any clip
with onset ≥2.0/s cannot reach either voice label, whatever its
pitch; the six percussive-called animal/voice clips measured onset
3.0–19.8/s (SCORE.md, PREDICTIONS.json evidence). Refutation
attempt: unreachability is not only the onset cap — voice also
requires partials >0.9 and pitch_conf ≥0.8/0.6 and pitch ≤200/500 Hz,
so removing the onset cap alone would not make rooster/sheep/baby
voice-like unless their partials/pitch_conf already qualify
(UNKNOWN from sealed evidence; whole-file features per clip were not
in PREDICTIONS.json beyond the evidence string). Card's phrasing
"however strong its pitch" is correct; any implication that onset is
the *only* barrier is not established. Must-change amendment A8
(feature audit table for the 24 before scope lock) closes this.

**Confidence clustering — OBSERVED, cause confirmed mechanically.**
Percussive confidence `0.68+0.17·min(1,(env_cv−0.62)/0.38)` saturates
at 0.85 for env_cv ≥1.0 (naming.py:429-432); all six animal-call
misses had env_cv 1.1–1.8, hence identical 0.85. Noise confidence
floors at 0.72 when flatness ≤0.30 (naming.py:424-428); five of six
noise calls sat at the floor. Card's "one feature of the winning
route" is exact. Refutation attempt: sparse/bass margins do vary
(0.74–0.93 observed), so "per-label constant" is true for the two
overfiring routes, not universally — card says "cluster," which
survives.

**Mechanism 3 overgeneralized — REFUTED in part.** Card: "mixed
bucket swallows harmonic-rich kinds (train, helicopter, crickets,
insects)." Sealed evidence: train partials 0.88, insects 0.851, but
**crickets 0.479 and helicopter 0.264** — the opposite of
harmonic-rich by the tool's own partial fraction. Their mixed cause
is different: noise gate blocked by pitch_conf ≥0.5 (INFERRED, since
flatness 0.103/0.114 <0.30 and partials <0.82, the first noise leg
must have failed on pitch_conf), and no other route wants low-partial
rhythmic/tonal material. A bass-rhythmic scored route keyed on
partials+bass share will not rescue helicopter (partials 0.264)
unless bass share/onset regularity carry it — card does not show
helicopter's bass share. Diagnosis must split mechanism 3 into
3a (boundary harmonic-rich: train/insects) and 3b (low-partial
rhythmic/tonal residue: helicopter/crickets), or scope B will be
designed for the wrong half. This also weakens the bass floor
attainability (below).

**Mechanism 5 sparse padding — INFERRED, alternative not excluded.**
Pouring_water quiet_fraction 0.766, car_horn 0.654, bed −140 dBFS.
Card reads this as padding. Alternative: the sound event genuinely
occupies a minority of the 5 s clip (a horn blast in silence *is*
sparse texture; rubric flagged it borderline for exactly this).
Active-span quiet fraction would fix pouring_water only if the pour
is continuous inside its span — UNKNOWN without the envelope. The
fix direction is plausible; the diagnosis is not proven, and the
card's refutation fixtures (true sparse with leading silence) do not
test the car_horn shape (single sustained tonal event + silence),
which active-span logic would call tonal/pad — matching rubric
(car_horn accepts voice-range/pad) but by redefining sparseness
around one event. Add that fixture shape explicitly.

**Mechanism 4 mirror claim — OBSERVED pattern, INFERRED symmetry.**
Noise-before-percussive order is code fact; that competition fixes
both directions is the scope hypothesis, not diagnosis. Pig→noise
(partials 0.794 implied by residual 0.206, pitch_conf 0.417) is a
voice-stratum clip failing through the *first* noise leg, which
competition must also outscore with voice evidence — card lumps pig
under noise preemption without noting it is also mechanism 2.

**Three-ways check — mostly concrete, one recitation risk.**
Meta-cognition produces a real refutation gate (discriminator probe
before routing). Paradox produces confusion-matrix + stratum floors.
Asymmetry produces top-2/margin output + separation bar. Refutation:
the asymmetry check assumes margin *can* separate right from wrong;
if both top routes are wrong-family (helicopter: mixed vs noise),
margin is confident nonsense — the check needs a stated failure
reading, which mechanism 6's refutation attempt partly supplies.

## 2. Scope correctness

**Does competition address the mechanisms, or rename them?**
Partially renames. An ordered gate chain has ~15 thresholds; nine
route score functions over ~10 features have far more free weights.
"Transparent" survives only if weights are few, named, and swept
under a stated protocol; the card bounds none of: number of weights,
score normalization (routes must be commensurable — a sparse score
and a voice score in what units?), tie-breaking, or score rounding
for parity. Without those, scope B is a hand-weighted classifier
whose tuning surface is larger than the gate chain it replaces, and
"least-invasive form" is asserted, not shown. Option A rejection is
also overstated: moving voice competition *only* against percussive
(a two-route contest, rest ordered) is a narrower variant the card
never considers; "reordering moves the theft" refutes pure reorder,
not targeted contests.

**Evidence-channel consumption is circular as written — OBSERVED.**
`ministries/evidence.py:48` imports `naming_features` from
`ministries.naming`. Naming consuming evidence measurements therefore
requires refactoring shared measurement out of both, or recomputing
fingerprint+features inside naming (performance: naming already
~0.35 s/s Python whole-file plus timeline repeat, step6.rs:620;
evidence `_measure` adds fingerprint FFTs per call, and naming
timeline calls naming per 5 s segment — evidence-per-segment cost is
unbudgeted). Card lists evidence.py as "only if a voice measurement
must be shared" — it must, by construction. Files-touched and effort
are understated.

**Rust parity feasibility — mixed.** Rust `ev_voice` exists
(step6.rs:1362) with formant/movement/syllabic/breath terms, so
voice features are not Python-only. But Rust evidence is explicitly
"no melody input" (step6.rs:1128): Python voice score can consume
melody voiced_fraction/movement (evidence.py:468-529), Rust cannot.
Card's guard ("if a voice feature cannot reach Rust parity, it does
not enter") is correct but means the Python design must be
constrained to the Rust subset from the start — the card should name
that subset, or implementation will design on melody features and
discover the bound late. Float parity: current exact parity rests on
thresholds over rounded features; competition adds sums of weighted
terms where Python/Rust float order and near-tie margins can flip
labels. No rounding/tie spec = parity bar at risk by construction.

**Label-semantics break hidden in scope — OBSERVED.** Scope route
list includes "high-frequency tonal/noise" inside post-hard-gate
competition, while must-remain-unchanged keeps core-bound gates.
The labels are "high-frequency tonal/noise-like sound **above core
bound**," currently emitted only when above_core_share ≥0.5 or
centroid ≥8000 (naming.py:323-336), with a `core_bound` field
attached. If competition emits that label for crickets/insects that
did *not* trigger the core gate (they reached mixed, so they did
not), the label asserts a bound condition that is false, and
`core_bound` surfacing logic (`name.endswith("above core bound")`)
would attach a false bound note. Either the route stays hard-gated
(then crickets/insects need pad/noise to win, and card mechanism 3
fix text is wrong) or a new label is needed (vocabulary break the
card claims to avoid; `.ttml` vocab is dynamic from window names,
ml_export.py:179, so a new label is survivable but must be named as
a break with owner ruling per card's own out-of-scope).

**Schema breaks — mostly survivable, unspecified.** Adding top-2/
margin to the evidence *string* is safe; adding structured fields
touches Rust `name_from_features` JSON, app naming stage
(app/src/server.ts:94 passes JSON through), structure naming_story
(segments carry name only), eye confidence rendering. Card does not
say string vs structured. New feature keys in `features` dict flow
into evidence `naming_features` echo and Rust features_json — parity
surface grows; tests asserting feature presence exist
(test_naming_fixtures.py) but no exact-schema test was found
(UNKNOWN for API tests). Determinism: score competition is
deterministic given identical floats; the risk is cross-language
float divergence, above.

**Pitched-onset share vs pitch sampling — OBSERVED infeasibility as
specified.** Naming pitch is autocorrelation on 0.1 s frames every
0.25 s (naming.py:215-232, pf=4410, ph=11025), frames with
seg_rms <1e-4 skipped, only conf >0.3 kept. Onsets are 10 ms
envelope jumps. "Pitch confidence in onset windows" cannot be
measured at onset resolution from 4 pitch samples/sec; it needs
denser pitch tracking (performance + Rust port + new parity surface)
or a coarser definition (pitch presence in 0.25 s bins containing
onsets) whose discriminating power for snoring (19.8 onsets/s) vs
drum is UNKNOWN. Card budgets this as a feature addition; it is a
measurement redesign. Pitch-presence fraction and movement are
feasible from existing frames (pitches/confs lists currently reduced
to medians; denominator of attempted frames must be retained).

## 3. Acceptance-bar arithmetic and gaming

**Stratum floors sum to exactly the bar — OBSERVED arithmetic.**
4+2+3+3+3+3 = 18 = the 18/24 bar, zero slack: every stratum must
hit its floor *and* the total is then exactly met; exceeding one
floor does not compensate another below floor. That is a defensible
design, but the card presents 18/24 and floors as two bars when they
are one conjunctive bar with no slack — attainability must be judged
per stratum, and the hardest are:

- **Sparse ≥3/4 + voice ≥4/5 jointly demand identity-like
  discrimination.** Sparse stratum: sneezing (match held), crow,
  dog, clock_tick. Crow and dog accept **only** "sparse events in
  silence" (RUBRIC.md); rooster/sheep/crying_baby accept only voice
  labels; snoring accepts voice/noise; pig voice/sparse. So the
  router must call crow caws and dog barks sparse while calling
  rooster/sheep/baby repeated pitched calls voice-like. Texture-wise
  these are the same family (repeated pitched calls in quiet); the
  distinction the rubric encodes is source identity / call duration
  semantics, not texture. A texture router that honestly calls all
  of them voice-like scores sparse 2/4 (sneezing+clock_tick) and
  fails; one that calls all sparse fails voice. Passing both floors
  requires features that separate dog/crow from rooster/sheep —
  i.e. fitting the burned clips' identities through feature choice.
  This is the card's largest correctness defect: the bar, as
  conjunctively specified, may be attainable *only* by overfitting,
  which the card elsewhere forbids. Either floors must drop (sparse
  ≥2/4, total bar re-derived) or the card must state plainly that
  crow/dog-vs-voice separation is a named discriminator requirement
  with fixture families for short bark/caw vs sustained call — and
  accept that this is identity-adjacent.
- **Bass ≥2/3:** train (partials 0.88), helicopter (0.264),
  thunderstorm (percussive-called, accepts bass/noise). Needs two of
  three; helicopter rescue is the mechanism-3b problem above.
- **Voice ≥4/5:** four of rooster/baby/sheep/snoring/pig must land
  voice (pig may land sparse, snoring noise). Plausible only if
  voice route genuinely works on 5 s animal/human calls — the exact
  unproven capability.

18/24 is therefore not shown attainable without fitting; it is an
aspiration with zero slack. Pilot 6/6 + Kun/Weight simultaneously:
plausible in principle (different durations/kinds), but Kun onset
2.26/s sits near percussive/voice boundaries and whole-file Kun
label is bass — competition must keep bass winning over layered/
voice on a 470 s mixture while voice wins on 5 s calls; card guards
whole-file label only, not Kun timeline segments, which is where a
voice-route widening would show first. UNKNOWN until probed.

**Fixture bar arithmetic is internally inconsistent — OBSERVED.**
Scope lists 12 fixture families; "≥8 per family" ⇒ ≥96 fixtures.
Bar says "at least 80 fixtures… at least 72/80… at least
8/10-equivalent per family (no family below 80%)." 72/80 = 90%;
72/96 = 75%, below the per-family floor's implied total. Per-family
80% of 8 = 6.4 ⇒ 7/8 = 87.5% effective. The three numbers cannot
all be the bar. Must-change: fix N (96), total bar (e.g. ≥86/96),
per-family bar (≥7/8) as integers.

**Confidence bar is gameable — OBSERVED by construction.**
Bar is on combined burned+pilot+fixtures (110–126 items, fixtures
dominant), per-set only "reported." Worked example: fixtures 87
match @0.85 / 9 miss @0.50, pilot 6 match @0.80, burned 18 match
@0.80 / 6 miss @0.85 ⇒ combined gap 0.199 (pass) while burned-only
gap is −0.05 (worse than today). High-confidence-miss ≤10% of misses
is dilutable by adding low-confidence fixture misses; zero misses
≥0.90 is trivially met by capping all confidence <0.90; mixed-bucket
retreat (misses at 0.50) *improves* both confidence metrics while
worsening naming — label bars counteract retreat globally, but the
confidence bar itself rewards it. Must-change: separation and
high-confidence-miss bars per set, with burned-24 as a named
required set, and a confidence floor for specific-label calls so
retreat/capping cannot manufacture separation.

## 4. Anti-overfit leakage

The line is asserted, not operationalized. Features (pitched-onset
share, active-span quiet, high-tonal share), fixture families
(motor hum, clap trains, padded bed), and stratum floors are all
derived from the burned 24's failures — legitimate as *hypothesis
generation*, but the card's only guard is "swept on fixtures, checked
on burned." Synthetic fixtures for rooster/baby/train are designed by
the same author who knows the burned answers; a "pitched repeated
call" fixture with sustained harmonic calls vs "drum" fixture with
decaying hits encodes the discriminator into the fixture, then the
sweep "discovers" it. No holdout variant protocol (fixture parameter
ranges fixed before sweep, unseen variants for scoring), no limit on
weight count, no requirement that fixture families include the
counterexample shapes at equal weight (frog/laughing accept
percussive; pitched drum; adhan vs hum). With ~9 routes × weights
swept against 96 author-designed fixtures and checked against an
18/24 zero-slack burned bar, the effective tuning target is the
burned set through two intermediaries. Fresh-pool claim verified:
remaining eligible = noise-bed 3 (airplane, toilet_flush, wind),
bass 0, percussive 2, sparse 4, voice 5, tonal-high 3 = **17/41,
bass exhausted — OBSERVED correct** against RUBRIC.md mapping minus
truth classes. Note the remaining voice pool (cat, cow, frog, hen,
laughing) contains both percussive-accepting classes (frog,
laughing) — a future draw could pass voice stratum via percussive,
which the fresh rubric must handle honestly.

## 5. Counterexamples the card missed

- **Crow/dog vs rooster/sheep** (above): breaks bars, not scope.
- **Snoring 19.8 onsets/s:** breath-noise onsets; pitched-onset share
  may read low while voice evidence (formant) is absent — snoring
  may honestly be noise/percussive texture; rubric accepts
  voice/noise, so noise route winning is a match the card's voice
  framing obscures.
- **Clock_alarm match at percussive 0.84** and church_bells-type
  tonal percussive: voice/tonal competition must not steal tonal
  alarms/bells into voice-range; no fixture family named for it.
- **Mixtures beyond Kun whole-file:** voice+pad fixture named, but
  naming timeline segments on Kun/Weight and naming_story joins are
  unguarded; segment-level voice overfire would not fail any bar.
- **Long clips:** all burned evidence is 5 s; owner clips are
  15–30 s+, pilot up to 220 s. Active-span/relative-floor sparse and
  pitch-presence fractions behave differently at 220 s (rickshaw);
  no duration-stratified fixture requirement.
- **Stereo/antiphase, ultrasonic, DC:** hard gates preserved —
  refutation failed, provided competition truly runs after gates
  (high-tonal route ambiguity above is the exception).
- **Quiet eventful noise:** named; relative floor could reintroduce
  sparse overfire at low gain — fixture required, present. PASS.
- **Frog/laughing:** named in refutation; but they are also in the
  remaining fresh pool — fixture design must not train them to voice
  only.

## 6. Stop conditions and effort

Stop conditions are directionally right, none decidable as written:
"cannot be separated by any candidate discriminator" — separated to
what numeric standard, on how many fixture variants, decided when?
"Reachable only by weights that fail fixtures" — the fixture bar
itself is arithmetically undefined (above). "Kun/Weight move without
a mechanism the owner accepts" — subjective, no segment guard.
Effort 3.5–4.5 sessions understates: evidence refactor (circular
import), denser pitch measurement or redefinition, Rust port of
features+scoring+evidence subset, parity tie handling, 96-fixture
authoring with counterexamples, timeline segment regression. A
realistic card would budget the discriminator probe as a genuine
go/no-go with a numeric bar (e.g. pitched-call vs drum fixture
separation ≥7/8 per family on holdout variants) before committing
to full competition.

## 7. Verdict

**CONFIRM WITH AMENDMENTS.** Diagnosis core (ordered gates, voice
onset caps, confidence saturation) is code-true and scope B aims at
the common cause; rejecting scope would discard a correct root-cause
finding. But the card as written can be "passed" by fixture dilution
and burned-set fitting through fixture design, and its conjunctive
bars may be unattainable honestly. Amend before implementation:

**Must-change**
- A1. Fix fixture arithmetic: 12 families × 8 = 96; state total and
  per-family bars as consistent integers.
- A2. Confidence bars per set (burned-24 required separately), plus
  a specific-label confidence floor or equivalent anti-retreat rule;
  combined-only bar deleted.
- A3. Resolve sparse/voice floor conflict: either lower sparse floor
  (re-derive total) or name short-call (bark/caw) vs sustained-call
  discrimination as an explicit requirement with its own fixture
  families and an honesty bound if it proves identity-adjacent.
- A4. Split mechanism 3 into 3a/3b with helicopter/crickets feature
  evidence; state how bass route rescues partials-0.264 material or
  lower bass floor.
- A5. Specify score normalization, weight-count bound, tie-breaking,
  and rounding for Python↔Rust parity; name the Rust-parity voice
  feature subset (no melody) as the design constraint.
- A6. Resolve high-frequency label semantics: hard-gated route only,
  or new label as a named vocabulary break needing owner ruling.
- A7. Architecture for evidence consumption: shared-measurement
  refactor, no circular import, per-segment timeline cost budgeted;
  pitched-onset share redefined to pitch-sampling reality or denser
  pitch tracking scoped with performance bar.
- A8. Pre-implementation feature audit table for burned 24 + pilot 6
  (all route-relevant features per clip) so attainability claims are
  evidence-based; numeric separability stop bar for the
  discriminator probe; Kun/Weight timeline-segment guard added.

**Should-change**
- S1. Consider targeted two-route contests (voice↔percussive,
  noise↔percussive) as a narrower option B′ before full competition.
- S2. Fixture holdout protocol: parameter ranges fixed before sweep,
  unseen variants scored; counterexample shapes at equal weight.
- S3. Duration-stratified fixtures (5 s / 30 s / long) and tonal-alarm
  family; snoring-as-noise acceptable path stated.
- S4. Effort re-estimate including refactor + parity + fixture
  authoring; stage gates with owner report points.

Every PASS above (gate order, unreachability narrowing, confidence
saturation, pool arithmetic, hard-gate preservation) survived a
stated refutation attempt; every failure is tied to code lines,
sealed evidence, or arithmetic shown in-line.
