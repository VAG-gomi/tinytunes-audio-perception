# G0+G1 — integrity fixes + licence/disjoint pool card (blind naming)

**Date:** 2026-12-17 · **Status:** CARD + bounded local integrity
library (see §7). This card authorizes **no** draw, seed,
acquisition/download, training, push, release, or claim. Owner
delegation: hold everything, parallel achievement, **zero owner
collection burden and zero owner decisions now**; gates below are
recorded for later, not asked now.
**Twin:** Modder v4 governs (baseline, task card, verification,
reversible handover); v5 crucible shadow (sealed journal, kill
criteria, conversion log, correction carry). V5 alone is not proven
default.
**Parents:** `BLIND-GRAMMAR-ROADMAP.md` §2–§5 (G0, G1),
`../UNKNOWNS-REGISTRY.md` U01/U02/U08/U38/U39/U40/U42/U45/U54
(+amendments M4/M6/M8/M11), `../LIMITATIONS-WRITING-AUDIT.md`
H5/H7/H8, M4/M7/M9. Proof stays `tuned-on-known /
calibrated-on-fixtures` (+U31 never-calibrated debt); v0.28.2.0
unchanged; CORA waits.

## 0. Sealed v5 journal (written before design)

- **Trigger → signal:** blind naming FAIL-known (pilot 2/6 strict,
  corpus-blind seed 7 5/24, FIX2/FIX3 failed bars) and the exam
  machinery itself has integrity holes (below), so even a future
  pass would not be believable until G0 lands.
- **Driving belief to counter-argue:** "Muse collects the set, so it
  is blind and burden-free." Counter: Muse is also the builder.
  Burden-free is true; blind is only true if a frozen mechanical
  procedure + owner-anchored hash chain removes the builder's
  steering after the hash.
- **Kill criteria:** any stage whose independence rests on Muse's
  good behaviour instead of a hash, frozen script, or sealed file
  shown to the owner before reveal is struck. Any bar without a
  provenance tag is struck. Any pool stratum filled by easier/
  synthetic material instead of declared NOT ESTABLISHED kills G1.
- **Conversion prescribed:** failure energy → integrity machinery
  that makes a future verdict (pass *or* fail) mechanically
  trustworthy, then grammar only on ear-grounded symbols.
  Observable delta: a prediction hash the owner has seen before any
  label reveal exists in the record.
- **Correction carry:** no new pricing layer (floor/conformal/cap/
  bridge) as headline fix without naming the audible symbol it
  serves; no synthetic evidence cited without the word synthetic in
  the same sentence (registry M5); no asserted check that code did
  not execute (audit H5).

## 1. Baseline — observed integrity defects (evidence)

Labels: OBSERVED = read in code/audit this round; INFERRED = follows
mechanically; UNKNOWN = not established.

| # | Defect | Evidence | Registry/audit |
|---|---|---|---|
| D-a | Cache/checkpoint key = audio SHA only; producer (binary/modules/config) not in key, so old/new producer channels can mix undisclosed | OBSERVED `merged-gate-mini/programme.py:652-662` cache hit iff `audio_sha256` matches; audit H7 (bundle binary changed mid-harder) | U45 |
| D-b | Freeze omits imported modules/binary | OBSERVED audit M4; story-fix freeze hashes 3 programme files + journal only (`story-fix/programme.py` freeze dump) | U45 |
| D-c | Repair guard accepts *any* post-freeze code change as "mechanical repair", overwrites REPAIR.json; would accept a scoring change | OBSERVED `story-fix/programme.py:447-452`; audit H8. Actual repair was documented; mechanism is the defect | U45/U54 |
| D-d | Burned registry = exact audio/parameter hashes only; near-duplicates (same recording, different crop/codec) not screened | OBSERVED `merged-gate-mini/programme.py:567-589` `build_registry`; audit M7 | U54 |
| D-e | Registry fields asserted, not checked: route/preview/burned-check hardcoded; supplement clips were previews contradicting registry; licence evidence hand-written | OBSERVED audit H5 (`real-bark/acquisition/acquire.py:259,261,265`); licence mix itself verified CC0/CC-BY only | U42/U39 |
| D-f | Sealed ear truth reconstructible from public durations + registry | OBSERVED audit M9 | U40/U54 |
| D-g | Acquisition code outside manifest/freeze hash coverage | OBSERVED audit L7 | U42/U45 |
| D-h | Pool counts unreconciled (admitted 84 vs 220 WAVs on disk; admitted vs candidate undistinguished) | OBSERVED audit top-20 #20 | U38/U42 |

