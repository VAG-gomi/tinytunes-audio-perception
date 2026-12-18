# Confidence/proof — stage-2 plan (plan-fixed values, implementation NOT authorized)

Date: 2026-12-17. Twin: Modder v4 governs (safety, task card,
verification), v5 crucible shadow (sealed predictions = §7 bars,
kill criteria §9, conversion log = before/after table kept with fix).
Sources: `../CONFIDENCE-PROOF-FIX-CARD.md` §13/§14/§17 (wins on
conflict), `../UNKNOWNS-REGISTRY.md` U03/U28–U32, limitations audit
A1–A3. Target tree OBSERVED 2026-12-17: `tinytunes-connections-clean`
at `fdf622f` (published v0.28.2.0) + dirty connections/writing work
(8 modified, 4 untracked incl. `ministries/connections.py`,
`rust/.../connections.rs`); local `pyproject.toml` version 0.29.0
unreleased. **This file is card/evidence only. No code edit, seed,
training, claim, commit, push, or release is authorized or made.
Owner burden now: zero decisions.** Every value below is a
plan-fixed proposal for the single later gate (§10); nothing here
decides conf-D6-narrow, conf-D1, or the conf-D9 sub-decisions.

## 1. Readiness verdict

**NOT READY to implement; READY for owner stage-1+2 gate review.**
Direction is settled (conf-D2 null UNKNOWN, D3 silence
measured+basis, D4 estimated/unknown, D5 ML 0.0+mask, D7 schema v2,
D8 tempo support, D9 calibration expansion). Blockers are decisions,
not unknowns of method: (a) conf-D6 narrow branch (§3, owner said
narrow first; branch unchosen); (b) conf-D1 confirm; (c) conf-D9
sub-decisions (evidence-channel proof wording, antiphase Rust
contract) — defaults proposed §3.3, not decided. Once §10 gate
passes, implementation may start exactly as §5–§8; any value change
after the gate re-opens the gate for that value.

## 2. Absent-evidence matrix (plan-fixed; reclassify-after-results = bar failure)

Legend: **U** = `confidence:null, level:"unknown", proof_state:"unknown"`,
basis + machine token naming missing evidence. **N** = numeric with
basis. Denominator law (card §17 M1): N cells are evidence-present
(UNKNOWN there scores stated 0, counts vs coverage); U cells are
evidence-absent (numeric there = bar failure, excluded from means,
reported in absent table). Silence-loudness N counts for loudness
only, never pooled.

| fixture \ field | loudness | tempo | melody | sections | separation | picture | stereo |
|---|---|---|---|---|---|---|---|
| empty-shaped (0 frames) | U | U | U | U | U | U | U |
| silent, frames, all checks present | N≤0.95 silence basis | U | U | U (no boundaries) | U (harmonic frac None) | N silence-picture basis, cap 0.95 | U (silent stereo, D6) |
| silent stereo lossless | N as above | U | U | U | U | N as above | U (0.65 floor deleted) |
| too-short (<1 full window) | N if frames+checks else U | U | U if 0 pitched frames else N | U | U if 0 sounding windows | N if windows>0 else U | U if no sounding stereo |
| DC | N, basis names DC, no content claim | U | U | U | U | N, basis names DC | per sounding-stereo rule |
| mono sounding | N | N if support key present | N if pitched frames>0 | N if ≥2 sections else U | N if sounding windows>0 | N | U mono abstention (null, D2) |
| dual-mono / one-channel-silent | N | as mono | as mono | as mono | as mono | N | U (no stereo evidence) |
| near-silent stereo (below gate, frames present) | N silence basis + gate-distance or "fixed, not margin-aware" | U | U | U | U | N silence basis | U |
| unknown discards (FFmpeg fallback), sounding | **§3 branch** | N capped+basis* | N capped+basis* | N/U by sections, capped+basis* | **§3 branch** | **§3 branch** | U (both branches) |
| silent + fallback | U (D6 wins over D3) | U | U | U | U | U | U |
| mono + fallback | **§3 branch** | capped+basis* | capped+basis* | by sections, capped+basis* | **§3 branch** | **§3 branch** | U mono |
| sounding, known discards (reference) | N≤0.95 | N≤0.95 | N≤0.95 | N≤0.90 if ≥2 else U | N≤0.86-until-recal. | N≤0.95 | N, formula cap named in basis |

