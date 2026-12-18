# Confidence/proof fix card — honest confidence, no invented floors

Date: 2026-12-17. **Card only. No code edits authorized or made.**
Owner ruling: "Fix code confidence/proof next" (limitations audit D2),
after writing-claims fix. Twin: Modder v4 governs (safety, task card,
verification), v5 crucible shadow (sealed journal, kill criteria,
conversion log). Workspace local only; no commit/push/release.
Published repo stays v0.28.2.0 (`fdf622f`); work tree is
`tinytunes-connections-clean` (published head + uncommitted connections
work + uncommitted writing-claims doc fixes). Proof stays
`tuned-on-known / calibrated-on-fixtures`; CORA waits.

## Task card (Modder v4)

- **Target:** confidence + proof labelling in `tinytunes-connections-clean`
  at `fdf622f` + uncommitted connections/writing fixes.
- **Owner/permission evidence:** owner "Fix code confidence/proof next"
  2026-12-17; this card is the propose step, implementation needs its
  own confirm.
- **Domain:** software / AI-ML labelling contract.
- **Requested behavior:** no confidence number or proof label may claim
  more than the evidence in the file supports; absent evidence reads
  UNKNOWN, never a floor constant.
- **Must remain unchanged:** all measurements, names, thresholds, and
  naming decisions (this fix changes labels about evidence, not the
  evidence); JSON schema `tinytunes.audio-perception/v1` keys; old
  `.ttml` files readable; naming proof_state `tuned-on-known` until a
  blind protocol passes; no claim upgrade anywhere.
- **Environment:** Python oracle + Rust core parity + TS CLI/app + eye
  HTML + `.ttml` ML export.
- **Risk level:** medium. Irreversible actions: none if additive;
  value changes in confidence/proof fields are a contract-visible
  change for consumers (priced in §6).
- **Acceptance tests:** §8 bars, fixed before implementation.
- **Rollback artifact:** pre-fix tree snapshot/patch (§9); fix is
  labelling-only, revert restores byte-identical outputs except docs.

## 1. Evidence (OBSERVED, re-verified 2026-12-17, read-only)

Audit A1–A3 confirmed in current code, plus two adjacent surfaces:

**A1 — confidence floors invent assurance** (`ministries/confidence.py:117-130`,
mirrored `rust/.../step6.rs:835-950` `confidence_json`). Verified by
running `build_confidence` on an empty-shaped result and a silent-shaped
result:

| field | empty result | silent result | why it lies |
|---|---|---|---|
| loudness_bands | 0.0 | **1.0 high** | self-check pass fraction; silence passes checks, 1.0 = certainty |
| tempo | 0.0 | 0.0 | coverage only; full coverage of weak tempo would read 1.0 |
| melody_pitch | **0.30 low** | **0.30 low** | `0.3 + 0.7·yin_share`; zero frames still 0.30, basis says "rest autocorrelation" when there is no rest |
| sections | **0.70 medium** | **0.70 medium** | `0.7 + 0.3·sharpness`; single section, no boundaries, still 0.70 |
| separation_timbre_peakiness | **0.86 high** | **0.86 high** | bare constant, no per-file evidence term at all |
| picture | **0.86 high** | **0.86 high** | constant × discard factor; empty picture still high |
| stereo_space | 0.40 medium | 0.40 medium | unknown-discards constant; mono abstention 0.0 is the one honest case |

All seven carry `proof_state: calibrated-on-fixtures`, yet the 2026-12-14
calibration (`docs/confidence-calibration.md`) measured stated-vs-correct
on sounding fixtures only (n=3–15/field, bar ±0.15) and never tested
empty/silent/absent-evidence inputs. The label therefore claims a
calibration that does not cover the inputs where the floors fire.

**A2 — naming confidence partly margin-aware, basis claims all**
(`ministries/naming.py:400-447`, Rust parity `step6.rs:499-540`).
Margin adjustment exists for sparse/noise/percussive/dense-bass/mixed.
Fixed constants remain for voice-like **0.95**, voice-like-range 0.90,
tonal-layered **0.80**, tonal-bed 0.85, percussive base path, silence/
too-short/DC/antiphase 0.95, ultrasonic 0.90, HF names 0.85/0.80 — a
call sitting exactly on its deciding threshold (e.g. pitch_confidence
0.80, partial_frac 0.901) reports the same 0.95 as a decisive call.
Basis text says "margin-aware rule evidence strength" for every name,
including the constant ones (`margin_note = "base rule confidence"` is
inside the parentheses; the headline claim still overstates). Antiphase
override (`naming.py:536-544`) hardcodes 0.95/`calibrated-on-fixtures`
outside the margin system entirely.

