# Ecological Production — MANIFEST-V6 refutation stress test

Date: 2026-12-19. Independent refutation pass; no implementation,
material collection/download, training, exam, seed draw, gate entry, or
CORA authorized. Inputs: `MANIFEST-V6.md`, `SUPPLY-COUNTS-V5.md`,
`STRESS-TEST-V5.md` (47/60 AMEND; its 8 must-changes folded into
MANIFEST-V5 v5.1 §8). All arithmetic recomputed in this pass.

## Score: 41/60 — AMEND. Do not approve/freeze as-is; do not stop.

The shrink itself is honest and the right direction: 300 real clips,
6 seen + 1 unseen cell, no synthetic engine to build or leak, no mixes,
dropped scope named in the verdict, abstentions score incorrect,
ear abandonment burns the attempt. What blocks approval is that v6
quietly regresses several v5.1 must-change fixes while claiming only
to shrink (family floors, invariance stratification, draw algorithm,
baseline on unseen), the seen bars can be passed by a plain 6-way
cell classifier with a lookup table — no separable action/body fields
required — the supply numbers are inherited from a different layout
and never recomputed under v6 rules, "macro" is undefined in a way
that flips verdicts, and POWER-CAPPED branches let decay/invariance/
wash bars evaporate inside a PASS. All fixable on paper plus one
supply rerun; none fixed yet.

| Category | /10 | Why |
|---|---:|---|
| Diagnosis & coverage honesty | 8 | Shrink ledger names dropped cells, costs, and claims; 7-of-25 in the PASS name. Docked: seen-cell determinism (§2) and designer-known unseen cell (§5) not stated; effective difficulty fall vs v5.1 not quantified. |
| Taxonomy & scope | 6 | 6+1 cells frozen, dropped scope enumerated. Docked: 4 of 6 seen cells have deterministic action↔body mapping; liquid/vocalize action=body same-name coupling; blow×liquid family truth (Gurgling/Boiling as "blow") unexamined. |
| Material supply feasibility | 6 | Reserve term now binds on paper; tightest cells named. Docked: comp-capped counts are v5-layout numbers, not a v6 allocation; reserve beyond face demand is 10 clips, not 1.5×; sacrifice priority and claim-shrink mechanics dropped/undefined. |
| Bars, power & attainability | 6 | Integer thresholds mostly clean; precision printed for 3 quantities. Docked: ≈30 sub-bars recounts to 33–34; "macro" undefined (pooled vs class-average flips PASS/FAIL); per-cell joint floor 40% is near-vacuous; bootstrap gate far weaker than the bars it guards; ear/S6/cell CIs unprinted. |
| Leakage, baselines & scoring | 7 | Train=dev=60 pinned, no proxy-unseen dev, sealed predictions, abstention penalized. Docked: pretraining/external-data/hand-rule provenance unbarred; burned/seen-pool exclusions not restated; baseline moved off the unseen cell and unspecified enough to strawman; ear selection/match target ambiguous. |
| Verdicts, burden & stop rules | 8 | PASS name carries 7-of-25, real-only, partial ear, coarse precision; failure cannot re-expand. Docked: PASS vs POWER-CAPPED/INCOMPLETE precedence undefined — a PASS with capped decay/invariance/wash is not excluded; claim-shrink would falsify the fixed PASS name. |

## 1. Arithmetic recomputation — mostly reconciles, three exceptions

OBSERVED, recomputed:

- Exam 240 + 30 + 30 = **300**; seen class totals strike/metal 80,
  all other claimed classes 40, sum 240 both fields. Dev 6×10 = 60.
  Owner burden 8 + 16 = 24. ✓
- Supply gate: max(ceil(1.5×40), 50) = **60** seen; ceil(1.5×30) =
  **45** unseen/S6. ✓ as formulas (but see §4: face demand is
  40 exam + 10 dev = 50, so reserve beyond face is 10 clips =
  20% of face, attrition tolerance at exactly-gate supply 10/60 =
  16.7% — "1.5× reserve binds" overstates what an approver hears).
