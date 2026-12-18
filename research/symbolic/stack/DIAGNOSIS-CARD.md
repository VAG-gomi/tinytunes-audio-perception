# Diagnosis card — why the stack grammar collapsed

**Verdict diagnosed:** FAIL, synthetic stack 162/832 vs weighted-alone
196/832 (margin −34; bar +52 and ≥572), real stack 3/17 vs weighted 9/17.
No commit/push/release/CORA. This card is diagnosis only: no tuning on the
burned sweep/holdout/real material, no code or manifest change. Counterfactual
counts below are diagnostic decomposition of sealed/burned predictions, not
candidate scores and not evidence any change would generalize.

Sources: `run/REPORT.md` SHA-256 `3be6885f…`,
`run/SYNTHETIC-RESULTS.json` `52a5849b…`, `run/REAL-RESULTS.json`
`a8c3f08a…`, `MANIFEST.json` `8179ba0a…`, `programme.py` `ab047198…`,
`STACK-DESIGN.md`, `MICEMOUSE-DESIGN.md`, sealed per-seed predictions/cases.

## 1. Bottom line

**OBSERVED:** The collapse was not one defect. It was a chain:

1. Ubiquitous, saturated atoms made `sustained-pad` and `sparse-padded`
   available almost everywhere.
2. Specificity accounting was a weighted average with no required-atom
   penalty, negative evidence, story-complexity price, or contradiction cost.
   Missing the defining atom therefore did not disqualify a story.
3. The implemented arbiter did not implement jurisdiction-first government:
   all 13 grammar stories competed globally, then specialist boosts were
   added. That is closer to the weighted soup the design forbade than to
   narrow specialists abstaining outside jurisdiction.
4. Surface was deterministically confounded with shape slot, and holdout
   surfaces were much stronger than sweep surfaces. Admission therefore
   selected parts under a different surface regime from the holdout.
5. Generator exclusions removed 86/832 holdout cases, concentrated in three
   families, while the denominator and unreachable-looking absolute bar
   remained.
6. Trace stages were weak or harmful as implemented and were removed at
   admission, so the holdout did not test Placement A trace naming at all;
   it tested the admitted stack naming from original audio.

**INFERRED:** The architecture idea was not cleanly falsified. The specific
grammar accounting + arbiter implementation + surface/generator protocol
was falsified. That distinction matters, but it does not rescue the result:
as written and run, the stack is bounded and weighted stands alone.

## 2. Evidence counts

### Label collapse

**OBSERVED** holdout stack labels: sustained-pad 279/832, sparse-padded
193, noise-bed 121, UNKNOWN 103, percussive 44, layered 29, hf-noise 25,
bass-body 18, voice-like 10, sparse-events 7, swept-tonal 3.
Machine-cycle, stepped-hybrid, and hf-tonal were never named.

Weighted labels were also concentrated (voice-like 238, bass-body 147,
noise-bed 140) but retained routes the stack lost, especially bark-like
49/52 vs stack 7/52, bass repeater 41/52 vs 0/52, true voice 28/52 vs
0/52. Stack won where its grammar matched the generator story directly:
padded sparse 39/52 vs weighted 0/52 and sustained pad 39/52 vs 0/52.
Those wins were label-taxonomy wins, not broad transfer.

Per-family stack/weighted: bark 7/49, true layered 0/0, stable machine
0/0, true voice 0/28, padded sparse 39/0, true sparse 6/6, event bed
4/4, chirp 0/0, percussive 11/12, stepped 0/0, motor jitter 0/0,
sustained pad 39/0, bass repeater 0/41, two bodies 17/17, noise bed
26/26, HF pair 13/13. Six families scored zero for both systems; the
absolute bar ≥572/832 required solving families neither system could
name under the story taxonomy.

### Atom firing

**OBSERVED** original-audio atoms over 832 holdout cases: bed >0.5 in
585, continuous-bed 562, sustain 580, pitched 554, turbulence 404.
Defining atoms were rare: cycle-stability >0.5 in 84, trajectory 75,
regular-repeater 60, hf 25, phrase 148, room-tone 115.

Mean atoms by expected story show the mechanism:

- Machine-cycle: cycle-stability only 0.14, while sustain 0.75,
  continuous-bed 0.75, pitched 0.96. Mean machine score 0.376 vs
  sustained-pad 0.815.