INFERRED: until D-a…D-h are closed by executed checks, any fresh
blind draw inherits "assertion-not-check" and its verdict — pass or
fail — is not mechanically trustworthy. UNKNOWN: whether a
CC0/CC-BY Tier-A pool can fill real music/words strata at minima
(U38); G1 is designed to answer that honestly, including
NOT ESTABLISHED.

## 2. G0 — integrity fixes (design; adoption gated, §7)

Each fix is a *rule + executed check + log artefact*. A field may be
written only by the check that verified it; hand-written evidence
dicts are forbidden (D-e).

### 2.1 Producer-versioned cache/freeze keys (U45; D-a, D-b, D-g)

- **Producer fingerprint** = SHA-256 over canonical list of
  (relative path, file SHA-256) for: candidate binary, every
  imported module of the programme, config/manifest, scoring
  script, pool-builder/draw/predictor/scorer scripts, and this
  integrity library version. Freeze = producer fingerprint +
  manifest hash, recorded before seed.
- **Cache key** = SHA-256 over canonical
  `{audio_sha256, producer_fingerprint, config_sha256,
  schema_version, stage}`. Cache hit requires full key equality;
  audio-SHA-only hit is a defect, not a shortcut. Missing/empty
  producer fingerprint = refuse (raise), never default.
- **Checkpoint reuse** additionally requires the checkpoint's stored
  producer fingerprint to equal the current freeze; mismatch =
  recompute or STOP, never silent mix.
- Acquisition/pool-builder code is inside the fingerprint (D-g).

### 2.2 Repair guard (U45/U54; D-c)

- Post-freeze code change ⇒ attempt is **void unless** all of:
  (1) change is confined to a predeclared allowlist of
  non-scoring files/functions named in the manifest; (2) a
  regression suite named in the manifest passes; (3) old and new
  producer fingerprints + diff hash are appended (never
  overwritten) to a repair ledger; (4) no scored/holdout material
  had been produced, or if produced, it is burned and the attempt
  restarts under fresh manifest+seed with owner ruling.
- Default when in doubt: void + burn. "Mechanical repair" is a
  conclusion the checks earn, not a label the code applies.

### 2.3 Burned registry incl. near-duplicates (U54; D-d)

- One append-only burned registry for all programmes: every scored,
  ear-shown, calibration, audited/inspected, or revealed clip is
  entered with: audio SHA-256, source ID, recording/session ID,
  uploader ID, duration, audio fingerprint token set, programme,
  date, reason burned. Entries are never removed; corrections are
  appended superseding entries.
- Admission check (executed, logged): candidate clip is excluded if
  exact hash matches, **or** recording/session/uploader matches a
  burned/training/fixture entry, **or** near-duplicate screen
  fires: fingerprint token Jaccard ≥ threshold [proposal 0.80,
  fixed in manifest before pool freeze] **and** duration ratio
  within [proposal ±10%] — same recording different crop/codec is
  the same source. Thresholds are manifest values, not tuned after
  seeing exclusions.
- Registry self-hash (canonical entries) recorded in manifest;
  registry counts reconciled: admitted vs candidate vs excluded
  are three named sets with counts that sum (D-h).

### 2.4 Executed-check registry fields (U42; D-e, D-f)

- Every registry field carries `checked_by` (script + version) and
  `evidence_sha256` produced by that check at run time: licence
  (per-clip licence record snapshot hashed), route (actual fetch
  route + codec of delivered file, verified from file header, not
  declared), preview-vs-original (delivered file probed), burned
  check (registry query result), disjointness (query results).
  A field without executed evidence = pool admission failure.
- Sealed-label leakage guard (D-f): public/package metadata must
  not reconstruct truth — durations rounded/coarsened in any
  owner- or predictor-visible list, no stratum-ordered packaging,
  opaque shuffled IDs, stripped metadata. Predictor receives no
  filenames, source labels, or network access; fingerprint lookup
  against external databases = attempt void (roadmap §2.1).

### 2.5 Attempt/seed governance (U54)

- One attempt per frozen candidate. Fail burns the set. New attempt
  = changed candidate + fresh manifest + fresh pool partition +
  owner ruling. Muse-picked seed forbidden for the blind claim;
  owner seed after manifest hash (seconds, not collection), or a
  public-randomness beacon only with verification method stated in
  the stage card. No seed searching, no reseed, no tuning on scored
  material — ever; scored sets are burned on reveal, pass or fail.