**A3 — `proof_state=measured` overstates estimates**
(`ministries/proof_state.py:29-43`, hardcoded again in
`rust/.../ml.rs:192`). `melody_pitch_hz` (Viterbi line-following over
lattice candidates; limitations text itself calls it "a continuity
choice"), `fingerprint_harmonics`, quantized partials
(`partial_bin/amp_q/phase_q/neigh_q`), `stereo`, `timeline` are all
labelled `measured` = "direct measurement from decoded samples" with no
confidence and no heuristic marker. Connections fields
(`ministries/connections.py:68`, Rust `connections.rs:184`) default
`grade="measured"` for formant track, independence, lattice track —
heuristic trackers — whenever `known > 0`, regardless of coverage.
Evidence channels (`ministries/evidence.py:50`) already use
`tuned-on-known` honestly; naming label proof is honest. The dishonesty
is concentrated in tensor/field provenance, exactly where an ML
consumer (CORA path) would trust it most.

**Adjacent, in scope only where proof wording touches:**
- NPC (`tinytunes_npc.py`): proof report wording vs extension-only
  refusal / invented phase (audit A6) — wording alignment only here;
  NPC mechanism fix is a separate card.
- Decoder fallback naming (audit A4): confidence basis already names
  "discards unknown (FFmpeg fallback)"; decoder reroute behaviour is a
  separate card. This card only forbids confidence from silently
  absorbing unknown-discards as a mid constant (stereo 0.40).

## 2. Three-ways thinking check (Modder v4)

- **Meta-cognition:** the failure pattern is the same one the
  decision-mistake audit named — a number attached before its evidence
  was grounded. Confidence constants were calibrated as *means over
  sounding fixtures* and then applied as *per-file claims*, including
  files with no evidence. The fix must bind every number to evidence
  present in that file, or refuse the number.
- **Paradoxical-cognitive:** lowering confidence everywhere is also
  dishonest — loudness of a clean sounding file, picture bins, mono
  abstention, and gate names (silence/DC) genuinely are strong.
  Honesty is discrimination, not deflation: strong evidence keeps high
  confidence, absent evidence gets UNKNOWN, threshold-edge gets
  visibly less than decisive. A fix that makes everything 0.5 fails
  the same bar from the other side.
- **Asymmetry:** consumers downstream (ML export, future CORA) cannot
  see the basis text as easily as the number; a wrong high number
  poisons training silently, a wrong UNKNOWN only costs a datapoint.
  Where evidence is ambiguous, err toward UNKNOWN/lower — the cheap
  error. But schema breakage is also asymmetric: `null` confidence
  crashes `ml_export.py:189` (`float(...)`) today, so the honest
  representation must be priced against every consumer (§6), not
  chosen in the abstract.

**V5 crucible shadow:** sealed journal entry = this card's predictions
(§8 bars) written before implementation; kill criteria in §10;
conversion log = before/after confidence table on the fixture set,
kept with the fix; pattern registry entry: "constant calibrated as
population mean, applied as per-file claim" — third occurrence
(cap-mass, naming constants, confidence floors).

## 3. Design principles (the law this fix installs)

1. **No evidence, no number.** If the field's evidence is absent in
   this file (zero frames, zero windows, no boundaries, unknown
   discards where discards decide), confidence is UNKNOWN
   (representation §6), basis states what is missing. Floors that fire
   on absent evidence are deleted, not lowered.
2. **No bare constants.** Every confidence value must contain at least
   one per-file evidence term (coverage, margin, share, jump, check
   fraction over non-empty checks). A constant may appear only as a
   cap or scale on an evidence term, named in the basis.
3. **Certainty cap.** No confidence reads 1.0. Cap 0.95 for direct
   measurement with full evidence (matches existing gate-name cap);
   estimates cap lower per §4. 1.0 is a claim no fixture earned.
4. **Margin or say so.** Naming confidence either moves with distance
   from its deciding boundary, or its basis says "fixed rule
   confidence, not margin-aware" — the basis headline must be true
   for the name it sits on.
5. **Proof labels describe method, not hope.** `measured` only for
   deterministic transforms of decoded samples with no threshold
   inference; algorithmic estimates get their own state (§5);
   rule labels stay `tuned-on-known`; `calibrated-on-fixtures` only
   where a calibration run covering that input class actually ran
   after the change.
6. **Labels never upgrade silently.** Any consumer-visible value or
   label change ships with a schema/provenance version note (§6) and
   a CHANGELOG entry; old files keep their stored labels.

## 4. Confidence redesign, field by field

Formulas are design targets for the implementer; exact constants must
be re-earned on the calibration fixture set (§8), not copied from here.

- **loudness_bands:** evidence = timeline frames present + self-check
  checks non-empty. Value = cap 0.95 × check-pass fraction × discard
  factor, only when frames > 0 and checks exist; else UNKNOWN.
  Silence with frames: loudness *of silence* is genuinely measured —
  basis must say "silence floor measured; no sounding content" rather
  than implying content confidence. (Decision D3.)
- **tempo:** coverage × support evidence. Summary currently exposes
  window + onset_count only; either expose tempo support fraction from
  rhythm ministry (additive summary key) or cap coverage-only
  confidence at 0.75 with basis "coverage only; support strength not
  exported". No tempo → UNKNOWN (today 0.0; representation §6).
- **melody_pitch:** delete 0.30 floor. Value from yin_share and
  pitched-frame share of duration; zero total frames or zero pitched
  frames → UNKNOWN, basis "no pitch frames; melody absent, not weak".
  Interp share must reduce, not hide inside total.
- **sections:** delete 0.70 floor. Single section → confidence in
  "one loudness section" is a different claim from boundary quality:
  either UNKNOWN for boundary confidence with basis "single section,
  no boundaries to judge", or a separately-named low value. Multi-
  section: sharpness term as today, scaled, capped 0.90, basis keeps
  "loudness-only labels".
- **separation_timbre_peakiness:** constant 0.86 deleted. Evidence
  terms available: sounding-window share, picture coverage; if no
  sounding windows → UNKNOWN. Cap 0.86 retained only as scale until
  recalibration earns a number.
- **picture:** constant × factor → coverage term (windows present /
  expected, sounding share) × discard factor, cap 0.95; empty picture
  → UNKNOWN. Basis keeps mono/16k/no-phase bound.
- **stereo_space:** mono abstention stays (honest). Unknown-discards
  0.40 constant → UNKNOWN with basis "stereo sharing unknown (FFmpeg
  fallback); no stereo confidence computable" — or keep numeric only
  if D2 chooses numeric-UNKNOWN representation, then 0.0 + level
  unknown. Lossless/shared formula keeps evidence terms, cap named.

**Naming confidence:** extend margin adjustment to every texture name
using its deciding features (voice-like: pitch_confidence and
partial_frac margins; tonal-layered: partial_frac margin over 0.88;
tonal-bed: partial_frac margin + pitch-confidence distance below 0.6;
HF names likewise). Gate names (silence/too-short/DC/ultrasonic/
antiphase) are measurement-boundary claims: keep high cap but scale by
distance from gate where a distance exists (peak dB below gate,
ultrasonic share margin, channel correlation), else basis says fixed.
Basis headline becomes per-name true: "margin-aware …" only where
margin computed; otherwise "fixed rule confidence …". Antiphase
override joins the same system. Mixed stays 0.50 generic-bucket.

## 5. Proof-state taxonomy redesign

Add two states; keep all existing states and meanings:

- `measured` — deterministic transform of decoded samples, no
  threshold inference (picture_db, picture_frequencies_hz, timeline
  RMS/bands, residual_band_q as stored quantization of measured bands).
