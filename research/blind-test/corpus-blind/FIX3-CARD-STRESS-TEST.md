# TinyTunes FIX3 card — adversarial stress test

Date: 2026-12-15. Owner-ordered. No card/code edits; uncommitted
implementation preserved. Card SHA-256 verified before and after:
`372a705753570f4c4c3caa20330e6b5c2327e1cd59f150704d6a57bb3a92fac2`.
Repo HEAD `fdf622f`, 6 modified +1285/−447, 5 untracked,
`git diff` SHA-256 `c3793154…` unchanged. Evidence: FIX3 card,
`fix2/FIX2-REPORT.md` (`a09e6595…`), FIX2 card amended v2,
FIX2 stress test, `ministries/naming.py` + `measure.py` read
directly. Every claim labelled OBSERVED / INFERRED / UNKNOWN.

## Verdict: CONFIRM WITH AMENDMENTS — 30/60

| Dimension | Score | One-line reason |
|---|---:|---|
| Diagnosis | 7/10 | Code-true in the main; frog/motor undiagnosed, two mechanism wordings loose |
| Scope | 5/10 | Delta bounds smuggleable via anchors/factors/new terms; cap ceiling 0.75 defeats its own bar |
| Bars | 5/10 | Arithmetic consistent; stratum difficulty silently easier, bar 7 allows trades |
| Anti-overfit / holdout | 4/10 | Interpolation half is tuned-region regression; failure coverage is intersect-only retreat |
| Feasibility / parity | 5/10 | Bark label flip attainability UNKNOWN; holdout-parity mechanism unspecified |
| Stop conditions | 4/10 | Identity line has no operational test; stage-1 gate weaker than FIX2's sweep result |

The card's honesty machinery (owner-visible ranges, owner seed
after manifest hash, holdout once, denominators fixed, confusion
matrices, no bar value lowered on paper) survives refutation.
What does not survive is the claim that unchanged bar *values*
mean unchanged bar *difficulty*, and several bound definitions
that can be walked around without breaking any written rule.

## What survived refutation (OBSERVED)

- **No layered/noise cap exists.** Caps in `naming.py` cover
  percussive (4 branches), pad, voice/voice_range, bass, sparse
  = 8 branches. Bark→layered at 0.93 is genuinely uncapped.
- **Layered structure as described:** 0.35·partial-ramp +
  0.15·mixture + side terms gated by mixture·partial-ramp, faded
  by bass share. The 0.20 side term is absence-of-voice pricing
  (`inv_ramp(max(formant, movement), 0.20, 0.60)`), so strong
  voice evidence can remove at most 0.20·mixture·ramp ≤ 0.20 —
  "too weak to veto" is code-true, direction of pricing aside.
- **voice_factor** discounts both voice routes by up to 0.80
  when onset 0.8–2.0/s and env_cv steady — D1/D2 mechanism real.
- **Mixture term** is `min(ramp(mid,0.30,0.65),
  ramp(bass,0.03,0.09))` — D2's weakening as pad energy leaves
  the bass band is code-true.
- **Tonal:** percussive onset/syllabic terms carry
  `inv_ramp(hf_share, 0.15, 0.50)`; pad carries the
  0.65·pitch-conf·presence discount. D3 code-true.
- **Hard gates:** HF noise 0.80 / HF tonal 0.85 / ultrasonic
  0.90 / silence/DC/too-short/antiphase 0.95 fixed bases;
  core-bound gate is `above_core_share ≥ 0.5 OR centroid ≥
  8 kHz` with sparse-duty exception. D4 code-true, including
  ultrasonic path.
- **C5 sample-unreachable** is INFERRED, not proven: bass
  winners on regression sets measure partial ≥0.79 and a
  synthetic search failed to produce partial <0.55 bass winner;
  feature-level unit tests exist in both languages. Replacement
  candidate is reasonable; "unreachable" must stay labelled
  INFERRED (the card mostly does).
- **Bar arithmetic** integers consistent: 22+21=43, floors sum
  17≤18, per-family floors dominated by totals as stated.
  Kun ≥85/94, Weight ≥33/36, suites ≥158/33, runtime vs
  original 42.50 s baseline all carried without weakening.