- Pass-counts-toward-CORA ruled **before** the run (U01).

## 3. Hash chain (roadmap §2.3, made executable)

Order is fixed; each step's hash is recorded in STATUS/report **and
shown to the owner** before the next step runs (owner-visible
message is the time anchor; local timestamps prove nothing).

1. **Manifest** hash → owner approves hash + interpretations.
2. **Pool registry** hash (per-clip source/licence/uploader/
   fingerprint/tier + disjointness log) → frozen before seed.
3. **Seed** (owner, after manifest hash) → deterministic draw;
   anonymized clip-list hash recorded.
4. **Sealed labels** file hash recorded, labels unopened.
5. **Predictions**: frozen candidate on anonymized clips →
   canonical predictions file → **prediction hash shown to owner.
   No label revealed yet.**
6. **Ear subset**: owner names first, own words, before machine or
   sealed labels shown; ear answers hashed.
7. **Score/reveal**: scorer verifies sealed-labels + prediction
   hashes, frozen scoring script, report + burned-registry update;
   report hash recorded.

Chain mechanics: append-only ledger, each entry
`{stage, artifact_sha256, prev_entry_sha256, producer_fingerprint}`
with entry hash over canonical JSON; stages must occur in the order
above, each exactly once per attempt; out-of-order, duplicate, or
hash-mismatch at reveal = attempt void, reported as such, set
burned anyway (it has been seen). §7 library implements and tests
exactly this ordering/refusal logic on synthetic fixture data
(synthetic evidence only — it proves the checker, not any audio
claim).

## 4. G1 — CC0/CC-BY Tier-A disjoint pool design (U38/U39)

Design only in this card; **no acquisition/download** until a later
stage card is stressed + owner-confirmed (roadmap §5 G1).

### 4.1 Admission rules (all mechanically checked + logged)

- **Licence:** per-clip CC0 or CC-BY only in the admitted scored
  pool; per-clip licence record snapshot hashed; attribution file
  generated from registry. NC/ND/unknown-licence = private
  diagnostic outside admitted pool only, never in a scored
  denominator. Dataset-level licence claims admit nothing; the
  per-clip record does. (Real-bark precedent: FSD50K+Freesound
  CC0/CC-BY; ESC-50/UrbanSound NC excluded from admitted pool.)
- **Label tier:** Tier-A only in scored sets (U39): source label
  unambiguous for the stratum; no known multi-source/modifier
  contamination unless the stratum is defined for it (echo/layered
  ruling U09/diag-D2 still owed — recorded as gate, not decided
  here). Pre-freeze label-audit sample may be inspected by Muse;
  inspected clips are then excluded from scored pool (inspection
  burns blindness) and entered in burned registry.
- **Disjointness:** no clip/recording/session/uploader shared with
  training data, fixtures, calibration, ear sets, or any burned
  set (pilot 6, corpus-blind 24, FIX2/FIX3, seed-11/seed-62 scored,
  synthetic BEFORE-ear, real-bark ear-before sets); near-duplicate
  screen §2.3; set A / reserve set B / ear subset mutually disjoint
  at recording level. Reserve B uninspected while A informs design;
  A-informed design disclosed at G6 (roadmap §2.2), else G6 acquires
  fully fresh pool.
- **Synthetic/rendered** material in its own labelled strata, never
  fills a real denominator; rendered-music PASS-on-scored-subset
  stays exactly that size; synthetic "bark" is synthetic burst
  (rename ruling still owed, registry M2) and fills nothing real.
- **Minima or NOT ESTABLISHED:** [proposal, roadmap §2.2] 20 clips
  per kind, ≥6 kinds, target 8 (160 clips set A). A kind the pool
  cannot fill is declared NOT ESTABLISHED **before** draw and claim
  scope shrinks then; core kind unfillable = STOP, no smaller exam
  under the same claim. Speech/noise/silence scope (U52) and
  voice-presence (U18) are strata with bars or explicitly out of
  scope by owner ruling in manifest — never silently absent.
- **Counts reconciled** (D-h): candidate / admitted / excluded-by-
  reason counts published in pool report and summing exactly.

### 4.2 Pool-builder procedure (scripted, frozen before seed)

1. Query licence sources by predeclared rules (sources, queries,
   caps named in stage manifest — no hand-picking clips).
