# TinyTunes mini-AI hybrid card v2 — adversarial stress test

Date: 2026-12-16. Method: attempt refutation per section; a checklist
item earns PASS only after a counterexample attempt (owner convention).
Scope: card only. **This test changed neither `MINI-AI-CARD.md` nor any
code**; it wrote only this file. No building, training, seed, draw,
holdout, commit, or CORA work was done.

Evidence read: `MINI-AI-CARD.md` (v2), `MINI-AI-CARD-STRESS-TEST.md`
(v1, 42/60), `BUG-GLITCH-HUNT-2.md`, `FIX-REPORT.md`, `STATUS.md`,
`../SHADOW-REPORT.md`, `../BIBLE-v2-DESIGN.md` laws section,
`../STACK-DESIGN.md` budget/admission lines.

Bounds carried into the test, not re-litigated: shadow follows body and
cannot move body; echo detector unvalidated and excluded (clean pad
1.0 > planted echo 0.75); calibration unfitted, `confidence=None`;
voice missed 3/3, root UNKNOWN; hard pairs unseparated, generic-abstain;
H2-12 training waits fresh-manifest calibration/admission separation;
loudness normalisation created 2 identity hallucinations while demotion
removed 2 (net 4/24 → 2/24). Symbolic v1 killed: boolean atoms,
residue-as-evidence, law-strain confidence ≈0.84 while wrong,
voice-absorbs-all, co-occurrence layered. One law worked:
one-body-one-resonance bark→layered in both fresh cases. Formant /
independence sensors real on calibration only.

## Verdict

**36/60 — CONFIRM WITH AMENDMENTS.**

The hybrid direction is evidence-shaped: laws strike, mini fits inside,
body/ear decide, v1 failure modes are excluded by name, and bars 8–10
make complexity earn its place. But v2 scores below v1's 42/60 because
the new law layer is the least-priced part of the card: every law rate,
margin, slack, pair count, and cap formula is deferred to a manifest
that does not exist yet, several "vetoes" are classifiers or gate rules
in new clothes, the ablation arms are not yet defined tightly enough
to attribute failure, and the mini is fed the law strike record — a
leak path around the very vetoes the hybrid is built on. Confirming v2
as written would confirm a blank numeric cheque. The must-changes below
are all amendable into card text before D3; none needs new evidence.
If they are not amended, the honest verdict becomes DO NOT CONFIRM.

## Scores /60 (refutation attempted before any PASS)

- **Diagnosis grounding 7/10.** Survived: v1 exclusions are correctly
  named with evidence; echo/voice/calibration bounds are honest;
  hard-pair generic-abstain is not dressed as separation. Failed:
  "proven candidate" Law A rests on n=2, and in both cases the symbolic
  system still named voice wrongly (0.95/0.86, `SHADOW-REPORT.md`) —
  the law forbade the wrong answer, it did not produce the right one,
  and the card's hybrid framing lets a reader forget the mini can make
  the same voice error inside the allowed set. Sensor evidence is
  point values (formant 0.64 vs 0.00; independence 1.00 vs 0.00/0.07)
  with no n, spread, or threshold margin in the card.
- **Scope narrowness 6/10.** Survived: one decision, forbidden inputs
  explicit, identity always INFERRED. Failed: 16 families + identity +
  ear + 8 laws + 2 architectures + shadow embedding is no longer the
  narrow job v1 priced; Law H governs a different output (identity)
  than Laws A–G (story); jurisdiction selection (step 1) is an
  unowned hidden namer — if jurisdiction is wrong, truth is excluded
  before any law fires, and no jurisdiction-error accounting exists.
- **Bars attainability 5/10.** Survived: carried bars not relaxed;
  UNKNOWN cap explicitly includes empty-allowed-set UNKNOWNs;
  attainability bound stated (bark +13/32, bass +6/32, padded-codec
  +13/128, high-confidence misses 86→≤10, UNKNOWN slack 22). Failed:
  bars 8–10 are placeholders ("pre-stated rate/margin" frozen later,
  after admission direction is visible — a margin chosen then can be
  chosen attainable); zero ≥0.9 misses is vacuous under the 0.89 cap;
  identity hallucination ≤5% of proposals has no minimum-proposal
  denominator, so near-total abstention passes vacuously or one wrong
  proposal fails at 100%.
