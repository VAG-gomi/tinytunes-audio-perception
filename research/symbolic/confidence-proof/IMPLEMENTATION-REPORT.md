# Confidence/proof stage-2 implementation report

Date: 2026-12-17. Local only in `tinytunes-connections-clean`;
no commit/push/release/seed/training claim. D6 N1 adopted:
direct-discard fields UNKNOWN under unknown discards, indirect
capped 0.85 + basis token. Rollback snapshot:
`rollback-snapshot/tree-before.tgz` + sha256 manifest.

## Implemented

- Python: confidence matrix null UNKNOWN/basis_token/caps,
  silence/DC measured basis, tempo support, melody/sections/
  separation/picture/stereo honesty, antiphase mono UNKNOWN;
  naming margin every name (edge ≤0.75, decisive gap ≥0.10),
  content_confidence null behind gates; proof estimated/unknown
  + tensor_proof_details_json; connections v2 per-subfield
  grade/grade_detail/weakest headline; schema v2 writers.
- Consumers: ML fixed-8 confidence + confidence_unknown_mask
  iff null, old v1 historical mask-unknown, eye UNKNOWN render,
  API/client/TS/app/android schema v2 + tempo support.
- Rust parity: confidence matrix, naming margin/content,
  ML mask/proof metadata, connections v2 grades, eye UNKNOWN,
  schema v2. Antiphase naming Python-door only, stated.
- Calibration expansion + sparse-click DC misread fix
  (steady-RMS condition, Python+Rust).

## Tests / evidence

- Python targeted 47 tests OK; full suite 173 tests, 8 failures
  all stale v1/floor expectations, updated to v2 and rerun OK
  (discards 6, CLI/stdio/tempo 3, full-setup 1).
- Cargo test 41 passed. Gate step6 PASS (release binary).
  App gate PASS 13 stages.
- Confidence parity Python=Rust exact on empty/silent/
  fallback/mono/DC fixtures; naming parity tone/silence/noise/
  DC/bass exact.
- Calibration expanded run absent failures 0; table in
  `docs/confidence-calibration.md`, log
  `confidence-proof/calibration-stage2.log`.

## Bars verdict — NOT all pass, no rescue

Stage-2 plan §7: matrix/naming/proof/null-mask/D6/tempo/
parity/schema/docs largely pass as tested. Failures/bounds:

1. Calibration bar 2: stereo_space stated 0.581 vs measured
   1.00 (n=8 fabricated, coverage 1.0) outside ±0.15; parked
   `uncalibrated`, not constant-tuned. Other fields within
   ±0.15, coverage 1.0, n floors met.
2. Fit/score: pooled regression, not split-scored; producer
   proof stays `uncalibrated` for all numeric confidence.
3. Door parity: android static contract only, no device run;
   TS no typecheck script (node start only, app gate passed).
4. Runtime baseline before/after not measured; no runtime claim.
5. Measurement drift: no byte-diff harness run; changes scoped
   to labelling/schema/support/mask plus DC-confidence guard.

Proof stays tuned-on-known / uncalibrated confidence;
published v0.28.2.0 unchanged; CORA waits.
