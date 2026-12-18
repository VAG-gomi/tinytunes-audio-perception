# Writing-claims fix log — 2026-12-17

Owner ruling: "Fix writing claims first" (limitations audit D1/D3/D4/D5
writing parts). Twin v4 governs / v5 shadow. No code behaviour changed,
no commit/push/release. History preserved: corrections are explicit
banners/notes, original wording quoted where replaced.

## Changed (before -> after)

1. Harder music PASS (audit H1): "PASS stage1 rendered/synthetic" ->
   "PASS on scored subset only (ear/bars incomplete)" in
   `merged-gate-mini/harder/REPORT.md` (correction banner + verdict
   lines) and `merged-gate-mini/harder/STATUS.md`. Numbers unchanged,
   overall NOT PASS stands.
2. README ear/universal (B13): "An ear — and an eye" -> "A measurement
   tool toward an ear... Not yet ear software, not universal/virtual";
   "ML export (virtual ear for AI)" -> "(toward a virtual ear — not
   earned yet)". `tinytunes-connections-clean/README.md`.
3. Blind softening (B13): "blind test still open" -> pilot FAILED 2/6
   strict, corpus-blind seed 7 FAILED 5/24, fixes tuned-on-known,
   fresh blind test owed.
4. Badge/version/APK (B14): badge 0.29.0 -> published 0.28.2.0, local
   pyproject 0.29.0 named unreleased; APK section -> APK code in tree,
   no APK asset on GitHub (owner ruling 2026-12-14), zip+SHA only.
5. Stale counts/architecture (B14-B15): research 83 -> 90 Python
   scripts (counted: 90 .py in research/tools, 50 reports) in README
   + research/README (48+ -> 50); architecture list adds evidence.py,
   proof_state.py, connections.py, ml_export.py; own-decoder-design
   "design (not built)" -> "steps 1-4 built, later steps not built".
6. Partials/split prose (B16): top-128 alone -> long top-128 / short
   top-64, 40-18000 Hz not full band, residual 48 log-band (code
   RESIDUAL_BANDS=48, SHORT_TOP_K=64); "layers sum to the original"
   -> sum to mono 16 kHz analysis view, not original stereo/full-band
   (README table + quick-check comment).
7. Connections STATUS PASS bounds (B17): PASS headline now carries
   suite-not-rerun, fixture-scoped parity, memory-comparison bound.
8. Registry assertions (H5/L2/pool): acquisition report correction —
   registry route/preview/burned/licence-evidence fields are
   assertion-not-check (hardcoded in acquire.py), preview surface is
   correct statement, licence counts include 4 calibration (88 = 84
   admitted + 4), pool/ ~220 WAVs includes candidates, uploader
   overlap named. `world-rules/real-bark/acquisition/ACQUISITION-REPORT.md`.
9. Stack denominators (H4): explicit note family aggregate 416/468 vs
   manifest bars 286/364, 260/312 never consistent; FAIL unaffected.
   `stack/run/REPORT.md`.
10. Diagnosis hypothetical (L1): §1 9/12, rivals 3/6 -> strict 8/12,
    rivals 2/6, original quoted in correction note.
    `world-rules/real-bark/EAR-BEFORE-DIAGNOSIS-CARD.md`.
11. Stale STATUS current-state (memory 1-2/M2): append-only current
    state superseding stale next/hash lines in symbolic STATUS,
    world-rules STATUS, real-bark STATUS. Synthetic-ear bound
    restated: Clip01-06 named only, bark-positive 0/0 NOT ESTABLISHED.

## NOT changed here (blockers / remaining)

- MEMORY.md + memory/topics/tinytunes-history.md: read-only for this
  agent; exact proposed corrections for parent/owner application:
  * MEMORY later-programmes bullet: "rendered music identity PASS
    stage-1 only" -> "PASS on scored subset only (ear/bars incomplete)";
    "he heard no dog barking in any clip" -> "named Clip01-06, stated
    no dog barking heard and stopped; bark-positive completed
    agreement NOT ESTABLISHED 0/0".
  * tinytunes-history harder bullet: same PASS relabel; history file
    ends before world-rules/real-bark — append those outcomes or mark
    superseded by symbolic STATUS.
  * Output-fields PASS in memory: add suite/parity/memory bounds.
- Code fixes remain (audit D2/D3-code/D6): confidence floors (A1),
  naming confidence basis (A2), proof_state measured (A3), decoder
  fallback naming (A4), connections wrong-measure (A5), NPC wording
  vs proof (A6), cache/freeze keys (H7), story-fix repair guard (H8),
  registry code checks (H5 code side), words lock hardcoded (H3),
  shadow lock ordering (H2), API/app drift (A9). None touched.
- pyproject.toml still 0.29.0 (code/version file, not writing-only);
  README now names it unreleased. Published v0.28.2.0 unchanged.
- CHANGELOG historical entries (96 bands, top-128, layers sum) left
  as dated history; later changelog entry already records 96->48 and
  short top-128->top-64.

Verification: grep for stale claims (ear headline, virtual-ear
heading, still open, 0.29 badge, 83 prototypes, design not built,
layers sum to original) returns only corrected/historical contexts;
corrected-claim grep hits in all edited files; before/after SHA-256
recorded in agent report. Connections tree had pre-existing
uncommitted changes (connections work); this fix touched only
README.md, STATUS.md, research/README.md there.
