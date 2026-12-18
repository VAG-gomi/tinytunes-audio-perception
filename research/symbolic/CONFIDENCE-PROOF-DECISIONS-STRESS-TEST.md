# Confidence/proof decisions §14–16 — adversarial stress test

Date: 2026-12-17. **Card-only stress test. No code edits; card,
registry, and STATUS not edited by this test.**
Under test: `CONFIDENCE-PROOF-FIX-CARD.md` §14–16 only — conf-D2 null
UNKNOWN, D3 silence loudness measured+basis, D4 `estimated`/`unknown`,
D5 ML 0.0+mask, D6 unknown-discards + silent-stereo UNKNOWN (strong
reading), D7 schema v2, D8 tempo support + single-section UNKNOWN,
D9 calibration expansion. Read with prior stress
`CONFIDENCE-PROOF-FIX-CARD-STRESS-TEST.md` (40/60, M1–M10),
`UNKNOWNS-REGISTRY.md` (U28–U31 update), `STATUS.md`.
Twin: Modder v4 governs (safety, task card, verification); v5 crucible
shadow (kill criteria, conversion log). Method: attempt refutation
before any PASS (AGENTS.md self-review rule) — decision consistency,
bar attainability/anti-gaming, consumer/schema/ML-mask parity,
calibration-expansion burden, runtime, remaining decisions.
Evidence labels: OBSERVED = in the card/registry text; INFERRED =
arithmetic/logic consequence; UNKNOWN = not settled by §14–16.

## Verdict

**CONFIRM WITH EXACT AMENDMENTS — 35/60. Do not implement yet.**
Direction of every ruling survives refutation (null over invented
floors, mask over NaN, schema v2 over silent v1 breakage, expansion
over inherited `calibrated-on-fixtures`). But §14–16 as written are
not yet an implementable specification: the bar-2 scoring algebra
punishes the very UNKNOWNs D6/D8 mandate, D6's "depends on discard
reduction" test is gameable by deleting the discard factor, a null
confidence can still carry `calibrated-on-fixtures` proof_state,
and at least ten load-bearing specifications are deferred to "the
implementation plan" while §16 lists only three remaining decisions.
Owner silence on the D6 strong reading must not be treated as
consent to it. Fold M1–M10 below, get explicit conf-D1 wording that
includes the D6 scope and the D9 sub-decisions, then implement.

| dimension | score |
|---|---|
| Decision consistency (D2–D9 against each other and §§3/8/13) | 7/10 |
| Bars attainability / anti-gaming (§15) | 6/10 |
| Consumer / schema / ML-mask parity | 6/10 |
| Calibration-expansion feasibility and burden (D9) | 5/10 |
| Runtime / rollback / scope | 5/10 |
| Remaining decisions / claim honesty (§16) | 6/10 |
| **Total** | **35/60** |

## What survived refutation (PASS)

- **D2 null + `unknown`, mono included** removes the three-meanings
  0.0 problem (§13/M7) and matches the connections null-is-UNKNOWN
  law. No counterexample found where numeric 0.0 is more honest.
- **D5 0.0+mask, NaN/sentinel forbidden** is the only ML encoding
  that does not poison training silently; naming-entry mask order
  moving with `confidence_names_json` is correctly required.
- **D7 schema v2** honestly prices the float→null break instead of
  hiding it in v1; old files historical, not reinterpreted, is the
  right law (its test is missing — M6).
- **D8 deleting the cap-0.75 tempo branch** is arithmetically forced
  (prior M3); support export is the only branch under which bar 2
  can pass without fixture gaming.
- **D9 expansion over default parking**, with uncovered/failing
  fields still parking `uncalibrated`, correctly refuses inherited
  calibration for stereo/gate/HF/antiphase debt (registry U31).
- **D3 silence loudness numeric-with-basis** is defensible in
  principle: measured absence is evidence. Its formula, scoring
  category, and D6 interaction are not settled (M3).

## Must-changes (exact amendments)

### M1. Scoring algebra contradicts mandated UNKNOWNs — redefine the denominator per field