- **Anti-overfit / holdout 6/10.** Survived: fresh manifest hashed
  before owner seed, burned regression-only, denominators fixed,
  excluded = miss. Failed: law mechanisms themselves were derived from
  burned failures (bark, machine, padded, chirp) and admission pairs
  are designed per law around the same mechanism — teaching to the
  test is possible even with frozen thresholds; law admission,
  architecture selection, and channel admission all select on the same
  admission material (multiple-comparison overfit, unpriced); reuse
  rules for a spent admission set after a failed lock are undefined.
- **Feasibility / parity 5/10.** Survived: small models, CPU/size
  budgets, determinism check, rollback trivial. Failed: effort
  (<1 h machine + manifest session + pairs + ear ~30 min) does not
  price 8 law witnesses (several do not exist as system channels:
  Law D cycle stability, Law F trajectory — sensor weak at 0.09 mean
  in stack evidence, Law C phrase/breath), 8 admission pair sets,
  4 ablation arms, 8 per-law ablations, per-channel-group ablations,
  and retraining variants; embedding dimension and parameter count vs
  training-case count are unspecified, so MLP ≤128 hidden cannot be
  audited for overfit; run9 admission dependency (H2-12) has no
  schedule or failure path in the card.
- **Stop conditions 6/10.** Survived: admission locks stop unspent,
  hunt-fix regression failure stops, no-rescue between bars, promotion
  needs owner ruling in own words. Failed: no stop if all laws fail
  admission (hybrid claim dead, holdout still spendable as mini-only);
  no admission-stage empty-set / truth-struck flood stop; no cap on
  amend-and-redraw cycles after admission is spent; failure-attribution
  equivalences (≈) undefined.

Total **36/60**.

## Section refutations

### Laws resurrecting v1 failures in new clothes

- **Law B is a classifier, not a veto.** Its second clause forbids
  single-source where independence is strong. In a layered/single
  jurisdiction that names layered by elimination. "Laws never name,
  never rank" is false in effect wherever the allowed set is small.
- **Laws A and B double-count one witness.** A strikes layered when
  independence is absent; B strikes layered without positive
  independence and strikes single-source with it. Same channel, two
  laws. Ablation then lies both ways: removing either may change
  nothing (the other covers) so a working law reads as decoration, or
  each claims the same gain at admission (criterion c) twice.
  C/D (voice/machine) have the same mirrored-pair shape.
- **Law G is the min-gate restated as a law.** "Any leg measured
  absent forbids bass; common evidence cannot compensate" is the run9
  defining-evidence gate. Counting it as a law inflates the law budget,
  double-counts gate evidence in admission criterion (c), and makes
  laws-only vs rules-only arms differ by a rule both already share.
- **Law H is not a story law.** It demotes identity proposals; its
  forbidden/legal admission pair, jurisdiction score, and ablation
  margin are undefined in story terms. It cannot pass or fail the
  §4 admission test as written.
- **Voice-absorbs-all, reversed.** Law C forbids voice for static
  hum, but nothing forbids the mini naming voice for percussive /
  sparse / noise inside the allowed set — v1's failure was voice
  permission, and permission now lives in the mini. Synthetic
  voice-glide may itself have near-static formants (voice missed 3/3,
  root UNKNOWN): Law C could veto the true voice family while passing
  admission against a formant-moving legal neighbour that the holdout
  voice family does not resemble. Breath-noise witness is confounded
  by reconstruction zizz — artefact can impersonate breath.
- **Boolean atoms, graded clothing.** A graded witness still becomes a
  binary strike at a threshold. Laws D/E/F are exactly the v1 atoms
  that did not fire (stable-machine, padding, sweep); naming a graded
  witness does not evidence that the witness exists in-system. Law F
  admits its sensor is weak; Law E depends on the unadmitted run9
  padding detector; Law D's channel is named, not measured.
- **Residue / strain re-entry.** Residue is "reported as UNKNOWN
  mass" (undefined quantity) and obligation-coverage caps confidence
  when witnesses are silent. An undefined reported mass plus a cap
  formula deferred to the manifest is law-strain confidence returning
  through the side door unless both are defined and barred from
  ranking/arbiter use in card text.

### Law budget 8 vs stack ≤4

