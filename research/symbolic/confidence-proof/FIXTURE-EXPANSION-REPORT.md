# Task A — fixture expansion + naming fit-only recalibration report

Date: 2026-12-17. Local only in `tinytunes-connections-clean`;
no commit/push/release/seed/training/claim upgrade. Plan
`FIXTURE-EXPANSION-PLAN.md` sha256
e266352d1ceec8d06d6951c527265a73817f71f57e278ffc044c2f8b412626ca
fixed before fitting. Rollback `rollback-fixture-expansion/`.

## Achieved

- Fixture expansion: existing fixtures/splits unchanged; 28 new
  field fixtures (tones/clicks/steps/noise, explicit fit/score,
  matched families) + 84 naming-kind fixtures (7 kinds × 12,
  fit 4 / score 8 per kind, audio-samples door). Every scored
  field now score n≥8; every naming kind score n=8. Naming min
  score n in algebra raised 4 → 8.
- Naming recalibration fit-only: single edge-shift δ in
  `scaled(edge+δ, min(cap+δ,0.95), margin)`, mixed 0.50 fixed,
  antiphase edge shifted (Python door), basis names the fit.
  Fit run touched fit rows only (score kind samples never
  generated): n=45, measured 0.978, stated 0.767 at δ=0. No δ
  in {0.00…0.05} reached measured−0.10; cap bound at δ=0.05
  (fit stated 0.816, diff −0.162 — outside ±0.15 on fit
  itself), recorded in STATUS before implementing δ and before
  any score run. Margin law preserved: edge 0.75, dense-bass
  0.70/0.80, decisive gap ≥0.10, cap ≤0.95, unknown-discards
  caps unchanged. Python/Rust δ+basis identical.
- Stereo split unchanged and re-scored in the same run:
  lossless calibrated, shared-fabricated unscorable parks.

## Bars (plan §5) — exact verdicts

- (a) plan hashed before fit: PASS.
- (b) δ fit-only by predeclared rule, recorded before score:
  PASS (cap-bound δ=0.05; fit-naming.log).
- (c) score n≥8 every field and naming kind: PASS (tempo 8,
  sections 8, melody 9, picture 10, separation 11, loudness 28,
  naming 15, stereo lossless 8, kinds 8 each).
- (d) disposition score-only ±0.15/coverage/absent: PARTIAL —
  absent failures 0, coverage 1.0 everywhere; calibrated:
  loudness, tempo, melody, sections, separation, picture,
  naming (0.827/0.933), drum, rumble, sparse, stereo lossless.
  Parked uncalibrated: fan (0.824/1.00), frying (0.79/1.00),
  rain (0.79/1.00), scratch (0.79/1.00), shared-fabricated
  stereo (unscorable). Bar as a whole does NOT pass; no rescue,
  no retune on score rows (burned).
- (e) margin law at δ=0.05 asserted both languages: PASS.
- (f) Python/Rust parity hand-computed (dense-bass decisive
  0.80, tonal-layered 0.85, voice-like cap 0.95, basis
  +0.05): PASS (unit tests both languages; gate_step6
  confidence exact PASS; app naming matches CLI exactly).
- (g) suites: targeted 30 tests OK; cargo 43 passed; full
  Python suite 186 tests OK (830.7 s, exit 0); app gate PASS
  13 stages; gate_step6 PASS. Logs in confidence-proof.
- (h) docs/STATUS/report: PASS (calibration doc table, repo
  STATUS, this report); producer proof_state stays
  uncalibrated, no claim upgrade.

## Honest failures / bounds

The four parked kinds are named via HF/noise routes at
near-uniform stated ≈0.79 vs synthetic measured 1.00 —
underconfident on designer-known fixtures; δ cap (edge ≤0.75
law) cannot close it, and closing it by raising stated
confidence would worsen blind overconfidence (pilot 2/6).
First full calibration attempt was killed by a service restart
(SIGTERM 410 s, before expanded/kind score fixtures); identical
rerun, interrupted log kept, no code/constant change between.
`/tmp` tmpfs was full from unrelated work at start; TMPDIR
under workspace used throughout. Synthetic fixtures, not
blind/real-song/encoder truth; naming tuned-on-known
unchanged; published v0.28.2.0 unchanged; CORA waits.

## Files changed (local, uncommitted)

- ministries/naming.py (NAMING_EDGE_SHIFT=0.05, scaled/antiphase/basis)
- rust/tinytunes-core/src/step6.rs (δ parity + basis + test)
- research/tools/confidence_calibration.py (expanded fixtures,
  naming-kind groups, naming min-n 8)
- tests/test_confidence_consumers.py (min-n + margin-law tests)
- docs/confidence-calibration.md, STATUS.md (repo)
- confidence-proof/: plan+sha256, fit_naming.py, fit-naming.log,
  calibration-fixture-expansion.log (+interrupted), targeted/
  cargo/app-gate/gate-step6/full-suite logs, this report,
  STATUS checkpoints, rollback-fixture-expansion/

## Next gate

Per-kind margin redesign (HF/noise route margin saturates at
stated ≈0.79 regardless of evidence) or harder kind fixtures,
under a fresh plan with fresh score parameters — current score
rows burned, no tuning on them. Encoder ground truth before
shared stereo can earn anything; per-field producer
proof_state wording remains a separate owner-gated decision.