OBSERVED: §13/M8 + §14/D9: "UNKNOWN on a sounding fixture scores
incorrect/stated 0" plus numeric coverage floor. §14/D8: single-
section boundary confidence is UNKNOWN. §14/D6: unknown-discards
discard-dependent fields are UNKNOWN. §14/D2: mono stereo UNKNOWN;
melody with zero pitched frames UNKNOWN.
INFERRED counterexample: a clean sounding mono percussive file with
one loudness section, no pitch, no tempo, via FFmpeg fallback —
honest output is UNKNOWN on most fields, and bar 2 scores every one
incorrect and fails the coverage floor. The fix is then punished
for obeying D2/D6/D8, and the cheapest way to pass bar 2 is to
re-invent numeric confidence on exactly those cells, or to classify
hard fixtures as "absent-evidence" and move them to the separate
table (gaming by classification, which §15.8 does not forbid).
Sections is the sharpest case: single-section is common in real
material, so a sections coverage floor over sounding fixtures may
be unattainable honestly at any n.
Amendment (exact): replace "UNKNOWN on a sounding fixture" with a
per-field evidence-present denominator fixed in the matrix (M2):
each field×fixture cell is pre-classified *evidence-present*
(numeric required; UNKNOWN scores stated 0/incorrect and counts
against coverage) or *evidence-absent* (UNKNOWN required; numeric
is a bar-1 failure; excluded from stated/correct means, reported
in the absent table). Classification is fixed before code, per
cell, with the evidence named; reclassifying a cell after seeing
results is a bar failure. Coverage floor and minimum n apply to
evidence-present cells only, with the numbers stated in the card
(not the plan): propose coverage ≥0.80 and n≥8 evidence-present
fixtures per field, n≥4 per naming name (edge+decisive pairs
counted separately), or owner-ruled alternatives recorded here.
Silence-loudness numeric (D3) is evidence-present for loudness
only; it must not enter any other field's denominator or inflate a
pooled mean.

### M2. The absent-evidence matrix is still not in the card; D2/D3/D6/D8 fix only some cells

OBSERVED: §13/M2 required the 7×7 matrix "written into the
implementation plan before code". §14 fixes loudness-of-silence,
loudness-of-empty, silent/empty/channels-missing stereo,
single-section sections. Still UNKNOWN, per cell: picture-of-
silence (floor bins measured — numeric or UNKNOWN?),
separation-of-silence (harmonic fraction `None`), sections-of-
silence/DC/too-short, loudness-of-DC (basis named, formula and cap
not), tempo-of-DC/aperiodic, melody-of-DC, stereo-of-dual-mono /
one-channel-silent / antiphase / near-silent-stereo, every field
under silent+unknown-discards combined (D3 numeric vs D6 UNKNOWN —
which wins?), too-short with one partial window.
INFERRED: implementer choosing these cells after seeing fixture
behaviour is the exact failure M2 was written to prevent; §15.1
("cells ruled UNKNOWN") cannot fail for cells nobody ruled.
Amendment: the full matrix, including combined-shape rows
(silent+fallback, mono+fallback, DC+stereo), is appended to the
card itself before conf-D1 is asked. "Fixed in the implementation
plan" is deleted wherever the choice changes a bar outcome
(matrix, mask spec M5, schema IDs M6, min-n/coverage M1, tempo
support semantics M7, fit/score choice M8) — or conf-D1 becomes
two-stage: confirm direction now, confirm the plan's fixed values
before code. One of the two must be stated; currently neither is.

### M3. D3 silence loudness: no margin, one-check loophole, tautological calibration

OBSERVED: D3 requires frames + non-empty passing self-checks, cap
0.95, silence basis. It does not require a minimum check count, a
distance from the silence gate, or a defined correctness truth.
Counterexamples: (a) one passing check + frames earns up to 0.95 —
the "one passing check with no frames" sentence implies the
with-frames twin is acceptable; (b) digital-zero silence and
near-gate noise just below the silence threshold both read 0.95,
violating §3 principle 4's spirit (margin or say so) for the one
field D3 makes numeric on absent content; (c) correctness of
silence loudness against constructed truth is trivially 1.0 for
constructed silence, so stated 0.95 passes ±0.15 by construction —
calibration theatre unless near-gate fixtures are included;
(d) silent file through unknown-discards fallback: D3 says numeric,
D6 says UNKNOWN (M2 combined cell).
Amendment: D3 gains (i) minimum self-check denominator (all
applicable checks present, count stated in basis), (ii) either a
gate-distance term or basis wording "fixed silence-floor
confidence, not margin-aware", (iii) calibration fixtures include
near-gate noise and DC, scored in the loudness evidence-present
denominator with constructed-truth correctness, (iv) D6 wins over
D3 on unknown discards (or owner rules otherwise explicitly).

### M4. D6 strong reading is gameable syntactically and under-inclusive semantically; scope consent