\* Indirect semantic dependence (unknown bandwidth could change the
evidence but formula uses no discard term): cap 0.85, basis token
`unknown-discards-indirect`, proof_state for fallback class =
`uncalibrated` unless D9 expansion covers fallback fixtures for that
field. Naming under unknown discards: HF/ultrasonic names capped
≤0.75 + basis token; other names unchanged margin system. This row
is part of the §10 gate wording, not implementer choice.

Caps (no 1.0 anywhere): loudness/tempo/melody/picture 0.95,
sections 0.90, separation 0.86 until recalibration earns more,
stereo formula cap named in basis, naming gates 0.95 / edge ≤0.75.
Level thresholds stated once: high ≥0.85, medium ≥0.60, low <0.60,
unknown = null only.

## 3. conf-D6 narrow — both branches planned, neither decided

Owner direction recorded: narrow first. The strong reading (every
semantically discard-dependent field UNKNOWN) is **not** the plan.
Unresolved narrow choice:

- **Branch N1 (recommended): direct-discard fields UNKNOWN.**
  Fields whose formula directly consumes discard evidence —
  stereo_space, loudness_bands, picture, separation_timbre_peakiness
  — emit U under unknown discards. Indirect fields (tempo, melody,
  sections, naming) numeric capped 0.85 (HF/ultrasonic naming ≤0.75)
  + basis token. Silent+fallback loudness/picture U (D6 over D3).
  Cost: fallback files lose 4 confidences (honest: the reduction
  they claim is uncomputable); calibration denominator for those
  fields excludes fallback class (absent table). No new cap constant
  to earn.
- **Branch N2: capped+basis everywhere.** Only stereo_space (and
  silent/empty/mono stereo) is U; loudness/picture/separation keep
  numeric confidence capped at **0.65** with basis token
  `unknown-discards-capped`, proof_state `uncalibrated` for the
  fallback class until D9 fallback fixtures calibrate the cap.
  Cost: 0.65 is a new constant that must be earned, not asserted —
  if fallback calibration cannot earn it, fields park `uncalibrated`
  with the cap labelled regression; risk of "capped constant =
  floor in disguise" (pattern registry, third occurrence) is named
  and must be answered by scatter, not wording.

Recommendation: **N1** — it is the only branch where no number
claims a discard reduction nobody computed, and it needs no new
constant. **Pending gate:** owner picks N1 / N2 / amend at §10.
Implementer may not narrow or widen either branch silently;
deleting a discard factor to evade U/cap is a bar failure (card
§17 M4). Both branches share: silent/empty/channels-missing stereo
U; absence of joint-stereo entry ≠ measured absence of sharing.

### 3.3 conf-D9 sub-decision defaults (proposed, not decided)
Evidence-channel scores: proof-wording pass **in** (labels/basis
only, scores unchanged), else named follow-up card + narrowed
requested-behaviour sentence. Antiphase Rust contract: **out**;
parity bar excludes antiphase naming, stated as naming divergence
by door (Python-only), not only a confidence bound.

## 4. Plan-fixed contract values

- **Schema ids:** main `tinytunes.audio-perception/v2`;
  `proof_state_schema: "tinytunes.proof-state/v2"`;
  connections `tinytunes.connections/v2` + `ALGORITHM_SHA256`
  recomputed; ML format version bumped in `docs/ml-format.md` with
  mask + `tensor_proof_details_json`. Version number: local 0.29.0
  already unreleased — ship labelling change inside 0.29.0 with
  CHANGELOG consumer-impact text shown at gate; published 0.28.2.0
  untouched. Old v1 JSON/.ttml: readable as historical v1,
  mask-unknown, never reinterpreted as v2 honest confidence.
- **Writers (every door):** Python CLI, `api_server.py`, app
  assembly, android assembly, Rust CLI, TS CLI (`ts/src/cli.ts`),
  `client.py`, research calibration tool, eye standalone (both
  templates + `unknown` CSS), .ttml writers per door. Door-parity
  bar §7.8. Connections SHA change priced vs cache/freeze (U45):
  old connections outputs invalidate by schema id; recorded in
  CHANGELOG + STATUS; no silent mixing.