- Precision: per-class n=40 Wilson half-width ≈13.7 pts at 70%,
  14.2 at 65% (claimed ±14 ✓); macro n=240 ±5.0 at 80% (✓ if
  pooled — see below); unseen joint 21/30 Wilson 52–83%, half-width
  15.6 (claimed ±16 ✓). Unprinted: ear 12/16 Wilson **51–90%**
  (±20), S6 24/30 63–91%, per-cell joint 16/40 26–55%,
  strike/metal floors n=80 ≈±10. "Precision printed wherever
  quoted" currently covers 3 of the quoted quantities.
- Integer thresholds: action macro 192/240, action floors 28/40
  (strike 56/80), body macro 180/240, body floors 26/40 (metal
  52/80), cell joint 16/40, unseen joint 21/30, unseen action
  24/30, unseen body ceil(22.5) = **23/30 = 76.7%** (not 75.0 —
  print it), S6 24/30 per field, UNKNOWN cap ≤40/270 per field,
  baseline margin 10 paired points = **24 net clips** at n=240,
  ear 12/16.

**Exception 1 — sub-bar count.** §4 claims ≈30. Enumerating each
separately fail-able threshold as written: seen 1+5+1+5+6+1 = 19;
unseen 3 → 22; S6 two fields 2 → 24; wash 1 → 25; UNKNOWN cap
two fields 2 → 27; confidence terciles two fields 2 → 29; decay
1 → 30; invariance gain + codec 2 → 32 (±6 dB as two sub-variants
→ 33); ear 1 → **33–34**, before ear-coverage and the 2 bootstrap
thresholds. Same undercount direction as v5 (≈118 claimed ≈64–82),
smaller magnitude. Joint ≥50% at independence needs ≈97.9%/bar at
33, not ≈97.7% at 30; correlation helps, but the count in the
manifest should be the count in the exam. Conditional bars
(decay/invariance POWER-CAPPED branches) also make the effective
count variable — state the range and which bars can drop out.

**Exception 2 — "macro" undefined, verdict-flipping.** Action/body
"macro ≥80%/75%" with strike/metal at n=80 and other classes at
n=40: pooled accuracy and unweighted class-average differ.
Construction: strike 80/80, other four actions 28/40 each (all
floors pass) → pooled 192/240 = 80.0% **PASS**, class-average
(100+70×4)/5 = 76% **FAIL**. Reverse constructions exist. §2's
"macro n=240, CI ±5" implies pooled, but a class-average has no
n=240 CI. Pin the formula and integer threshold for bars 1 and 3
(and confirm baseline joint, bar 6, is pooled).

**Exception 3 — supply numbers are not v6 numbers.** The comp-capped
counts (pluck×string 81, blow×metal 89, blow×liquid 133, …) come
from the v5 layout: exam 25/cell, mix tranches, 50% family cap
(60% blow×metal), v5.1 family floors, per-cell computation ignoring
cross-cell uploader use. V6 changes every one of those parameters
(exam 40, no mix, 60% cap everywhere, ≥3 family floor, exam/dev/
cross-cell uploader disjointness at larger tranche sizes: minimum
18 distinct uploaders per seen cell, ≥128 distinct across the exam).
"Every cell clears its gate with reserve" is therefore **not
established under v6 rules**; it is an inherited upper bound under
other rules. A constructive v6 allocation (gate reserve allocated
disjointly, not just face demand) must be rerun before approval —
the exact must-change v5 imposed and v6 skipped.

## 2. The seen bars do not test separation — cell classifier + lookup passes

This is the central refutation. In the 6 seen cells the action↔body
mapping is nearly deterministic: membrane→strike, string→pluck,
vocal-tract→vocalize, liquid→liquid-event (seen), and
pluck/vocalize/liquid-event/blow each appear on exactly one body.
Only strike (metal/membrane) and metal (strike/blow) are ambiguous.
A plain **6-way cell classifier** whose output cell is split by a
lookup table into action+body fields has action accuracy ≥ cell
accuracy and body accuracy ≥ cell accuracy (strike×metal↔
strike×membrane confusions keep action correct;
strike×metal↔blow×metal keep body correct). At ~80% cell accuracy
it passes bars 1–5 with no separable fields, no action
representation, no body representation. Two cells
(vocalize×vocal-tract, liquid-event×liquid) are same-name
action=body: one label copied to both fields, floors resting on
identical clips, both macros double-counting one success.