- **`estimated`** (new) — algorithmic estimate with named method
  (melody_pitch_hz, fingerprint_harmonics, partial_* quantized
  selections, stereo fields, connections formant/independence/lattice
  grades, tempo). Method named in detail string.
- `tuned-on-known` — rule labels (naming, evidence channels) unchanged.
- `calibrated-on-fixtures` — only fields/names covered by a post-fix
  calibration run including absent-evidence fixtures (§8).
- `uncalibrated` — any remaining documented constant not yet
  recalibrated; honest parking state during transition.
- `blind-tested` — reserved, unchanged.
- **`unknown`** (new, connections grade already uses it) — absent
  evidence; also the confidence UNKNOWN representation partner (§6).

Tensor map changes (`proof_state.py` + Rust `ml.rs` hardcoded JSON must
move together): melody/fingerprint/partials/stereo → `estimated`;
picture/timeline/residual stay `measured`; naming/confidence unchanged
in kind. Connections `_field` grade becomes per-field declared
(formant/independence/lattice `estimated`; split/phase/stereo-fine
declared by method), never default-`measured`; coverage already
reported, grade must not imply more than coverage. `PROOF_STATES`
tuple and `docs/ml-format.md` enum text update together; a strict
consumer refusing non-`blind-tested` is unaffected (new states are
also refused/downweighted — safe direction).

## 6. Contract compatibility (priced)

Consumers found: eye HTML (`eye.py:75-78`, JS `v.confidence*100` —
`null` renders width 0 and text "null unknown", needs a display
touch), ML export (`ml_export.py:189` `float(confidence)` — **crashes
on null today**, must change in same fix), app/TS (pass-through,
display), Rust `confidence_json` + naming parity (must move in
lockstep, gate_step6 compares), tests (`test_audio_perception.py:1089`,
`test_discards.py`, naming fixtures), `.ttml` metadata consumers
(tensor proof values change; keys unchanged).

- **D2 representation decision (owner):**
  - **Option N (recommended): `confidence: null`, `level: "unknown"`.**
    Honest, matches connections null-is-UNKNOWN law. Cost: ml_export
    + eye + Rust/TS type touches in same change; external consumers
    assuming float break loudly (fail-visible, not silent).
  - **Option Z: `confidence: 0.0`, `level: "unknown"`.** Numeric
    contract preserved; but 0.0 already means mono-abstain and
    tempo-unknown today — three meanings, one number; ML tensor
    cannot distinguish absent from measured-zero. Cheaper, less
    honest. If chosen, basis + level carry the distinction and
    ml_export must add an UNKNOWN mask channel or accept the loss
    explicitly.
- Additive provenance: `proof_state_schema: "tinytunes.proof-state/v2"`
  key in JSON + `.ttml` metadata; old keys preserved. Confidence
  objects keep keys {confidence, level, basis, proof_state}; level
  gains `"unknown"` value.
- Version: behaviour-visible labelling change → CHANGELOG entry +
  version bump decision at implementation (local pyproject already
  0.29.0 unreleased; published 0.28.2.0 untouched by this card).

## 7. Scope boundary

In: `confidence.py`, `naming.py` confidence block + antiphase
override, `proof_state.py`, `connections.py` grade declaration,
`ml_export.py` null/mask handling, eye display, Rust parity
(`step6.rs` confidence+naming, `ml.rs` tensor JSON, `connections.rs`
grade), TS types if they name confidence/proof, docs
(confidence-calibration, ml-format, connections-schema), tests.
Out: measurement/naming decisions and thresholds; decoder reroute
(A4); NPC mechanism (A6, wording only if touched); evidence-channel
scores (already tuned-on-known; their internal constants are a
separate audit); registry/cache/freeze fixes (audit D3-code/D6);
ear-before D1–D4. No seed, no programme run, no blind claim.

## 8. Acceptance bars (fixed before implementation; all must pass)

1. **Absent-evidence honesty:** empty-shaped, silent, too-short, DC,
   mono, and unknown-discards fixtures: no field reports numeric
   confidence above 0.0-equivalent/UNKNOWN for absent evidence;
   melody/sections/separation/picture floors gone (grep + fixture
   assert). Basis names the missing evidence.
2. **Discrimination kept:** sounding known-truth fixture set
   (existing calibration fixtures + absent-evidence additions):
   stated-vs-measured within ±0.15 per field as before, now including
   absent-evidence cases scored as correct UNKNOWN; loudness/picture
   on clean sounding fixtures stay ≥0.85 (no deflation-to-safe).
3. **Margin truth:** for every naming texture, a threshold-edge
   fixture reports strictly lower confidence than a decisive fixture
   of the same name; basis headline matches mechanism per name
   (asserted in tests). No name at 0.95 from a constant alone.
4. **Proof labels:** no `measured` on melody/fingerprint/partials/
   stereo/connections-heuristic fields (grep both languages);
   `estimated` detail names method; tensor JSON Python == Rust
   byte-equal; connections grade declared per field, no default.
5. **Parity:** Python vs Rust confidence+naming outputs equal on
   fixture set (existing gate mechanism); eye renders UNKNOWN
   without NaN/broken bar; ml_export writes UNKNOWN representation
   without crash and round-trips; app/TS types compile.
6. **No measurement drift:** names, measurements, thresholds byte-
   identical on fixture set before/after except confidence/proof/
   basis fields (diff asserted).
7. **Suite:** full Python test suite + Rust tests pass; runtime
   change within noise (confidence is post-processing; naming margin
   arithmetic O(1) per name).
8. **Docs:** calibration doc rerun table replaces 2026-12-14 numbers
   with post-fix run incl. absent-evidence rows; ml-format enum +
   connections-schema grade text match code; CHANGELOG entry states
   labelling change and consumer impact.

Failure of any bar = fix not done; no partial "mostly honest" ship.
If bar 2 cannot be met with honest formulas, confidence proof_state
drops to `uncalibrated` rather than constants creeping back.

## 9. Rollback and runtime

- Rollback: snapshot patch of touched files before edit; labelling-
  only change, revert restores prior outputs exactly. No data
  migration; old `.ttml`/JSON keep stored labels and remain readable.
