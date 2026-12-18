# Mini-AI hybrid manifest — stage report (2026-12-16)

Manifest only. No mini built, no training, no draw, no admission or
holdout scoring. Stopped at hash for owner approval.

**MINI-MANIFEST.json SHA-256:**
`baa2b18515e34f216827b9a851292761a981af63888eb254b03117268cac1b18`
(rebuild via `build_mini_manifest.py` verified byte-identical twice;
JSON valid; arithmetic checks in manifest all pass.)

## Deviations / bounds first

- **Run9 dependency is live, not resolved.** Run9 manifest v5
  (`66a83b08…`) still awaits owner approve + seed; no run9 admission
  evidence exists. This manifest freezes the branch: mini training/
  admission scoring stops at the dependency gate if run9 is not
  approved/run or its admission fails; channels not admitted by run9
  are excluded by rule, never substituted; rules-only/laws-only arms
  are NOT ESTABLISHED without an admitted run9 gate and hybrid cannot
  claim beating them. Hybrid does not replace run9; seeds are separate.
- **Split sizes and MLP shape are interpretations** (M-I1/M-I2):
  calibration enlarged to 2048 so the card's parameter rule
  (params ≤ training cases/4) can hold; MLP frozen input 32 /
  hidden 8 / params 408 ≤ 512. Card froze disjointness, not sizes.
- **Identity suspended** under D2 story-only: identity forced
  UNKNOWN-identity, Law H deferred, echo ineligible, hallucination
  bar suspended (not vacuously passed).
- **Sensor n/spread UNKNOWN** (formant/independence point values);
  manifest requires stating n/spread or re-measuring on calibration
  before law admission scoring.
- **Burned registry** is a mechanism, not yet a file: registry
  assembled from named records and its hash reported at draw time
  (M-I6). Collision = excluded, scored miss.
- Echo detector unvalidated (bound), calibration unfitted, voice
  missed 3/3, hard pairs unseparated — carried from fix report,
  unchanged by this manifest.

## What is frozen

- Families/surfaces/ranges copied verbatim from run9 manifest v5;
  sweep ranges calibration/admission/law pairs, holdout ranges holdout.
- Splits disjoint: calibration 2048, admission 512 (half1 law
  admission / half2 architecture+channel selection), law pairs
  384 (6 laws × 64), holdout 512 sealed, ear 16. Denominators never
  shrink; excluded scored misses; burned sets excluded incl. seed-8
  holdout, stack/symbolic/FIX2/FIX3/pilot/ESC-50/shadow 24.
- Laws A–F all enter admission, admission decides: pooled bars
  (refusal ≥24/32, legal-keep ≥28/32, degradation ≤2/32, breadth
  ≤2.0, ablation ≥4, truth-struck ≤3/64, empty ≤2/64) plus
  split-half guard (each half refusal ≥12/16, legal-keep ≥14/16);
  cap ≤4, mirrored pairs {A,B}/{C,D}, worst-half lexicographic
  margin, tie-at-cutoff disables all tied. Law G = run9 gate rule,
  not a law. Law H deferred; echo ineligible.
- Mini: logistic floor + MLP candidate, inputs/forbidden inputs,
  channel pool + ≤32 selection, artefact tick/zizz channels, shadow
  groups + embedding ablation/exclusion rule, aggregation features,
  loudness/padding/input contract, hash-verified inputs, label-map
  validation. Strike record report-only.
- Training known-truth calibration only, masked to law-allowed set;
  NLL temperature post-masking, confidence cap 0.55+0.34×coverage
  (max 0.89); bars carried unchanged (story ≥320/512, floors,
  UNKNOWN ≤64, confidence gap ≥0.12, high-conf misses ≤10, ear
  ≥13.0/16 owner-names-first UNKNOWN ≤0.5) plus labelled hybrid
  bars (law admission, margins +32 rules/YAMNet and +16
  laws-only/mini-only separately, truth-struck/empty/jurisdiction,
  gain/padding ≤5% story).
- Admission locks/stops, runtime caps (10 s/case, 4 h, 2 GB,
  2 workers, checkpoint/resume), failure attribution (≈ = within
  8/512), rollback, promotion gate.
- File hashes: card, stress test, hunt, fix report, shadow card/
  code, label mapping, recon manifest, YAMNet weights + class map,
  run9 manifest/fixlib/programme, generator spec. Untracked/generated
  outputs excluded and named in manifest.

## Arithmetic checked

Family floors 16×15=240 (slack 80 vs 320); surface floors 4×80=320
(zero slack); forbidden+legal 2×160=320 (zero slack); UNKNOWN cap
mean 4/family under 6/family cap; MLP params 408 ≤ 512; law halves
16+16 ×2 = 64; total generated 3456 cases.

## Interpretations for owner ruling (with hash)

M-I1 split sizes · M-I2 MLP shape/params, logistic exempt ·
M-I3 input pool/selection, embedding projection budget ·
M-I4 separate law-pair material + freeze-file witness ranges ·
M-I5 runtime caps carried from run9 · M-I6 burned registry
mechanism · M-I7 ear narration template from run9 ·
M-I8 admission locks carried from run9 probe ·
M-I9 cap ≤4 + margin/tie-disable conservative reading ·
M-I10 channel admission AUC/coverage carried from run9.
Full text in manifest `interpretations_for_owner_approval`.

## Exact next gate

1. Owner approves manifest hash `baa2b185…` + interpretations
   M-I1..M-I10, or amends (amend = rehash before seed).
2. Owner gives one seed. Plain why: your number comes after the
   manifest hash so the draw cannot be chosen to suit the method;
   no seed is luckier than another, and searching for a seed that
   passes would destroy the proof.
3. Admission/training authorization is the explicit next step after
   hash approval + seed, and remains gated by run9 dependency above.
   Run9 manifest ruling is separate and still pending; mini seed and
   run9 seed are different numbers, never shared.

Verified unchanged: repo HEAD `fdf622f2e932dc28dabbce9f97eae14b2b4645d7`,
run9 manifest `66a83b08…`. Workspace only; no commit/push/release,
no CORA, no identity claim, proof stays `tuned-on-known`.
