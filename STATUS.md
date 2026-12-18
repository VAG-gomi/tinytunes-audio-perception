> **Superseded as current state:** this file is dated history ("local only, uncommitted" lines predate the 2026-12-18 backup push). Live state: [CURRENT.md](CURRENT.md). Proof table: [PROOF.md](PROOF.md).

# TinyTunes status — fixture expansion + naming fit recalibration (2026-12-17)

Local only, uncommitted; no seed/training/push/release/claim
upgrade. Plan hashed before fitting (workspace confidence-proof
FIXTURE-EXPANSION-PLAN.md). Every scored field score n>=8 and
every naming kind score n=8. Naming edge-shift delta=0.05
fitted on fit half only (fit n=45, measured 0.978, stated
0.767 at delta 0; cap bound, fit stated 0.816 still outside
+-0.15), recorded before score run; margin law edge<=0.75,
gap>=0.10, cap<=0.95, Python/Rust parity. Score: loudness/
tempo/melody/sections/separation/picture/naming/drum/rumble/
sparse/stereo-lossless calibrated-on-fixtures; fan/frying/
rain/scratch park uncalibrated (stated ~0.79-0.82 vs measured
1.00, HF/noise-route underconfidence on synthetic fixtures);
shared stereo unscorable parks. Absent failures 0. Targeted
30 OK, cargo 43 OK, full Python 186 OK, app gate PASS,
gate_step6 PASS. Producer proof_state stays uncalibrated;
published v0.28.2.0 unchanged; CORA waits. Detail:
docs/confidence-calibration.md. Next gate: per-kind margin
redesign or harder kind fixtures under fresh plan/fresh score
parameters (current score rows burned).

# TinyTunes status — stereo calibration + fit/score split (2026-12-17)

Task A local only, no commit/push/release. Plan hashed before
fitting (workspace confidence-proof STEREO-CALIBRATION-PLAN.md
sha256 659d271b…). Stereo lossless cap 0.88 fitted on fit half
only; score half stated 0.863 vs measured 1.00, n=8, coverage
1.0, absent failures 0 → calibrated-on-fixtures for the
lossless class only. Shared/AAC/no-joint fabricated shapes are
unscorable (no encoder ground truth) and park uncalibrated;
basis names the class. Disposition now score-half only:
loudness also calibrated; naming parks (score 0.776 vs 1.00,
outside ±0.15), tempo/melody/sections/separation/picture park
(score n<8). Producer proof_state stays uncalibrated; no
blind/ear/claim upgrade. Detail: docs/confidence-calibration.md.

---
# TinyTunes status — confidence/proof stage 2, consumers (2026-12-17)

Consumer scope only (ml_export, eye, API, client, TS, app,
android, docs, tests, calibration); core confidence/naming/
proof/connections/Rust producers are a separate scope and
must land the same contract for door parity.  Consumers now:
schema `tinytunes.audio-perception/v2` +
`tinytunes.proof-state/v2` at API/app/android doors, null
confidence rendered/stored as UNKNOWN (never 0.0), ML v3
fixed-8 confidence + `confidence_unknown_mask` (naming slot
always present, `naming_run` distinguishes not-run), old v1
JSON/.ttml historical mask-unknown, calibration scoring with
evidence-present/absent denominator law and absent-failure
table.  No calibrated/blind/ear claim is earned by the
consumer change alone; disposition awaits a post-fix
calibration run.  Workspace only: no commit/push/release.

---
# TinyTunes status — connections/v1 output fields (workspace branch, 2026-12-16)

## Verdict
PASS as written for output-fields sub-card v3, workspace only, on branch
`connections-v1` from baseline `fdf622f`. Not pushed, not released, no
version bump. GitHub main remains v0.28.2.0. Proof_state remains
`tuned-on-known`; this earns no naming, blind, real-arm, or CORA claim.
Bounds on that PASS (writing correction 2026-12-17, audit B17): full
Python suite was not rerun end-to-end after the final one-line fix
(156 tests with 1 error, then the fixed test + connections tests 10/10);
Python/Rust parity is fixture-scoped, not whole-surface; the memory
comparison that passes is against existing-ministries footprint, while
the core-only streaming comparison exceeds +20% (named below).

## Why / what changed
Owner confirmed clean baseline, workspace only, then approved processing
the clean clone. Added opt-in `--connections[=all|formant,independence,
lattice,split,phase,stereo]` (CLI, stdio, API, Rust mode, TS types)
emitting additive `connections` schema `tinytunes.connections/v1`:
formant_track, independence (new measurement, labelled), lattice_track,
split_spectra, picture_phase, stereo_fine. Null = UNKNOWN, coverage and
merged unknown_spans per field, whole-field size-cap omission only.
Frozen constants: docs/connections-schema.md (algorithm_sha256 in producer).
Decoders, naming, NPC, ml_export untouched; live FIX3 tree untouched.