- Runtime: implementation estimate 2–4 h machine/agent time incl.
  Rust parity + fixture recalibration; owner time ~15 min (decisions
  D1–D4 + result review). Estimate, not promise. No owner ear burden:
  this fix claims nothing about hearing.

## 10. Kill criteria (v5 shadow)

Stop and re-card if: parity cannot be held Python/Rust; honest
formulas fail bar 2 twice (then `uncalibrated` path or redesign, not
constant-tuning); consumer breakage beyond priced list appears;
measurement drift (bar 6) cannot be isolated to labelling fields.

## 11. Owner decisions

- **D1:** Confirm card → implement as designed / amend / stop.
- **D2:** UNKNOWN representation: null+level-unknown (recommended)
  vs 0.0+level-unknown (numeric contract kept).
- **D3:** Silence loudness: measured-silence high confidence with
  explicit basis (recommended) vs UNKNOWN when no sounding content.
- **D4:** New proof states `estimated`/`unknown` added (recommended)
  vs reuse `uncalibrated`/`tuned-on-known` only (no enum growth,
  weaker distinction).

## 12. What this card does not claim

Confidence after this fix is still fixture-calibrated evidence
strength, not blind-tested probability and not real-song calibration.
Naming stays `tuned-on-known`; blind test still owed. No ear,
identity, words, or universality claim moves. Ear-before D1–D4 and
audit D3-code/D6 remain open separate decisions.

## 13. Amendments after stress test (2026-12-17, supersede conflicting text above)

Separate adversarial stress: **40/60, CONFIRM WITH EXACT AMENDMENTS**
(`CONFIDENCE-PROOF-FIX-CARD-STRESS-TEST.md`). M1–M10 folded below.
Implementation still needs owner D1 plus D2–D9 rulings. Where §13
conflicts with §§1–12, §13 wins.

**M1 — Evidence corrected.** §1 stereo row was shape-dependent and
wrong for the common shape: silent lossless stereo reads stereo_space
**0.65 medium** ("lossless stereo, no encoder sharing"), not 0.40;
0.40 is only the unknown-discards branch. Channels-missing and
no-joint-stereo-entry also fall through to 0.65 — absence of a discard
entry treated as measured absence of sharing. Unknown discards leave
loudness 1.0 / picture 0.86 unreduced with a basis note. Sections
basis can lie ("single section" with two sections + empty timeline).
§4 stereo redesign gains: silent/empty/channels-unknown stereo →
UNKNOWN. Unknown-discards effect on loudness/picture/separation is
owner decision D6, not implementer choice; principle 1 and §4 must
not contradict after D6.

**M2 — Absent-evidence matrix.** Bar 1 is replaced by a fixed
7-field × 7-fixture matrix (empty-shaped, silent, silent-stereo,
too-short, DC, mono, unknown-discards) stating UNKNOWN vs
numeric-with-basis per cell, written into the implementation plan
before code and asserted by tests. Cells the matrix must decide
explicitly include picture-of-silence, sections-of-silence,
separation-of-silence (harmonic fraction is None on silence),
loudness-of-DC, stereo-of-mono. Implementer does not choose the
matrix after seeing results.

**M3 — Tempo branch pinned by arithmetic; caps per field.** The
cap-0.75 coverage-only branch breaks bar 2 (stated ≤0.75 vs measured
1.00 on correct full-coverage fixtures) and is deleted unless owner
rules D8 otherwise with bar 2 changed in the same ruling. Default
design: expose tempo support fraction as additive summary key,
priced across Python summary, app assembly, android assembly, TS
Rhythm type, gate/test fake shapes; bar 6 allowlist includes it.
Cap table (all fields, no 1.0 anywhere): loudness 0.95, tempo 0.95,
melody 0.95, sections 0.90, separation 0.86-until-recalibrated,
picture 0.95, stereo 0.65-formula-cap named in basis, naming 0.95
gates / per-name caps in margin table. Coverage clamped to [0,1].

**M4 — Input-shape contract.** Per formula, exact input keys listed
with semantics proven identical across Python result, app-assembled,
android-assembled, gate fabricated, test-fake, and old result.json
shapes — or missing-key → UNKNOWN in both languages, with fakes/gate
shapes updated in scope. Known traps: melody count semantics differ
Python vs app/android; `voiced_frames` Python-only (pitched share
must derive from keys present in all shapes or be UNKNOWN);
separation/picture keys absent from gate/test fakes (Python KeyError
vs Rust default divergence forbidden); summary average_rms semantics
differ (sounding-only vs all-frame) — silence detection must not
depend on it.

**M5 — Naming margin table complete; edge floor; antiphase bound.**
Margin features tabled per name including pitch/onset bounds,
two-route silence, DC dual margin, too-short reversed distance, HF
share-or-centroid route. Existing margin names included: edge
confidence capped ≤0.75 and edge-vs-decisive gap ≥0.10 after 2-dp
rounding (bar 3 strengthened; 0.94-vs-0.95 slope no longer passes);
basis names the route that actually fired (noise partial-route basis
must not claim flatness margin). Precedence margin: either computed
(distance to nearest rival rule) or basis admits own-threshold-only
(S1). **Antiphase parity bound stated:** Rust naming receives mono
samples only, no correlation input; parity bar excludes antiphase
unless owner prices a Rust input contract under D9. Per-name
proof_state: `calibrated-on-fixtures` only for names covered by the
post-fix calibration run; uncovered names park `uncalibrated`.

**M6 — Taxonomy per column/subfield; detail carriers named.**
Per-tensor assertion replaced by per-column table with method:
residual_band_q selection-dependence argued or relabelled with
partial_*; partial bin-selection vs quantized-value distinction kept
for ML consumer; stereo deterministic transforms stay `measured`
(definition-consistent) and the silent-window 0.0 value problem is
named as a value fix or explicit bound, not hidden by relabel;
timeline gated shares, picture floor-clip, picture_frequencies
constants each classified. Connections: all six fields declared
per subfield (split estimated; phase/coherence/balance deterministic;
mixed fields carry per-subfield grade or weakest-subfield grade with
detail). Detail carriers are exact new keys:
`tensor_proof_details_json` (.ttml + JSON proof block) and per-field
`grade_detail` (connections), in Python, Rust, docs, bar 4.
Connections grade enum growth inside `tinytunes.connections/v1` +
`ALGORITHM_SHA256` update is owner decision D7. "Strict consumer
unaffected" withdrawn: enum-validating consumers can break on new
states; breakage stated honestly in CHANGELOG.