Stack design proposed ≤4 vetoes as a complexity budget. V2 allows ≤8
admitted laws and answers the discrepancy with "admission is per law,
the active set must earn each place" — circular: the stack cap existed
precisely because per-part earning tests over-admit under multiple
comparisons. Eight laws = 256 strike combinations, union false-veto
compounding (eight independent 5% false-veto rates strike truth in
≈34% of cases), and eight admission decisions on shared material.
Displacement only bites at cap, so the expected active set is 8, not 4.
Either the active cap returns to ≤4 (candidates may be 8, admitted
active ≤4) or the card must state what evidence justifies doubling.

### Admission pairs gaming

- **Forbid-everything-but-neighbour passes.** A law striking every
  story except the legal neighbour refuses the forbidden target and
  keeps the neighbour. Criterion (c) can even improve if the neighbour
  is the truth in forbidden-target cases. The pair design stops
  forbidding *everything*; it does not stop naming by elimination.
  Missing: legal-keep measured across all legal stories in the
  jurisdiction, plus a strike-breadth cap (mean stories struck/case).
- **Legal neighbour choice is designer-chosen.** An easy, far-from-
  boundary neighbour passes keep-rate while near-boundary legal cases
  are struck in holdout. Missing: neighbour must be the hardest legal
  case (failure-neighbourhood, mechanism values where v1/weighted
  failed), with boundary ranges disjoint from calibration.
- **Rates and pair counts are blank.** A ≥ rate on an unstated n is
  unauditable: 7/8 and 70/80 are different evidence. Binomial noise
  at small n admits lucky laws. Slack in criterion (d) is likewise
  blank and can hide cross-jurisdiction damage.
- **Balanced pairs ≠ holdout prevalence.** Jurisdiction-score
  improvement on constructed pairs does not price how often the law
  fires, or false-fires, at holdout family mix.
- **Criterion (c) and per-law ablation are the same test counted
  twice** (improve-with vs worsen-without on the same material), so
  bar 10 adds no independent evidence for laws admitted under §4.

### Law strike record as mini input — leak and learn-around

The strike/silence record is a deterministic function of witnesses the
mini already receives, plus law thresholds. As an input it lets the
mini (i) use a strike as *positive* evidence for the surviving
neighbour — the veto becomes a namer, double-counting the witness;
(ii) learn silence patterns (witness UNKNOWN correlates with family /
surface / coverage), i.e. learn the measurement process, not the
sound; (iii) partially invert thresholds to reconstruct how close a
struck story was. The mini cannot output a struck story if masking is
enforced, but it can shift mass to the nearest legal proxy and can
raise neighbour confidence without new evidence — masked-softmax
renormalisation already does this mechanically, and whether training
is masked or unmasked (calibration differs) is unstated. The record
also contaminates the arms: mini-only either retains the record (not
mini-only; laws leak) or drops it (a different, retrained mini —
variance unpriced). Same defect, smaller: gate scores/vetoes as inputs
duplicate the arbiter that later overrules the mini.

### Embedding learn-around

Excluding the echo *channel* does not exclude echo from the waveform
embedding; likewise tick/zizz and voice cues the card bounds at label
level remain inside the embedding. Artefact augmentation (tick/zizz,
identity target unchanged) can also teach ignoring genuine percussive
identity cues. The M1 guard (embedding gain + artefact-probe failure
⇒ exclude) has no probe thresholds, and story gain can trade against
identity hallucination with no stated exchange rate.

### Ablation arms fairness

- **Laws-only** (laws + rules gate, no mini): the rules gate is not a
  namer of the same kind; hybrid beating it mostly proves a learned
  namer names better, not that laws help. **Mini-only** is undefined
  re strike record / masked training / retraining (above).
  **YAMNet shadow v1** has no defined story score (UNKNOWN 20/24;
  generic-abstain) — beating it by +32/512 is near-vacuous.
  **Rules-only run9** is a moving comparator: run9 manifest ruling is
  still pending, so the arm may not exist in admitted form.
- **Margins frozen after admission direction is visible** can be set
  attainable; +32 vs rules/YAMNet is labelled estimate, but laws-only
  / mini-only margins have no floor in the card. A +1 margin on 512
  cases is inside paired noise (discordant-pair count unreported).
- **Admission direction vs all four arms** on small admission material
  is noise-dominated both ways: it can stop a real hybrid unspent or
  wave through a lucky one, and evaluating arms on admission material
  that also selected laws/architecture/channels biases direction.
