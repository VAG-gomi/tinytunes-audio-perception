# TinyTunes naming fix — task card (Modder v4)

Status: PROPOSAL, awaiting owner confirm/amend. No code changed yet.
Source evidence: 6-clip blind pilot FAIL 2026-12-14
(`SCORE.md`, predictions hash `57ebe5e3…d089e`).

## Task card

- **Target:** TinyTunes naming ministry at frozen commit
  `052e9ee0d3ec6a82e31f46398e8941cfcf542e41` (v0.28.1.0 fixes line)
- **Owner/permission evidence:** owner ordered pilot, revealed truth,
  then ordered this fix task card prepared (2026-12-14). Implementation
  still needs owner confirmation of this card.
- **Domain:** AI/ML heuristic rules (transparent naming rules, Python
  oracle + Rust mirror)
- **Requested behavior:** naming texture rules stop misreading eventful
  noise as sparse silence, stop swallowing percussive/noise kinds into
  the generic mixed bucket, and stop reporting 0.9 confidence on those
  misses — without claiming identity and without blind-proof claims.
- **Must remain unchanged:** zero identity claims; UNKNOWN honesty;
  proof_state `tuned-on-known`; audibility/DC/ultrasonic/core-bound
  gates; decoder, picture, tempo, sections, NPC, .ttml format;
  Kun/Weight naming unless a deviation is reported with reason;
  CORA/ML learning still waits; 12-clip blind test still owed with
  fresh clips (pilot clips are burned, usable only as known regression).
- **Environment:** Python oracle `ministries/naming.py`, Rust mirror in
  `rust/`, existing test suites (145 Python, 31 Rust at baseline)
- **Risk level:** medium — rule-order/threshold changes can regress
  known kinds; label rename touches ML vocabulary. Irreversible
  actions: none. Rollback: revert commit; baseline `052e9ee` preserved.
- **Acceptance tests:** fixed below, before implementation.
- **Rollback artifact:** git revert of the fix commit; release zip+SHA
  only, no APK (owner ruling).

## Three-ways thinking check

- **Meta-cognition.** Assumption named: crest factor measures
  sparseness. Pilot refutes it — crest measures peak-vs-average, and
  poppy continuous noise (rain, frying) has high crest with a sounding
  bed between pops. Missing information: how much of the time is
  actually near silence (duty cycle / bed level). What would change my
  mind: a duty-cycle feature that does not separate true sparse-events
  fixtures from rain/frying fixtures.
- **Paradoxical-cognitive.** Two truths: the rules are transparent and
  fixture-calibrated, AND they failed 4/6 on real blind audio at high
  confidence. Mechanism holding both: fixtures were cleaner than the
  world — synthetic kinds sit far from rule boundaries, real recordings
  sit on them. Missing information that dissolves it: feature
  distributions of real kinds near each boundary.
- **Asymmetry.** Stored: whole-file medians (crest, partial fraction,
  onset rate). Discarded: time distribution — whether sound is a bed
  with events or events in silence lives in the envelope's floor, which
  no current feature reports. Judge asymmetry: confidence constants
  were calibrated where the judge (fixtures) was easy; the blind judge
  is harder. The lost information is exactly the needed information.

## Diagnosed mechanisms (from pilot features, OBSERVED)

1. **Sparse rule preempts everything:** `crest > 15` fires before
   percussive/noise rules. Rain crest 20.36, frying crest 127.46.
   Frying onset rate 11.85/s and env_cv 0.999 would have been
   percussive if sparse had not preempted it.
2. **Percussive gate too narrow:** `onset >= 2.5 AND env_cv > 0.8`.
   Drum onset 10.07/s env_cv 0.652; scratching onset 21.65/s
   env_cv 0.722 — both failed the env_cv leg and fell through.
3. **Noise gate blocked by partial fraction / pitch confidence:**
   drum partials 0.799 but pitch confidence 0.653; scratching
   partials 0.846. Both landed in generic "mixed sound" at 0.5.
4. **Confidence is a per-name constant**, so a wrong sparse call
   reports 0.9. No margin, no boundary distance.
5. **Label wording:** "dense bass-heavy ensemble" for a rickshaw —
   texture right, word carries a music assumption.

## Proposed fix scope (smallest change first)

1. **Add envelope duty-cycle features** to `naming_features`:
   quiet fraction (share of 10 ms envelope frames below a stated
   relative floor) and bed level (low percentile envelope). Sparse
   rule then requires high crest AND high quiet fraction; eventful
   noise with a sounding bed routes to noise/percussive instead.
2. **Reorder/widen percussive and noise routes** using onset rate and
   duty cycle, thresholds chosen by sweep on synthetic fixtures
   (rain-like patter, frying-like bed+pops, tonal drum hits,
   scratch bursts, true sparse events, fan noise, engine rumble),
   not by fitting the six pilot clips alone.
3. **Margin-aware confidence:** confidence reflects distance from the
   deciding boundary; sparse/mixed calls near a boundary cannot
   report 0.9. Calibration table updated, proof_state unchanged.
4. **Label rename:** "dense bass-heavy ensemble" →
   "dense bass-heavy sound"; check "tonal ensemble with rhythmic
   layer" similarly. ML vocabulary and tests updated in same commit,
   rename noted in CHANGELOG as a label break.
5. **Rust mirror port** of every rule/feature change, parity gate
   re-run; Python remains oracle.

## Acceptance bars (fixed before implementation)

- Pilot clips as known regression (not proof): at least 5/6 texture
  names correct, zero identity claims. Reported as tuned-on-known.
- New synthetic fixture suite for the four failure kinds plus true
  sparse/fan/rumble controls: at least 90% texture agreement,
  per-kind results reported, no kind averaged away.
- Existing suites green: Python 145, Rust 31 (counts may grow with
  new tests; no existing test weakened or deleted).
- Kun and Weight of Reason naming unchanged, or deviation reported
  with mechanism before delivery.
- Python↔Rust naming parity exact on gate cases.
- No sparse/mixed prediction above 0.75 confidence without
  duty-cycle confirmation in evidence.
- Release: version bump on fixes line, zip+SHA only, no APK,
  CI green, local HEAD = GitHub main verified before claiming done.
- Proof state stays `tuned-on-known`; fresh 12-clip blind test still
  owed. CORA learning does not start from this fix.

## Out of scope

CORA section, answer dataset, identity/instrument naming, ML model,
decoder/picture/tempo changes, APK, re-running the pilot as proof.