**M7 — Null contract completed.** Consumer list gains: Rust ML
`unwrap_or(0.0)` silent-zero (must change with Python, same fix),
Rust eye template JS + `unknown` level CSS both templates, naming
confidence joined into confidence dict (ML tensor 7-vs-8 fields,
`confidence_names_json` varies), app/android/client/API/TS
pass-through named as checked, research calibration tool in scope.
"Break loudly" claim withdrawn — two consumers break silently today.
ML tensor UNKNOWN encoding is owner decision D5 (0.0+mask tensor
recommended; NaN forbidden — poisons training silently; sentinel
only if owner rules it). `proof_state_schema` writer named per
assembly point (Python CLI, API, app, android); main schema v1
float→null type change needs D7 acceptance.

**M8 — Bar 2 scoring algebra.** UNKNOWN on a sounding fixture scores
incorrect (stated 0); numeric coverage floor per field on sounding
fixtures; minimum n per field; absent-evidence rows in a separate
table; per-fixture stated/correct scatter reported with n and
coverage (S2). Attainability arithmetic shown per field under the
card's own formulas before implementation (separation cap edge
named). Loudness correctness redefined against constructed truth or
row labelled self-consistency, not calibration (self-check vs
self-check tautology removed). Constants fitted and scored on same
fixtures = regression bound stated in card + calibration doc, or
fit/score split. Stereo/shared/unknown-discards and gate/HF/
antiphase naming fixtures in plan, else those fields/names park
`uncalibrated` (D9).

**M9 — Bar precision.** Bar 3 fixture kind stated per name
(feature-dict arithmetic vs audio construction). Bar 4 grep scope =
named files + allowlist (docs/history hits excluded explicitly).
Bar 5 parity set includes absent-evidence shapes, unknown-discards,
silent-stereo; antiphase bound per M5. Bar 6 allowlist includes
additive keys (proof_state_schema, tempo support, ML mask,
grade_detail) and naming-timeline basis strings. Bar 7 names exact
commands (Python suite, cargo test, gate_step6, app gate) and a
runtime baseline/method or drops the runtime claim; picture
sounding-share scan cost named O(windows×64) both languages.

**M10 — Rollback, runtime, scope, decisions D5–D9.** Rollback =
file copies + hash manifest including untracked files, taken before
edit, restore verification command named; "patch snapshot /
byte-identical" claim withdrawn on the dirty tree. Runtime
re-estimate **4–8 h** agent time; owner time >15 min with D2–D9.
Scope gains README/STATUS confidence claims, ml-format
partial_neigh line, research calibration tool, assembly points.
NPC wording: **out** of this fix (separate card), §1 adjacent note
is context only. Evidence-channel scores: proof-wording pass in
scope or owner-accepted exclusion with named follow-up under D9 —
requested behaviour reads broader than §7 as drafted.
New owner decisions: **D5** ML UNKNOWN encoding (0.0+mask
recommended); **D6** unknown-discards effect + silent-stereo
UNKNOWN; **D7** schema versions (main v1 type change vs v2;
connections enum + algorithm sha); **D8** tempo support export
(default) vs cap with bar change; sections single-section UNKNOWN
vs low numeric; **D9** calibration expansion scope vs
`uncalibrated` parking; evidence scores in/out; antiphase Rust
contract in/out.

Should-changes S1–S6 adopted where named above (precedence margin
or admission, scatter report, unknown-level CSS + mono-abstain level
consistency, basis machine-checkable UNKNOWN tokens, parked-state
wording, pattern-registry check for future confidence-like scores).

## 14. Owner decisions conf-D2–conf-D9 amended (2026-12-17)

Owner ruled D2–D9 one by one, then chose **amend card first** before
implementation. This section records those rulings as design law. It
supersedes conflicting text in §§1–13. **Card only: no code edits,
implementation, calibration run, seed, commit, push, or release is
authorized by this amendment.** Implementation still needs conf-D1
confirm after the amended-card stress amendments are folded in.

### conf-D2 — UNKNOWN is `null` + level `unknown`

- Every absent-evidence confidence in the seven-field confidence block
  is JSON `null`, with `level: "unknown"` and a basis naming the
  missing evidence. Numeric `0.0` is not used as a synonym for absent
  evidence.
- Mono stereo abstention follows the same representation:
  `confidence: null`, `level: "unknown"`, basis states mono/no stereo
  evidence. This removes the old three-meanings-one-number problem.
- Naming confidence remains numeric only where a name was actually
  decided from present deciding evidence. A content-UNKNOWN naming
  outcome must not borrow a high gate confidence: gate certainty and
  content certainty are separate claims in basis/proof detail; if the
  implementation cannot represent both honestly in the existing naming
  object, that is a schema-v2 design item, not permission to invent a
  number.
- All consumers priced in §13/M7 must become null-safe in the same
  implementation: Python ML export, Rust ML export (delete silent
  `unwrap_or(0.0)` semantics for confidence), both eye templates + CSS,
  app/android/API/client/TS pass-through checks, research calibration
  tool, tests, and gate shapes. Silent conversion of null to 0.0
  outside the explicit ML tensor encoding in conf-D5 is a bar failure.

### conf-D3 — Silence loudness is measured, with silence basis

- Silence with timeline frames and non-empty passing self-checks keeps
  a numeric loudness_bands confidence, capped at 0.95, because the
  silence floor/band absence is a real measurement.
- Basis must say, in substance: silence floor measured; no sounding
  content; confidence is in the measured silence/bands, not in musical
  content. It must not read as content confidence.
- Empty result, zero timeline frames, or empty self-check set remains
  UNKNOWN under conf-D2. One passing check with no frames cannot earn
  numeric loudness confidence.