- Stepped-hybrid: trajectory 0.20, strike 0.47, pitched 0.87; mean
  stepped score 0.433 vs pad 0.800.
- Voice-like: formant movement 0.15, phrase 0.49, breath 0.41,
  pitched 0.81; mean voice score 0.628 vs pad 0.685.
- Bass-body: bass 1.00 and pitched 0.96, but regular-repeater 0.05;
  mean bass score 0.699 vs pad 0.792.
- Layered: independence 0.57, pitched 0.80, bed 0.75; mean layered
  0.682 vs pad 0.841.
- Swept-tonal was the refutation case: trajectory 0.92 and mean swept
  score 0.833 exceeded pad 0.762, yet swept was named only 3 times.
  Specialist boosts and margin/UNKNOWN handling buried a working sensor.

Expected story ranked first by admitted score in only 181/832, second
127, third 108; rank 7 or worse in 308. Mean expected-story score
0.655 vs mean sustained-pad score 0.706.

### Specificity accounting defect

**OBSERVED implementation:** each story score is
`sum(atom × specificity_weight) / sum(specificity_weight)`.
There is no minimum required-atom gate, no penalty for a required atom
near zero beyond dilution, no negative evidence, no complexity price,
and no contradiction/residue term in the winning score.

**INFERRED:** Specificity weights therefore did the opposite of their
intent in saturated regions. Pad's atoms are common, but all three are
present together; machine/voice/stepped stories have one rare defining
atom missing and several common atoms present. A weighted average lets
common evidence compensate for absent defining evidence. Symbolic v2's
same failure — permitted evidence outweighing required-atom strain —
recurred in a new accounting form.

Diagnostic counterfactuals on burned holdout (not tuning evidence):
admitted configuration 162; grammar alone 87 but with diverse labels
(UNKNOWN 496, percussive 119, swept 80, machine 53); removing S1 gives
124; removing S4 gives 156; removing V1 or CONS changes nothing.
Specialists raised the count while narrowing the label distribution —
they rescued some cases by boosting already-available stories, not by
creating jurisdiction discipline.

### Jurisdiction / arbiter defect

**OBSERVED implementation:** `score_case` scores every grammar label for
every case. S1 adds +0.35 to the weighted label (plus +0.05 to pad when
weighted says voice-like); S4 adds +0.18 to three bed/sparse labels;
S2 subtracts 0.60 from non-HF labels when hf >0.5. No specialist first
claims jurisdiction, no abstention boundary is enforced, and specificity
is not applied only inside a jurisdiction. Vetoes then strike labels,
margin <0.05 becomes UNKNOWN, and CONS can demote by profile distance.

**INFERRED:** This violates the design's anti-soup rule in effect, if not
in name. S1 is a large global vote from the weighted namer; S4 is a
global bed vote. The arbiter never asks “which specialist is entitled to
speak here?” before comparing stories. V1 and CONS ablation worsening
were both 0: the law/consistency layer did not govern outcomes.
Planted wrong-name demotion was 23/832 = 2.8% vs bar 75%, so trace
consistency as implemented was nearly inert.

### Surface rendering and excluded cases

**OBSERVED:** Surface was assigned by `slot % 3`: slots 0 and 3 clean,
slot 1 room-coloured, slot 2 padded/codec. Surface is therefore perfectly
confounded with shape. Holdout surfaces were stronger by design: room
tilt −12…−9 dB and bed −34…−28 dB vs sweep −9…−3/−48…−42 ranges in
effect; padding 0.55–0.75 and bandlimit 4–5 kHz vs sweep 0.15–0.30 and
6.5–7.5 kHz.

Slot results: slot 0 clean stack 32/208, weighted 32; slot 1 room
38 vs 62; slot 2 padded/codec 24 vs 42; slot 3 clean 68 vs 60.
Surface accuracies were clean 24.0%, room 18.3%, padded/codec 11.5%.
The stack's only slot win was clean slot 3; it lost heavily where the
mouse surface story was supposed to help.

**OBSERVED:** 86/832 holdout cases were excluded and scored miss:
event-bed family 39, true-layered 34, HF pair 13; by surface clean 61,
padded/codec 25, room 0. Replacement draws reused the same slot/shape
derivation family and also excluded. Excluding them from the denominator
diagnostically still leaves stack 162/746 vs weighted 196/746 — the
generator defect explains part of the absolute failure, not the margin
failure or label collapse.

