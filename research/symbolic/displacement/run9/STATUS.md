# Run-9 displacement fix — status (2026-12-16)

## Verdict
Implementation complete **to the manifest gate only**. No seed, no draw,
no admission/probe/holdout/ear run. No pass/proof claimed.
Manifest v5 SHA-256:
`66a83b08e5ea828bc3ba10a0da88aaf1ed921f7964e090f7cfe4421fbdb5f064`

## Why
Owner confirmed diagnosis+fix card (D1 min-gate, D2 filters in gate,
D3 corrections+tightenings, D4 confirm). Run 8 failed: headline passed,
bark/bass/padded floors collapsed under a trained arbiter that was never
the designed accounting, plus three construction-flawed instruments.

## What was built (workspace only, new `run9/`, run8 untouched)
- `fixlib.py` — min-gate jurisdiction arbiter, gate table all 16 families,
  hard-pair vetoes, NLL single-global calibration, balance estimator v2
  (absolute core−bed, cap, sentinel=coverage loss), onset v2, padding
  detector, surface estimator, corrected filter metric + gain floor 0.75,
  learned balance-preserved target, cross-surface tightened kept,
  cross-family ablation donors, ear UNKNOWN credit cap, 128 unique
  invented trace variants, confusion matrix, proper inseparable count.
- `programme.py` — orchestration; refuses to draw without owner-approved
  manifest hash + owner seed (verified: exits STOP, no draw).
- `base.py` — run8 programme copied as library, globals repointed to run9,
  seed gated by env, recon picture exposed; generator/bundle unchanged.
- `test_fix.py` — 27/27 pre-seed unit/smoke tests pass (synthetic fixtures,
  smoke not proof). Smoke caught a real balance flaw (constant core bin
  never active vs own-bin floor); estimator fixed and retested.
- `MANIFEST-v5.json` + `build_manifest.py` — bars unchanged + D3
  tightenings, gate table, burned list incl. seed-8 holdout, code hashes,
  interpretations I9–I14 for owner approval, arithmetic checked.

## What it means / does not mean
The designed accounting now exists in code and its instruments are
repaired. Nothing is proven: gate attainability (bark +13, bass +6,
padded +13, high-conf misses 86→≤10 with UNKNOWN slack 22) is unproven
until admission probe. Proof stays `tuned-on-known`; GitHub v0.28.2.0
unchanged (repo git-status hashes identical to stress-test baseline:
`57f1588a…`, `fc990a7a…`); no commit/push/release/APK; CORA waits.

## NOT authorized
Seed/draw/admission/holdout/ear before owner approves manifest hash and
gives seed; tuning on any burned set; bar changes; repo changes; CORA.

## Next gate (exact)
1. Owner approves MANIFEST-v5 hash `66a83b08…` (and interpretations
   I9–I14, or amends).
2. Owner gives one seed. Plain why: your number comes after the manifest
   hash so the draw cannot be chosen to suit the method; no seed is
   luckier than another, and searching for a seed that passes would
   destroy the proof.
3. Then sweep → calibration thresholds frozen → admission probe with
   locks (bark/bass ≥8/16, padded ≥40/64, monotonicity ≥80%); probe
   fail stops with holdout unspent.

Update 2026-12-16 execution: owner approved manifest v5 + I9-I14 and explicitly delegated seed picking to Muse ("simulate corrective seed number your favourite number because i picked too much i want you to try this time"). MUSE-PICKED seed 19 declared before any draw, no seed searching/simulating outcomes. DEVIATION: owner-independent seed proof weakened; do not claim owner-seed independence. Manifest hash before seed, sealed holdout, no tuning after scoring, burned excluded still hold.
Mechanical repair 2026-12-16: first execution crashed NameError SR before any case produced (SR/BIN swallowed by comment in base.py line 7). Restored SR=44100 and BIN path exactly as run8; no method/bar/range/seed change; same seed 19 rerun. Code hash in FREEZE.json/report will differ from manifest code hash by this repair — deviation recorded, not hidden.
Result 2026-12-16 seed19: STOP probe holdout unspent. Admission 48/256, bark 5/16, bass 16/16, padded 15/64, monotonicity 76.6%, inseparable 0, trained comparator 244/256. REPORT.md/REPORT.json/PROBE.json/ADMISSION-EVIDENCE.json. Mini dependency gate therefore stops mini training. Next: diagnosis/fix card owner ruling; no tuning under this manifest.

Diagnosis+fix card 2026-12-16 (owner ordered, card only): GATE-DIAGNOSIS-AND-FIX-CARD.md + stress test 41/60 CONFIRM WITH AMENDMENTS, must-changes amended. Mechanical diagnosis: calibration self-score 48/256 = admission; 16/57 gate predicates wrong-direction on calibration; min-conjunction over midpoint thresholds + common harm channel cap + uncalibrated cross-family min-score winner (wrong 115 > UNKNOWN 93); bass passes by extreme separability; padded surface best, not root; balance probe first-64 families1-4 only, plant flawed fam1; synthetic smoke assumed false directions. Recommendation Option B merged jurisdiction/veto+defining floor, mini decides inside allowed set. No implementation/tuning/draw/holdout/mini training authorized; owner D1 option, D2 seed provenance, D3 confirm manifest-build-only pending.

Card v2 B+ + E + F 2026-12-16 (owner confirmed architecture, card only): GATE-DIAGNOSIS-AND-FIX-CARD.md amended to v2 + GATE-DIAGNOSIS-AND-FIX-CARD-V2-STRESS-TEST.md 38/60 CONFIRM WITH AMENDMENTS, V2-M1–M8 amended. B+ 8 pair-jurisdiction 3-way (A/B/neither) mini specialists + global combiner/calibration; E teacher distillation (244/256 recipe retrained fresh calibration only) into predicates, split-half sign/AUC + per-surface guard + common-channel ban, seed-19 regression only excluded training/proof; F split-conformal UNKNOWN, alpha grid frozen, exchangeability bound named (holdout extrapolation), measured coverage bar. Run9+mini merged one programme, mini run9_dependency explicitly amended; ablation arms pair-only/global/laws-floor/no-distill/no-conformal/YAMNet/rules with margins; bars/locks carried, NEW conformal/pair bars labelled; layout train2048/combiner-cal1024/law384/admission512/holdout512/ear16. No implementation/training/draw/holdout authorized. Owner D1 seed provenance (owner-given recommended), D2 confirm build manifest only stop at hash.
