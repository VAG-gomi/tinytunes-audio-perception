# Decision-Mistake Audit — refutation stress test (separate pass)

**Date:** 2026-12-17 · **Target:** `DECISION-MISTAKE-AUDIT.md` (unchanged by
this pass; no audit text edited) · **Scope:** audit only. No build, manifest,
seed, training, tuning, repo change, or CORA authorization follows.
**Method:** refutation first. Every audit claim below was challenged with a
counterexample or checked against the named report before scoring.
Spot-checked: `merged-gate-mini/{STATUS,REPORT}.md`,
`merged-gate-mini/harder/{STATUS,REPORT,STORY-FLOOR-DIAGNOSIS-CARD}.md`,
`merged-gate-mini/story-fix/{STATUS,REPORT,BARK-BASS-DIAGNOSIS-CARD}.md`,
`shadow-ai/{STATUS,SHADOW-REPORT-v0}.md`, `stack/run/REPORT.md`,
`displacement/run8/REPORT.md`, `displacement/run9/{STATUS,REPORT,STAGE-REPORT}.md`,
plus `SHADOW-REPORT.md` (symbolic v1), `v2/STAGE1-REPORT.md` (v2),
`displacement/BUNDLE-REPORT.md` (speed) where the audit cites those rows.

## Verdict

**33/60 — CONFIRM WITH AMENDMENTS.** The audit's central pattern (naming
before symbol-grounding; common evidence compensating absent defining
evidence; prices layered on forcing) survives refutation and its numbers are
largely accurate. It does **not** survive as written on three points:
(1) attribution is asymmetric — successes are owner rows, failures are Muse
rows, although the standing propose→confirm→act rhythm means owner
confirmation sits behind most Muse mechanisms too; (2) GROUNDED/FORCING is
applied to inconsistent units (intent in some rows, mechanism in others,
outcome in others), so the classification can be gamed by re-describing a
decision at the level that flatters it; (3) the recommendation to supersede
the owner-confirmed bridge card is not justified by the audit alone — the
bridge as carded does not train the admission band, its holdout is farther
extrapolation, and superseding an owner D1/D2 ruling needs an owner
re-ruling, not an audit inference. Must-change amendments M1–M10 below are
exact; until applied, the audit is a strong draft, not a settled record.

## Score by category (/10 each)

| Category | Score | One-line reason |
|---|---|---|
| Evidence accuracy vs reports | 8 | Numbers spot-check true; a few overstatements/compressions (below) |
| Classification fairness (owner vs Muse) | 5 | Attribution asymmetry; inconsistent unit of analysis |
| GROUNDED/FORCING definitions (gameability) | 5 | Narrative distinction, no operational test; threshold can wear grammar costume |
| World-rules draft falsifiability | 5 | Draft labelled honestly, but §0 kill criteria not applied to §6 itself |
| Recommendation (bridge supersede) justification | 5 | Sequencing argued, supersession not; conflicts frozen owner rulings |
| Completeness (missing decisions) | 5 | Major omitted decisions: runtime halving, glitch hunt, channel selection, lock design, synthetic-exam choice |
| **Total** | **33/60** | CONFIRM WITH AMENDMENTS |

## 1. Evidence accuracy — what checked true, what did not

OBSERVED true on spot-check (selection): merged seed-22 candidate 500/512
vs pair 506, global 508, no-conformal 505; harder seed-62 story self-check
36/128, extreme floor truth-struck 77/128, empty 62/128, teacher 124/128,
q05/q0.5% from 8 values / 2 unique stems per family; music rendered holdout
solo 1.0, mixture F1 0.643, OOV false-accept 0.0; words English/Bangla
synthetic macro 0.125 each, spoken diagnostic 0.1625 / 0.10; story-fix
seed-11 candidate 198/256, ensemble-only 205, UNKNOWN 26 vs 6, cap-mass
0.687 (158/230 at cap), gap 0.098, extreme diagnostic arm 83/256, bass
f0 train 50–88 → admission 92–135, bark duration 0.15–0.45 → 0.50–0.95 s,
defining-only bass 7–8/16 vs 0/16 full channels; shadow v0 proposals
13/24, generic Music 8/24, hallucinations 4/24, voice missed 3/3; stack
162/832 vs weighted 196/832, real 3/17 vs 9/17, only P6 passed ablation;
run8 headline 358/512, bark 2/32, bass 9/32; run9 admission 48/256,
16/57 predicates wrong-direction, calibration self-score = admission
score; symbolic v1 corpus 8/24 vs weighted 18/24, mean confidence ≈0.84,
bark→layered weighted 0.74/0.93 forbidden by L3 in both fresh cases;
v2 story 13/64, voice-like won 31/64; bundle ~570× wall, 700× not reached.

