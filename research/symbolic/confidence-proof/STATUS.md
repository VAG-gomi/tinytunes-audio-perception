# Confidence/proof — STATUS (visible run)

- 2026-12-17 visible implementation run started. Owner delegated hold
  everything / parallel achievement; D6 branch N1 adopted per task:
  direct-discard fields UNKNOWN under unknown discards, indirect capped
  0.85 + basis token. Schema v2, null UNKNOWN, ML 0.0+mask fixed-8,
  estimated/unknown proof, tempo support, calibration expansion.
- Checkpoint 1: stage2 plan/card/roadmap read; rollback snapshot taken
  `rollback-snapshot/tree-before.tgz` + sha256 manifest + git status.
  Local only; no commit/push/release/seed/training claim.
- Parallel: Python core / Rust parity / consumers+calibration.
- Bars: stage2 plan §7 twelve bars, all must pass, no rescue.
- Checkpoint 2: Python core + consumers implemented; Rust parity
  implemented by coordinator after child execution-risk blocks
  (confidence matrix, naming margin/content, ML mask/proof,
  connections v2 grades, eye UNKNOWN, schema v2).
  Python targeted 47 tests OK; cargo 41 tests OK; confidence
  parity empty/silent/fallback/mono/DC exact; naming parity
  tone/silence/noise/DC/bass exact. Calibration + gate running.
- Checkpoint 3 final: implemented local Python/Rust/consumers.
  Cargo 41 OK, gate_step6 PASS, app gate PASS, parity exact
  fixtures, calibration absent failures 0. Bars NOT all pass:
  stereo calibration outside ±0.15 parked uncalibrated,
  fit/score regression pooled, android static only, runtime
  baseline unmeasured. Report IMPLEMENTATION-REPORT.md.
  No commit/push/release/seed/training claim.
- Task A stereo/split checkpoint 1 (2026-12-17): diagnosis recorded
  (fabricated correct-by-construction rows; pooled fit/score;
  lossless cap conflates mono picture with placement fidelity; Rust
  AAC branch missing). Rollback `rollback-stereo-split/`. Plan
  `STEREO-CALIBRATION-PLAN.md` sha256
  659d271bdcbdc0cbf5f9695e4af573e732b3949b9f48d401a3fe8b2483ad26ad
  fixed BEFORE fitting; score half not run. Local only.
- Task A checkpoint 2: fit half run (log fit-stereo.log), score not
  run. Fit measured 7/8 under coded truth; mean evidence factor
  0.990625; cap rule gives 0.88. One fit miss is an analytic-truth
  arithmetic error in fit-balance-flip correlation (coded 0.941,
  correct derivation avg(gL*gR)/avg(g^2)=0.471, matching measured
  0.471): truth code corrected with derivation, but fitted cap
  RETAINED at 0.88 (no upward refit benefit from the correction;
  corrected fit measured would be 8/8). Implementing cap 0.88
  Python+Rust, then score half runs once via full calibration.
- Task A checkpoint 3 final: score half run once (full calibration
  log calibration-stereo-split.log, absent failures 0). Stereo
  lossless PASS score stated 0.863 vs measured 1.00 n=8 coverage
  1.0 calibrated-on-fixtures (lossless class only); shared-
  fabricated unscorable parks uncalibrated; loudness calibrated;
  naming parks (score 0.776 vs 1.00 outside +-0.15), tempo/
  melody/sections/separation/picture park score n<8. Targeted
  28 tests OK, cargo 42 OK, full Python suite 184 OK (exit 0,
  log full-suite-stereo-split.log). Report STEREO-SPLIT-REPORT.md.
  Producer proof stays uncalibrated; no commit/push/release/
  seed/training/claim upgrade. Next gate: score-n fixture
  expansion + naming fit-half recalibration.
- Task A fixture-expansion checkpoint 1 (2026-12-17): rollback
  `rollback-fixture-expansion/` (tar+sha256 749 files+git status)
  before edits. Plan `FIXTURE-EXPANSION-PLAN.md` hashed before
  fitting (see .sha256 beside it): field fixtures to score n>=8,
  naming-kind score n=8/kind, naming edge-shift delta in
  {0..0.05} fitted on fit half only by predeclared rule, score
  untouched until delta recorded. /tmp tmpfs full (unrelated);
  TMPDIR under workspace for all runs. Local only.
- Task A fixture-expansion checkpoint 2: fit half run once
  (fit-naming.log, exit 0, score fixtures not generated).
  Fit naming n=45, measured 0.9778, stated at delta 0 = 0.7669;
  no delta in {0..0.05} reaches measured-0.10 (delta 0.05 stated
  0.8160, diff -0.1618, still outside +-0.15 on fit itself).
  Cap binds: delta = 0.05 per predeclared rule, recorded BEFORE
  implementing delta value and BEFORE any score run. Margin law
  at 0.05: edge 0.75, dense-bass edge 0.70/cap 0.80, caps <=0.95.
- Task A fixture-expansion checkpoint 3: first full calibration
  run killed by service restart (SIGTERM, 410 s, log partial to
  old-fixture tone330; expanded/kind score fixtures not reached).
  No code/constant change; rerunning identical calibration,
  interrupted log kept as calibration-fixture-expansion-interrupted.log.
- Task A fixture-expansion checkpoint 4 final: calibration
  rerun exit 0, absent failures 0, scatter 365 rows. Score n>=8
  all fields/kinds. Calibrated: loudness/tempo/melody/sections/
  separation/picture/naming/drum/rumble/sparse/stereo-lossless.
  Parked: fan/frying/rain/scratch (outside +-0.15), shared
  stereo unscorable. Bar (d) PARTIAL, no rescue/retune, score
  rows burned. Targeted 30 OK, cargo 43 OK, full Python 186 OK
  (830.7 s), app gate PASS 13 stages, gate_step6 PASS. Report
  FIXTURE-EXPANSION-REPORT.md. Producer proof uncalibrated; no
  commit/push/release/seed/training/claim upgrade. Next gate:
  per-kind margin redesign or harder kind fixtures, fresh plan
  + fresh score parameters.
