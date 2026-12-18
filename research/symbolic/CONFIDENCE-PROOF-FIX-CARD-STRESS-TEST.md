# Confidence/proof fix card — adversarial stress test

Date: 2026-12-17. Card-only stress test; no card, code, or STATUS edits.
Card under test: `CONFIDENCE-PROOF-FIX-CARD.md`. Method: attempt
refutation of every design claim before any PASS (AGENTS.md self-review
rule); re-ran `build_confidence` read-only on empty/silent/variant
shapes, ran real synthetic files through `analyze_audio` (clicks 120 BPM,
440 Hz tone, silent stereo, silent mono), probed `name_from_features`
with threshold-edge feature dicts, and grepped the whole tree
(Python/Rust/TS/app/android/api/client/research/tests) for
confidence/proof consumers.

## Verdict

**CONFIRM WITH EXACT AMENDMENTS — 40/60.** Direction is right and the
audit findings A1–A3 are real, but the card as drafted is not
implementable without guessing at load-bearing points: the evidence
table's stereo row is wrong for the common shape, bar 2 is both gameable
and (on the tempo-cap branch) unattainable, the null contract is
under-priced (Rust ML silently turns null into 0.0), antiphase parity is
impossible as scoped, and several owner decisions are missing.
Implementation stays unauthorized until M1–M10 are folded into the card
and D5–D9 (M10) are ruled.

| dimension | score |
|---|---|
| Evidence accuracy | 7/10 |
| Design principles / coverage | 6/10 |
| Field redesign feasibility | 5/10 |
| Proof taxonomy correctness | 5/10 |
| Contract / consumer pricing | 4/10 |
| Bars attainability / anti-gaming | 4/10 |
| Parity / runtime / rollback | 4/10 |
| Scope / decisions / claim honesty | 5/10 |
| **Total** | **40/60** |

## What survived refutation (PASS, with evidence)

- A1 floors: empty shape → melody 0.30, sections 0.70,
  separation/picture 0.86 high; silent shape → loudness 1.0 high
  (`ministries/confidence.py:117-130`, re-run 2026-12-17). Real files
  agree: silent stereo/mono → loudness 1.0, melody 0.30, sections 0.70,
  separation/picture 0.86; 440 Hz tone → melody 1.0 (cap violation is
  live, not hypothetical); clicks → tempo 1.0, melody 0.30 with
  `ac_only_frames=22, voiced_frames=0`.
- A2 constants: edge vs decisive feature dicts both report voice-like
  0.95 (pitch_confidence 0.80/partial 0.901 vs 0.99/0.999), tonal-bed
  0.85, tonal-layered 0.80, HF 0.85/0.80, gates 0.95/0.90, all under
  basis headline "margin-aware…" (`ministries/naming.py:400-447`).
  Antiphase override hardcodes 0.95/`calibrated-on-fixtures`
  (`naming.py:539-544`).
- A3: tensor map labels melody/fingerprint/partials/stereo `measured`
  (`ministries/proof_state.py:29-43`, hardcoded again
  `rust/tinytunes-core/src/ml.rs:192`); connections grade defaults
  `measured` (`ministries/connections.py:68`,
  `rust/tinytunes-core/src/connections.rs:184`).
- Calibration never covered absent-evidence inputs; fixtures are
  sounding synthetics, n=3–15/field, all mono
  (`research/tools/confidence_calibration.py:23-47`,
  `docs/confidence-calibration.md:18-28`). Stereo_space was explicitly
  not calibrated ("calibration n/a") yet carries
  `calibrated-on-fixtures` — card understates this: it is not only the
  floors that outrun the calibration, it is the whole stereo field and
  every naming name outside the 10-fixture naming set (gates, HF,
  antiphase, tonal-bed/layered margins).

## Must-changes (exact card amendments)

### M1. Correct the evidence table; add the stereo cases the card missed

Card §1 table gives stereo_space 0.40 for empty and silent. That is
only the unknown-discards branch (`confidence.py:57-59`) and the table
never states its source shape. Verified counterexamples:

