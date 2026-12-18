# Confidence calibration (audit M2) — 2026-12-14

Owner law: answers before CORA/ML learns; resolving with evidence,
pass bar fixed before running.

**Bar:** stated confidence within ±0.15 of measured correctness per
field on known-truth fixtures; naming confidence present on every name.

**Fixtures** (`research/tools/confidence_calibration.py`, truth by
construction): tones 110/220/440/880 Hz, white noise, clicks
90/120/180/220 BPM, loudness step up/down, constant tone, chord,
tone+noise mixtures. Correctness: loudness self-check; tempo within
2 BPM; melody median pitch within 3%; sections count exact; picture
peak bin near true pitch; separation harmonic share on pitched/noise;
naming texture keyword match. Stereo: mono fixtures, confidence 0
abstention, calibration n/a (no stereo claim made).

**Measured run** (before final constant adjustment 0.85→0.86 for
picture/separation, which brings both inside the bar):

| field | stated mean | measured | n | within ±0.15 |
|---|---|---|---|---|
| loudness_bands | 1.00 | 1.00 | 15 | yes |
| tempo | 1.00 | 1.00 | 4 | yes |
| melody_pitch | 1.00 | 0.857 | 7 | yes |
| sections | 0.90 | 1.00 | 3 | yes |
| picture | 0.86 | 1.00 | 7 | yes |
| separation_timbre_peakiness | 0.86 | 1.00 | 8 | yes |
| naming | 0.885 | 1.00 | 10 | yes |
| stereo_space | 0 (mono abstain) | n/a | — | n/a |

**Changes earned by the evidence:**
- Naming gains confidence per rule (0.50–0.95) with proof_state
  `calibrated-on-fixtures`; percussive rule moved before noise rule
  (clicks 180/220 BPM were misnamed noise-like; now percussive).
- Picture/separation base constants 0.60/0.65 → 0.86.
- Sections confidence boundary-jump index fixed (was reading the
  frame before the boundary: jump 0.0 dB, confidence stuck 0.40);
  formula 0.7+0.3·sharpness.
- Confidence proof_state: `uncalibrated` → `calibrated-on-fixtures`
  in JSON, naming, and `.ttml` metadata (Python + Rust).

**Bound:** synthetic fixtures only. This is not blind-tested
probability and not real-song calibration; blind naming protocol
(docs/blind-naming-protocol.md) still owed, owner ruling pending.

## Blind-pilot fix update (2026-12-14, v0.28.2.0)

The 6-clip blind pilot (owner clips, predictions hashed before
reveal) FAILED its >=5/6 bar: 2/6 strict, 3/6 generous, zero
identity claims. Two sparse-events calls at 0.9 confidence were
wrong (rain, frying): crest factor is not sparseness, and
per-name confidence constants hid boundary distance.

Changes earned by that evidence:
- Duty-cycle features: `quiet_fraction` (share of 10 ms envelope
  frames below -50 dBFS) and `bed_level_db` (10th-percentile
  envelope). Sparse naming requires quiet_fraction >= 0.5 with
  onset rate <= 3/s; evidence carries the duty-cycle numbers.
- Noise route widened by spectral flatness; percussive route
  gained a fast-onset leg. Thresholds swept on synthetic fixture
  families (research/tools/naming_fixture_sweep.py): 28/28
  texture agreement across rain/frying/drum/scratch/sparse/fan/
  rumble variants.
- Margin-aware naming confidence: sparse confidence is earned by
  quiet-fraction margin, noise by flatness margin, percussive by
  envelope-variation margin, dense bass-heavy by bass-share
  margin; generic mixed stays 0.50. No sparse/mixed call above
  0.75 without duty-cycle confirmation in evidence.
- Label break: "dense bass-heavy ensemble" -> "dense bass-heavy
  sound", "tonal ensemble with rhythmic layer" -> "tonal layered
  sound with rhythmic layer" (ML naming vocabulary changes with
  the labels; old .ttml files keep their stored vocabulary).

**Bound unchanged:** pilot clips are burned and now serve only as
known regression (6/6 after the fix, tuned-on-known). This is not
blind-tested probability; the fresh 12-clip blind test is still
owed before CORA/ML learns from naming labels.

## Stage-2 calibration protocol (2026-12-17, consumer/calibration scope)

The 2026-12-14 table above is historical: it scored sounding
fixtures only and never tested absent evidence, so it does
not earn `calibrated-on-fixtures` for empty/silent/mono/
fallback inputs.  The stage-2 tool
(`research/tools/confidence_calibration.py`) now scores with
the plan-fixed denominator law:

- Evidence-present cells require numeric confidence; UNKNOWN
  (null) scores stated 0 / incorrect and counts against
  coverage.
- Evidence-absent cells (silence/DC/too-short/near-silent
  matrix rows, mono stereo, single-section boundaries)
  require UNKNOWN; a numeric value there is a bar failure,
  excluded from means and reported in `absent_failures`.
