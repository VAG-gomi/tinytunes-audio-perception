# TinyTunes — CURRENT STATE (read this first)

Updated 2026-12-18. This page is the single current-state entry point
for a new agent/human. Older STATUS/report files are history; where
they conflict with this page, this page wins. Update this page at
every gate change.

## What TinyTunes is

Deterministic DSP measurement tool toward an ear — and an eye — for
AI agents. **Not yet ear software, not a universal/virtual ear.**
Blind naming is unproven; exact instrument/voice identity, words,
mixture ownership, emotion/genre meaning remain UNKNOWN. Category:
"tool for now until it becomes an ear software."

## Published vs this branch

- GitHub `main` = `fdf622f2e932dc28dabbce9f97eae14b2b4645d7`,
  release **v0.28.2.0**, full zip + SHA only, **no APK asset**.
  A visitor on main still sees the older README (overclaiming "an
  ear", 0.29.0 badge, APK claim) until an owner merge ruling.
- Branch `backup-2026-12-18` (this branch) carries the corrected
  README, the pinned candidate overlay, and all research reports.
  It is a backup/working branch, **not a release**. Merge to main,
  version bump, and release each need a separate owner ruling.
- Local package version 0.29.0 in `pyproject.toml` is unreleased.

## Proof labels (one table: PROOF.md)

- Naming proof: `tuned-on-known` (blind naming FAIL-known).
- Confidence: `calibrated-on-fixtures` only for fields/kinds whose
  score-half calibration passed; producer/global proof_state stays
  `uncalibrated`; fan/frying/rain/scratch and shared/AAC stereo
  park `uncalibrated`; absent evidence = UNKNOWN/null.
- See `PROOF.md` for the full table. Do not upgrade any label
  without a fresh pre-barred test.

## Standing failures (never rescue, sets burned)

Blind pilot 2/6 strict; corpus-blind seed 7 **5/24** (pointer:
`research/blind-test/corpus-blind/SCORE-POINTER.md`); FIX2/FIX3
failed bars; symbolic v2 NO-GO; stack 162/832 vs weighted 196/832;
displacement run8 floors failed; run9/merged seed-22/harder
seed-62/story-fix seed-11 STOPs; synthetic BEFORE-ear material fail
(no bark heard); real-bark ear-before **4/12 FAIL**; fingerprint
controls v6/v7/v8 failed (v8 discrimination passed, pad hard-
negative power not established — accepted bound). Harder-exam music
identity = PASS on scored subset only (ear/bars incomplete).

## Live gate: texture blind exam, STOP before reveal

- Manifest v9 `a613b5d10e2bc9412db435b08b7722a027e54801b35ddd0c30b4e11656677216`
  (its internal "STOP_SEED" status string is **superseded**: seed,
  draw, quarantine, prediction, ear package are done — see
  `research/symbolic/blind-grammar/texture-manifest/SUPERSEDED-STATUS.md`).
- Pool frozen 724 clips. Pool-entry hash
  `fbaf47dc8997a4f7655dce2cbd533edb37add8d9f409ab595e5dc93437a9fd8c`,
  anonymized-list `4a30e6d9124543ed5517691ee292e1175b0fb8b1a69c95dd87788e1629e1ea92`.
- Seed (CSPRNG, owner-approved) `ef137c215d1c3995ce86aa9f6721c788`,
  commitment `0e5f2602af890acbaf63136ac33c3b0dc79307e84ff50ec57529dc3685a3efd4`,
  sealed labels `a84031b0f18e648c4e5ef232eb59f057934186b4cb293202e9f05c7b12b71a07`,
  **prediction hash `956d96d7388c3373dc33c2215db56a4c8d7b28e83c3547291d31eeb9621e44da`
  shown before ear/reveal**, ear package
  `96e3e45cbe286d636b100aef32aeb814a272f688e5554d3937cb69139c7887a1`.
- Bars (all must pass): headline ≥128/160, per-stratum ≥14/20,
  UNKNOWN/non-specific ≤24/160 and ≤6/20, identity claims 0,
  ear owner-vs-sealed ≥18/24, owner-vs-machine ≥15/24.
- **Next step is the owner's ear only:** calibration 8 naming
  (own words first), then scored 24, then reveal/score.
  Instructions: `research/symbolic/blind-grammar/texture-manifest/acquisition/seed-draw-v9/ear-package/LISTENING-INSTRUCTIONS.md`.
- **Must not, before ear completes:** reveal/score, tune, reseed,
  redraw, change candidate, merge/release, start CORA/final-boss
  learning, upgrade any claim. Do not open draw/sealed-adjacent
  JSONs under `acquisition/seed-draw-v9/` (final-draw, draw-round*,
  seed.json) — they are audit artefacts for after reveal; opening
  them to learn clip identities would unblind the exam.

## Candidate

Pinned candidate = this branch's root overlay (39 files from local
`tinytunes-connections-clean`, connections-v1 on base `fdf622f`):
connections fields, confidence/proof schema v2, naming margin.
Entry `ministries.naming.naming_audio_file`. Do not change it
while the texture exam is live.

