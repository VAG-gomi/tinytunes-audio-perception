# Task A — stereo calibration + fit/score split report

Date: 2026-12-17. Local only in `tinytunes-connections-clean`;
no commit/push/release/seed/training/claim upgrade. Plan
`STEREO-CALIBRATION-PLAN.md` sha256
659d271bdcbdc0cbf5f9695e4af573e732b3949b9f48d401a3fe8b2483ad26ad
fixed before fitting. Rollback `rollback-stereo-split/`.

## Achieved

- Split algebra: disposition from score half only (fit/pooled
  reported, never pooled into verdict); per-class grouping
  field:input_class; unscorable rows (correct=None) excluded
  from means and park their class; split-missing parks;
  absent-evidence failure in any class blocks the base field.
- Stereo claim per class: decoded placement represents source
  placement. Lossless cap 0.88 fitted on fit half only (8 real
  constructed stereo WAVs, analytic truth; fit measured 7/8
  under coded truth, mean evidence factor 0.990625, predeclared
  rule → 0.88; truth-arithmetic error found, corrected, cap
  retained with no upward refit). Value = class_cap ×
  sharing_factor × (0.85+0.15·sounding_share). Shared/AAC/
  no-joint cap 0.65, uncalibrated class named in basis.
  Python/Rust parity incl. previously missing Rust AAC branch.
- Fabricated shared shapes no longer correct-by-construction:
  6 unscorable rows, class parks uncalibrated.

## Bars (plan §6) — exact verdicts

- (a) plan hashed before fit: PASS.
- (b) cap from fit half only, recorded before score: PASS
  (0.88; fit-stereo.log, STATUS checkpoint 2).
- (c) stereo lossless score: PASS — stated 0.863, measured
  1.00, diff 0.137 ≤0.15, n=8, coverage 1.0, absent
  failures 0 (dual-mono/silent/one-channel/near-gate UNKNOWN).
- (d) shared-fabricated parks, no correct-by-construction:
  PASS.
- (e) split algebra unit tests: PASS (28 targeted tests incl.
  pool-rescue, score-n floor, unscorable, split-missing,
  class/absent blocking, stereo classes).
- (f) Python/Rust parity: PASS on hand-computed shapes
  (lossless 0.88, half-sounding 0.81, shared 0.49, AAC 0.49,
  no-joint 0.65) asserted in both languages.
- (g) suites: cargo 42 passed; Python full suite 184 tests
  OK (1189 s, exit 0, log full-suite-stereo-split.log; first
  suite run's exit code was masked by a pipe, rerun with log
  capture rather than claimed).
- (h) docs/STATUS/report: PASS (calibration doc score table,
  repo STATUS, this report); producer proof_state stays
  uncalibrated, no claim upgrade.

## Honest failures exposed by the split (not rescued)

Score-half dispositions: loudness calibrated (0.95/1.00,
n=14); naming parks uncalibrated (0.776 vs 1.00, outside
±0.15 — pooled had hidden this); tempo/melody/sections/
separation/picture park (score n=4–6 <8). Stage-2 bar 2 as a
whole therefore still does NOT pass for all fields.

## Bounds

Synthetic designer-known fixtures, not blind/real-song;
shared class has no encoder ground truth; dual-mono/
one-channel detection needs stereo windows in shape (default
analyze door does not join them before confidence — pre-
existing bound); calibration log table predates a reason-
wording-only fix for absent/unscorable-only groups (no
disposition change, unit-tested).

## Files changed (local, uncommitted)

- ministries/confidence.py (stereo classes, cap 0.88)
- rust/tinytunes-core/src/step6.rs (parity + AAC branch + test)
- research/tools/confidence_calibration.py (split algebra,
  stereo fixtures, unscorable fabricated rows)
- tests/test_stereo_confidence.py (new),
  tests/test_confidence_consumers.py (split tests)
- docs/confidence-calibration.md, STATUS.md (repo)
- confidence-proof/: plan+sha256, fit_stereo.py, fit-stereo.log,
  calibration-stereo-split.log, this report, STATUS checkpoints,
  rollback-stereo-split/

## Next gate

Fixture expansion so score halves reach n≥8 for tempo/
melody/sections/separation/picture; naming margin
recalibration fitted on a fit half (never tune on score rows
above); encoder ground-truth fixtures before shared stereo
can earn anything; per-field producer proof_state wording is
a separate owner-gated decision. Published v0.28.2.0
unchanged; CORA waits.