- **ML mask (D5):** tensor `confidence_unknown_mask`, f32, shape
  `[8]` fixed (7 fields + naming slot always present; naming
  not-run = mask 1 + metadata `naming_run:false`, distinguished
  from UNKNOWN-content), order = `confidence_names_json` order,
  values ∈{0,1}, mask=1 iff JSON confidence was null (or naming
  not run). Value tensor 0.0 where mask=1; NaN forbidden; no
  sentinel. Stackability: fixed 8 gives it. Absent-evidence tensor
  values (melody 0 Hz silence, stereo 0.0 silent windows) carry
  explicit bound in ml-format + non-claims (no value-absence
  encoding in this fix; named bound, not hidden).
- **Proof taxonomy per column/subfield:** `measured` only
  deterministic, selection-free (picture_db, picture_frequencies_hz
  with floor-clip/constants classified in detail, timeline RMS/bands,
  deterministic stereo transforms, connections phase/coherence/
  balance subfields); `estimated` + method in
  `tensor_proof_details_json` / connections `grade_detail`
  (melody_pitch_hz, fingerprint_harmonics, partial_* selection,
  residual_band_q if selection-dependent — argued in plan diff or
  relabelled with partial_*, timeline gated shares, connections
  split/formant/independence/lattice); mixed connections fields =
  per-subfield grade, weakest-subfield headline. Method-name
  registry, detail length capped. Enum-validating consumers may
  break — stated in CHANGELOG, not called safe.
- **Naming gate-vs-content:** naming object gains additive
  `content_confidence` (null+unknown when content UNKNOWN) beside
  gate `confidence`; basis separates gate certainty from content
  certainty. No borrowed high gate number for UNKNOWN content.
- **Tempo support semantics (D8):** additive summary key
  `tempo_support_fraction` = share of onset windows whose
  inter-onset interval supports selected tempo within tolerance,
  octave rival named: basis admits "octave rival not scored" unless
  rival term implemented; missing key in a shape that should carry
  it → U. Identical semantics Python/app/android/TS Rhythm type/
  gate+test fakes; fakes use fixture-derived values, never bare 1.0.
  Aperiodic/DC/silence tempo = U (matrix).
- **Input-shape contract:** per formula, exact keys + semantics
  proven identical across Python/app/android/gate/test-fake/old
  result.json shapes, or missing-key → U in both languages.
  Known traps carried: melody count semantics, Python-only
  `voiced_frames`, separation/picture keys absent from fakes,
  `average_rms` semantics (silence detection must not depend on it).

## 5. Calibration expansion plan (D9; fixed before fitting)

Fixture table (class, count, real-vs-fabricated, fit/score) hashed
before fitting; additions allowed before fitting, none after
scoring. Minimum classes: absent-matrix fixtures (all §2 rows),
silent-stereo, shared-stereo, dual-mono/one-channel, near-gate
silence noise, DC, unknown-discards fallback shape (fabricated
shape labelled fabricated — no real decoder-path claim), gate names,
HF names, antiphase (Python-only, divergence stated), tonal-bed/
layered margins, tempo octave, melody interp-share, multi-section
sharpness range, stereo_space. **Fit/score split** (not regression):
constants fitted on fit half, scored on score half; if a field
cannot split, its basis/proof detail at point of consumption says
"regression: fitted and scored on same fixtures". Loudness
correctness vs constructed truth or row labelled self-consistency.
Scoring algebra: evidence-present denominator per §2; UNKNOWN on
evidence-present = stated 0/incorrect; coverage ≥0.80 and n≥8
evidence-present per field, n≥4 per naming name (edge/decisive
pairs separate); absent rows separate table; per-fixture
stated/correct scatter with n, coverage, fixture hashes.
`calibrated-on-fixtures` only for field/name/input-class covered
and passing; else park `uncalibrated`, README/STATUS wording,
constants do not creep back. Attainability arithmetic per field
(incl. tempo, separation 0.86 cap edge) shown before code.