- Absent-evidence matrix cells fixed by this ruling: loudness-of-
  silence = numeric-with-silence-basis; loudness-of-empty = UNKNOWN.
  Loudness-of-DC and other matrix cells still must be tabled before
  code under §13/M2; DC is sounding evidence for level/bands but not
  for melody, and its basis must name DC rather than imply pitched or
  musical content.

### conf-D4 — Add `estimated` and `unknown` proof states

- Proof taxonomy gains `estimated` and `unknown` as designed in §5 and
  corrected per column/subfield in §13/M6.
- `measured` is reserved for deterministic transforms of decoded
  samples with no threshold inference or selection dependence.
  Selection-dependent quantized values are not upgraded by being
  quantized; deterministic stereo transforms are not downgraded merely
  to hide silent-window value problems.
- Detail carriers are mandatory where method is claimed:
  `tensor_proof_details_json` for tensor proof detail and per-field
  `grade_detail` for connections. A proof state without its named
  method/detail where §13/M6 requires one fails bar 4.
- Enum-validating consumers may break on new states; that breakage is
  stated honestly under schema v2 (conf-D7), not described as safe.

### conf-D5 — ML UNKNOWN encoding is `0.0` + mask; NaN forbidden

- F32 ML tensors cannot carry JSON null. UNKNOWN confidence is encoded
  as value `0.0` plus an explicit mask channel/tensor marking absent
  evidence. NaN is forbidden. Sentinel values such as -1 are not used.
- The mask must distinguish absent evidence from a measured numeric
  0.0 and from mono abstention. It must cover the variable naming
  confidence entry when present (7-vs-8 confidence fields), with
  `confidence_names_json` and mask names/order moving together in
  Python and Rust.
- Mask name, shape, dtype, order, and ML format/schema version are
  fixed in the implementation plan before code and asserted by
  round-trip tests in both languages. Dropping UNKNOWN fields or
  changing tensor shape silently is forbidden.
- Outside ML tensor encoding, conf-D2 null remains the representation;
  the mask is an encoding of UNKNOWN, not a second confidence claim.

### conf-D6 — Unknown discards and silent stereo are UNKNOWN

- Silent, empty, channels-missing, or otherwise no-sounding-stereo-
  evidence stereo_space is UNKNOWN (`null` + `unknown`), deleting the
  silent-stereo 0.65 floor and channels-missing fall-through.
- Unknown discards (for example FFmpeg fallback where encoder sharing/
  bandwidth discards cannot be computed) make every confidence field
  whose value depends on discard reduction UNKNOWN rather than
  unreduced-with-note. At minimum this covers stereo_space and the
  discard-factor use in loudness_bands, picture, and
  separation_timbre_peakiness unless the implementation plan proves,
  field by field, that a field's formula does not use discard evidence
  at all. Basis names unknown discards as the missing evidence.
- This is the strong reading of the owner ruling "Unknown discards +
  silent stereo UNKNOWN" and resolves the §3 principle-1 vs §4
  contradiction in favour of UNKNOWN. If owner intended only stereo,
  that narrowing must be ruled before implementation; implementer may
  not narrow it silently.
- Known-discards sounding stereo keeps an evidence-term formula with
  named cap; absence of a joint-stereo discard entry is not by itself
  measured absence of sharing unless decoder evidence proves channels
  and coding mode.

### conf-D7 — Schema v2 for honest UNKNOWN

- Main result schema moves to a v2 schema identifier for the
  float-to-null confidence type change; the breaking change is not
  hidden inside `tinytunes.audio-perception/v1`. Exact v2 identifier,
  `proof_state_schema` value, writer at every assembly point (Python
  CLI, API, app, android), and old-file reading behaviour are fixed
  before code.
- Connections grade enum growth (`estimated`/`unknown`, per-subfield
  grade/`grade_detail`) likewise ships as a versioned connections
  schema change with `ALGORITHM_SHA256` updated for the changed
  producer; frozen connections/v1 semantics are not mutated silently.
- ML format version/spec updates for conf-D5 mask and proof detail
  carriers. Old JSON/.ttml files keep stored labels and remain
  readable as historical v1; readers must not reinterpret old numeric
  floors as v2 honest confidence.
- CHANGELOG/docs state consumer impact plainly: null confidence,
  unknown level, new proof states, mask encoding, and any enum
  validation breakage.

### conf-D8 — Tempo support exported; sections honest

- Tempo support fraction is exported as an additive summary key; the
  coverage-only cap-0.75 branch is deleted. Carriers priced in §13/M3
  are in scope: Python summary, app assembly, android assembly, TS
  Rhythm type, gate/test fake shapes, bar-6 allowlist.
- Tempo confidence uses coverage × support evidence with cap 0.95 and
  coverage clamped to [0,1]. No tempo evidence or missing support key
  in a shape that should carry it reads UNKNOWN, not coverage-only
  numeric confidence.
- Sections: single-section / no-boundary boundary confidence is
  UNKNOWN (`null` + `unknown`) with basis stating single loudness
  section and no boundaries to judge. A separately named low numeric
  value is not used. Multi-section confidence uses boundary sharpness
  evidence, cap 0.90, basis keeps loudness-only bound. Empty timeline
  cannot produce a "single section" basis lie; basis must match the
  actual section/timeline shape.

### conf-D9 — Calibration expansion evidence

- Calibration is expanded rather than parking fields/names
  `uncalibrated` by default. Expansion covers absent-evidence matrix
  fixtures, silent-stereo, shared-stereo, unknown-discards/FFmpeg-
  fallback shape, gate names, HF names, antiphase naming where the
  chosen contract can represent it, tonal-bed/layered margins, and
  stereo_space.
- Bar 2 scoring algebra from §13/M8 is mandatory: UNKNOWN on a
  sounding fixture scores incorrect/stated 0; numeric coverage floor
  and minimum n per field; absent-evidence rows in a separate table;
  per-fixture stated/correct scatter with n and coverage reported.
- Fit/score honesty: constants fitted and scored on the same fixtures
  are labelled regression, not validation, in card, calibration doc,
  and proof basis; or the implementation plan splits fit/score
  fixtures before fitting. Loudness correctness is against constructed
  truth or the row is labelled self-consistency, not calibration.