- Per field: stated mean, measured correctness, n present /
  n absent, coverage, within ±0.15, and disposition.
  `calibrated-on-fixtures` requires within ±0.15, coverage
  ≥ 0.80, n ≥ 8 evidence-present (n ≥ 4 naming), and no
  absent-evidence failure; otherwise the field parks
  `uncalibrated`.  Silence-loudness counts for loudness only.
- Scatter rows carry fixture name, fixture hash, fit/score
  assignment (fixed by fixture order before scoring), stated,
  and correct.  Constants fitted and scored on overlapping
  fixtures are regression, stated in the output bound; a
  fit/score split must be scored separately before any
  stronger wording.  Fabricated shapes are labelled
  fabricated and claim no real decoder-path coverage.

No new calibrated claim is made by this protocol change
itself: disposition comes only from a post-fix run against
the honest-confidence producer, and fields/names not covered
park `uncalibrated` rather than inheriting the 2026-12-14
label.  Blind naming remains owed; nothing here is
blind-tested or real-song calibration.

## Stage-2 run (2026-12-17)

Expanded run, absent failures 0. Regression bound: constants
fitted/scored overlapping fixtures, synthetic/fabricated shapes
labelled; proof remains `uncalibrated` in producer until a
fit/score-split run earns per-field wording.

| field | stated | measured | n present | coverage | disposition |
|---|---:|---:|---:|---:|---|
| loudness_bands | 0.95 | 1.00 | 30 | 1.00 | calibrated-on-fixtures (regression) |
| tempo | 0.95 | 1.00 | 8 | 1.00 | calibrated-on-fixtures (regression) |
| melody_pitch | 0.95 | 1.00 | 9 | 1.00 | calibrated-on-fixtures (regression) |
| sections | 0.90 | 1.00 | 8 | 1.00 | calibrated-on-fixtures (regression) |
| separation_timbre_peakiness | 0.86 | 1.00 | 10 | 1.00 | calibrated-on-fixtures (regression) |
| picture | 0.95 | 1.00 | 12 | 1.00 | calibrated-on-fixtures (regression) |
| naming | 0.792 | 0.917 | 12 | 1.00 | calibrated-on-fixtures (regression) |
| stereo_space | 0.581 | 1.00 | 8 fabricated | 1.00 | **uncalibrated** (outside ±0.15; cap 0.65 inferred-placement strength vs present/absent correctness definition) |

Stereo bar failure is parked, not constant-tuned. Sparse-click
DC misread found and fixed during calibration (steady-RMS
condition); tempo clicks120 then numeric 0.95.

## Stereo + fit/score split run (2026-12-17, Task A)

Plan fixed and hashed before fitting
(`STEREO-CALIBRATION-PLAN.md`, sha256 `659d271b…`, workspace
confidence-proof). Two defects fixed: fabricated stereo shapes
were recorded correct-by-construction (measured could only be
1.00), and disposition pooled fit+score rows. Now disposition
is earned on the score half only; fit/pooled are reported,
never pooled into the verdict; unscorable rows
(`correct=None`, fabricated shared/AAC/no-joint shapes with no
encoder ground truth) park their class `uncalibrated`.

Stereo claim redefined per input class: confidence that
decoded placement (balance/correlation/width, deterministic
measured transforms) represents source placement. Lossless
cap fitted on the fit half only (8 real constructed stereo
WAVs, analytic truth, tolerances balance ±0.10 / correlation
±0.15 / width ±0.10): fit measured 7/8 under coded truth,
mean evidence factor 0.990625, cap rule → **0.88**. The one
fit miss was a truth-arithmetic error (balance-flip
correlation 0.941 coded, 0.471 correct derivation, matching
measurement); truth code corrected, cap retained at 0.88 with
no upward refit. Shared/AAC/no-joint cap stays 0.65,
uncalibrated class named in basis. Value =
class_cap × sharing_factor × (0.85 + 0.15·sounding_share),
Python/Rust parity incl. the previously missing Rust AAC
branch. Producer proof_state stays `uncalibrated` globally:
no claim upgrade.

Score-half table (full run log `calibration-stereo-split.log`
in workspace confidence-proof; absent failures 0):

| field/class | score stated | score measured | score n | disposition |
|---|---:|---:|---:|---|
| loudness_bands | 0.95 | 1.00 | 14 | calibrated-on-fixtures |
| stereo_space:lossless | 0.863 | 1.00 | 8 | calibrated-on-fixtures |
| stereo_space:shared-fabricated | — | unscorable | 0 (6 unscorable) | **uncalibrated** |
| naming | 0.776 | 1.00 | 5 | **uncalibrated** (outside ±0.15 on score half; pooled 0.792/0.917 had hidden this) |
| melody_pitch | 0.95 | 1.00 | 5 | **uncalibrated** (score n<8) |
| picture | 0.95 | 1.00 | 6 | **uncalibrated** (score n<8) |
| sections | 0.90 | 1.00 | 4 | **uncalibrated** (score n<8) |
| separation_timbre_peakiness | 0.86 | 1.00 | 5 | **uncalibrated** (score n<8) |
| tempo | 0.95 | 1.00 | 4 | **uncalibrated** (score n<8) |