OBSERVED: D6 makes UNKNOWN "every confidence field whose value
depends on discard reduction… unless the implementation plan
proves… a field's formula does not use discard evidence at all."
Refutation: an implementer can delete the discard factor from
loudness/picture/separation formulas, prove non-dependence, and
keep full confidence on FFmpeg-fallback files whose bandwidth is
unknown — obeying the letter, defeating the ruling. Conversely,
unknown discards damage evidence beyond the factor: picture bins
above an unknown cutoff, melody harmonics, tempo onsets, HF/
ultrasonic naming, separation harmonic share. D6 as written is
simultaneously evadable and narrower than its own rationale
("unknown discards where discards decide", §3.1).
Also OBSERVED: §14 calls D6 "design law"; §16 says the strong
reading "stands unless owner narrows it". That converts owner
silence into consent to an interpretation the owner did not state
in those words — against the standing propose-confirm-act rule.
Amendment: (i) dependence is semantic, fixed per field in the
matrix: a field is discard-dependent if unknown bandwidth/sharing
could change its evidence, regardless of formula shape; removing a
discard term to evade UNKNOWN is a bar failure, and any formula
that drops discard evidence must cap confidence and say so in
basis on known-discards files too; (ii) naming confidence under
unknown discards is explicitly ruled (HF/ultrasonic/gate names at
minimum); (iii) conf-D1 confirmation wording must restate the
strong reading in one sentence the owner confirms or narrows —
§16's stands-unless-narrowed is deleted.

### M5. Null/mask contract gaps: proof_state on null, mask iff-assertion, old-file mask absence, 7-vs-8 shape

OBSERVED gaps in D2/D5/§15.1/§15.4:
- A null confidence object's `proof_state` is never specified. As
  drafted it can remain `calibrated-on-fixtures` on an UNKNOWN
  cell — a calibrated claim about absent evidence, the original
  sin in new clothes. Same for naming proof_state on content-
  UNKNOWN outcomes, and for silence-loudness proof_state.
- §15.4 asserts distinguishability and round-trip equality, not
  the iff: mask=1 exactly where confidence was null, mask ∈ {0,1},
  across the whole matrix in both languages. A mask of all zeros
  with 0.0 values round-trips perfectly and passes as written.
- Old `.ttml` without a mask: reader behaviour unspecified. If
  absent mask defaults to all-measured, historical floors are
  silently reinterpreted as honest — violating D7's own law.
- Mask does not fix the 7-vs-8 confidence shape variability;
  datasets mixing naming/no-naming exports still cannot stack.
  D5 claims distinguishability, not stackability — say so, or fix
  shape at 8 with naming masked-absent when not run (distinguish
  not-run from UNKNOWN in metadata).
- Mask covers confidence only. Absent-evidence tensor values
  (melody 0 Hz on silence, stereo 0.0 silent windows, §13/M6)
  remain plausible numbers for the ML consumer; D4 relabelling
  does not mask them. Either scope a value-mask/NaN-free absence
  encoding for those columns or state the bound in ml-format and
  §12-style non-claims.
- "Grep/test proof no consumer silently converts null" (§15.1) is
  unprovable for JS/TS pass-through by grep; name the actual
  checks per consumer (render test both eye templates, type
  compile, door-parity diff M6).
Amendment: add all six as exact §15 assertions; null cell
proof_state = `unknown`; absent-mask old files read as historical
v1 with mask-unknown, never all-measured.

### M6. Schema v2: identifiers deferred, assembly-point list incomplete, reader test undefined

OBSERVED: D7 defers exact v2 identifier, `proof_state_schema`
value, writers, and old-file reading behaviour to "before code"
(M2 deferral problem). Assembly points named: Python CLI, API,
app, android. Not named: Rust CLI direct output, TS CLI, client,
research calibration tool output, eye standalone, `.ttml` writers
per door. Prior M4/M7 traps (app/android summary semantics,
`average_rms_db` divergence, gate fakes fabricating shapes) are
not closed by any decision; a gate fake updated with fabricated
tempo-support/proof keys can pass parity while a real door omits
them. §15.6 "old v1 readable as historical, not reinterpreted"
has no test: readable by whom, refusing what?
Amendment: (i) exact identifiers and writer list (every door that
emits JSON/.ttml/eye) in the card or two-stage D1 (M2); (ii) a
door-parity bar: same file through Python CLI, API, app, android,
Rust CLI — confidence/proof/schema fields diffed, antiphase bound
stated; (iii) old-file test defined: v1 JSON/.ttml fixture fed to
v2 readers and ML export must surface historical-v1 labelling and
mask-unknown (M5), never v2 honest confidence; (iv) connections
`ALGORITHM_SHA256` change priced against cache/freeze
comparability (registry U45): state whether old connections
outputs invalidate, and where that is recorded; (v) version-bump
number and CHANGELOG consumer-impact text owner-visible before
implementation, since published v0.28.2.0 vs local 0.29.0 makes
"v2 schema in 0.29.0" a claim a visitor must be able to check.

