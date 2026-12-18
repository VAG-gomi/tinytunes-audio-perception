# Bark/bass calibration amendment (§9 draft) — separate stress pass

Status: STRESS ONLY. This file refutes the proposed §9 cross-fit
amendment; it does not amend the card or any code. No manifest,
implementation, draw, or seed authorized. Twin law: Modder v4
governs, v5 crucible shadow.

## Verdict

**38/60 — CONFIRM WITH EXACT AMENDMENTS (M1–M8 below).**

The cross-fit design is basically honest and the fold arithmetic is
exact. It is not confirmable as drafted because (a) its central
honesty claim ("temperature never fit in-sample") is overstated,
(b) several quantities that decide architecture and diagnostics are
undefined or deferred to the manifest (temperature grid values, OOF
naming/Brier rule, median definition, comparator-arm temperatures),
and (c) it risks crediting cross-fitting with a cap-mass rescue that
only the bridge band could plausibly deliver. None of these requires
rejecting the scope; all are fixable in card text before manifest.

Score by category (10 each):

| Category | Score | One-line reason |
|---|---|---|
| Diagnosis / scope | 6 | Scope tight, bars untouched; mechanism attribution and rejected alternatives missing |
| Fold arithmetic / balance | 8 | Balance recomputes perfect; formula and shape identities not reproducible as written |
| Leakage / selection honesty | 5 | OOF scores honest; deployed-T claim overstated, winner's curse unnamed, exclusions misdescribed |
| Bars gaming / attainability | 5 | No new gate, probe gate kept; grid deferred, OOF metric undefined, attainability undemonstrated |
| Conformal interaction | 7 | Order and split disjointness frozen; dominance/alpha flattening interaction and self-check placement open |
| Runtime / failure meaning | 7 | Machine delta plausible, failure meaning mostly honest; building delta and saturation consequence unproven |
| **Total** | **38/60** | |

## Verified facts (against card / STATUS / REPORT, not the summary)

- Seed 11: candidate 198/256, UNKNOWN 26 vs ensemble-only 205/256,
  UNKNOWN 6; bark 4/16, bass 0/16; cap-mass 0.687 = 158/230 named at
  the 0.89 cap; confidence gap 0.098 (halves 0.109/0.092); T=1.5 fit
  on train-band confidence-128; MLP 118/128 vs logistic 117/128 on
  that split (Brier 0.1220 vs 0.1311, margin 0.0091, REPORT.json);
  alpha tie at ceiling on select64 chose 0.02. All match card §0/§1.3
  and REPORT.md.
- Card §8: A+B+C+D bridge and cap-mass ≤0.25 kept are owner-ruled;
  layout 2,064 (train 768, calibration 640 = predicate_A 128 +
  predicate_B 128 + combiner 128 bridge + confidence 128 bridge +
  conformal 128 bridge fit64/select64, probe 128, admission 256,
  holdout 256, ear 16); probe cap-mass ≤0.25 gate on named output
  (§8.2); staged tranche-1; burn rules §8.3 (any scored case burns
  split + seed). §8.2 current rule: one architecture shared by both
  globals, Brier on confidence-128, tie→logistic, temperature fit
  after selection on the same split labelled in-sample, confidence
  cap-mass diagnostic only.
- Code facts checked (seed-11 programme, reused architecture):
  confidence = min(p_top, 0.89); cap-mass = fraction of **named**
  with confidence ≥0.89, i.e. p_top ≥0.89. Temperature divides
  stacker logits before masked softmax. `fit_temperature_nll`
  default grid is [0.25, 0.5, 0.75, 1.0, 1.25, …, 4.0]; it
  **excludes truth-struck and empty-allowed cases** from the fit and
  counts them; it has no non-finite-logit handling (NaN NLL never
  wins the grid loop, silently returning T=1.0). Architecture
  selection rows used the margin rule (p_top ≥0.18, margin ≥0.05),
  and `brier()` replaces UNKNOWN rows' probs with uniform over
  allowed but **skips rows with probs=None** (denominator shrink).
  The seed-11 Ensemble constructor fits temperature on all of
  confidence-128 and qhat/dominance on conformal cases at
  construction time — construction order matters for §9.