2. Mechanical filters: licence → tier → disjointness/near-dup →
   duration/quality bounds named in manifest.
3. Label-audit sample drawn by script, inspected, burned.
4. Pool registry + disjointness log + attribution written; hashes
   into chain step 2. No manual per-clip inspection after freeze.

Owner burden: zero collection. Later, priced honestly: manifest
hash approval (minutes), one seed (seconds), ear subset ~30–45 min
split ≤45 min sessions (roadmap §2.5; protocol repairs mandatory:
calibration separate/labelled/never scored, one-by-one naming,
identity echo-back, no "rest are X" default, loudness verified
per clip U53, no limiter-by-default on ear-test material).

## 5. Bars — all must pass, no rescue (provenance-tagged)

| Bar | Value | Provenance |
|---|---|---|
| Headline texture agreement, strict | ≥80% of set A | **[inherited]** gap M1 via registry M4 (U01) |
| Per-kind floor | every kind ≥14/20 (70%); no kind at zero identity-held without named cause | floor [proposal]; no-zero-cause [inherited U02/M4] |
| Identity claims | zero — exact instrument/voice/speaker identity on untaught material = FAIL | [inherited U01/U15] |
| UNKNOWN rate | ≤15% of set A, counted as misses | [proposal] |
| Ear subset owner-vs-sealed-label | ≥18/24 | [proposal values; ear-subset requirement inherited M11] |
| Ear subset owner-vs-machine | ≥15/24, reported beside | [proposal] |
| Hash chain | §3 complete, all hashes verify at reveal | mechanism [proposal]; predictions-hashed-before-reveal [inherited U01] |
| Integrity checks | §2 checks executed + logged; any asserted-not-checked field = stage FAIL | [inherited direction U42/U45/U54; values here] |
| Confidence verdict | reported separate, non-gating for naming until U03/U31 fix lands; then its bars gate CORA-bound data | [inherited roadmap §4.3] |

Ear fail = overall NOT PASS, no clip removed to rescue (M11).
Denominators never shrink. Strict scoring vs sealed acceptable-name
mapping; no post-hoc "close enough". Per-kind results + Clopper–
Pearson intervals beside headline; every miss listed (diagnosis
material, never tuning material for same-set retest).

## 6. Grammar sequencing gate (unchanged, binding)

Grammar does **not** start on a symbol the ear has not grounded.
Order: G0 integrity+decisions → G1 pool → G2 blind verdict on
current candidate (FAIL does not block ear grounding, forbids blind
claim until G6) → **G3 fresh real-bark ear-before** (new material,
repaired protocol per sibling `world-rules/real-bark/
FRESH-EAR-PROTOCOL.md`, bars [inherited] ≥9/12, ≥5/6 positives,
≥4/6 rivals, all must pass; fail = STOP, seed unspent, diagnosis,
no grammar) → G4 grammar manifest/pre-seed gates → G5 grammar
programme (roadmap §4.4 bars) → G6 fresh blind re-test → G7 gate/
CORA dataset. Bass enters only if owner re-rules beyond bark-only
**and** real bass passes its own ear-before; synthetic bass 3/3 ear
positives are synthetic evidence and ground nothing real.
Diag-D1–D4 + U09 rulings remain owed and gate G3; under zero-
decision delegation they are recorded here, not asked now.

## 7. Bounded local integrity library (this task's code)

Scope, deliberately narrow and reversible:

- New directory `blind-grammar/integrity/` only: pure-stdlib Python
  functions implementing §2.1 cache key + producer fingerprint,
  §2.3 burned/near-duplicate admission check, §3 hash-chain ledger
  ordering/verification, §4.1 pool admission/minima checker.
  No audio, no network, no draw, no seed, no programme wiring.
- Unit tests on synthetic fixture metadata (synthetic evidence:
  proves checker logic/refusals, proves nothing about audio or
  naming). All tests must pass; failures reported, not hidden.
- **Adoption gate:** existing programmes' caches/freezes (D-a…D-d)
  are *not* fixed by this library existing. A future programme
  adopts it by including it in the producer fingerprint + manifest
  and passing its tests in that programme's freeze; until then
  D-a…D-h remain open defects of the old code, named as such.
- **Rollback:** delete `blind-grammar/integrity/`; nothing else
  references it. No commit/push/release.

## 8. Verification plan for this card's deliverables

