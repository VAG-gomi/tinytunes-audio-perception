# TinyTunes mini-AI hybrid programme report

Verdict: **STOP**
Manifest: `baa2b18515e34f216827b9a851292761a981af63888eb254b03117268cac1b18`
Seed: 91 (Muse-picked seed 91 by owner delegation; DEVIATION owner-independent seed proof weakened)
Proof state: tuned-on-known; identity UNKNOWN-identity

## Deviations / bounds
- dependency gate checked before any draw (stronger stop; seed unused if it triggers)
- law witness thresholds frozen in code from structural channel semantics, hashed in FREEZE.json
- law-pair boundary ranges = sweep/holdout gap where one exists; families 8/10 reuse sweep range
- NLL temperature fitted on calibration split post-masking (in-sample bound)
- gate-score summary features (max/margin) instead of 16 per-family gate scores, to fit input budget
- generic shadow group excluded entirely, never a vote
- echo excluded from veto/demotion/training/inputs

## STOP
run9 dependency gate: run9 admission locks failed or incomplete; hybrid training STOP, holdout unspent, no channel substitution
Holdout unspent.

Full machine record: REPORT.json beside this file.
