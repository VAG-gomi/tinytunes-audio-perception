# Stereo calibration + fit/score split — plan fixed before fitting

Date: 2026-12-17. Task A (owner delegated hold-everything parallel
achievement). Twin: Modder v4 governs, v5 crucible shadow (this plan =
sealed prediction/bars; kill criteria §6). Local only; no
commit/push/release/seed/training/claim upgrade. Rollback:
`rollback-stereo-split/` (tar + sha256 + git status before edits).

## 1. Diagnosis (OBSERVED, stage-2 report/log/code)

- Stereo stated 0.581 vs measured 1.00 (n=8 fabricated) is degenerate:
  fabricated shared/lossless shapes were recorded `correct=True` by
  construction, so measured could never be anything but 1.00. That is
  self-consistency, not calibration.
- `score_rows` pooled fit+score rows for disposition; split labels
  existed but were never scored separately (plan §5/§11 violated).
- Semantic conflation in the lossless branch: cap 0.65 justified by
  "core decode is mono; placement inferred", while (a) lossless decode
  is sample-identical to source (placement fidelity is exact), and
  (b) balance/correlation/width are deterministic measured transforms
  (proof_state `measured` for the stereo tensor). Mono picture width
  is a separate bound and does not cap placement fidelity.
- Rust stereo branch lacks the Python AAC-tools branch (parity gap).

## 2. Claim definition (fixed before fitting)

`stereo_space` confidence = confidence that the decoded stereo
placement (balance/correlation/width_side_share) represents the
source placement, given discard evidence and sounding evidence.
Per input class, disposition earned separately; no class inherits
another class's calibration:

- `lossless` (WAV/FLAC, sounding, non-degenerate): calibratable on
  real constructed stereo WAVs through `analyze_audio` +
  `stereo_audio_file` median window stats vs analytic truth.
- `shared-fabricated` (MP3 joint-stereo / AAC-tools / MP3 no-joint
  fabricated shapes): correctness unmeasurable without encoder
  ground truth. Rows recorded unscorable (`correct=None`), excluded
  from stated/measured means, disposition `uncalibrated` with reason.
  Never recorded correct-by-construction again.
- Absent classes (mono, silent/near-gate stereo, dual-mono,
  one-channel-silent, unknown discards): UNKNOWN required; numeric
  there is an absent-evidence failure in either split.

## 3. Fixture plan (hashed before fitting; additions only before fit)

Lossless real stereo WAVs, 3 s, 44.1 kHz, truth analytic from
construction parameters. Correct iff median balance within ±0.10,
median correlation within ±0.15, median width_side_share within
±0.10 of analytic truth. Split predeclared by name prefix fit-/score-,
matched families, different parameters; score half not run until the
fitted constant is implemented.

Fit (8): fit-pan (L0.12/R0.36 tone 330), fit-indep-tones
(0.30@262 / 0.30@392), fit-midside (c0.30@330, d0.15@440),
fit-indep-noise (gains 0.35/0.20, seed 101), fit-half-silent-pan
(1.5 s silence + L0.10/R0.40 @440), fit-quiet-pan (L0.002/R0.008
@440), fit-pan-chord (same chord, gains 0.15/0.45), fit-balance-flip
(L/R gains swap at half, tone 440).
Score (8): score-pan (L0.45/R0.15 @523), score-indep-tones
(0.42@196 / 0.18@587), score-midside (c0.18@262, d0.36@349),
score-indep-noise (0.18/0.40, seed 202), score-half-silent-indep
(1.5 s silence + 0.30@262 / 0.30@392), score-quiet-noise
(gains 0.004/0.002, seed 303), score-indep-chords (disjoint tone
sets, equal gains), score-phase-flip (R sign flips at half).
Absent real stereo WAVs (UNKNOWN required): fit-dual-mono,
fit-silent-stereo, score-one-channel, score-near-gate
(amp 0.00005). Fabricated shared/AAC/no-joint shapes: unscorable
rows, labelled fabricated, no decoder-path claim.

Method probe disclosure: one throwaway panned-tone WAV was run before
this plan to verify door mechanics/timing only (decoder name,
windows shape); it is not a plan fixture and no constant was chosen
from it.

## 4. Formula structure + fitting rule (fixed before fitting)

Numeric stereo value = class_cap × sharing_factor × evidence_factor,
evidence_factor = 0.85 + 0.15 × sounding_share (sounding timeline
frames / rms frames; same shape as picture factor). Sharing factor:
lossless/no-joint/AAC-no-sharing 1.0, AAC-sharing 0.75, MP3 shared
(1 − 0.5·ms − 0.5·intensity). Class caps: shared/AAC/no-joint stay
0.65 (uncalibrated classes, unchanged). Lossless cap is the ONLY
fitted constant, fitted on fit half only by this rule:
cap = clamp(measured_fit / mean_evidence_factor_fit, 0.65, 0.95),
rounded DOWN to 2 dp. 0.95 is the pre-existing global no-1.0 cap
family (loudness/tempo/melody/picture); 0.65 floor = previous cap
(fit may not lower below status quo on synthetic evidence alone —
if fit measured is low, that is reported and score still runs once).
Basis text must name class, cap, sounding share, and (for shared)
uncalibrated-class bound. Python and Rust identical, incl. AAC branch.

## 5. Split algebra (all fields)

`score_rows`: group by field, or field:input_class when class given.
Disposition from SCORE half only: within ±0.15, coverage ≥0.80,
n_score_present ≥8 (naming ≥4), no absent failure in either split,
no unscorable-only group. Fit half reported separately, pooled
reported for comparison only and never earns disposition. Rows
missing split: disposition uncalibrated (split-missing), counted.
Unscorable rows (correct=None): excluded from means/coverage,
counted n_unscorable, group with only unscorable rows parks
uncalibrated. Bound text states score-only disposition + synthetic/
fabricated labels. Producer proof_state stays `uncalibrated`
globally — no claim upgrade from this task.

Expected honest consequence: fields whose score-half n < 8 park
uncalibrated in the calibration doc (previously pooled-regression
"calibrated"). That is the split fix working, not a regression to
hide; fixture expansion for those fields is the next gate.

## 6. Bars / kill criteria

Pass requires ALL: (a) plan hash recorded before fit run;
(b) fit cap derived by §4 rule from fit half only, recorded before
score run; (c) stereo lossless score: n≥8, coverage ≥0.80,
|stated−measured| ≤0.15, absent failures 0; (d) shared-fabricated
parks uncalibrated, no correct-by-construction rows; (e) split
algebra unit tests (score-only disposition, pooled cannot rescue,
unscorable, split-missing, class grouping); (f) Python/Rust stereo
parity exact on lossless/shared/AAC/no-joint/absent shapes;
(g) targeted tests + full Python suite + cargo test pass, or exact
failures reported; (h) docs/STATUS/report updated with per-class
table, no producer claim upgrade.
Kill: score fails bar (c) → park stereo lossless uncalibrated, do
NOT retune cap on score half, report fail. Parity cannot be held →
stop, report. Any bar fail = not done, no rescue wording.

Non-claims: synthetic designer-known fixtures, not blind, not
real-song, not encoder ground truth for shared class; naming
tuned-on-known unchanged; published v0.28.2.0 unchanged; CORA waits.