- **Per-law ablation** is undefined re retraining the mini without the
  law vs masking at inference; the two give different attributions,
  and redundant pairs (A/B, C/D) break the decoration test as noted.
  Per-channel-group ablation groups are undefined.

### Empty allowed set, UNKNOWN flood, confidence caps

- UNKNOWN ≤64/512 including empty-set UNKNOWNs is the right shape,
  but false vetoes mostly do not produce UNKNOWN — they convert a
  correct name into a wrong legal name. The cap therefore does not
  bound the main law damage. Missing bars: truth-struck rate and
  empty-set rate, overall and per family, at admission (stop) and
  holdout. A hard family can breach ≤6/32 UNKNOWN from empty sets
  alone while the global cap looks fine; no per-law empty budget.
- Confidence: cap 0.89 makes zero ≥0.9 misses automatic — the bar
  tests the cap, not calibration. Obligation-coverage cap formula,
  denominator (silent vs not-applicable laws), and interaction with
  temperature + masking + arbiter UNKNOWN are undefined; one global
  temperature for story and identity heads is unstated either way.
  Confidence-gap denominator (UNKNOWNs in or out) is unstated, so the
  gap can be improved by abstaining on hard cases within the UNKNOWN
  cap. Calibration fitted on calibration split while laws/architecture
  are selected on admission means the fitted temperature describes a
  system that admission may then change (disabled laws).

### Identity path contamination

D2 is undecided, yet the card already carries an identity proposal,
Law H, and bar 5. If story-only first, all three are dead weight with
undefined admission; if identity now, synthetic generator truth
contains no dog/cat identity to train on, owner clips are a separate
material path with its own bars, and YAMNet-embedding identity is
AudioSet resemblance by construction (contamination bound stated, but
the ≤5% synthetic-abstract hallucination bar does not test it).
Identity proposals are not subject to story law vetoes or the
min-gate in the order of operations. Loudness normalisation already
traded 2 hallucinations created vs 2 demoted; the card correctly
leaves the trade to fresh material, but bar 5's denominator defect
(above) means that judgement can be vacuous.

### Effort, attribution, decisions

- Effort is optimistic by roughly the whole law layer (witnesses,
  pairs, arms, ablations) and ignores the run9-admission dependency:
  if run9 admission fails or its manifest ruling stalls, H2-12 blocks
  training — the card names no stop/branch for that.
- Attribution table: "≈" undefined; laws-only ≈ hybrid can mean
  ceiling or rules-gate carrying, not laws carrying; mini-only ≈
  hybrid can mean laws silent (witness UNKNOWN), not decoration —
  strike/silence rates must accompany any attribution. Hybrid < either
  arm can be retraining variance or masked-calibration defect, not
  only the named interaction. Missing rows: all arms fail locks;
  jurisdiction-error dominant; story pass / identity fail divergence;
  ear vs bars divergence.
- D2/D3 clarity: D3 "authorizes manifest build + law-admission/
  training scope as written, stops at manifest hash for owner approve
  + seed" is self-contradictory — training/admission scope cannot be
  both authorized now and gated on a future hash/seed. Sequence
  (manifest → hash → approve+seed → calibration/admission draw → law
  admission → training → locks → holdout) and which seed draws what
  must be explicit, as must admission-material burn/reuse after a
  failed lock. D2 changes bars, Law H, inputs, and effort, so D3
  confirmation before D2 is confirmation of an undefined scope.

## Must-changes (amend into card before D3)

- **V2-M1 Active law cap.** Candidates ≤8, *admitted active* laws ≤4
  (stack budget), or state evidence justifying more; displacement
  rule applies at the active cap. Mirrored/redundant pairs (A/B, C/D)
  count as one slot unless each proves non-redundant gain with the
  other present.
- **V2-M2 Veto-only enforcement.** Remove or reclassify naming-by-
  elimination clauses: Law B second clause and Law G (gate rule) are
  not vetoes; Law H moves to the identity section with its own
  admission pair definition or is bound/report-only until D2. State
  that a law whose strike leaves a single legal story in jurisdiction
  is reported as naming-by-elimination in the strike log.