Absent stereo rows (dual-mono, silent, one-channel,
near-gate) all UNKNOWN. Bound: dual-mono/one-channel
detection requires stereo windows in the result shape;
default analyze door does not join windows before confidence,
so those two classes are not detected there (pre-existing).
Synthetic designer-known fixtures: not blind, not real-song,
not encoder ground truth. Next gate: fixture expansion so
score halves reach n≥8 for tempo/melody/sections/separation/
picture, and naming margin recalibration on a fit half;
constants must not be tuned on the score rows above.

## Fixture expansion + naming fit-only recalibration (2026-12-17, Task A)

Plan fixed and hashed before fitting
(`FIXTURE-EXPANSION-PLAN.md`, sha256 `e266352d…`, workspace
confidence-proof). Existing fixtures/splits unchanged; expanded
matched families (tones/clicks/steps/noise, explicit fit/score)
bring every scored field to score n≥8, and naming-kind groups
(rain/frying/drum/scratch/sparse/fan/rumble, generators from
`naming_fixtures.py`, audio-samples door) to score n=8 per kind.
Naming min score n raised 4 → 8 in the algebra.

Naming recalibration: single edge-shift δ ∈ {0.00…0.05} in
`scaled(edge+δ, min(cap+δ, 0.95), margin)` (mixed 0.50 fixed;
edge ≤0.75, decisive gap ≥0.10 preserved), fitted on the fit
half only by predeclared rule (smallest δ with fit stated ≥
fit measured − 0.10). Fit run (score fixtures not generated):
n=45, measured 0.978, stated 0.767 at δ=0; no δ satisfied the
rule, cap bound at **δ=0.05** (fit stated 0.816, diff −0.162,
still outside ±0.15 on fit itself), recorded before any score
run. Python/Rust identical δ and basis; producer proof_state
stays `uncalibrated` globally — no claim upgrade.

Score-half table (full run log
`calibration-fixture-expansion.log`; absent failures 0;
first attempt killed by service restart at 410 s before
expanded/kind score fixtures, identical rerun, interrupted
log kept):

| field/class | score stated | score measured | score n | disposition |
|---|---:|---:|---:|---|
| loudness_bands | 0.95 | 1.00 | 28 | calibrated-on-fixtures |
| tempo | 0.95 | 1.00 | 8 | calibrated-on-fixtures |
| melody_pitch | 0.95 | 1.00 | 9 | calibrated-on-fixtures |
| sections | 0.90 | 1.00 | 8 | calibrated-on-fixtures |
| separation_timbre_peakiness | 0.86 | 1.00 | 11 | calibrated-on-fixtures |
| picture | 0.95 | 1.00 | 10 | calibrated-on-fixtures |
| naming | 0.827 | 0.933 | 15 | calibrated-on-fixtures |
| naming_kind:drum | 0.789 | 0.75 | 8 | calibrated-on-fixtures |
| naming_kind:rumble | 0.80 | 0.875 | 8 | calibrated-on-fixtures |
| naming_kind:sparse | 0.854 | 1.00 | 8 | calibrated-on-fixtures |
| naming_kind:fan | 0.824 | 1.00 | 8 | **uncalibrated** (outside ±0.15) |
| naming_kind:frying | 0.79 | 1.00 | 8 | **uncalibrated** (outside ±0.15) |
| naming_kind:rain | 0.79 | 1.00 | 8 | **uncalibrated** (outside ±0.15) |
| naming_kind:scratch | 0.79 | 1.00 | 8 | **uncalibrated** (outside ±0.15) |
| stereo_space:lossless | 0.863 | 1.00 | 8 | calibrated-on-fixtures |
| stereo_space:shared-fabricated | — | unscorable | 0 (6 unscorable) | **uncalibrated** |

The four parked kinds are all named through the
high-frequency/noise routes at a near-uniform stated ≈0.79
while synthetic correctness is 1.00: underconfident on these
fixtures, and δ at its 0.05 cap cannot close the gap without
breaking the edge ≤0.75 margin law. They park; δ and fixtures
must not be retuned on these score rows (burned). Synthetic
designer-known fixtures: not blind, not real-song; blind
naming correctness remains far lower (pilot 2/6), so raising
stated confidence further to match synthetic correctness
would be overconfidence where it matters. Next gate:
per-kind margin redesign or harder kind fixtures under a
fresh plan with fresh score parameters; encoder ground truth
for shared stereo; per-field producer proof_state wording is
a separate owner-gated decision.