**INFERRED:** Clipping/short/silent checks after surface rendering, with
no pre-registered repair/normalisation path, made some families partly
unwinnable. HF-tonal expected cases were especially damaged: hf atom
mean 0.00, digital-padding 1.00, decay 0.99, so they read as
sparse-padded. That is generator/surface/implementation interaction,
not evidence about hearing HF tones.

### Trace admission: zero and negative

**OBSERVED pooled sweep admission:** S3 −8, V2 0, V3 0, TR1 0
(other +2), TR2 0 (other −2), TR3 −7. All candidates were removed.
Sweep diagnostic counts: all parts 100/832, no-TR1 98, no-TR2 102,
no-TR3 107, admitted configuration 121. Trace stages never entered
holdout naming.

Atom-change diagnostics on sweep: full trace reconstruction changed
atoms by mean absolute 0.0871 vs original; no-TR1 0.0868, so TR1's
surface correction was nearly inert (difference ≈0.0003). No-TR2 and
no-trace reconstruction both ≈0.036, so most atom change came from
TR2/reconstruction processing, and it hurt.

**INFERRED implementation causes:**

- TR1 estimated tilt from quiet-frame profile vs median profile with a
  capped ± correction; it did not estimate the actual rendered surface
  parameters (tilt, bed, padding fraction, bandlimit) and had no
  padding/codec correction. It was a gesture toward calibration, not
  transfer inversion.
- TR2 Wiener gain used quietest-20% noise profile with alpha 1.5 and
  floor 0.25 on every case, including clean cases. It likely removed
  defining weak structure (phrase, trajectory, cycle) along with bed.
- Reconstruction kept top-15% magnitude bins at full gain and residual
  at 0.30, then restored RMS. That is not the NPC partials contract; it
  is a spectral gate that can manufacture sustain/bed atoms and erase
  event structure. Reconstruction agreement was 602/832 = 72.4%.
- Admission compared all-parts vs all-minus-one. Interactions were
  therefore judged inside a configuration already damaged by other
  candidates. TR1 could be neutral because TR2/TR3 damage dominated;
  the protocol cannot separate that. **UNKNOWN:** whether a correctly
  isolated TR1 would help.

**Refutation:** Naming-from-reconstruction beating naming-from-original
was falsified as implemented (TR3 −7 sweep). The mouse order itself is
not thereby falsified, because reconstruction quality and trace stages
were not the designed NPC/trace contract.

### Weighted superiority and taxonomy

**OBSERVED:** Weighted-alone won margin −34 synthetic and −6 real, but
weighted itself scored only 196/832 synthetic story labels. Machine,
pad, stepped, chirp, and true-layered families were largely outside its
label mapping. The comparator was simultaneously weak in absolute story
terms and stronger than the stack on transferable texture routes.

**INFERRED:** The test mixed two questions: (a) can stack beat weighted
at texture naming, and (b) can a new story grammar name generator
families weighted cannot express? The absolute bar ≥572 required (b)
at a level no prior evidence supported. Future tests should separate
texture-margin bars from story-family admission bars, or the verdict
will again conflate taxonomy invention with naming improvement.

### Real transfer

**OBSERVED:** Real stack labels: sustained-pad 6/17, percussive 5,
UNKNOWN 5, sparse-events 1. Weighted used five label types and scored
9/17. Stack correct only church bells, plus two others; it lost noise-bed
0/3 vs 2/3, sparse 0/4 vs 1/4, voice-pitched 1/5 vs 3/5. Same collapse
shape as synthetic: pad/percussive/UNKNOWN.

**INFERRED:** No synthetic-to-real transfer was earned. The real arm also
cannot rescue or condemn trace parts, because trace parts were not
admitted and real surface was estimated/unlabelled. N=17 remains a weak
label by design.

## 3. Generator vs architecture vs implementation