- Silent **lossless stereo** file (real `analyze_audio` run):
  stereo_space **0.65 medium**, basis "lossless stereo, no encoder
  sharing" (`confidence.py:60-72`). Empty shape with stereo lossless
  source: also 0.65. §4's stereo redesign (mono abstain / unknown →
  UNKNOWN / shared formula kept) leaves silent/empty stereo at 0.65 —
  a floor on absent evidence, violating principle 1 in the card's own
  headline case.
- **Channels missing** from decoder_report + lossless decoder →
  0.65 "lossless stereo" even if the file was mono
  (`confidence.py:54-72`: only `channels < 2` abstains; `None` falls
  through). Same for MP3 with no joint-stereo entry → 0.65
  "no joint-stereo sharing reported": absence of a discard entry is
  treated as measured absence of sharing.
- **Unknown discards**: loudness_bands 1.0 and picture 0.86 with basis
  note "no discard reduction can be computed" (`confidence.py:48-50`,
  factor stays 1.0). Card §1 adjacent scope only forbids absorbing
  unknown-discards in stereo; §4 keeps discard factor for
  loudness/picture, so FFmpeg-fallback files keep full confidence
  precisely where bandwidth/bitrate are unknown. Principle 1
  ("unknown discards where discards decide → UNKNOWN") and §4
  contradict each other.
- Loudness 1.0 needs only checks non-empty and passing: one passing
  check, empty timeline → 1.0 (verified). §4 requires frames > 0 —
  good — but the table's empty 0.0 is shape-dependent (checks empty),
  unstated.
- Sections basis lies when jumps are empty for other reasons:
  two sections + empty timeline → 0.70, basis "single section, no
  boundaries" (verified; `confidence.py:97-112`).

Amendment: restate table with source shape per row; add
silent-stereo/channels-missing/unknown-discards rows; §4 stereo gains
"no sounding stereo evidence (silent/empty/channels unknown) →
UNKNOWN"; rule explicitly what unknown-discards does to
loudness/picture/separation (UNKNOWN, cap, or unreduced-with-note —
owner decision, see M10 D6).

### M2. Absent-evidence matrix, field × fixture, fixed in the card

