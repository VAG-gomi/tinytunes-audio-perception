# Blind pool metadata probe — report (metadata only, hash stop)

**Date:** 2026-12-17 · G1 amendment M6 (metadata-only probe first).
No audio download/acquisition, no seed, no draw, no training, no
push/release/claim. Owner collection burden: zero. Twin: Modder v4
governs, v5 crucible shadow. Bars unchanged: headline ≥80% strict
[inherited]; per-kind floor ≥14/20, UNKNOWN ≤15%, ear ≥18/24 +
≥15/24 [proposals, roadmap §4]. Proof stays `tuned-on-known /
calibrated-on-fixtures` (+U31 debt); v0.28.2.0 unchanged; CORA waits.

## Method (mechanical, reproducible: `probe.py` → `counts.json`)

Source: already-local FSD50K metadata + ground truth (51,197 clips;
zip sha256 in counts.json, matching real-bark probe). No network.
Tier-A assigned mechanically only (M5): required label present AND
every label inside the stratum family set — any cross-family label
excludes. Licence per-clip CC0/CC-BY only. Burned exclusion executed:
91 source IDs + 70 uploaders from real-bark acquisition registry
(incl. near-duplicate quarantined) excluded by ID **and** uploader;
then cross-strata uploader exclusion (M2, deterministic order).
Minima [proposal]: pool ≥40/kind (20 set A + 20 reserve B),
≥16 uploaders/kind.

## Counts after all exclusions (OBSERVED)

| Stratum [proposal] | Tier-A | CC0/CC-BY | After burned+cross excl. | Uploaders | CC0/CC-BY split | Minima |
|---|---:|---:|---:|---:|---|---|
| dog_bark | 459 | 188 | **67** | 61 | 41/26 | PASS (thinnest) |
| bird_vocal | 539 | 443 | 407 | 197 | 176/231 | PASS |
| human_speech | 1428 | 1173 | 685 | 151 | 321/364 | PASS |
| piano_tonal | 826 | 701 | 431 | 87 | 170/261 | PASS |
| guitar_plucked | 1871 | 1493 | 775 | 189 | 405/370 | PASS |
| drum_percussion | 1225 | 1132 | 994 | 161 | 364/630 | PASS |
| rain_water | 509 | 447 | 307 | 195 | 164/143 | PASS |
| vehicle_engine | 622 | 525 | 393 | 202 | 261/132 | PASS |

**8/8 kinds meet minima.** Thinnest margin dog_bark (67 vs 40)
because strict burned-uploader exclusion removes most bark uploaders
(real-bark pool drew from the same source) — still 1.7× minima.
Drum pool max-uploader share 0.426: the ≤25% cap binds at draw
selection, not pool existence; 161 uploaders make a capped draw
feasible. No stratum is NOT ESTABLISHED at metadata level.

## Bounds (counts are an upper bound, not admission)

- Duration absent from clips_info; duration/privacy/description/
  modifier-text attrition unmeasured (real-bark precedent: material
  attrition). Dog_bark margin absorbs some, not unlimited, attrition.
- Burned registry not yet consolidated across all programmes (M10):
  pilot/corpus-blind/FIX2/FIX3/seed-11/seed-62 material is largely
  synthetic/rendered, but any FSD50K-sourced burned clip outside the
  real-bark registry is UNKNOWN contamination until inventoried.
  Pool freeze is blocked on that inventory for affected strata.
- Near-duplicate screen needs audio fingerprints (M1 positive
  controls) — cannot run metadata-only; same-recording crops from
  different uploaders would not be caught here.
- Strata + acceptable-name mapping are proposals: candidate naming
  vocabulary is not yet pinned (M8), speech/noise/silence scope
  (U52) and voice-presence (U18) not ruled. If the frozen candidate
  cannot output these kind names, strata must be remapped before
  manifest approval — never after scoring.
- Feasibility ≠ naming truth. Blind naming remains FAIL-known
  (pilot 2/6, seed7 5/24); this probe earns no performance claim.

## Manifest / hash-chain plan — STOPPED AT HASH

Stage manifest (to be owner-approved later, nothing asked now)
must pin: strata + sealed acceptable-name mapping, candidate
binary/code + config hash, producer fingerprint incl. integrity
library + fingerprint algorithm/version, bars with provenance,
attempt budget (one per frozen candidate), pass-counts-toward-CORA
ruling **before** run, uploader cap, near-dup thresholds, licence
strings, checker identity per field. Chain (entry hash owner-shown
at each step, M4): 1 manifest → 2 pool registry (per-clip source/
licence/uploader/fingerprint/tier + disjointness log, counts
reconciled) → 3 owner seed → deterministic draw, anonymized list
hash → 4 sealed labels hash → 5 predictions hash owner-shown
before any reveal → 6 ear subset (answers+loudness+package hash,
M7) → 7 score/reveal, report + burned update. Out-of-order/
duplicate/mismatch = attempt void, set burned anyway.

**Stop point reached:** this probe + manifest plan hashed
(see STATUS CP5). Next gate (owner, later): confirm/amend/stop
G0+G1 and strata/bars; then M10 burned inventory + manifest build
stopped at its hash — still no acquisition, seed, or draw until
that hash is approved. Grammar still only after fresh ear-before
pass (≥9/12, ≥5/6, ≥4/6); diag-D1–D4 + U09 gate that.

**Conversion log (v5):** signal = blind FAIL-known + pool existence
unknown → action = metadata probe → delta = 8/8 strata feasible at
metadata level, dog_bark named thinnest. **Correction carry:** do
not cite these counts as admission or naming evidence; attrition
and M10 inventory can still kill a stratum, honestly.