| Layer | Verdict | Evidence |
|---|---|---|
| Generator/protocol | **Defective in part** | 86 excluded concentrated in 3 families; surface=shape confound; holdout surface much stronger; absolute bar conflated taxonomy invention with margin. |
| Architecture design | **Not cleanly tested** | Jurisdiction-first, abstention, required-atom strain, complexity price, NPC reconstruction contract, and trace inversion were not implemented as designed. |
| Implementation | **Falsified as written** | Global weighted-average grammar, global specialist boosts, inert V1/CONS, near-inert TR1, harmful TR2/reconstruction gate, planted demotion 2.8%. |
| Sensors/atoms | **Mixed** | Trajectory worked for chirp (0.92); independence separated two-body layered partly (17/52); cycle/phrase/regular-repeater/hf atoms too weak or mis-scaled. |
| Weighted comparator | **Stands** | Better margin synthetic and real; still tuned-on-known, no blind claim. |

## 4. What to keep

By manifest ablation rule, only **P6** passes (57 ≥26). Keep P6 as a
candidate bed/surface sensor, with the caution that bed atoms are
ubiquitous and its keep may partly measure label-collapse dependence.

Return as candidates, not keeps: S1 (ablation 38 <52 but removing it
diagnostically drops 162→124; it is weighted evidence, not a specialist),
S2 HF router (untested cleanly because HF cases excluded/misread),
independence sensor, trajectory sensor, formant sensor. V1/CONS/P4/S4
are decoration as implemented. S3, V2, V3, TR1, TR2, TR3 leave in
current form.

## 5. Fix candidates, ranked

All require a fresh manifest, fresh material, owner seeds, and bars fixed
before draw. None may be tuned on this burned programme.

1. **Required-atom accounting first.** Story score must include
   required-atom strain: e.g. geometric mean or minimum-gated score,
   contradiction penalties, and complexity price. Admission test:
   defining-atom-absent stories cannot win on common atoms. This attacks
   the observed collapse directly.
2. **Real jurisdiction arbiter.** Specialists claim/abstain by pre-stated
   jurisdiction; specificity compares only inside jurisdiction; weighted
   evidence is one specialist, not a global +0.35 vote. Ablation must
   remove jurisdiction, not just a boost.
3. **Generator/surface repair.** Randomise surface independently of
   shape/slot; pre-register normalisation so clipping/short cases are
   repaired or replaced from a fresh derivation, never silently scored;
   sweep/holdout surface ranges disjoint but not catastrophic; report
   excluded rate as a generator bar.
4. **Sensor repair before grammar expansion.** Cycle-stability,
   regular-repeater, phrase, and hf atoms need measurement audits on
   disjoint calibration material. If an atom cannot fire for its own
   family, its story is UNKNOWN-capped, not averaged into pad.
5. **Trace isolation test.** Test TR1, TR2, TR3 separately against the
   admitted base, not only all-minus-one. TR1 must estimate named surface
   parameters; reconstruction must use the NPC partials contract;
   naming-from-reconstruction must beat naming-from-original on sweep
   before holdout admission.
6. **Separate bars.** Texture margin vs weighted, story-family
   admission, forbidden/legal, reconstruction, and consistency judged
   separately; no absolute bar that requires inventing taxonomy and
   beating weighted in one number.

## 6. Learned filter / Placement B assessment

**Learned AI filter:** Not justified yet as the next step. The mouse's
learned stage worked after a measurable displacement trace and classical
filtering; here classical trace stages were inert/harmful and grammar
accounting collapsed before learning could help. A learned filter now
would likely learn generator/surface artefacts and hallucinate story
labels. Revisit only after required-atom accounting, jurisdiction, and
isolated trace tests show a clean trace signal worth filtering, with
hallucination signature bars retained.

**Placement B (whole trace-first):** Also not justified yet. Placement A
did not fail because stack government blocked working trace parts; trace
parts failed admission inside a damaged implementation. Placement B
would retire naming-from-original before reconstruction has earned it.
Revisit if isolated trace/reconstruction tests beat original naming.

**Bound option:** If owner prefers, bound the stack as written, keep P6
and sensors as candidates, weighted stands alone, and redirect to
blind naming truth / answer-dataset bounds. CORA still waits either way.

## 7. Owner decisions

1. Fix card ranked above (required-atom accounting + jurisdiction +
   generator repair) under fresh manifest/seeds — recommended.
2. Learned-filter design despite the caution, with hallucination guards.
3. Placement B design despite the caution.
4. Bound stack as written; weighted stands; move to next CORA-before
   gap.