## Actuals (measured, not only cap compliance)
Size total: Kun 30 s 11.08 KB/s, Weight 30 s segment 11.21 KB/s,
synthetic 10 s 11.33 KB/s (cap 20). Per-field KB/s Kun/Weight/synthetic:
formant .94/.96/.90, independence .35/.35/.36, lattice 1.50/1.50/1.56,
split 4.11/4.10/4.18, phase 4.07/4.19/4.26, stereo .15/.15/.18.
Runtime CLI core baseline -> +connections: Kun 55.57 -> 76.41 s (+37%),
Weight 45.87 -> 52.19 s (+14%; cap +50%). Per-field compute sec
Kun/Weight/synthetic: formant 1.54/2.07/.73, independence 1.48/2.09/.76,
lattice 2.53/3.59/1.14, split .04/.07/.02, phase 2.22/3.01/.97,
stereo .76/1.11/.31, all 8.59/12.04/3.91; largest single field
(lattice) is <8% of same-file CLI baseline (re-card bar +30%).
Memory: API full-default ministries footprint Kun 30 s 224.0 MB peak RSS
-> 228.1 MB with connections (+1.8%, cap +20% beyond existing ministries).
Bound: core-only CLI baseline is streaming (Kun 65.4 MB, Weight 44.1 MB)
while connections decode whole mono+stereo views (219.2/231.4 MB);
that core-only comparison exceeds +20% and is named, not hidden.

## Verification
Python connections tests 9/9; API+connections 18/18 after final wiring.
Full Python suite: 156 tests, 1 error (test namespace lacked new
`connections` attribute); fixed with getattr and that test + connections
tests rerun 10/10 — full suite not rerun end-to-end after the one-line fix.
Rust cargo test 41/41 (32 existing + 9 connections). Python/Rust parity:
13-fixture harness byte-identical compact JSON; independently rechecked
2 s harmonic fixture byte-identical after algorithm-hash update.
Connections-off literal stdout byte-identical to baseline worktree on
synthetic stereo WAV; Kun/Weight 30 s off-vs-on-minus-connections parsed
JSON equal (literal baseline bytes not rerun on those two files).

## Deviations / bounds
- Phase frame known threshold is >=1 coherent bin (schema amended and
  algorithm hash updated in Python+Rust); >=32 made pure tones coverage 0.
- Rust picture_rows rounds dB ties-even to match Python oracle; crate's
  pre-existing picture_row rounds half-away (exact .05 dB boundary only).
- Rust binary sanitises f32 input (clamp +-4, non-finite -> 0) as all modes.
- Rust library requested is string-only; CLI also accepts lone stereo .f32.
- Weight actuals use existing 30 s original segment file
  weight-seg50-80-original.wav, not the full song.
- Float rounding-boundary flips possible in principle; none in fixtures.
- TS checked with node --check only; no TS build exists in repo.

## NOT authorized / next
No push, release, version bump, APK, prototype stage-0, sub-tool
consumption, naming change, or CORA work is authorized by this branch.
Next is owner ruling: confirm displacement prototype card v8 stage-0,
amend, or stop. Connections fields alone prove no displacement story.

---
# TinyTunes status — v0.28.2.0 blind-pilot naming fix (2026-12-14)

## Why
The owner-run 6-clip blind naming pilot failed its locked bar
(>=5/6 texture matches): 2/6 strict, 3/6 generous, zero identity
claims. Rain and frying were named "sparse events in silence" at
0.9 confidence; drum and scratching fell into generic "mixed
sound". Crest factor was measuring peak-vs-average, not
sparseness, and per-name confidence constants hid boundary
distance.

## What changed
- Duty-cycle features in naming (Python + Rust): quiet_fraction
  (share of 10 ms envelope frames below -50 dBFS) and
  bed_level_db (10th-percentile envelope). Sparse naming now
  requires actual quiet between events, stated in evidence.
- Noise route widened by spectral flatness; percussive route
  gained a fast-onset leg. Thresholds swept on synthetic fixture
  families, 28/28 texture agreement, per-kind reported.
- Margin-aware naming confidence; sparse/mixed never above 0.75
  without duty-cycle confirmation in evidence.
- Label break: "dense bass-heavy ensemble" -> "dense bass-heavy
  sound"; "tonal ensemble with rhythmic layer" -> "tonal layered
  sound with rhythmic layer". ML vocabulary follows labels.

## What it means / does not mean
Pilot clips are burned; after the fix they read 6/6 as known
regression. That is tuned-on-known evidence, NOT blind-tested
proof. Naming proof_state stays tuned-on-known, confidence
calibrated-on-fixtures.

## NOT authorized / still owed
- Fresh 12-clip blind test (pass >=10/12, zero identity claims)
  before any blind-tested claim.
- CORA section / CORA learning and the answer dataset still wait
  for blind truth.
- No identity/instrument naming; UNKNOWN honesty unchanged.
- No APK on GitHub (owner ruling): release is zip + SHA only.

## Next
Owner supplies fresh shuffled clips for the 12-clip blind test
when ready; predictions hashed before reveal, same protocol
(docs/blind-naming-protocol.md).