1. Integrity library tests pass (command + count recorded in
   STATUS); refutation cases included: audio-only cache key
   refused, missing producer refused, out-of-order chain refused,
   prediction-after-reveal refused, near-duplicate excluded,
   NC licence excluded, Tier-B excluded, uploader overlap excluded,
   stratum below minima → NOT ESTABLISHED (not silently dropped).
2. Separate stress test of this card (`G0-G1-STRESS-TEST.md`),
   must-changes amended into §9 below before card counts as ready
   for owner gate.
3. STATUS checkpoints + file hashes recorded; root STATUS line
   appended. No claim beyond: card + checker library exist.

## 9. Amendments after stress test

Separate stress **34/60 CONFIRM WITH EXACT AMENDMENTS**
(`G0-G1-STRESS-TEST.md`). Where this section conflicts with text
above, this section wins.

- **M1 Near-duplicate screen validation.** Fingerprint algorithm +
  version named in stage manifest and inside producer fingerprint.
  Before pool freeze, screen must pass positive controls: known
  same-recording crops/codecs from burned material fire; known
  distinct recordings do not. Fail = screen NOT ESTABLISHED, pool
  cannot freeze. Missing fingerprint tokens ⇒ admission exclusion
  `asserted-not-checked` (library fixed during stress + test).
- **M2 Uploader rules adopted.** Same uploader across strata =
  exclusion (library behaviour, now card law). Within-stratum
  uploader cap is a manifest value [proposal ≤25% of stratum];
  counts reported per stratum.
- **M3 Checker + licence pinning.** Manifest pins checker identity
  (script + version, inside producer fingerprint) for every
  `checked_by` field and the exact admitted licence strings per
  source (CC-BY-2.x or other forms admitted only by explicit
  manifest amendment with attribution note). At reveal, scorer
  re-verifies licence evidence from snapshot files on a
  script-drawn sample; mismatch = attempt void.
- **M4 Chain entry hash owner-shown.** At every chain step, and
  explicitly at prediction, the owner-shown hash is the ledger
  *entry hash* (binding artefact + prev entry + producer), not the
  artefact hash alone; wholesale ledger rewrite is then detectable.
- **M5 Mechanical tier assignment.** Tier-A assigned only by
  metadata rules named in manifest (exact label set, modifier-tag
  exclusions). Any human-judged tier assignment = inspection =
  clip burned and excluded from scored pool.
- **M6 Metadata-only probe first.** G1 begins with a metadata-only
  probe (counts per stratum × licence × tier, no audio download);
  strata below minima are reported NOT ESTABLISHED from the probe
  before any acquisition stage is proposed.
- **M7 Ear artefact binding.** Chain ear-step artefact hash covers
  ear answers + loudness-verification record (U53) + ear package
  hash.
- **M8 Candidate identity pinned.** G2 candidate = binary/code hash
  pinned in manifest; this card assumes no specific binary. If the
  confidence/proof fix changes the candidate first, fresh manifest
  (and fresh pool partition if any material was seen).
- **M10 Burned-registry consolidation.** G0 includes a one-time
  inventory of burned/scored/ear/calibration material across all
  programmes into the single append-only registry, counts
  reconciled (admitted/candidate/excluded/burned). A programme not
  yet inventoried = UNKNOWN contamination; pool admission for
  strata it could contaminate is blocked until inventoried.
- **Bounds standing (stress attacks 1, 12):** blindness is
  procedural/mechanical, not cryptographic against a cheating
  operator; integrity library is unwired until a programme adopts
  it via freeze — D-a…D-d remain open defects of old code until
  then. Neither bound may be silently upgraded in later reports.

## 10. What this card does not do / next gate

No draw, seed, acquisition, training, claim, push, or release. No
bar lowered, no burned set retested, bridge programme not reopened,
cap-mass ≤0.25 untouched. **Next gate (owner, later):** confirm/
amend/stop G0+G1; if confirmed, G1 stage manifest (sources, strata,
thresholds) built and stopped at hash — still no acquisition until
that manifest is approved. Diag-D1–D4 gate G3 in parallel.

**Conversion log (v5):** signal = blind FAIL-known + assertion-not-
check machinery → action = G0 integrity rules + tested checker +
G1 pool design → delta required = first G2 artefact is an owner-seen
prediction hash; first G5 artefact is symbol citations with time
extents. **Correction carry:** next proposal that collects an exam
the builder can steer, or writes a registry field no check executed,
repeats the audited mistake and must call itself out.
