# Run-9 displacement programme — report (2026-12-16)

Verdict: **STOP probe (holdout unspent)**. No ear package; holdout never produced/scored.

Seed deviation lead: owner approved manifest v5 `66a83b08…` + I9-I14 and explicitly delegated seed picking to Muse. **MUSE-PICKED seed 19**, declared before draw, no seed searching/simulating outcomes. Owner-independent seed proof weakened; do not claim owner-seed independence. Manifest hash before seed, sealed holdout, no tuning after scoring, burned excluded still hold.
Mechanical repair: first execution crashed NameError SR before any case produced (SR/BIN swallowed by comment); restored SR=44100/BIN exactly as run8, same seed rerun; code hash differs from manifest by this repair.

## Probe actuals vs locks
- Admission story **48/256** (lock >=144) FAIL
- Bark family5 **5/16** (lock >=8) FAIL; bass family12 **16/16** PASS
- Padded-codec **15/64** (lock >=40) FAIL
- Balance monotonicity **76.6%** n=64 (lock >=80%) FAIL
- Inseparable families **0** PASS
- Per-family admission: 1:0 2:9 3:3 4:4 5:5 6:0 7:0 8:0 9:0 10:0 11:0 12:16 13:4 14:7 15:0 16:0 (each /16)
- Trained comparator admission **244/256** (reported comparator, never candidate)
- Temperature 0.2, calibration NLL 2.096
- Sweep produce 544.9 s

Meaning bounded: channels carry strong information (trained comparator 244/256) while designed min-gate scored 48/256 — gate threshold derivation/accounting as implemented failed admission, not evidence channels are useless. No tuning on this admission material under this manifest; new selection/fix needs new card/manifest + owner ruling. Proof stays `tuned-on-known`; no blind/real/identity/CORA claim. Workspace only, no repo push/release.