## Fold balance — recomputed mechanically

With fold = (pair_index + family − 1) mod 4 and the four cell pairs
as listed, every fold recomputes to exactly: 32 cases, 2/family,
8/surface, 16/shape-label, 4 per surface×shape-label cell, and
12 bridge-family (1,2,5,6,11,12) + 20 other-family cases. The
claimed balance is true. Two reproducibility holes remain (M2):
the rotation formula/direction and pair order are implied, not
stated; and h0/h1 are "the two shapes present" — §8.1 never states
which two shapes confidence-128 carries, so 16/shape/fold is proven
only for shape *labels*, and only if the same two shapes are present
for every family. "padded" must read padded-codec.

## Refutation attempts

### 1. "Neither in-sample" is not true as claimed (leakage honesty)

Per-case OOF scores are honest: held fold k's temperature was fit on
the other 96, and base models/stacker/floor/PCA never saw
confidence-128, so each case's OOF posterior is out-of-sample for
selection + temperature. That part survives.

The deployed pipeline claim does not. Deployed T = median of four
fold temperatures, each fit on 96 of the same 128 cases; every
confidence case sits inside 3 of the 4 fits, and any two fold
training sets overlap in 64 cases. Deployed T is therefore derived
from all 128 confidence cases — not a refit on the full split, but
not out-of-sample with respect to confidence-128 either. Likewise
the winning architecture's OOF Brier is selection-biased (winner's
curse over 2 architectures; small, but the seed-11 margin was
0.0091, so "tiny margin = coin-flip" will likely apply). The honest
statement is narrower: OOF estimates are unbiased per case before
selection; the deployed pipeline is out-of-sample only with respect
to probe/admission/holdout — which is also true of the §8.2
in-sample-labelled fit. Cross-fit buys an honest selection
estimate, not a purer deployed temperature. It also costs
efficiency: median-of-96-case fits discards information versus a
refit on 128, fold temperatures are correlated so their spread
understates T uncertainty, and with 4 folds "median" is ambiguous
(mean of middle two log T vs lower/upper median can differ by a
full grid step, e.g. T ∈ {1.0,1.5,2.0,4.0} → 1.73 vs 1.5 vs 2.0).

### 2. Cross-fit cannot plausibly be the cap-mass mechanism (attainability)

Cap-mass ≤0.25 at seed-11 named counts means ≤57/230 named at cap;
101 of the 158 at-cap cases must move below p_top = 0.89. A named
case sits at cap roughly when its top-vs-rest logit gap exceeds
2.09·T (T=1.5 → gap 3.14; T=3 → 6.27). The median fold temperature
on bridge confidence-128 will land near the pooled bridge NLL
optimum — i.e. near what §8.2's full-split bridge fit would already
produce, ± fold noise. Cross-fitting changes the *estimate's
honesty*, not its expected value. If bridge-band cases do not drive
the NLL-optimal T high enough (or logits are less saturated under
bridge training), cap-mass stays >0.25 and §9 fails exactly where
§8.2 would. The amendment must not be sold, even implicitly, as
moving 0.687 → ≤0.25; the bridge band is the only candidate mover,
and its effect is undemonstrated. Evidence that would show
attainability, in order: fold temperatures off the grid edge with
spread ≤2×; OOF cap-mass ≤0.25 (diagnostic, naming-rule caveat
below); then the real check, probe cap-mass ≤0.25 jointly with
probe story/bark/bass gates. Note the tension the bars jointly
impose: seed-11 cap-bin accuracy was 93% (147/158), so saturated
confidence was largely honest; forcing ≤25% at cap via flattening
pushes against ECE ≤0.05, gap ≥0.12 (flattening compresses the
correct/wrong confidence gap), dominance rescue (p_top ≥ dominance
threshold), and the trade-off Brier lock. NLL-optimal T will not
flatten past the NLL optimum to chase cap-mass — that is the
anti-gaming property, and also why attainability is genuinely open.