- **Author-blinding** (ranges owner-visible, seed after manifest
  hash, drawn values sealed, holdout once) carried intact.

## Refutations

### R1. Interpolation stratum is tuned-region regression; 22/24 is below expected (OBSERVED arithmetic)

Interpolation slots draw seed values inside the union of v2 and
FIX2 *sweep* ranges — regions tuning has already fitted, with
identical generator shapes and non-mechanism parameter ranges.
Expected interp score from observed tuned-region rates: old96
95/96 ⇒ 23.75/24; FIX2 sweep 46/48 ⇒ 23.0/24. The bar 22/24
allows two misses in the region where the namer is strongest.
Consequence: holdout 43/48 with half interpolation is
**materially easier evidence** than FIX2's 43/48 all-disjoint,
while the card claims "bars unchanged, difficulty labelled".
Labelling is honest; equivalence is not. The extrapolation
stratum (21/24 = 87.5%, neighbouring shift ≤1 width) carries
the entire generalization claim, against FIX2's observed
39/48 = 81.25% at shifts up to ~2 widths. Whether 87.5% at
half shift is harder or easier than 81.25% at full shift is
UNKNOWN — the card must not imply the pass means the same.

### R2. Failure-neighbourhood coverage is intersect-only = retreat path (OBSERVED arithmetic)

"Must intersect the failure zone" is satisfied by a sliver.
Tonal: union lower edge 1400 Hz, sweep width 400, centre shift
≤400 ⇒ band centre ≥1000; a 50 Hz band at 975–1025 intersects
the 700–1050 failure zone covering 75/350 Hz of it and retreats
from 700–950 where chirps actually failed. Pitched: max
coverage of the 1.05–1.35 zone under the shift bound is
0.20/0.30 even with a full-width band. Also "centre shift ≤1.0×
sweep width beyond the union edge" is ambiguous (from edge or
from union centre?) and the union is often two disjoint
intervals (pitched v2 0.2–0.7 ∪ sweep 0.75–0.95), so "the union
edge" needs definition per family/direction. Sweep extrapolation
band must additionally sit between union and holdout band,
disjoint with ≥10% gap — for pitched that squeezes sweep extrap
into roughly 0.95–1.03 s, i.e. sweep "extrapolation" barely
extrapolates and stage-2 tuning signal on the failure mechanism
is thin. Feasibility of all constraints simultaneously per
family is asserted, not demonstrated; stage 0 could discover
infeasibility after confirmation.

### R3. Family×stratum cells n=2 cannot decide the families that matter (OBSERVED)

Per-family holdout ≥3/4 with 2 interp + 2 extrap allows each
failing family (pitched, mixed, tonal) to miss 1 of 2 extrap
slots — 50% extrapolation failure in exactly the repaired
families — and still pass family, stratum (3 extrap misses =
21/24 exactly), and total bars if everything else is perfect.
The card's anti-averaging claim fails at the cell level where
the repair claim lives.

### R4. Stage-1 probe gate is weaker than FIX2's already-achieved sweep (OBSERVED)

FIX2 sweep (all disjoint from v2) scored 46/48. FIX3 stage-1
gate is sweep ≥44/48 where 24 slots are interpolation
(expected ~24/24), so extrapolation sweep need only reach
20/24, and pitched/mixed/tonal ≥3/4 can pass as 2 interp + 1
extrap. A probe weaker than the previous round's tuning-set
result cannot gate a wider unfreeze. Silent weakening of the
gate, whatever the final bars do.

### R5. Delta bounds are smuggleable; term granularity undefined (OBSERVED code)

- Per-term ≤0.10 / per-route Σ|Δ| ≤0.25 counts *weights only*.
  Anchor moves ≤25% of interval are uncounted: layered partial
  ramp 0.85–0.95 (width 0.10), a 0.025 anchor move changes the
  ramp by 0.25 mid-zone ⇒ 0.0875 score swing from one anchor,
  repeatable across anchors.
- Factor coefficients ≤0.20 each are uncounted in Σ|Δ|:
  voice_factor 0.80→0.60 raises voice scores multiplicatively
  by up to ~0.20·score on top of weight deltas.