- `calibrated-on-fixtures` may be claimed only for fields/names and
  input classes covered by the post-fix expanded run. Anything not
  covered, or failing its bar, parks `uncalibrated` with README/STATUS
  wording; constants do not creep back.
- Remaining conf-D9 sub-decisions not settled by "calibration
  expansion evidence": evidence-channel scores proof-wording in/out,
  and antiphase Rust input contract in/out. Those remain owner
  decisions before implementation; parity bar must state the antiphase
  bound if the Rust contract stays out.

## 15. Amended acceptance bars and runtime after conf-D2–D9

Bars in §8 as corrected by §13 remain, with these decision-specific
assertions added. All bars must pass; no rescue by averaging, parking
without naming, or consumer-silent-zero.

1. **Null UNKNOWN:** absent-evidence matrix cells ruled UNKNOWN emit
   `confidence: null`, `level: "unknown"`, basis naming missing
   evidence in Python and Rust; mono abstention included. Grep/test
   proof that no consumer silently converts null to numeric outside
   conf-D5 ML encoding.
2. **Silence loudness:** silent-with-frames loudness numeric ≤0.95
   with silence basis; empty/no-frame/no-check loudness UNKNOWN.
3. **Proof taxonomy:** `estimated`/`unknown` present only with §13/M6
   per-column/subfield classification and detail carriers; no
   heuristic/selection-dependent field labelled `measured`.
4. **ML mask:** UNKNOWN encodes 0.0+mask, NaN absent, measured 0.0
   distinguishable from absent, naming-entry mask order correct,
   Python/Rust round-trip equal.
5. **Unknown discards / silent stereo:** silent/empty/channels-missing
   stereo UNKNOWN; unknown-discards fields depending on discard
   reduction UNKNOWN with basis; no 0.65 silent-stereo floor and no
   unreduced full confidence on fallback shape.
6. **Schema v2:** main/connections/ML version identifiers and writers
   asserted at every assembly point; old v1 files readable as
   historical, not reinterpreted; CHANGELOG consumer impact present.
7. **Tempo/sections:** tempo support key present with identical
   semantics across shapes or UNKNOWN; no coverage-only tempo
   confidence; single-section boundary confidence UNKNOWN; multi-
   section cap/basis honest.
8. **Calibration expansion:** expanded fixture plan fixed before code;
   bar-2 algebra, scatter, n, coverage, fit/score bound, and
   per-field/per-name calibrated-vs-uncalibrated disposition reported.
   Stereo/gate/HF/antiphase debt is either covered or explicitly
   parked, never labelled calibrated by inheritance.
9. **No drift/parity/suite:** §8 bars 5–7 and §13/M9 exact commands,
   allowlists, antiphase bound, and runtime baseline/method remain.

Runtime re-estimate after decisions: **5–9 h agent time** (schema v2
assembly points + calibration expansion added to §13/M10 4–8 h);
owner time is decision review plus result review, no ear burden.
Estimate, not promise. Rollback remains file copies + hash manifest
including untracked files, taken before edit, with restore
verification; schema v2 outputs produced during a failed attempt are
quarantined, not reinterpreted as v1.

## 16. Decisions remaining

- **conf-D1:** confirm amended card → implement / amend again / stop.
  Not yet ruled; owner chose amend-first, so implementation remains
  unauthorized.
- **conf-D6 scope confirmation:** strong reading above (all discard-
  dependent fields UNKNOWN) stands unless owner narrows it before
  implementation.
- **conf-D9 sub-decisions:** evidence-channel scores proof-wording
  in/out; antiphase Rust input contract in/out (or parity bound).
- Ear-before diag-D1–D4 remain separate pending decisions; this card
  does not answer them.

Proof stays `tuned-on-known / calibrated-on-fixtures` only where that
calibration actually ran, with stereo/gate-name debt named until
conf-D9 expansion covers it. Published v0.28.2.0 unchanged; CORA waits.

## 17. Amendments after decisions stress test (2026-12-17, supersede §§14–16 conflicts)

Separate adversarial stress of §§14–16: **35/60, CONFIRM WITH EXACT
AMENDMENTS** (`CONFIDENCE-PROOF-DECISIONS-STRESS-TEST.md`). Direction
of conf-D2–D9 survives; implementation is **not** authorized. M1–M10
below are folded in. Where §17 conflicts with earlier sections, §17
wins. Card only; no code.

**M1 Scoring denominator.** "UNKNOWN on a sounding fixture scores
incorrect" is replaced by a per-field evidence-present denominator
fixed in the absent-evidence matrix before code: evidence-present
cells require numeric confidence (UNKNOWN scores stated 0/incorrect
and counts against coverage); evidence-absent cells require UNKNOWN
(numeric is a bar failure; excluded from stated/correct means,
reported in the absent table). Reclassifying a cell after seeing
results is a bar failure. Coverage floor and minimum n apply to
evidence-present cells only; proposed numbers to confirm at conf-D1:
coverage ≥0.80, n≥8 evidence-present fixtures per field, n≥4 per
naming name with edge/decisive pairs counted separately.
Silence-loudness numeric is evidence-present for loudness only and
must not inflate any pooled mean.

**M2 Matrix / two-stage conf-D1.** The full 7-field × fixture matrix,
including combined rows (silent+fallback, mono+fallback, DC+stereo,
dual-mono, one-channel-silent, near-silent stereo, too-short partial
window, picture/separation/sections-of-silence, loudness/tempo/
melody-of-DC), is not yet in this card. Therefore conf-D1 is
**two-stage**: stage 1 confirms direction + D6 scope + D9
sub-decisions; stage 2 confirms the plan-fixed values (matrix cells,
mask spec, schema identifiers/writers, min-n/coverage, tempo support
semantics, fit/score choice) before any code. "Fixed in the
implementation plan" without stage-2 owner confirmation is deleted
wherever the choice changes a bar outcome.

**M3 Silence loudness tightened.** Conf-D3 gains: all applicable
self-checks present with count stated in basis (one-check loophole
closed); either a silence-gate distance term or basis wording "fixed
silence-floor confidence, not margin-aware"; calibration includes
near-gate noise and DC with constructed-truth correctness; on unknown
discards, conf-D6 UNKNOWN wins over conf-D3 numeric unless owner
rules otherwise explicitly at conf-D1 stage 1.