### M7. D8 tempo support: semantics undefined, attainability unshown, fake-shape gaming

OBSERVED: "tempo support fraction" is exported, but support for
what — selected tempo vs octave rival, window fraction, onset
fraction — is UNKNOWN; §13/M8 required attainability arithmetic
per field under the card's own formulas before implementation,
and §14–15 still defer it. INFERRED risks: support = 1.0 on
periodic noise/clicks at wrong octave gives 0.95 confidence in a
wrong tempo (registry U21 half-rate failure is live); missing-key
→ UNKNOWN makes old result.json and any lagging door read UNKNOWN
on sounding material (correct per D8, but then bar-2 coverage
depends on door, M6); gate/test fakes must invent support values,
and invented 1.0 in fakes is indistinguishable from real support
in parity tests.
Amendment: define support semantics + octave-rival term or basis
admission; show attainability arithmetic for tempo (and separation
cap edge, prior M8) in the card; fakes/gate shapes use support
values derived from named fixtures, never bare 1.0; tempo
confidence on aperiodic/DC/silence cells fixed in matrix (M2).

### M8. D9 calibration expansion: burden unpriced per fixture class, fit/score choice deferred, regression still labelled calibrated

OBSERVED: expansion list is long (absent matrix, silent/shared
stereo, unknown-discards/FFmpeg shape, gate, HF, antiphase, tonal
margins, stereo) but no fixture counts, construction method, or
per-class burden. Refutations:
- Shared-stereo and FFmpeg-fallback fixtures: fabricated result
  shapes calibrate the formula, not the real decoder path; real
  joint-stereo/fallback files need encoder/decoder construction
  the card does not price. A `calibrated-on-fixtures` claim earned
  on fabricated shapes must say so in basis/doc.
- Antiphase "where the chosen contract can represent it" is
  circular while the Rust contract sub-decision is open: Python-
  only antiphase calibration + parity bound means the same file
  gets different name/confidence by door — that is a naming
  divergence, not only a confidence bound, and §15.9 must say so.
- Fit/score: "labelled regression… or split" defers the choice
  (M2). Regression-labelled in the doc but still
  `calibrated-on-fixtures` in every JSON basis is claim overreach
  at the point of consumption; the basis/proof detail must carry
  the regression bound or the split must happen.
- Mean ±0.15 with scatter *reported* but no per-fixture or binned
  bar remains gameable by fixture selection within the expanded
  set; expansion without pre-registered fixture list (hash before
  fitting, like a manifest) invites quiet selection.
- Expansion list may be read as exhaustive; it omits near-gate
  silence (M3), dual-mono/one-channel stereo, tempo octave,
  melody interp-share, multi-section sharpness range, evidence
  channels (open sub-decision). State list is minimum, with
  additions allowed before fitting and none after scoring.
Amendment: fixture plan table in card (class, count, construction
real-vs-fabricated, fit/score assignment, hash-before-fit), basis-
level regression wording or split, antiphase door-divergence
sentence, minimum-list wording.

### M9. Runtime 5–9 h is not credible against the priced work; rollback quarantine undefined

OBSERVED workstreams after D2–D9: 7 field formulas ×2 languages,
naming margins per name ×2, per-column taxonomy + detail carriers
×2, connections six fields/subfields ×2, ML mask ×2, eye ×2,
schema writers ≥4 doors, door parity, calibration fixture
construction + reruns (prior stress: `analyze_audio` 3–10 s/
fixture Python, naming ~0.35 s/audio-second; expanded set plausibly
50–100 fixtures ×2 languages), docs/CHANGELOG/README/STATUS,
156 Python tests + Rust tests + gates. §13 said 4–8 h before
schema-v2 assembly points and calibration expansion; §15 adds
both for +1 h at the top end. INFERRED: 5–9 h is the same
optimism pattern as the original 2–4 h (prior M10). Owner time is
also understated: D1 + D6 scope + two D9 sub-decisions + matrix/
scatter review is a real adjudication load, not "decision review"
in passing. Rollback: "schema v2 outputs quarantined" — where,
named how, and what stops a quarantined .ttml entering a dataset?
Amendment: re-estimate 8–14 h agent time with the fixture-count
assumption stated, owner time priced as its own line (decisions +
matrix/scatter review, split sessions), kill criteria (§10) tied
to the estimate (exceeding top end = stop and re-card, not silent
overrun); quarantine path/naming and dataset-exclusion check
named. Estimate remains estimate, not promise — but it must be
an honest one.