Bar 1 ("no field reports numeric confidence above UNKNOWN for absent
evidence") has no per-field expectation, so it cannot fail. DC is
sounding evidence for loudness but absent for melody; mono is absent
only for stereo; silence is measured for loudness (D3) but what about
picture-of-silence (floor bins are measured), sections-of-silence,
separation-of-silence (`overall_harmonic_fraction` is `None` on
silence, verified)? Too-short: timeline may hold one partial window.
Amendment: a 7-field × 6-fixture matrix (empty-shaped, silent,
too-short, DC, mono, unknown-discards; plus silent-stereo) stating
UNKNOWN vs numeric-with-basis per cell, asserted by tests. Without it
implementer chooses the matrix and bar 1 ratifies the choice.

### M3. Pin the tempo branch; cap every field

§4 offers either/or: expose tempo support (additive summary key) or cap
coverage-only at 0.75. The cap branch makes bar 2 unattainable:
calibration tempo stated 1.00 vs measured 1.00, n=4
(`docs/confidence-calibration.md:21`); clicks fixture tempo window
covers 100% (verified) and is correct, so capped stated mean ≤0.75 vs
measured 1.00 breaks ±0.15 unless incorrect/absent fixtures are added
to drag measured down — gaming by fixture selection. The support
branch is unpriced scope: summary is produced in
`audio_perception.py:420-430`, assembled separately in
`app/src/server.ts:138-146` and android `Server.java` summary block,
typed in `ts/src/cli.ts` Rhythm interface, and absent from gate/test
fake shapes; rhythm support lives inside `_select_beats`
(`ministries/rhythm.py`) and exposing it touches bar 6 (additive key
must be allowlisted). Also caps: principle 3 caps at 0.95 but §4
states no cap for tempo-with-support or melody (tone today reads
melody 1.0, tempo 1.0 — verified); coverage can also exceed 1.0 if
window/duration rounding disagrees. Amendment: choose one branch in
the card, price its carriers, state a cap per field in a table.

### M4. Input-shape contract for confidence formulas

`build_confidence`/`confidence_json` consume a result dict whose shape
differs by producer, and §4 formulas silently assume keys that are not
in all shapes:

- Python melody counts: `yin_frames` = YIN observations,
  `ac_only_frames` = ac-without-yin (`audio_perception.py:360-362`);
  app/android counts are source-string counts (`app/src/server.ts:155-161`,
  `Server.java` melody block) — different semantics, same key names.
  `voiced_frames`/`contested_frames` exist only in Python shape;
  "pitched-frame share" (§4) computed from `voiced_frames` reads
  missing→0 in Rust/app shape → UNKNOWN divergence, parity bar 5
  failure by construction.
- Gate fabricated result (`rust/gate_step6.py:150-185`) and test fakes
  (`tests/test_discards.py:20-31`,
  `tests/test_audio_perception.py:1089-1101`) lack
  separation/timbre/peakiness/picture-frequencies/melody pitch_hz.
  New formulas reading them either crash Python (`KeyError`) while
  Rust defaults 0.0, or need defensive UNKNOWN-on-missing in both.
- App summary `average_rms_db` is sounding-only, Python's is all-frame;
  silence detection via summary diverges between shapes.

Amendment: card lists, per formula, the exact input keys and proves
each exists with identical semantics in Python, app-assembled,
android-assembled, gate, and old-result.json shapes — or specifies
missing-key → UNKNOWN in both languages and updates fakes/gate shapes
in scope.

### M5. Naming margin: complete feature table, edge floor, antiphase parity bound

- §4 margin features are incomplete per name. Voice-like also decides
  on pitch_median ≤200 and onset <2.0; voice-like-range on pitch
  70–500 and onset <1.0; tonal-bed on partial >0.98 (card says margin
  over partial + pitch-confidence below 0.6 but the partial range is
  0.02 wide); HF names decide on above_core_share ≥0.5 **or**
  centroid ≥8000 plus partial 0.88; silence has two routes (peak gate;
  RMS gate + crest ≤15) with no single distance; DC has two margins
  (share ≥0.99, |offset| ≥1e-3); too-short distance runs backwards
  (shorter = more certain of the gate, content still UNKNOWN).
  Precedence margins (near-miss earlier rules) are unaddressed: a
  tonal-layered call at flatness 0.29/pitch_conf 0.76 nearly routed
  to noise. All deciding features are present in `name_from_features`
  (verified by edge probes), so feasibility is fine — the card must
  table them per name instead of examples.
- Existing margin formulas floor at 0.65–0.72 exactly on threshold
  (sparse 0.65, dense-bass 0.65, noise 0.72 — verified; noise via the
  partial route with flatness 0.05 still reports 0.72 with basis
  "flatness 0.05 margin over noise gate", which is false). Bar 3
  ("strictly lower than decisive") passes with a 0.94-vs-0.95 slope.
  Amendment: edge cap or minimum edge-vs-decisive gap (e.g. edge
  ≤0.75 and gap ≥0.10 after 2-dp rounding), applied to existing margin
  names too, and basis must name the route that actually fired.
- Antiphase parity is impossible as scoped: Rust naming receives mono
  f32 samples only (`rust/tinytunes-core/src/main.rs:233-238`,
  `step6.rs` naming_json has no override); correlation exists only in
  the Python decoder discard (`ministries/decoder.py:226-238`).
  Bar 5 "naming outputs equal on fixture set" either excludes
  antiphase (state the bound) or adds a Rust input contract (price
  it). Card currently claims both join-the-system and parity.
- Naming confidence `proof_state`/`basis` hardcode
  `calibrated-on-fixtures 2026-12-14` for every name
  (`naming.py:442-447`); §5's rule (calibrated only where a post-fix
  run covered that input class) must explicitly apply per name, with
  uncalibrated parking for uncovered names.

### M6. Proof taxonomy per tensor column and per connections subfield; detail carrier