- ≤2 new terms/route: new-term weight bound unstated — does a
  new 0.25-weight term count as Δ=0.25 from zero, or as a fresh
  term outside the delta budget? Route sum ≤1.00 forces
  compensating reductions, but those reductions can be taken
  from terms that never fire on sweep.
- Existing "terms" are composites (`voice_common` has 5
  subterms; `hit_composite` is max of 3 mechanisms). Without an
  A1-style term definition for weights, a "new term" can smuggle
  a composite mechanism, exactly the hole FIX2 A1 closed for caps.
- Sparse/percussive/noise movable "where a mechanism demands
  it" with clap/drum locks at ≥7/8 fresh (old clap 8/8): one
  fresh clap miss is tradable, and burned percussive floor
  3/4 is the only other brake.

### R6. Cap ceiling 0.75 defeats the high-confidence bar (OBSERVED)

High-confidence miss is defined ≥0.75. Hard-gate cap ≤0.75 and
new-cap range [0.60, 0.75] both permit exactly 0.75 — still a
high-confidence miss by the card's own definition. Evidence
scaling that lands gate labels at the cap recreates the FIX2
failure at 0.75 instead of 0.80. Cap must be ≤0.74 to function,
≤0.70 to be meaningful. Interaction unanalysed: hard-gate
*matches* capped ≤0.75 drag mean-match and ≥half-≥0.75 floors
(bar 10) and add 0.60-floor matches against bar 18; tonal_high
expected labels include HF-tonal, so this is not hypothetical.
Attainability of bar 10 under the cap is UNKNOWN until probed.

### R7. Bark label-flip attainability UNKNOWN; cap alone cannot pass family bar (OBSERVED arithmetic)

Bark holdout confidence 0.93 ⇒ margin ≥0.20 (ramp saturates).
A layered cap fixes confidence, not the label; pitched ≥7/8
needs the label flipped or every other pitched variant correct
in both halves. Flipping needs >0.20 combined swing; bounds
allow up to ~0.50 across two routes in principle, but whether
that swing exists without breaking Kun/Weight/burned voice
floors is exactly what stage 1 must show — the card's probe
gate (R4) does not require showing it for bark specifically.
Also undiagnosed: frog→bass 0.60 (one of three pitched misses,
no mechanism given) and motor am_hum→voice 0.60 (voice unfreeze
can worsen motor; fresh motor already exactly 7/8). D2's
"voice_factor caps the error at 0.60 confidence" is loose:
voice_factor lowers voice *score*; 0.60 confidence comes from
small margin/near-tie cap — INFERRED, not OBSERVED.

### R8. Bar 7 allows trades on burned suites (OBSERVED)

FIX2-96 ≥85/96 at observed value with per-family floors only
for clap/drum: pitched could fall 5/8→4/8 compensated by a
gain elsewhere; "≥0.90 misses ≤1, none >0.93" permits a *new*
0.92 miss replacing bark's 0.93. Regression floor is a
legitimate design, but as written it cannot detect harm to the
families under repair. Same shape for high-confidence ≤3.

### R9. Identity line has no operational test (INFERRED risk)

"Separation proves to need identity-shaped evidence" — no
numeric criterion, no named decider, no counterexample duty.
A layered cap with formant/movement/syllabic thresholds tuned
on the sweep bark shape is identity-adjacent fitting unless it
is shown to fire on single-source voice texture generally and
not fire on layered music (Kun/Weight windows, sustained_voice,
burned crow/rooster/dog). Stage-1 gate requires none of this.

### R10. Holdout parity mechanism unspecified; effort optimistic (UNKNOWN)

Bar 17 requires holdout parity "on scored items without
re-draw" — FIX2 explicitly did *not* parity-run holdout because
regenerating re-draws burned material. FIX3 must specify
retention (generated files/features hashed at scoring, Rust run
on the same artefacts) or the bar is undecidable as written.
Hard-gate margin has two OR paths (share vs centroid) plus
sparse-duty exception; margin formula/anchors deferred to
stage 0/1 means parity surface is undefined at confirmation.
Effort 6 sessions for five routes + hard-gate confidence +
strata manifest, vs FIX2's narrower scope consuming its full
stage plan: stage 2 at 2 sessions is the optimistic cell;
7–8 total is the honest estimate.