## What is NOT in this repo (by design)

Songs/owner audio; licensed pool audio (FSD50K/BSD/Freesound);
ear clips; sealed labels/acceptable sets/calibration map/
prediction artefact; pool registries/attribution clip maps;
generated case trees; caches; secrets. Hashes/manifests/reports
for excluded material are included. Therefore real-audio results
are audit-by-report/hash from a clone, not rerun-by-clone; the
tool itself runs from clone. Research scripts may reference local
`workspace/` paths; numpy/scipy deps are unpinned in research.

## Where to read next

1. `PROOF.md` — proof-state table.
2. `research/INDEX.md` — programme index (what each track is,
   verdict, where its report lives).
3. `research/GLOSSARY.md` — terms and D-namespace collisions.
4. `research/symbolic/UNKNOWNS-REGISTRY.md` — U01–U55 open items.
5. `research/BACKUP-2026-12-18-STATUS.md` — what this branch holds.

## CI status (2026-12-18)

`tests` workflow on this branch head (`7e23569`, snapshot part
8/8): **success** (run #74). Runs #67–#73 (snapshot parts 1–7/8)
failed because each intermediate snapshot push triggered CI on an
incomplete tree before the remaining parts landed; they are not
test failures of the final tree. Local full suite
(`python3 -m unittest discover -s tests`) also passes.
Known cosmetic annotation: Node.js 20 deprecation for
`actions/checkout@v4` / `actions/setup-python@v5` (forced onto
Node 24). Fix prepared (checkout@v5, setup-python@v6,
cancel-in-progress per ref) but the Muse GitHub App lacks
`workflows` write permission (403), so the workflow file change
needs the owner or an App permission grant.

## 2026-12-18 texture verdict

Machine 28/160 FAIL all floors; confidence SCREEN_FAIL (29 high-conf misses); owner ear incomplete 5/24 answered, cannot PASS; A burned. See research/symbolic/blind-grammar/texture-manifest/acquisition/seed-draw-v9/VERDICT.md. Proof unchanged, CORA waits.

## CFAR Stream/Event Ledger (2026-12-19)

Stage 0a FAIL, freeze refused (joint all-pass 0.000 < 0.5), stage 0b
NOT spent, no rescue. 44/57 bars pass on 1,348 generator-A clips;
detection 0.796, buried -6/-12 dB 0.660/0.580, count 0.850 in-sample.
Shadow only, INFERRED, no gate entry, no claim upgrade. Detail:
`research/cfar-ledger/STATUS.md`. Published main/release unchanged.

- Ecological production v6.1 dev proof (2026-12-19): supply recheck PASS metadata upper bound; dev action 0.65 / body 0.58 / joint 0.583 cross-fitted n=60, BELOW exam bars, freeze refused, no exam/seed/ear. See research/ecological-production/DEV-PROOF-REPORT.md.
- Ecological enlarged family-balance dev (2026-12-20): 179 dev clips/157 uploaders licence-clean, repeated grouped folds base+all action 0.594 / body 0.557 / joint 0.517, LOFO joint 0.263, BELOW bars, freeze refused, no exam/seed/ear. See research/ecological-production/DEV-ENLARGE-REPORT.md.