- `residual_band_q` stays `measured` (§5) but residual is defined by
  exclusion of the top-16 peak keep-set (`ministries/ml_export.py:124-141`)
  — it depends on the same selection that makes `partial_*`
  `estimated`. Either both are selection-dependent or the distinction
  is argued; card asserts without argument. Conversely
  `partial_amp_q/phase_q/neigh_q` are quantized measurements at
  selected bins; lumping all `partial_*` as estimated loses the
  bin-selection vs value distinction an ML consumer needs.
- `stereo` → `estimated` contradicts §5's own definition: balance/
  correlation/width/centroid are deterministic transforms
  (`ministries/stereo.py:49-79`), like timeline. The real dishonesty
  is silent windows reading balance/correlation/width/centroid 0.0
  (plausible numbers, absent content) — a value problem the label
  change does not fix. `timeline` bass/mid/treble are gated shares
  (zeroed ≤-60 dB RMS), not pure transforms; `picture_db` is
  floor-clipped at -140; `picture_frequencies_hz` are constants, not
  measurements. Taxonomy needs a per-column table with method, not
  per-tensor assertion.
- Connections: **all six** fields default `measured`, not only
  formant/independence/lattice (`connections.py:68,182,256,333,369,406,454`
  all call `_field` without grade). Split (HPSS soft-mask inference)
  is estimated by any reading; phase_rad/coherence and stereo-fine
  balance/correlation are deterministic; single grade per field cannot
  represent mixed subfields (formant peaks+strength+swap-rate, lattice
  f0+shares+continuity, stereo+asymmetry). §5 "declared by method"
  defers the actual decision. Grade enum growth also touches the
  frozen `tinytunes.connections/v1` schema
  (`docs/connections-schema.md` states independence grade `measured`),
  `ALGORITHM_SHA256` producer identity (`connections.py:24`, already
  an opaque constant per audit A5), TS `grade: string`
  (`ts/src/cli.ts` ConnectionsField), and Rust test asserting
  `measured` (`connections.rs:1250`).
- "Method named in detail string" (§5, bar 4) has no carrier:
  `tensor_proof_states_json` values are plain state strings
  (`proof_state.py:53-54`, `ml.rs:192`); connections fields have no
  detail key. Amendment: name the exact new keys (e.g.
  `tensor_proof_details_json`, per-field `grade_detail`) in Python,
  Rust, docs, and bar 4 assertions — or drop the claim.
- "Strict consumer unaffected" (§5) is overreach: enum-validating
  consumers crash on `estimated`/`unknown`; downweight mappings have
  no defined weight/order for new states. State breakage honestly.

### M7. Null contract: complete consumer list and ML tensor encoding

Priced list (§6) misses verified consumers, two of which break
**silently**, refuting "break loudly (fail-visible)":

- Rust ML export: `unwrap_or(0.0)` turns null confidence into tensor
  0.0 (`ml.rs:94`) — silent, and diverges from Python crash/mask
  handling. App ML path uses Rust export (`app/src/server.ts:204-208`).
- Rust eye template duplicates the JS (`rust/tinytunes-core/src/eye_template.html:58-61`);
  `null*100 = 0` width, text "null unknown", level class `unknown`
  has no CSS (`.fill` defaults green). Card prices only `eye.py`.
- Naming confidence is joined into the confidence dict
  (`audio_perception.py:644-645`, `api_server.py:222-224`), so the ML
  confidence tensor has 7 or 8 fields depending on `--naming`;
  `confidence_names_json` already varies. Card never mentions the
  `naming` entry.
- Unpriced pass-through/display consumers (verified null-safe by
  inspection, but must be named as checked): app `index.html`
  honest-JSON + evidence proof display, android `index.html` +
  `Server.java:243-245,413`, `client.py:81-82`, `api_server.py`
  capabilities/schema, TS CLI (no confidence type). Android is absent
  from the card entirely.
- `research/tools/confidence_calibration.py:50-51,95` sums stated
  confidences — crashes on null; bar 8 rerun needs the tool in scope
  (§7 omits research/).