## 6. Integrity checklist (pre-implementation; safe-local, no code)

- [ ] Rollback snapshot: file copies + sha256 manifest of every
      touched file **including untracked** (`ministries/connections.py`,
      `rust/.../connections.rs`, `docs/connections-schema.md`,
      `tests/test_connections.py`), taken before first edit;
      restore = copy back + `sha256sum -c` manifest; verify
      `git status --porcelain` matches pre-fix list exactly.
- [ ] Dirty-tree bound stated: no "byte-identical patch" claim;
      connections/writing uncommitted work is inside snapshot.
- [ ] Schema-v2 quarantine: outputs of a failed attempt go to
      `confidence-proof/quarantine-v2-<date>/`, excluded from any
      dataset/calibration pool; exclusion checked by grep of pool
      manifests before any later programme.
- [ ] Consumer inventory re-verified by grep at implementation
      start (eye both templates, `ml_export.py`, Rust
      `unwrap_or(0.0)`, app/android/API/client/TS, research tool);
      any new consumer = stop, re-price.
- [ ] Registry rows U03/U28–U32 marked "implementation owed, bars
      unmet" until §7 passes; no DECIDED row reads as done.
- [ ] Pattern-registry check: any new confidence-like score in diff
      must name its per-file evidence term or fail review.
- [ ] No seed/training/blind claim anywhere in diff; proof stays
      `tuned-on-known / calibrated-on-fixtures` only where earned,
      U31 debt named until expansion covers it.

No integrity code fix is executed by this plan: the bounded safe
items are the snapshot/quarantine/registry-wording steps above,
executed at implementation start under the §10 gate, not now —
running them now on a tree that may change before the gate would
snapshot the wrong state.

## 7. Consolidated acceptance bars — ALL must pass, no rescue

1. **Matrix honesty:** every §2 cell asserted in Python and Rust;
   U cells null+unknown+token basis; floors gone (grep named files
   + allowlist; docs/history excluded explicitly).
2. **Discrimination/calibration:** §5 algebra; stated-vs-measured
   within ±0.15 per field on score half; coverage ≥0.80, n floors
   met; loudness/picture clean sounding ≥0.85 (no deflation);
   absent table separate; scatter published in calibration doc.
3. **Margin truth:** every naming texture edge ≤0.75 and
   edge-vs-decisive gap ≥0.10 after 2-dp rounding; fixture kind
   (feature-dict vs audio) stated per name; basis headline true per
   name/route; precedence margin computed or admitted
   own-threshold-only; no 0.95 from constant alone.
4. **Proof labels:** no `measured` on heuristic/selection-dependent
   column/subfield (grep both languages, named scope); `estimated`
   detail carriers present; tensor proof JSON Python == Rust
   byte-equal; connections grade declared per subfield, no default.
5. **Null/mask:** mask iff null across whole matrix both languages;
   mask ∈{0,1}; NaN absent; measured 0.0 distinguishable; old
   .ttml mask-unknown historical; no silent null→0.0 outside D5
   (per-consumer render/type/door tests, grep alone insufficient).
6. **D6 branch:** chosen branch (§3) asserted on fallback fixtures;
   silent/empty/channels-missing stereo U; no 0.65 silent floor;
   branch cap/U exactly as gated, no evasion by formula edit.
7. **Tempo/sections:** support key semantics identical across
   shapes or U; no coverage-only tempo; single-section U;
   multi-section cap/basis honest; basis never lies about shape.
8. **Parity/doors:** Python vs Rust confidence+naming equal on
   fixture set incl. absent/fallback/silent-stereo (antiphase
   excluded, divergence stated); same file through Python CLI, API,
   app, android, Rust CLI — confidence/proof/schema diffed; eye
   renders UNKNOWN both templates, no NaN/broken bar; TS types
   compile; ml_export round-trips both languages.
9. **Schema/reader:** v2 ids + writers asserted every door; v1
   fixture through v2 readers/ML export = historical + mask-unknown;
   connections SHA/cache invalidation recorded; CHANGELOG impact.
10. **No drift:** names/measurements/thresholds byte-identical
    before/after except allowlist (confidence/proof/basis,
    `proof_state_schema`, tempo support, ML mask, `grade_detail`,
    `tensor_proof_details_json`, `content_confidence`,
    naming-timeline basis strings).