### 3. Dishonest cap-mass passes — attempted

- **Flattening via temperature:** blocked by NLL-only fitting
  *provided the grid is frozen in the card*. As drafted, grid values
  are deferred to the manifest: a manifest-stage choice to widen the
  grid (e.g. to T=8) after seeing seed-11 cap-mass is a researcher
  degree of freedom that changes deployed T whenever the optimum
  saturates. The existing default grid caps at T=4.0. Freeze the
  values in §9 (M1); edge optimum = saturation, named, no extension.
- **Architecture shopping:** only 2 predeclared architectures, OOF
  Brier, tie→logistic. Residual risks: exact-float "tie" is
  near-vacuous (a 1e-9 margin picks MLP); selection compares
  (architecture + its fold temperatures) bundles, not architecture
  alone; Brier-optimal choice need not be cap-mass-optimal. These
  are nameable, not fatal (M8).
- **Fold gaming:** assignment from family/surface/shape only,
  pre-draw, no outcome — sound once the formula is frozen (M2).
  Manifest-stage freedom in rotation direction / h0-h1 mapping is
  the only hole, and it closes with M2.
- **Excluded-case gaming:** draft point 8 misdescribes the existing
  function. Truth-struck/empty-allowed cases are excluded from
  temperature fits by `fit_temperature_nll` regardless of finite
  logits; non-finite logits are currently unhandled (silent T=1.0).
  Exclusion counts per fold/architecture must be reported, or a
  fold with many truth-struck cases quietly fits T on a selected
  subset. The uniform-over-allowed Brier fallback is undefined for
  empty allowed sets, and existing `brier()` skips probs=None rows —
  the "all 128" denominator is a code change that must be stated,
  not assumed (M3, M4).
- **Median-temperature exploit:** median discards the extreme fold;
  if two folds saturate high (flattening needed) and two sit low,
  the median under-flattens relative to pooled NLL; conversely one
  wild fold is ignored. This is robustness bought with bias —
  acceptable only with the exact median definition frozen and fold
  temperatures + spread reported (draft does report; definition
  missing, M5). Spread >2× as diagnostic-only with no consequence
  means proceeding on a known-unstable T; since confidence scoring
  already burns the seed (§8.3), proceeding to probe is defensible
  evidence-gathering, but that reasoning must be predeclared (S1).
- **Denominator gaming via UNKNOWN:** cap-mass is at-cap/named, so
  more UNKNOWN among saturated cases lowers it. Bounded by probe
  story ≥104/128 (denominator ≥104 per §8.2), admission story
  ≥96/half, trade-off lock, and holdout UNKNOWN ≤32 — and §9
  changes no UNKNOWN rule. Flattening itself raises UNKNOWN via
  conformal set growth and failed dominance rescue; that coupling
  is priced by the same locks. No hole found here.
- **Comparator gaming:** the draft is silent on temperatures for
  the ensemble-only trade-off comparator and the 11 ablation arms
  (§7.7). In seed-11 code ensemble-only refit its own temperature
  on confidence-128. If candidate gets cross-fit T while the
  comparator keeps in-sample T (or vice versa), trade-off Brier is
  confounded; if ablations inherit candidate arch/T, arm verdicts
  are confounded differently. Freeze per-arm rule in §9 (M6).

### 4. Undefined OOF metrics (executability)