- ML tensor encoding for UNKNOWN is undecided: F32 cannot hold null.
  NaN poisons training silently (reverses §2 asymmetry argument);
  0.0+mask adds a tensor (spec change, `docs/ml-format.md:47`);
  sentinel -1 is a new convention; dropping the field changes shape.
  This is an owner decision (M10 D5), not implementer detail. Bar 5
  "round-trips" is undefined until encoding is chosen
  (`read_safetensors` returns raw floats, `ml_export.py:65-79`).
- `proof_state_schema` key (§6): main JSON result has no proof block
  today; who writes the key in Python CLI, API, app assembly, android
  assembly? And main `schema_version` stays
  `tinytunes.audio-perception/v1` while a field type changes
  float→null — breaking change inside v1, needs explicit owner
  acceptance (M10 D7).

### M8. Bar 2 scoring algebra: anti-gaming and attainability

- UNKNOWN scoring undefined: excluded from stated mean but counted
  correct inflates measured; scored stated=0/correct=1 drags the mean;
  excluded from both makes all-UNKNOWN pass vacuously (n=0). Combined
  with no coverage floor, melody/sections/tempo/separation/stereo can
  abstain on every sounding fixture and bar 2 still passes —
  deflation-to-safe, which §2 itself calls dishonest. Amendment:
  UNKNOWN on sounding fixture scored incorrect (or stated 0), numeric
  coverage floor per field on sounding fixtures, minimum n per field,
  absent-evidence rows scored in a separate table.
- Mean-only ±0.15 hides per-fixture error and is fragile at n=3
  (sections) / n=4 (tempo): one miss swings 0.33/0.25. Separation cap
  0.86 × evidence term <1 vs measured 1.00 already sits at the bar
  edge (diff 0.14 today); any sounding-share multiplier <0.99 fails.
  Card must show attainability arithmetic per field under its own
  formulas, or change the bar (per-fixture |stated−correct| is wrong
  for probabilistic reading; use binned/mean with n and coverage
  stated).
- Correctness definitions are partly circular/weak and inherited
  silently: loudness correctness = self-check passed
  (`confidence_calibration.py:56-57`) while loudness confidence is
  self-check pass fraction — tautology; picture = peak bin near pitch
  (pitched fixtures only); separation = harmonic-share threshold.
  Amendment: redefine loudness correctness against constructed truth
  (known RMS/band shares) or label the row self-consistency, not
  calibration.
- Constants "re-earned on the calibration fixture set" (§4) = fitted
  and scored on the same fixtures; bar 2 is then regression, not
  validation. State that bound in card + calibration doc, or split
  fit/score fixtures. Stereo and per-name naming coverage must be in
  the fixture plan (shared-stereo, unknown-discards, gate/HF/antiphase
  names) or those fields/names stay `uncalibrated` per §5.

### M9. Bars 1/3/4/5/6/7 precision

- Bar 3 fixture kind unspecified: feature-dict edge fixtures are
  trivially constructible (verified above) but test only arithmetic;
  audio edge fixtures for DC share 0.99 / ultrasonic 0.90 / HF
  partial 0.88 are a construction project. State which, per name.
- Bar 4 grep scope undefined (docs/comments/tests/history will hit
  `measured`); define files and allowlist.
- Bar 5 parity fixture set undefined; must include absent-evidence
  shapes, unknown-discards, silent-stereo, and state the antiphase
  bound (M5). Existing parity mechanism is `rust/gate_step6.py`
  (fabricated result) + app gate; bar 7 lists only Python suite +
  Rust tests — cargo test is not in CI (`.github/workflows/tests.yml`
  Python only) and gates are scripts, not tests. Name exact commands.
- Bar 6 diff allowlist must include additive keys (proof_state_schema,
  possible tempo support, ML mask tensor, grade_detail) and basis
  strings in naming timeline windows; "byte-identical except…"
  otherwise fails on its own design.
- Bar 7 runtime "within noise" has no baseline/method; picture
  sounding-share scanning windows_db is O(windows×64) in both
  languages, not pure post-processing of scalars. State measurement
  or drop the claim.

### M10. Rollback, runtime, scope, missing owner decisions