Consequences that must be stated or fixed:

- Seen PASS is evidence of 6-way cell classification on real clips,
  **not** of action/body separation. The entire separation claim
  rests on 30 unseen clips. The verdict enumeration should say so,
  or a seen bar must break the lookup (e.g. per-cell joint floors
  with teeth — current 16/40, Wilson 26–55%, is near-vacuous:
  pooled joint ≥55% is already implied by the two macros
  (80+75−100), so cell floors sum to 96 against an implied 132;
  a cell at joint 40% with action 70%/body 65% sits inside PASS).
- There is **no pooled seen-joint bar**; joint appears only as
  baseline margin (bar 6). Model joint 55% vs baseline 45% passes
  bar 6. Meanwhile unseen joint ≥70% is stricter than the seen
  joint the macros imply (≥55%) — the hardest joint bar sits on
  the smallest, noisiest denominator (n=30; at true 70% the pass
  probability is 59%, at true 60% still 18%).
- Unseen single-cell honesty: blow×liquid cannot distinguish true
  composition from an elimination heuristic ("liquid body, not
  liquid-event, therefore blow") because strike/pluck/vocalize on
  liquid and blow on membrane/string/vocal-tract are untested.
  One pairing, one direction, designer-known in advance (§5).
  The claim as worded in §1 ("one unseen action×body pairing") is
  honest; any quote dropping "one pairing, blow×liquid only,
  elimination heuristic not excluded" is broader than earned.
  Put that bound in the verdict enumeration.

## 3. Family composition — v5.1 floors regressed, tokenism loophole

V5.1 §8.3 (a must-change fix): per-tranche family floors
8/5/4/3 by family count, 50% cap, dev/exam family-share matching
±20 pts, pooled share >50% named. V6 §3: cap loosened to 60% for
every cell, floor cut to ≥3 clips and only for families at ≥10%
"supply share", dev matching dropped, pooled-share naming dropped.
Constructions inside PASS:

- strike×metal (8 screened families): Bell 24/40 (60%) + five
  families token 3–4 each + two families excluded-named. PASS
  quoted as "strike×metal" is 60% one instrument family; token
  families at joint 0/3 are printed/named but not barred.
- vocalize: Bark 24/40 + Speech/Singing/Bird token shares —
  "vocalize×vocal-tract" mostly barking. liquid×liquid: Stream
  24/40, Drip/Splash/Rain token. blow×metal: one of
  Trumpet/Brass/Harmonica at 24/40 (and Brass vs Trumpet taxonomy
  overlap is a metadata-label artifact, not annotated truth).
- Families under 10% supply share can vanish from the exam
  **silently** — the naming duty only covers ≥10% families.
  "Supply share" denominator is undefined (screened clips?
  comp-capped? uploaders?), and family assignment is keyword
  metadata, gameable and unverified by annotation.
- Dev has no composition rule at all: 10 clips/cell can be one
  family, disjoint in family distribution from the exam tranche
  (the v5 allocation artifact, now legal by design). Tuning on an
  easy-family dev while the exam draws another distribution — or
  the reverse, choosing dev to match model strengths — is
  unconstrained.

Restore v5.1 floors/matching scaled to N=40 (or argue the weaker
rule explicitly as a shrink cost in §1 — currently §1 does not
mention composition weakening at all, so the shrink ledger is
incomplete), define supply share, name every excluded screened
family regardless of share, and bar or bound token-family 0%.

## 4. Supply gate, annotation truth, real-only leakage

- **Reserve reading.** Gate 60 vs face 50: at exactly-gate supply,
  annotation attrition above 16.7% breaks face demand. Tightest
  cells on inherited numbers: pluck×string comp-capped 81 vs gate
  60 (slack 21; 61.7% of the comp pool must survive screening to
  meet face demand), blow×metal 89 vs 60 (56.2% survival).
  Attrition is not uniform across families/uploaders; binding-family
  slack is unknown because the v6 allocation was never run (§1).
- **Sacrifice/shrink mechanics undefined.** V5.1 pinned sacrifice
  priority exam > mix > dev; v6 drops it. Shortfall ⇒ "exactly one
  predeclared cap per cell (claim-shrink ruling or INCOMPLETE)":
  cap undefined, predeclared where/when, chooser unnamed, and
  several cells shrinking at once would falsify the fixed PASS
  name ("7 of 25: 6 seen + 1 unseen") with no renamed-verdict rule.
  Sequence (§6) puts the supply gate before implementation/dev
  tuning, which is good — say explicitly that shrink rulings happen
  before any dev result is seen, and how the verdict name changes.
- **Annotation truth underspecified.** Agreement ≥80% per cell:
  per field or joint? Adjudication procedure absent. Annotators
  blind to keyword/family/title/uploader? If they see "bubbling
  water" metadata, truth is a metadata echo and the exam tests
  keyword recovery. Isolation/duration/trimming/loudness criteria
  absent from v6 (inherited from v5/v4 only if the layering rule
  says so — "supersedes wherever conflict" leaves every unrepeated
  v5/v4 provision in ambiguous force, including provisions v6
  intends to drop). State whether v6 is standalone or layered, and
  list inherited provisions by section.
- **Blow×liquid truth risk.** Families Gurgling/Boiling: boiling is
  not obviously a "blow" action, gurgling is plausibly
  liquid-event×liquid. If annotators label honestly, the unseen
  cell may collapse at the agreement gate or survive only by
  instructing annotators that bubbling = blow, which manufactures
  the compositional claim. The action semantics for this cell need
  a ruling before supply is counted, not after.
- **Real-only leakage surfaces unbarred.** No statement on
  pretrained embeddings/models (whose corpora contain bubbling,
  bells, barking — possibly these very clips), external data, or
  hand rules derived from previously heard material. Burned/seen ID
  and uploader exclusions (1,152 IDs / 75 uploaders in v5 screens)
  and seen-pool bounds are referenced only as "v5 bound carried"
  for composition; exam clips could share uploader/session with
  texture-pool material already heard, and same-recording
  re-uploads under different uploaders defeat uploader disjointness
  (fingerprint/session NOT ESTABLISHED, with no gate bar attached).
  "Real-only" also needs its exception named: gain/codec variants
  are transformations of real clips.

## 5. Baseline, bootstrap, ear, honesty bars

- **Baseline strawman + moved off unseen.** Bar 6: log-mel baseline
  on identical dev, margin ≥10 paired points (24 net clips),
  paired CI printed but not required to exclude 0; discordant
  counts not required (v5.1 required them). Architecture, capacity,
  tuning budget, augmentation, seed variance unspecified — a weak
  baseline is choosable after seeing the main model. Identical dev
  ≠ identical tuning/compute/pretraining: if the main model uses
  pretraining and the baseline does not, the margin proves
  pretraining. V5 put the baseline margin on unseen joint; v6
  moves it to seen, so the one compositional claim has **no
  baseline comparison at all** — a log-mel classifier or the
  elimination heuristic might also "generalize" to blow×liquid.
- **Bootstrap gate much weaker than the bars.** Hard stop: dev
  joint point <50% or lower CI <30%. Exam bars imply seen joint
  ≥55% pooled and unseen joint ≥70%; a dev joint of exactly 50%
  (30/60, Wilson 38–62%) freezes happily and then almost surely
  burns the exam and the ear attempt. Cross-fitting procedure
  undefined (folds, refits; hyperparameters tuned on all 60 dev
  clips make cross-fitted predictions still tuned-on-known).
  Resampling 60 unique predictions up to exam N narrows CIs
  artificially (half-width 6.3 pts at N=240 vs honest 12.3 at
  n=60) unless the resampling unit/weighting is pinned — v6's one
  line ("exam-matched, cross-fitted, integer thresholds") drops
  v5.1's cluster-unit/weight freezing. Per-class floors estimated
  from dev n=10/cell (strike 20) are noise. Unseen/ear/baseline
  "proxied" — how, with no unseen dev? Leave-one-cell-out dev
  would be an honest unseen proxy; it is not stated. Designer-known
  unseen cell compounds this: architecture/features/thresholds can
  be hand-designed for bubbling while "withheld from train/dev"
  remains literally true.
- **Ear ambiguous.** Bar 16: "≥12/16 action+body specific match" —
  match to truth (tests clips are hearable) or to model prediction
  (tests owner/model agreement)? Different claims, one wording.
  Selection of the 16 unspecified (seeded? stratified? chosen after
  scoring, when selectors know which clips the model got right —
  sequence is scoring → ear). Coverage ≥4/5 actions allows
  13 strike + 1 + 1 + 1, no liquid-event, no body coverage, unseen
  and S6 inclusion/exclusion unstated. Calibration ≤8 "from exam
  material" — if calibration clips are exam clips, are they disjoint
  from scored 16, and does hearing them teach the exam distribution?
  CI 51–90% unprinted. Abandonment-burned is good; keep it.
- **Honesty bars with escape hatches.** Decay: log base undefined
  (≤0.5 is factor 1.65 natural, 3.16 base-10); median allows half
  the clips arbitrarily wrong; no per-cell floor; "annotatable"
  subset is selection-biased toward easy decays, and denominator
  <40 converts the bar to report-only POWER-CAPPED — making decay
  unannotatable is an exit. Invariance: variant clip selection
  unspecified, denominator ≥40 source-correct can be 40 easiest
  clips from one cell (v5.1's ≥4/action-class stratification
  dropped); retention ≥80% with no absolute floor (source joint
  55% → variant joint 44% passes); gain invariance is trivial under
  loudness normalization, MP3 128k is a weak perturbation — the
  invariance claim is narrow and should be named as such.
  Confidence terciles: top > bottom by 1 clip of 90 passes; tie
  handling and per-field confidence definition absent; scope
  (S6 included?) unstated. UNKNOWN cap ≤40/270 is largely redundant
  given floors (a 40-clip class can hide at most 12–14 unknowns
  before its floor fails) — harmless, but do not count it as an
  independent honesty check. S6: both fields ≥24/30 allows joint
  UNKNOWN as low as 18/30; engine/train split can be 27/3;
  UNKNOWN-as-truth is policy, not truth (a train whistle heard as
  blow×metal is penalized) — name S6 scope Engine/Train-only in
  the verdict, as v5.1 did. Wash ≤1/min over 10 min = ≤10 events;
  at true rate 1/min pass probability is 58% — a coin flip at the
  boundary, and wash supply (duration) remains NOT ESTABLISHED
  with shortfall mapped to POWER-CAPPED, not INCOMPLETE.

## 6. Verdict wording and precedence

PASS name is strong (7 of 25, 6+1 named, real-only, partial ear,
single-exam, coarse, shadow-only) and dropped-scope enumeration is
required. Remaining gaps: quoted alone it omits which 6 seen cells,
seen-separation bound (§2), elimination-heuristic bound, S6
Engine/Train-only, ear n=16, train=dev=60, designer-known unseen,
pretraining status, and — critically — **precedence**: nothing
excludes PASS-with-POWER-CAPPED-decay/invariance/wash, since
POWER-CAPPED is "named per affected bar" and PASS requires "every
bar" while capped bars are report-only. Either PASS requires zero
capped bars, or the capped bars enter the PASS name. Same for ear
INCOMPLETE vs PASS, and FAIL+INCOMPLETE co-occurrence. Freeze hash
scope undefined (code, weights, thresholds, confidence definition,
baseline, ear mapping, draw algorithm?) and the constrained draw
algorithm itself is unpinned (v5.1 pinned deterministic
backtracking; choosing the draw procedure after the seed is known
is seed search by algorithm choice). Ear/invariance/wash selection
seeding absent.

## Must-changes (before owner approval of v6 as design)

1. **Seen-separation honesty.** State in §1 and the verdict
   enumeration that seen bars are passable by 6-way cell
   classification + lookup and earn no separation claim; separation
   rests on the 30 unseen clips, elimination heuristic not excluded.
   Or add a seen bar that breaks the lookup. Give per-cell joint
   floors teeth or label them sanity checks; add a pooled seen-joint
   floor.
2. **Macro definition + bar count.** Pin pooled vs class-average
   formulas and integer thresholds for bars 1/3/6; correct ≈30 to
   33–34 enumerated, with conditional-bar range stated; print
   ear/S6/cell-joint/strike-metal CIs and unseen body 23/30=76.7%.
3. **V6 supply allocation rerun.** Constructive allocation under v6
   rules (exam 40, dev 10, 60% cap, family floors as amended,
   exam/dev/cross-cell uploader disjointness), gate reserve
   allocated disjointly, binding-family slack printed. Inherited
   v5 comp-capped counts may not be quoted as clearing the v6 gate.
4. **Family composition restored or ledgered.** Restore v5.1
   floors/matching scaled to N=40, or record the weakening as a
   shrink cost in §1; define supply share; name every excluded
   screened family; composition rule for dev tranche; token-family
   0% barred or bounded in verdict.
5. **Gate/shrink mechanics + layering.** Sacrifice priority pinned;
   claim-shrink cap defined, ruled before dev results, verdict-name
   change rule stated; v6 standalone-vs-layered status and inherited
   v5/v4 provisions listed by section; annotation protocol pinned
   (per-field agreement, adjudication, metadata blindness,
   isolation/duration criteria); blow×liquid action semantics ruled
   before supply counting.
6. **Leakage provenance.** Pretraining/external-data/hand-rule
   policy stated (allowed-and-named in verdict, or barred);
   burned/seen-pool exclusions restated for v6; fingerprint/
   re-upload screening given a gate bar or an explicit bound;
   designer-known unseen cell named in verdict enumeration.
7. **Baseline + bootstrap with teeth.** Baseline architecture/
   tuning/compute/pretraining parity pinned; discordant counts
   printed; baseline margin also on unseen joint or its absence
   named as a bound. Bootstrap: resampling unit/weights frozen,
   cross-fitting procedure pinned, unseen proxy specified
   (e.g. leave-one-cell-out), hard-stop thresholds justified
   against the exam bars they guard (50%/30% currently freeze
   near-certain failures).
8. **Ear pinned.** Match target (truth vs prediction) stated;
   seeded stratified selection before scoring is revealed to
   selectors; action+body coverage floors; unseen/S6 inclusion
   ruled; calibration disjointness stated; CI printed.
9. **POWER-CAPPED precedence + escape hatches closed.** PASS
   requires zero capped bars or capped bars enter the PASS name;
   decay log base, per-cell floor, annotatable-denominator rule
   fixed so unannotatability cannot exit the bar; invariance
   variant selection stratified by cell/class with an absolute
   joint floor; draw algorithm and freeze-hash scope pinned;
   S6 joint-UNKNOWN and family split bounded/named.

## Should-changes

- Confidence tercile margin >1 clip (or rank-correlation bar), tie
  rule, S6 scope stated; UNKNOWN cap labelled redundant-with-floors.
- Wash bar restated as total events with boundary pass probability
  printed; wash shortfall ⇒ INCOMPLETE rather than POWER-CAPPED,
  or the cap named in the verdict.
- Seen-pool uploader use quantified at freeze with composition
  under full exclusion rerun, not only "NOT ESTABLISHED".
- Unseen body/action integer thresholds (23/30, 24/30) printed
  wherever the percentages are quoted.
- Effort/burden re-estimate includes annotation of gate reserve
  (≥60/cell screened) not just face demand 300+60.
- Single-exam multiple-comparison note: PASS at exact thresholds
  is compatible with true rates at CI lower bounds (action floor
  true ≈55%); verdict already says coarse — attach the numbers.

## Bounds

This stress test authorizes nothing: no implementation, material
collection/download, training, exam, seed draw, gate entry, or
CORA. Metadata supply remains an upper bound under v5 rules;
isolation, duration, two-annotator truth/agreement,
fingerprint/session, and privacy content remain NOT ESTABLISHED
until the acquisition/annotation gate, and v6-layout supply is not
established at all until the allocation rerun. Even PASS would be
shadow-only, 7 of 25 cells (6 seen + blow×liquid unseen), real-only,
partial ear (n=16), single-exam, coarse precision, excitation
report-only, transformation NOT ESTABLISHED, no wood/mix/synthetic/
dense-scene claim, seen separation not established beyond cell
classification. Texture FAIL 28/160, CFAR dev FAIL, ear incomplete,
published v0.28.2.0 unchanged, CORA waits.