Draft points 4/6 never state the OOF naming rule. Cap-mass, gap,
and ECE are defined on named rows; named under the margin rule
(seed-11 selection rows), under argmax-always, and under
conformal+dominance (unavailable pre-conformal, by draft point 7's
own order) give three different denominators and three different
cap-mass values. OOF cap-mass under the margin rule is **not
comparable** to the probe gate's conformal-named cap-mass, so
"OOF >0.25 named as probe-fail risk" overstates the diagnostic
unless the rule and non-comparability are stated. Brier likewise:
raw posterior Brier vs UNKNOWN-uniform-replacement Brier can rank
architectures differently (uniform replacement costs ≈1−1/|allowed|
≈0.94 for UNKNOWN). ECE binning (seed-11: 5 equal-mass bins on
named, capped confidence) and gap's undefined cases (no correct or
no wrong named) must be frozen or the diagnostics are
post-hoc-choosable (M3).

### 5. Conformal / order interaction

Draft point 7's order (cross-fit → freeze → conformal fit64 →
alpha-select64 → probe) and split disjointness are correct and
close the main leakage path. Remaining: (a) self-check placement —
ensemble-proxy on predicate_B needs the frozen architecture/T, so
§8.3's "self-checks → alpha → probe" gate order must be restated
with cross-fit first and proxy after freeze; (b) implementation
must not construct the seed-11-style Ensemble (which fits
full-confidence T and qhat/dominance in its constructor) before the
freeze, even if discarded — auditability requires the construction
order frozen/asserted; (c) flattening interacts with dominance
rescue and alpha feasibility (larger T → larger qhat, lower
threshold, bigger sets, fewer dominance rescues, more UNKNOWN at
alpha-select64, discrimination/feasibility STOP risk) — honest
failure, but the verdict language should pre-name it so a STOP is
read as confidence/conformal interaction, not a surprise (M7, S6).

### 6. Runtime / failure meaning

Machine delta <1 min for 8 temperature fits on cached logits plus
OOF rows for 2 architectures is plausible. Building delta "inside
45–90 min" is asserted, not itemized: fold assignment + unit tests,
OOF row construction, median/fallback semantics, per-arm temperature
rules (M6), and construction-order refactor are new code paths.
Total ≈1.5–2.8 h/attempt unchanged is acceptable as an estimate if
labelled unproven for the building part. Failure meaning (draft
point 10) is mostly honest; missing bounds: temperature never sees
mixture cases (confidence 0% mixture vs probe/admission 25%) or
shapes 2/3 (admission half 2), so bridge→admission extrapolation
is band + mixture + shape; and the two rejected alternatives with
reasons (lower cap is backwards — more cases exactly at a lower
cap, cap-mass rises; more UNKNOWN repeats the seed-11 failed
1-for-1 trade, 26 vs 6 UNKNOWN buying insufficient named-error
reduction) are absent from the draft text and must be named in the
amendment itself (M8).

## Must-changes (exact amendments; card passes dishonestly, unattainably, or unexecutably without them)

- **M1 Grid frozen in card.** §9 states the temperature grid
  verbatim: [0.25, 0.5, 0.75, 1.0, 1.25, …, 4.0] (existing
  `fit_temperature_nll` default). Manifest may not choose or extend
  it. Optimum at either edge = saturation, named per fold;
  deployed median T may fall off-grid and is reported as-is.
- **M2 Fold assignment reproducible.** §9 states: pair order as
  listed, fold = (pair_index + family − 1) mod 4; h0/h1 are named
  shape ids, identical for all 16 families in confidence-128
  (state which two shapes the split carries); "padded" =
  padded-codec. Fold counts (32; 2/family; 8/surface; 16/shape;
  4/surface×shape) unit-tested pre-draw.
- **M3 OOF metric definitions frozen.** §9 states the OOF naming
  rule (margin rule p_top ≥0.18, margin ≥0.05, as seed-11 selection
  rows — or argmax-always; one, chosen in card), Brier form
  (UNKNOWN → uniform over allowed; empty-allowed Brier value
  stated; probs-missing handling stated; denominator all 128, no
  skipped rows), cap-mass denominator = named count (reported)
  plus argmax-all cap fraction beside it, ECE = 5 equal-mass bins
  on named capped confidence, gap undefined-case handling. OOF
  cap-mass labelled not comparable to probe conformal-named
  cap-mass; diagnostic only, never a gate (unchanged).