Overstatements / compressions found (each is a refutation hit, none fatal
alone, together they tilt the story):

- **#6 "voice absorbed all"** (v1) overstates; voice-absorbs is the v2
  finding (31/64). V1's recorded failure is 8/24 with saturated confidence.
- **#10 "trained logistic"** arbiter in run8: report says
  calibration-trained multinomial model. Minor, but exactness is the
  audit's own standard.
- **#11 omits the other half of run9:** bass 16/16 passed and the trained
  comparator scored 244/256 on the same admission material — channels
  carried the information; the gate accounting failed. Omitting this makes
  "hand directions" look like the whole story and hides the audit's hardest
  counterexample: a pure numbers model nearly solved admission.
- **#13 cherry-picks seed-22** (global mini 508 > candidate 500). On
  seed-11 global-mini-only scored 195, *below* candidate 198 and
  ensemble-only 205. "Mini learns regions very well" is seed-dependent.
- **#20 omits admission voice 0.875** and that rendered identity is also
  synthetic-generator material (see §2 circularity).
- **#21 "render cannot be heard as the word"** is INFERRED, presented as
  mechanism fact. No ear check of the word renders is in the harder
  report; ASR-direction lock also failed, which cuts both ways.
- **#25 ear 15.0/16** is not in run8's report (ear pending, "cannot
  rescue"); it comes from the later ear record. The audit mixes records
  without naming which, against its own OBSERVED definition ("in a
  report/record named here" — the ear record is not named).
- **#26 "semantics preserved"** overstates the bundle report, which records
  semantic changes and warns the ratio is producer-path speedup, not
  identical-work speedup.
- **#12 omits shadow v1 fix results** (hallucinations 4/24 → 2/24 after
  the glitch-hunt fixes) and the cases where shadow resemblance helped
  (sine-wave machine, swept alarm). Borrowed symbols were weak, not useless.

## 2. Classification fairness — owner vs Muse

