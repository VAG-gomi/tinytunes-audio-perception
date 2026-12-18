# Blind naming manifest — stage report (STOP at hash, before seed)

**Date:** 2026-12-17 · **Manifest sha256:**
`abfee5de74f0e8a1abeb662e8181ad0f22b6dea41670963043f31917092288d6`
Twin: Modder v4 governs, v5 crucible shadow (`TWIN-JOURNAL.md`).
All bars must pass, no rescue. No audio download/draw/seed/training/
push/release/claim in this stage. Proof stays `tuned-on-known /
calibrated-on-fixtures` (+U31 debt); v0.28.2.0 zip+SHA no APK
unchanged; CORA waits. Blind naming remains FAIL-known (pilot 2/6,
corpus seed7 5/24, FIX2/FIX3 failed bars).

## What was built (reproducible)

- `build_manifest.py` → `MANIFEST.json` (deterministic, no
  timestamps/absolute paths; `--check` PASS, byte-identical rebuild;
  pinned source-file hashes inside, so any source change changes
  the manifest hash).
- `programme.py` skeleton: `--smoke` PASS 10/10 invariants (exit 0,
  touches no audio/seed/labels); pool/seed/draw/predict/ear/score
  and bare invocation all STOP exit 2. No draw/predictor/scorer
  logic exists to run by accident.
- Integrity checker re-run: 23/23 tests pass on synthetic fixture
  metadata (synthetic evidence: checker logic only, unwired until a
  programme adopts it via freeze).

## Design pinned in the manifest

- **Strata/counts:** 8 kinds (dog_bark 67/61 thinnest, bird_vocal
  407/197, human_speech 685/151, piano_tonal 431/87,
  guitar_plucked 775/189, drum_percussion 994/161, rain_water
  307/195, vehicle_engine 393/202 — probe pool clips/uploaders,
  upper bound, attrition unmeasured). Set A 20/stratum = 160,
  reserve B 20/stratum sealed, ear subset 24 (3/stratum, subset of
  A), calibration 8 (1/stratum, separate, never scored, burned).
  All 8 core: any stratum below minima at pool freeze = STOP +
  NOT ESTABLISHED, no smaller exam, no synthetic substitution.
- **Vocabulary:** machine output exactly one canonical token
  (8 stratum ids + UNKNOWN); other strings scored UNKNOWN + logged.
  Candidate-native names need a deterministic adapter table pinned
  in an amended manifest before seed, derived from candidate
  vocabulary only. Owner ear free naming (EN/Bangla) scored against
  sealed acceptable-name lists per stratum in the manifest.
- **Bars (all must pass):** headline ≥128/160 strict [inherited];
  per-stratum ≥14/20; identity claims 0 (incl. raw/evidence
  fields); UNKNOWN ≤24/160 and ≤6/20 per stratum, counted as
  misses; ear owner-vs-sealed ≥18/24, owner-vs-machine ≥15/24;
  hash chain complete + verified; every registry field executed-
  checked; confidence binned beside accuracy, non-gating for
  naming, gating for CORA-bound data (null >15% = confidence
  NOT ESTABLISHED).
- **Licence/disjoint/burned:** per-clip CC0/CC-BY exact strings
  only, snapshot hashed, attribution generated; Tier-A mechanical
  (required label + family subset, copied from probe); duration
  2–30 s [proposal]; no clip/recording/session/uploader shared
  with training/fixtures/calibration/ear/burned; cross-strata
  uploader exclusion; A/B uploader-disjoint; ≤5/uploader/set.
  M10 consolidation plan pinned (inventory all programmes into one
  append-only registry, counts reconciled, uninventoried =
  UNKNOWN contamination blocking affected strata) — plan only,
  not executed here.
- **Hash chain:** manifest → pool → seed → sealed labels →
  prediction → ear → score; entry hash (artifact+prev+producer)
  owner-shown at every step; prediction entry hash shown before
  ear and before any reveal; ear artifact binds answers+loudness+
  package; violation = attempt void + set burned. Bound stated:
  procedural/mechanical blindness, not cryptographic.
- **Ear/burden:** owner names first, own words, one-by-one,
  identity echo-back, no "rest are X", calibration separate,
  loudness verified per clip, no limiter-by-default. Burden:
  hash approval minutes, later one seed seconds, ear 24+8 clips
  ~30–45 min split ≤25 min sessions; zero collection.
- **Scope rulings proposed:** silence/noise OUT (U52, new hash to
  add); speech = kind/presence only, no words/identity, no
  separate voice-presence claim (U18). Grammar only after fresh
  real-bark ear-before PASS (≥9/12, ≥5/6, ≥4/6; diag-D1–D4+U09
  owed), ear before+after every gated symbol.

## Pre-seed gates (approval of this hash does NOT authorize seed)

G-a candidate binary/code+config+adapter pinned (amended hash;
identity deliberately not invented here) · G-b M10 burned
consolidation executed+reconciled · G-c fingerprint algorithm/
version pinned + positive controls pass · G-d pool built by frozen
script, checks executed+logged, counts reconciled, pool entry
hash owner-shown · G-e owner rules pass-counts-toward-CORA (I6)
and approves amended hash + interpretations; only then owner seed.

## Interpretations for owner approval (I1–I10, full text in manifest)

PASS = this candidate names these 8 Tier-A CC0/CC-BY kinds blind
≥80% with all floors/ear/chain — not universal hearing/words/
identity/confidence. FAIL = FAIL-known stands, set burned, misses
are diagnosis never tuning. Denominators fixed; acceptable-name
lists complete; scope as above; [proposal] PASS counts toward
CORA answers for these 8 kinds as naming evidence only, CORA
dataset still needs confidence + known-answer bars. Reserve B
sealed; ear subset part of A; probe counts upper-bound feasibility
only; this hash approves design only.

## Self-stress (same-agent adversarial pass, not separate-agent stress)

Attacks run before final hash; must-changes amended into the
manifest (hash above is post-amendment): (1) ear acceptable names
missed family members (banjo/duck/motorcycle/tambourine…) → lists
widened pre-seal, plain "thunder" still excluded; (2) A/B could
share uploaders → A/B uploader-disjoint; (3) identity claim could
hide in raw_output → definition covers token+raw+evidence;
(4) all-null confidence dodges bins → null cap for confidence
verdict; (5) adapter could be tuned on material → vocabulary-only
derivation rule; (6) ear-subset-of-A vs disjointness contradiction
in roadmap → resolved as subset-of-A, disjoint from B/calibration
(I8). Standing bounds: candidate unpinned, M10/fingerprint/pool
unexecuted, blindness procedural, duration bounds proposal —
each is a named gate, none silently upgraded. A separate-agent
stress of this manifest is still recommended before owner gate if
the owner wants the usual card→stress→confirm sequence.

## Next gate

Owner (later): approve/amend/stop hash + I1–I10. Then G-a..G-e
under amended hash, then owner seed. Nothing else authorized.
Rollback: delete `manifest/`; nothing references it.