### M10. §16 remaining-decisions list is incomplete; §15 bars duplicate/conflict with §8

OBSERVED: §16 lists conf-D1, D6 scope, D9 sub-decisions
(evidence-channel wording, antiphase Rust contract). Deferred
decisions not listed: matrix cells (M2), mask name/shape/dtype/
order and 7-vs-8 shape (M5), schema identifiers/writers/reader
behaviour (M6), tempo support semantics (M7), fit/score choice
(M8), min-n/coverage numbers (M1), connections per-subfield vs
weakest-subfield grade (§13/M6 either/or still open), naming
gate-vs-content representation (D2 names it a possible schema-v2
item — inside a card already shipping schema v2, so decide now or
the v2 schema ships without it and v3 is owed), version number
(M6). Confirming D1 as written authorizes the implementer to make
all of these — contradicting §13's own law that the implementer
does not choose after seeing results.
Also OBSERVED: §15 renumbers bars while §8 bars and §13
corrections "remain"; §8.1 (numeric above 0.0-equivalent) is
obsolete under null, §8.2 (loudness/picture ≥0.85 clean sounding)
conflicts with D6 UNKNOWN on fallback sounding files, §15.9
incorporates §8.5–7 + M9 by reference without naming commands.
Amendment: single consolidated bar list replacing §8+§13+§15
(numbered once, exact commands, allowlists, antiphase bound);
§16 rewritten as the full decision list with each item marked
owner-rule vs plan-fixed-under-two-stage-D1 (M2); evidence-channel
exclusion, if ruled out, carries a named follow-up card and the
requested-behaviour sentence is narrowed to match — otherwise
"no confidence number claims more than evidence" remains false
for evidence scores by design.

## Should-changes

- S1. Basis machine-checkable UNKNOWN-reason tokens (prior S4)
  now mandatory in practice: matrix tests asserting free-text
  substrings across two languages will drift; token + human text.
- S2. Level thresholds for numeric cells stated once (low/medium/
  high cut points) so `unknown` is not the only defined level;
  mono-abstain consistency is already fixed by D2.
- S3. `estimated` detail strings: cap length, method-name registry
  (one spelling per method, both languages) to keep byte-parity
  attainable.
- S4. Calibration scatter plot/table published in the calibration
  doc with fixture hashes (M8), not only means.
- S5. Registry U28–U31 wording: "DECIDED" rows should carry
  "implementation owed, bars unmet" in the same cell so a skim
  cannot read decided as done (registry itself not edited here).
- S6. Pattern-registry entry (§2) extended: "deferred to the plan"
  counted as a recurrence risk alongside constant-as-per-file-claim.

## Claim overreach in §14–16

- "Design law" (§14) for D6 strong reading the owner has not
  confirmed in those words; §16 stands-unless-narrowed (M4).
- "All consumers priced in §13/M7 must become null-safe" — priced
  list still misses doors/checks in M5/M6; grep proof overclaimed.
- D9 heading "calibration expansion evidence" — no evidence exists
  yet; expansion is a plan. Registry U31 "DECIDED direction" is
  honest; the card heading is not.
- Runtime 5–9 h (M9); owner time unpriced.
- §15 "all bars must pass; no rescue" while bars duplicate §8 and
  the scoring denominator contradicts D6/D8 (M1/M10) — as written,
  honest implementation can fail and gaming implementation pass.
- Proof footer "calibrated-on-fixtures only where that calibration
  actually ran" is correct law, but null-cell proof_state (M5) and
  regression-labelled calibration (M8) can still violate it at the
  point of consumption.

## Bottom line for parent

Confirm direction of conf-D2–D9 only with M1–M10 folded into the
card and conf-D1 worded to include D6 scope + D9 sub-decisions
(or two-stage D1 per M2). Score **35/60**. No implementation, seed,
commit, push, or release authorized by this test. Proof stays
`tuned-on-known / calibrated-on-fixtures` with stereo/gate/HF/
antiphase debt named; published v0.28.2.0 unchanged; CORA waits;
ear-before diag-D1–D4 remain separate.