- **M4 Exclusion truth.** Replace draft point 8's fit sentence:
  temperature fit excludes truth-struck and empty-allowed cases
  (existing function behaviour), counts reported per fold and
  architecture; non-finite logits excluded from fit and counted,
  held-fold non-finite case scored by the M3 fallback; excluded
  (scored-miss) cases counted and never removed from denominators.
- **M5 Honesty claim corrected.** §9 states: per-case OOF scores
  are out-of-sample for selection+temperature; deployed median T
  is derived from all 128 confidence cases via overlapping fold
  fits (each case in 3 of 4 fits) and is not out-of-sample w.r.t.
  confidence-128; winning architecture's OOF Brier is
  selection-biased; deployed pipeline is out-of-sample w.r.t.
  probe/admission/holdout only. Median defined exactly:
  exp(mean of the two middle log T_k) — or another named rule,
  frozen.
- **M6 Comparator/ablation temperatures frozen.** §9 states the
  architecture/temperature rule for ensemble-only (trade-off
  comparator) and each §7.7 ablation arm: same cross-fit procedure
  per arm, or candidate arch/T inherited — one rule, with the
  confounding label that follows from the choice. No arm silently
  keeps §8.2 in-sample temperature.
- **M7 Order completed.** §9 order: cross-fit arch+temperature →
  freeze → ensemble-proxy self-check (predicate_B) → conformal
  fit64 (qhat/dominance) → alpha-select64 (§7.6 objective +
  discrimination STOP unchanged) → probe (incl. probe cap-mass
  gate). Construction order asserted: no full-confidence
  temperature or qhat/dominance fit before the freeze.
- **M8 Attribution + rejected alternatives named.** §9 states:
  bridge band is the candidate cap-mass mover; cross-fit is
  selection honesty with expected ΔT small versus §8.2's bridge
  full-split fit; cap-mass attainability undemonstrated, evidence =
  fold-T saturation/spread, OOF diagnostics, probe gate. Rejected:
  lowering the 0.89 cap (backwards — more cases exactly at the
  lower cap, cap-mass rises); more UNKNOWN (repeats seed-11's
  failed 1-for-1 trade). Tie = exact Brier equality (or a stated
  tolerance); margin reported, margin <0.01 named coin-flip
  (diagnostic label only, tie rule stands).

## Should-changes

- **S1** Predeclare consequence of saturation (≥2 folds at grid
  edge) and spread >2×: proceed to probe as evidence (seed already
  burned by confidence scoring) with expected-fail named, or STOP —
  chosen in card, not after seeing values.
- **S2** OOF diagnostics split bridge-family vs other-family and
  bark/bass cap fraction beside the pooled numbers (single global T
  can hide lock-family saturation).
- **S3** Name the median-of-folds efficiency cost and the rejected
  refit-on-128 alternative (more data-efficient deployed T, honest
  OOF selection retained; rejected only if owner prefers no-refit
  purity with M5's corrected claim).
- **S4** Carry mixture/shape bounds into verdict language:
  temperature fit sees 0% mixture and 2 shapes; probe/admission
  are 25% mixture and admission half 2 is shapes 2/3.
- **S5** Itemize building delta (fold tests, OOF rows, fallback,
  per-arm rules, construction refactor) inside the 45–90 min
  estimate; restate total at seed ask per §8.4.
- **S6** Report dominance-rescue count and alpha-select UNKNOWN
  beside deployed T, so flattening→conformal interaction is
  visible in the tranche-1 verdict.

## Bottom line

Confirm the cross-fit scope with M1–M8 amended into §9 (S1–S6
stated). Do not confirm the draft as written: its fold design and
probe-gate retention are sound, but its honesty claim, undefined
OOF metrics, deferred grid, and silent comparator temperatures are
exactly the seams where a dishonest or unexecutable pass would
enter, and cross-fitting alone must not be credited with a cap-mass
rescue it cannot mechanically deliver.