## Must-change amendments (before confirmation)

- **A1. Stratum difficulty honesty.** Either raise bars to
  compensate (interp ≥23/24 and extrap ≥21/24, total ≥44/48)
  or keep 22+21 and state in the card that a pass is weaker
  evidence than FIX2's bar, with the generalization claim
  resting on extrap stratum + fresh blind test. Add per-family
  extrap floor for pitched/mixed/tonal (≥1/2 is implied;
  require extrap misses in those families ≤1 combined, or
  2/2 in at least two of three — pick one, numeric).
- **A2. Failure coverage with teeth.** Coverage = band ∩ failure
  zone ≥50% of failure-zone width (or band centre inside the
  zone), per failing family; define centre-shift origin and
  union-edge for multi-interval unions; stage-0 feasibility
  proof that sweep+holdout extrap bands + gap + coverage fit
  simultaneously per family, reported before seed.
- **A3. Unified delta accounting.** One score-swing budget per
  route counting weight deltas, new terms at full weight from
  zero, anchor moves converted to max ramp change × term
  weight, factor coefficient changes × max affected score.
  A1-style term definition for weights (no composite smuggling;
  existing composites enumerated). Cap ceilings ≤0.74 hard-gate,
  ≤0.70 new layered cap; new cap must fire sample-level on
  sweep or burned material, not feature-level only.
- **A4. Stage-1 gate at least FIX2-strength, stratum-split.**
  Sweep interp ≥23/24 and sweep extrap ≥21/24 separately
  (total ≥44 with composition fixed); pitched/mixed/tonal
  extrap ≥1/2 each with the bark-shape miss either flipped or
  capped ≤0.70 in probe; hard-gate confidence probe showing
  bar-10 floors attainable under the ≤0.74 cap.
- **A5. Bar 7 no-trade floors.** FIX2-96 per-family floors at
  observed values for pitched ≥5/8, mixed ≥5/8, tonal ≥6/8;
  ≥0.90 miss, if any, must be the named bark→layered only and
  ≤0.93; no new ≥0.90 miss anywhere.
- **A6. Identity-line operational test + missing diagnoses.**
  Probe must report cap/term firing rates on counterexample
  sets (Kun/Weight windows, sustained_voice, burned
  crow/rooster/dog/sheep) with pre-stated acceptable rates;
  frog→bass and am_hum→voice mechanisms diagnosed or named
  bounds with family-bar risk stated.

## Should-change

- **S1.** Shape↔stratum rotation across halves specified in
  manifest (same shape not extrap in both halves for failing
  families), so stratum is not confounded with shape.
- **S2.** Holdout-parity retention mechanism written into bar
  17 (artefacts hashed at scoring; Rust on same artefacts;
  second evaluation ≠ re-draw, stated).
- **S3.** Hard-gate margin formula form fixed in card (both OR
  paths, sparse-duty exception interaction), anchors stage-0.
- **S4.** Effort re-estimated 7–8 sessions; stage-2 stop also
  triggers if extrap sweep regresses while interp improves
  (interpolation-fitting signal).

## Counterexample weight

Equal weight given to: interp triviality (R1) against the
card's labelling honesty; C5 replacement reasonableness against
"unreachable" overclaim; cap-fixes-confidence against
cap-cannot-fix-label (R7); regression-floor legitimacy against
trade invisibility (R8). No refutation found for: diagnosis
core mechanisms, author-blinding protocol, bar arithmetic,
Kun/Weight/suite/runtime carry-overs, zero-identity and
proof-state honesty.

## Bottom line

Confirm only with A1–A6 amended and re-shown. The design
direction (stratified strata, bounded unfreeze, cap replacement,
hard-gate confidence) is sound; as written, a pass could be
earned by interpolation strength + neighbouring-extrapolation
retreat + delta smuggling, and the card would call it the same
bar FIX2 failed. That is the one outcome this protocol exists
to prevent.
