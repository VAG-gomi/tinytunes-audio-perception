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