The tally exposes the tilt. Pure GROUNDED rows: #1, #2, #3, #20, #24, #25,
#26 — owner or joint in six of seven. Pure FORCING rows: #5, #6, #11, #15,
#17, #18, #21, #22 — Muse sole or Muse-led in seven of eight. That
distribution is not credible under the project's own rhythm
(propose → confirm → act): the harder-exam card containing the extreme
floor (#15) was owner-confirmed (card v3, any-language scope owner-amended);
run9's min-gate (#11) was owner-confirmed D1–D4, yet #11 says "Muse" alone
while #10, the same programme family, credits "owner rulings D1–D4"; the
conformal layer (#17) and mini hybrid (#13) were owner-confirmed
architectures. Conversely #22 and #18 do name the owner inside FORCING
rows, proving the audit *can* do it — it just does not do it consistently.
§2 promises "where Muse proposed and owner confirmed, both are named";
rows #11 and #15 break that promise. This is blame-theatre by omission,
exactly what §2 disavows. It also matters practically: if confirmation
does not share authorship, the correction "owner confirms world-rules card"
carries no protection against the same failure mode.

Second fairness failure: **unit of analysis shifts per row.** #1 is
GROUNDED by intent although the gate is unpassed (outcome: no success
yet). #20 is GROUNDED by outcome (PASS) although its mechanism — a learned
classifier over rendered-generator timbres — is the same species as #21's
FORCING synthetic words; the only demonstrated difference is that timbre
classes were separable and word renders were not. Classifying by outcome
makes the audit circular: PASS ⇒ grounded, FAIL ⇒ forcing, and the
"pattern" in §1 (grounded survives, forcing collapses) becomes true by
definition. #9 splits idea/mechanism; #6 does not split law/accounting in
the class column (it does in Keep/Retire); #24 (seed discipline) and #26
(speed) are GROUNDED by epistemic/engineering virtue, not by the §2 sound
rule at all — neither is a body-causes-sound symbol decision. A reader
counting rows gets a pattern the definitions did not earn.

Counterexamples the audit must absorb: trained comparator 244/256 (run9)
and global mini 508/512 (seed-22) are forcing mechanisms that worked on
admission material; the one-body law (grounded) rests on n=2 fresh bark
cases; rendered identity (grounded) has never faced real instruments.
Grounded ≠ proven, forcing ≠ failed, on this record. The audit's §1
wording ("tended to survive") is defensible; several row classes are not.

## 3. Are GROUNDED / FORCING gameable? Yes, as defined

The definitions are narrative, not operational. Any threshold can be
re-dressed: define "strike" by an onset threshold, call the threshold a
grammar, name a falsifier chosen after seeing failures, choose the
invariance range to match the training band — and a forcing decision
passes all four §6 tests on paper. Run9 is the proof: its gate table
already had named predicates, jurisdictions and vetoes (grammar costume),
and 16/57 pointed the wrong way because nobody had shown them on audible
examples. The audit's own correction for #11 (show direction on
ear-verifiable examples *before* gating) is the operational test — but it
lives in one row, not in the §2 definition, so §6's draft grammar is not
subject to it.

Further holes: (a) no blind reclassification test — would an independent
reader, given §2 only, reproduce the 27 classes? Untested, and §2 above
suggests not; (b) no requirement that a grounded symbol *outperform* the
numeric baseline it replaces, so grounding can be pure overhead (the v5
trial's +45.5% lesson, #27, applies to grammar too); (c) implementation
always thresholds somewhere — the audit never says where detector
thresholds stop being forcing, so every future grounded implementation can
be reclassified FORCING after a failure and GROUNDED after a pass
(outcome circularity again); (d) "human can point to it in time" fails for
the audit's own relational symbols: bass *role* needs beat context,
machine *period* needs elapsed cycles, voice *trajectory* needs a window —
none is a pointable instant. §6 violates §6(a) for three of its seven
symbols unless "point to" is widened, and widening it reopens the gaming
door.

## 4. World-rules draft — falsifiable or poetry theatre?

Partial defence: §6 labels itself draft hypotheses, §8 repeats the bound,
and §0 sets kill criteria. But the kill criteria are never applied to §6:
no symbol names a concrete counterexample *sound* (specimen or synthesis
spec), no composition rule has tolerances (how much decay? how exact a
period? how slow is pad movement?), no rival-exclusion boundary separates
UNKNOWN from a weak fit. Refutation attempts succeed easily:

- **Utterance:** one dog barking in a stairwell produces strike +
  resonance + echo-layered decay — one body, layered sound; the rule
  "layered requires a second independent body" is false in reverberant
  space, and two dogs barking in unison produce one resonance family from
  two bodies. Body-count is not audible in either direction without
  further rules the draft does not state.
- **Bass role:** a solo bass line with no beat, a sub-bass drone in
  ambient music, and a bass drum all break "low pulse + pitched body +
  rhythm place" in different directions; the draft cannot say which are
  bass, so it cannot be falsified — any verdict can be rationalised.
- **Machine vs pad:** a human-played exact loop and a machine pad with
  breath-like LFO swap the draft's criteria.
- **Voice/word:** whisper (no formant trajectory of the stated kind),
  vocoder, and sung vowels held static are unclassified by the draft.

None of this refutes the *direction*; it refutes readiness. As written §6
is a vocabulary for a card, not yet a grammar, and the audit's §7 bar list
(symbol–ear agreement, invariance, falsifier rejection) has no numbers,
no ear-burden estimate, and no failure consequence for the grammar itself
— the exact shape of card that produced run9's hand directions, now in
world-rule costume. The correction carry in §7 ("must not propose a new
pricing layer without naming the audible symbol") needs its mirror: must
not propose a symbol without showing it on ear-verifiable examples and
naming the numeric baseline it must beat.

## 5. Recommendation: bridge supersede — not justified as stated

Three refutations. **First, authority:** A+B+C+D bridge and cap-mass ≤0.25
are frozen owner rulings (D1/D2 in the diagnosis card §7–§9; runtime and
calibration amendments owner-ordered and separately stress-tested 26/60
and 38/60; D3 confirm pending). An audit recommending supersession before
manifesting is recommending the owner reverse himself; that may be right,
but it must be framed as a re-ruling request with the cost named (three
stress passes and two owner amendments set aside), not as sequencing
hygiene. **Second, mechanism:** the bridge as carded does not teach the
admission band — bridge strata stop short of admission, admission
(92–135 Hz bass, 0.50–0.95 s bark) remains extrapolation, and holdout is
farther still (140–190 Hz, 1.0–1.4 s). A bridge pass therefore *does* test
invariance beyond the taught neighbourhood; "teaching the exam's
neighbourhood so numbers interpolate" misdescribes the card the audit
itself cites, and B+C+D (defining view, specialist balance) is the
grounding-by-subtraction the audit marks Keep in #23. **Third, sequencing
economics:** the audit gives no runtime or owner-ear-burden estimate for
the world-rules card (standing law: burden-free paths first; ear protocol
in §7(2) loads the owner), no date by which grammar must beat a baseline,
and its own §7(5) admits merging bridge as sampling under grammar-defined
families — which is compatible with running the bridge card's *data
design* under grammar labels rather than superseding it. "Grammar first,
bridge bounded or merged, owner re-ruling explicit" is justified;
"supersede" is not yet.

## 6. Missing decisions (completeness)

Decisions with observed consequences that the audit never classifies:

1. **Runtime halving of the harder exam** (12,416 → 6,440 cases) cut
   predicate calibration to 2 unique stems/family — the direct cause of
   the extreme-floor collapse (#15). The audit blames the percentile and
   omits the resource decision that made the percentile meaningless.
   Runtime caps recur as a forcing pressure (95-min story-fix, 2,064-case
   bridge layout) and are never audited as decisions.
2. **Bug/glitch hunt findings** (14 findings, 11/14 training-poison;
   gain/padding/aggregation seams) — data-quality decisions that poisoned
   training before any symbol question arose. Absent entirely.
3. **Channel selection itself** (selected-32, embedding PCs, absolute
   centroid as shortcut channels) — audited only as bridge repair (#23),
   not as the original decision that let position-in-band become a symbol.
4. **Admission-lock design** (candidate must beat simpler arms on
   direction) — the lock that stopped seed-22 at 500/512 and seed-11;
   arguably the most consequential governance decision, unclassified.
5. **Choosing synthetic generator families as the exam** (#4 audits family
   definition, not the prior choice to examine synthetic kinds while real
   strata stay NOT ESTABLISHED; stack generator excluded 86/832 cases,
   reconstruction picture bound ~67% rows ≥0.9, D1 4 Hz decoder cap).
6. **Identity forced UNKNOWN / story-only D2, echo ineligible, surface
   design (padded-codec), filter/balance/onset instrument construction
   (run8 deviations), music ear package never generated, Muse-picked
   seeds 19/91 weakening #24's discipline, bar-lowering to stage-1
   (bark/bass ≥5/8 is already lowered), real-data licence path deferred.**
   Each shaped outcomes the audit attributes to grounding alone.

## 7. Must-change amendments (exact)

Apply verbatim or record owner ruling against each. Audit text was not
changed by this pass; these are the required edits.

- **M1 (attribution symmetry).** In rows #11 and #15, replace Who
  "Muse" with "Muse design, owner confirmed card (run9 D1–D4 / harder
  card v3)". Add to §2 after "confirmation does not transfer authorship":
  "Confirmation is nevertheless named in every row where it occurred,
  including FORCING rows; an unnamed confirmation is an audit error."
- **M2 (unit of analysis).** Add to §2: "Class applies to mechanism, not
  intent and not outcome. A PASS does not make a mechanism GROUNDED and a
  FAIL does not make it FORCING; rows #1, #20, #24, #26 are re-labelled
  accordingly (intent/epistemic/engineering virtues are named as such,
  outside the sound-rule classes)." Reclassify #20 as MIXED (grounded
  symbol candidate, forcing synthetic-render mechanism, real stratum
  NOT ESTABLISHED) and #24/#26 as "GROUNDED (epistemic/engineering, not
  a sound symbol)".
- **M3 (counterexamples in §1).** Append to §1: "Counterexamples kept
  visible: trained comparator 244/256 (run9 admission) and global mini
  508/512 (seed-22) are forcing mechanisms that worked on admission
  material; the one-body law rests on n=2 fresh cases; rendered identity
  has faced no real instruments. Grounded is a design discipline, not a
  proven success predictor on this record."
- **M4 (operational definition).** Add to §2 GROUNDED: "…and (e) each
  unit/direction was shown on ear-verifiable examples before it may gate
  or name, and (f) the symbol must state the numeric baseline it has to
  beat. A grammar whose units were never shown to an ear is FORCING in
  symbolic costume (run9). Detector thresholds are permitted only where
  the ear-shown unit boundary is stated; post-hoc reclassification by
  outcome is forbidden."
- **M5 (pointability repair).** In §6(a) replace "a human can point to it
  in time" with "a human can point to its extent in time (instant, window,
  or relational span such as beat-place or period), with the span type
  stated per symbol".
- **M6 (kill criteria applied).** Add to §6 head: "By §0 kill criteria
  this draft is not yet a card: no symbol below yet names a concrete
  counterexample sound or composition tolerances. Each must gain (i) a
  named falsifier specimen/spec, (ii) numeric tolerances, (iii) the
  UNKNOWN boundary, before owner confirmation is requested." Add the
  stairwell-echo and unison counterexamples to the Utterance bullet and
  solo-bass/sub-drone/bass-drum to the Bass bullet as open falsifiers.
- **M7 (evidence corrections).** #6: "voice absorbed all" → "confidence
  ≈0.84 while wrong (voice-absorption is the v2 finding, #7)". #10:
  "trained logistic" → "calibration-trained multinomial model". #21:
  mark render-unhearability INFERRED, no ear check on record. #25: name
  the ear record source for 15.0/16. #26: "semantics preserved" →
  "no semantic cut taken to chase the number; bundle records semantic
  changes and the ratio is producer-path, not identical-work, speedup".
  #12: add shadow v1 fix outcome (hallucinations 4/24 → 2/24).
- **M8 (bridge recommendation).** Replace §7 "before manifesting the
  bark/bass bridge card" framing with: "This asks the owner to re-rule
  frozen D1 (A+B+C+D) / D2 (cap-mass ≤0.25) with D3 pending; cost named:
  three stress passes and two owner amendments set aside or merged. The
  bridge as carded stops short of the admission band and its holdout is
  farther extrapolation, so a bridge pass would test invariance, not
  only interpolation; B+C+D defining-view discipline is kept either way.
  Options for owner: grammar-first with bridge merged as sampling under
  grammar families / bridge first as bounded stage-1 / grammar card in
  parallel with no seed spent." Delete "supersede" as the default verb.
- **M9 (missing decisions).** Add rows or a §3a listing at minimum:
  runtime halving → 2-stem calibration; glitch-hunt training-poison
  findings; channel selection / shortcut channels; admission-lock
  direction design; synthetic-exam choice + generator exclusions;
  Muse-picked seeds as bound on #24. Each with Who/Class/Evidence or an
  explicit "not classified, reason" line.
- **M10 (card bars).** In §7(4) add: "bars must include numeric
  thresholds, owner ear-burden estimate with burden-free alternative,
  the numeric baseline grammar must beat, and the failure consequence
  for the grammar itself (what result sends §6 back as poetry theatre)."

Should-change (not blocking): name report files per row (OBSERVED
definition requires named records; most rows name none); split #6 class
column into law/accounting like #9; state row-class tally so readers do
not recount a tilted pattern; date-bound #27 trial numbers to their
record.

## 8. Bounds of this stress pass

Spot-checks read STATUS/REPORT-level records named above, not raw JSON or
programme code; attribution of owner confirmation rests on those records
and standing rhythm, not chat transcripts. Scores are judgement under
refutation, not measurements. Nothing here authorizes build, manifest,
seed, bridge supersession, or grammar-card implementation; next gate is
owner ruling on M1–M10 and on the bridge re-ruling question in M8.
Proof state unchanged: `tuned-on-known / calibrated-on-fixtures`;
published v0.28.2.0 (`fdf622f`) untouched; audit file unmodified.