**M4 Conf-D6 consent and semantic dependence.** The strong reading is
an interpretation, not yet owner-confirmed in those words; §16
"stands unless owner narrows" is deleted. Conf-D1 stage-1 wording
must restate the strong reading in one sentence for owner to confirm
or narrow; owner silence is not consent. Dependence is semantic and
fixed per field in the matrix: a field is discard-dependent if
unknown bandwidth/sharing could change its evidence, regardless of
formula shape. Deleting a discard factor to evade UNKNOWN is a bar
failure; any formula dropping discard evidence must cap confidence
and say so in basis on known-discards files too. Naming confidence
under unknown discards (HF/ultrasonic/gate names at minimum) must be
explicitly ruled in the matrix/stage-1 wording.

**M5 Null/mask assertions.** Null confidence cell `proof_state` is
`unknown`, never `calibrated-on-fixtures`; same for content-UNKNOWN
naming outcomes; silence-loudness proof_state follows its actual
calibration coverage. ML mask iff-assertion: mask=1 exactly where
confidence was null, mask ∈ {0,1}, across the whole matrix in both
languages. Old `.ttml` without mask reads as historical v1 with
mask-unknown, never all-measured. The 7-vs-8 confidence shape is
either fixed at 8 with naming masked-absent when not run
(not-run distinguished from UNKNOWN in metadata) or the card/docs
state plainly that mask gives distinguishability, not stackability;
choice is plan-fixed at conf-D1 stage 2. Absent-evidence tensor
values (melody 0 Hz on silence, stereo 0.0 silent windows) either
gain a value-absence encoding or carry an explicit bound in
ml-format and non-claims. Consumer checks are named per consumer
(render tests both eye templates, type compile, door-parity diff);
grep alone is not proof for JS/TS pass-through.

**M6 Schema v2 doors and reader test.** Exact v2 identifiers,
`proof_state_schema` value, and writer list cover every door emitting
JSON/.ttml/eye: Python CLI, API, app, android, Rust CLI, TS CLI,
client, research calibration tool, eye standalone, .ttml writers per
door — fixed in card or at conf-D1 stage 2. Door-parity bar: same
file through Python CLI, API, app, android, Rust CLI;
confidence/proof/schema fields diffed; antiphase bound stated.
Old-file test: v1 JSON/.ttml fixture fed to v2 readers and ML export
surfaces historical-v1 labelling and mask-unknown, never v2 honest
confidence. Connections `ALGORITHM_SHA256` change is priced against
cache/freeze comparability (registry U45): whether old connections
outputs invalidate and where recorded is stated before code.
Version-bump number and CHANGELOG consumer-impact text are
owner-visible before implementation.

**M7 Tempo support semantics.** Support fraction semantics (selected
tempo vs octave rival, window/onset fraction) and octave-rival term
or basis admission are defined before code (stage 2). Attainability
arithmetic for tempo and the separation cap edge is shown in the
plan before implementation. Gate/test fakes use support values
derived from named fixtures, never bare invented 1.0. Tempo cells
for aperiodic/DC/silence are fixed in the matrix.

**M8 Calibration expansion plan.** Fixture plan table before fitting:
class, count, construction real-vs-fabricated, fit/score assignment,
fixture list hashed before fitting. Fabricated-shape calibration
says so in basis/doc; it does not claim real decoder-path coverage.
Antiphase Python-only calibration with parity bound is stated as a
naming divergence by door, not only a confidence bound. Regression
(fit and score same fixtures) wording must appear in JSON basis/proof
detail at point of consumption, or fit/score split happens; doc-only
labelling is insufficient. Expansion list is a minimum; additions
allowed before fitting, none after scoring; near-gate silence,
dual-mono/one-channel stereo, tempo octave, melody interp-share, and
multi-section sharpness range are included.

**M9 Runtime/rollback honesty.** Runtime re-estimate **8–14 h agent
time** with fixture-count assumption stated in the plan; owner time
priced separately (stage-1/stage-2 decisions + matrix/scatter review,
split sessions). Exceeding the top end is stop-and-re-card under kill
criteria, not silent overrun. Schema-v2 quarantine path/naming and
dataset-exclusion check are named before implementation. Estimate,
not promise.

**M10 Consolidated bars + full remaining-decisions list.** §8, §13,
and §15 bars are replaced by one consolidated bar list in the
stage-2 plan (numbered once, exact commands, allowlists, antiphase
bound, M1 denominator, M5 iff-assertions, M6 door parity/reader
test). Obsolete §8.1 numeric-above-0.0 wording and §8.2 conflict with
conf-D6 fallback UNKNOWN are withdrawn. Remaining decisions, each
marked owner-rule vs plan-fixed-under-stage-2: conf-D1 stage 1
(direction + D6 scope sentence + D9 evidence-channel in/out +
antiphase Rust contract in/out); conf-D1 stage 2 (matrix cells, mask
name/shape/dtype/order + 7-vs-8 shape, schema identifiers/writers/
reader behaviour, tempo support semantics, fit/score choice,
min-n/coverage numbers, connections per-subfield vs weakest-subfield
grade, naming gate-vs-content representation inside schema v2,
version number). Evidence-channel exclusion, if ruled out, carries a
named follow-up card and narrows the requested-behaviour sentence;
otherwise evidence scores are in scope for proof wording.
Ear-before diag-D1–D4 remain separate.

Should-changes adopted: machine-checkable UNKNOWN-reason tokens +
human basis text; numeric level thresholds stated once; `estimated`
method-name registry with capped detail length; calibration scatter
with fixture hashes in the doc; registry DECIDED rows carry
"implementation owed, bars unmet"; pattern registry adds "deferred
to the plan" as recurrence risk.

Proof stays `tuned-on-known / calibrated-on-fixtures` only where that
calibration actually ran, with stereo/gate/HF/antiphase debt named.
Published v0.28.2.0 unchanged; CORA waits; no implementation, seed,
commit, push, or release authorized.