11. **Suite/runtime:** exact commands pass —
    `python3 -m pytest tests/ -q`;
    `cargo test --manifest-path rust/tinytunes-core/Cargo.toml`;
    `python3 rust/gate_step6.py`; app/TS start-smoke per package
    scripts. Runtime baseline measured before/after on named
    fixture (median of 5); confidence post-processing within noise
    or picture sounding-share O(windows×64) cost named both
    languages. No baseline = no runtime claim.
12. **Docs:** calibration doc rerun table + scatter + hashes
    replaces 2026-12-14 numbers; ml-format/connections-schema/
    README/STATUS match code; per-field/name calibrated-vs-parked
    disposition table; regression wording at point of consumption
    where applicable.

Any bar fail = fix not done. Bar 2 unmeetable with honest formulas
→ `uncalibrated` parking, not constant-tuning.

## 8. Runtime and rollback

Runtime estimate **8–14 h agent time** (card §17 M9; assumes §5
fixture counts ≈ matrix 12 rows × 7 fields + calibration expansion
≈ 90–130 fixtures, fit/score split); owner time priced separately
at §10 gate + scatter review, split sessions, no ear burden.
Exceeding 14 h = stop-and-re-card (kill criteria), not silent
overrun. Rollback per §6 checklist: snapshot copies + hash
manifest incl. untracked, restore + `sha256sum -c` + git-status
match; labelling-only change, no data migration; v2 outputs from
failed attempt quarantined (§6), old v1 files untouched/readable.

## 9. Kill criteria (v5 shadow)

Stop and re-card if: Python/Rust parity cannot be held; honest
formulas fail bar 2 twice; consumer breakage beyond priced list;
measurement drift cannot be isolated to allowlist; runtime exceeds
14 h; D6 branch as gated proves uncalibratable (N2 cap unearned and
parking unacceptable to owner).

## 10. Next owner gate (later; nothing asked now)

One bundled gate, owner words, when owner chooses: (1) conf-D6
narrow branch N1 vs N2 (§3 one-sentence restatement); (2) conf-D1
confirm implement as this plan / amend / stop; (3) conf-D9
sub-decisions (§3.3 defaults accept/amend). After that gate, next
owner contact is pass/fail review of §7 scatter + bars — ear
decisions (diag-D1–D4) remain separate and are not bundled into
this fix. Until the gate: no implementation, no claim change,
published v0.28.2.0 unchanged, CORA waits.

## 11. Stress-check of this plan (brief, adversarial)

- *Matrix invented cells?* Picture/separation/sections-of-silence
  and DC rows are plan proposals, not owner rulings — labelled
  plan-fixed for gate, consistent with D2/D3/D8 law; if owner
  amends a cell, denominator changes before code, not after results.
- *N1 recommendation smuggles strong reading?* No: N1 U-set =
  direct-formula fields only; indirect capped — narrower than
  strong reading, wider than N2. Both priced; gate decides.
- *0.85/0.65 caps are new constants?* Yes, named as such: 0.85
  indirect cap and N2 0.65 must be earned in §5 or park
  `uncalibrated`; plan forbids asserting them as calibrated.
- *Fixed-8 mask invents naming slot?* Priced: `naming_run:false`
  distinguishes not-run from UNKNOWN; alternative (variable shape,
  no stackability) rejected in plan, gate may amend.
- *Fit/score split halves n?* n floors apply to score half;
  fixture counts in §8 assume it; if counts cannot be met, field
  parks — bar does not shrink.
- *Door list complete?* Verified against tree listing 2026-12-17
  (app/android/ts/client/api/research/eye); §6 re-grep at start
  catches drift. Android assembly not read line-by-line — named
  residual risk, door-parity bar is the detector.
- *Runtime honesty:* 8–14 h carried from card stress, fixture
  assumption stated; exceeding = kill, not overrun.

Non-claims: confidence after fix = fixture-calibrated evidence
strength, not blind probability, not real-song calibration; naming
`tuned-on-known`, blind test still owed; no ear/identity/words/
universality claim moves.