- Rollback (§9) "snapshot patch; revert restores prior outputs
  exactly" is false as stated: tree is already dirty (modified
  api_server/audio_perception/rust/ts + untracked connections files,
  verified `git status`), so a patch snapshot mixes pre-existing work;
  generated `.ttml`/eye/CHANGELOG/calibration-doc changes are not
  restored by code revert. Amendment: snapshot = file copies + hash
  manifest incl. untracked files, taken before edit, with restore
  verification command.
- Runtime 2–4 h is optimistic: two-language formula+basis parity,
  eye template, ML mask both languages, connections grades, app/
  android checks, calibration fixture expansion + reruns
  (`analyze_audio` measured 3–10 s/fixture Python; naming adds
  ~0.35 s per audio-second), 156 Python tests + Rust tests + gates.
  Re-estimate 4–8 h agent time; owner time exceeds 15 min once
  D5–D9 are included.
- Scope leaks: README:168 / STATUS.md:103 confidence proof claims;
  `docs/ml-format.md:127-128` "`partial_neigh_q` is measured";
  research calibration tool (M7); coordinator/API/app/android
  assembly points (M4/M7). NPC wording: §1 says wording alignment in
  scope, §7 says out unless touched — pick one. Evidence-channel
  scores (`ministries/evidence.py:50,375,608`: family score,
  presence_score with template constants, `tuned-on-known`) are the
  same pattern excluded by assertion; card must either include a
  proof-wording pass or record owner-accepted exclusion with a named
  follow-up, since requested behaviour ("no confidence number…")
  reads broader than scope.
- Missing owner decisions to add:
  - **D5** ML tensor UNKNOWN encoding: 0.0+mask tensor (recommended)
    vs NaN vs sentinel; mask name/spec version.
  - **D6** Unknown-discards effect on loudness/picture/separation
    (M1) and silent-stereo UNKNOWN (M1).
  - **D7** Main schema stays v1 with float→null type change, or v2;
    connections grade enum growth inside connections/v1 + algorithm
    sha update (M6).
  - **D8** Tempo support export vs cap, given bar-2 arithmetic (M3);
    sections single-section UNKNOWN vs low numeric (card either/or).
  - **D9** Calibration fixture expansion scope (stereo/shared/
    FFmpeg/gate/HF/antiphase synthetics) vs fields/names parked
    `uncalibrated`; evidence scores in/out.

## Should-changes

- S1. Precedence-margin term for naming (distance to nearest rival
  rule) or basis wording that admits own-threshold-only margin.
- S2. Calibration report shows per-fixture stated/correct scatter, not
  only means; n and coverage per field printed.
- S3. Level thresholds: `unknown` level CSS in both eye templates;
  consider whether 0.0 mono-abstain should also read level `unknown`
  for consistency under either D2 option.
- S4. Basis strings: cap length, keep machine-checkable tokens for
  UNKNOWN reason (tests assert substrings today,
  `tests/test_discards.py:57-89`).
- S5. `uncalibrated` parking: state which fields/names ship parked if
  bar 2 fails, instead of kill-criteria-only mention; README/STATUS
  wording for parked state.
- S6. Pattern registry entry (§2) is fine; add "mean calibrated,
  per-file applied" check to future confidence-like scores
  (evidence channels) explicitly.

## Claim overreach in the card itself

- §1 stereo row 0.40 (M1); "mono abstention 0.0 is the one honest
  case" misses silent-stereo 0.65 and channels-missing 0.65.
- §2 asymmetry: "external consumers assuming float break loudly" —
  Rust ML and eye JS break silently (M7).
- §5 strict-consumer safety (M6); §6 "old .ttml readable" true for
  container, unproven for confidence semantics under new encoding.
- §9 rollback byte-identical (M10); runtime estimate (M10).
- Task card "JSON schema keys unchanged" vs additive
  proof_state_schema/mask/detail keys — keys change additively; say so.

## Bottom line for parent

Confirm direction only with M1–M10 folded in and D1–D4 plus new D5–D9
ruled by owner. No implementation, no seed, proof stays
`tuned-on-known`/`calibrated-on-fixtures` (with stereo/gate-name
calibration debt named), published v0.28.2.0 unchanged, CORA waits.