- **V2-M3 Admission numbers in card, not manifest.** Per law: pair
  count n, refusal rate, legal-keep rate, criterion-(d) slack, and
  ablation margin floor are stated in the card (manifest may tighten,
  never loosen). Legal-keep measured across all legal stories in
  jurisdiction; strike-breadth cap (mean stories struck per case);
  legal neighbour = hardest/failure-neighbourhood case, boundary
  ranges disjoint from calibration.
- **V2-M4 Strike record removed from mini inputs** (report-only in
  strike log), or a leak ablation is pre-stated: mini with vs without
  record, record excluded if it carries gain. State masked vs
  unmasked training and that calibration is fitted post-masking on the
  final admitted law set. Gate vetoes likewise report-only or ablated.
- **V2-M5 Arm definitions frozen.** Mini-only = retrained without law
  vetoes and without strike record, same training material/budget;
  laws-only, rules-only, YAMNet story-score definitions stated;
  per-law ablation = inference-masking or retraining, one choice,
  stated. Margins vs laws-only/mini-only have card-level floors and
  are reported with discordant-pair counts; margins may not be set
  after admission direction is seen.
- **V2-M6 Truth-struck and empty-set bars.** Admission stop and
  holdout bars for truth-struck rate and empty-allowed-set rate,
  overall and per family, beside UNKNOWN caps; union false-veto rate
  reported. Jurisdiction-error rate reported (truth outside
  jurisdiction set) with its own bound.
- **V2-M7 Confidence contract.** Obligation-coverage cap formula and
  denominator defined; silent vs not-applicable distinguished; story
  and identity temperatures stated separately or shared with reason;
  confidence-gap denominator defined (UNKNOWN handling); ≥0.9-miss bar
  either removed as vacuous under the 0.89 cap or cap raised by owner
  ruling so the bar tests calibration.
- **V2-M8 Identity denominator and D2 gating.** Bar 5 gains a minimum
  proposal count / recall floor on identity-bearing material, or is
  explicitly suspended under story-only D2. Identity proposals pass
  through artefact demotion + min-gate in the order of operations, or
  the exemption is stated with reason. Echo-in-embedding bound stated
  beside echo-channel exclusion.
- **V2-M9 Selection-overfit bound.** Law admission, architecture
  selection, and channel admission on shared admission material is
  named as a bound with a stated correction (e.g. admission split in
  two, or selection decisions capped and reported); admission-material
  burn/reuse rule after failed locks stated; no amend-and-redraw loop
  without new owner ruling.
- **V2-M10 Effort and dependency honesty.** Effort re-estimated
  including law witnesses D/F/C, pair builds, four arms, per-law and
  per-channel ablations; run9-admission dependency given a stop/branch
  (what happens if run9 admission fails or stalls). Embedding
  dimension, parameter count, and training-case count stated so the
  MLP budget is auditable.
- **V2-M11 Attribution completion.** "≈" given a numeric equivalence
  margin; strike/silence rates required beside attribution; rows added
  for all-arms-fail, laws-silent, jurisdiction-dominant, and
  story/identity/ear divergence. No promotion path from a failed-bars
  arm without new owner ruling.
- **V2-M12 D2/D3 sequence.** D2 decided before or inside D3 with scope
  stated for each branch; D3 authorizes manifest build only, stopping
  at hash for owner approve + seed; admission/training authorization
  is a separate explicit step after hash approval. Seed-draw mapping
  (calibration/admission/holdout) stated.

## Should-changes

- **V2-S1** Sensor evidence table gains n and spread for formant /
  independence calibration values, and Law A is labelled n=2 with the
  both-cases-still-wrong-voice fact beside "proven candidate".
- **V2-S2** Residue-as-UNKNOWN-mass defined or deleted; barred from
  ranking/arbiter use in text.
- **V2-S3** Ear-bar case selection and narration source stated
  (narration generated by system under test = circularity bound).
- **V2-S4** Gain/padding stability denominator defined (story and
  identity proposals separately).
- **V2-S5** All-laws-fail-admission stop: hybrid claim withdrawn,
  holdout not spent as mini-only under this card.

## Disposition

Card and code unchanged by this test; only this file was written.
Must-changes V2-M1..M12 and should-changes V2-S1..S5 are proposals for
amendment into `MINI-AI-CARD.md` with per-item disposition logged
there, before owner D3 confirmation. Nothing here authorizes building,
training, a seed/draw/holdout, promotion, or CORA work.
