# TinyTunes Symbolic Sound World — Bible v2 design + fresh-test protocol

**Status:** DESIGN ONLY. No implementation authorised by this document.
No repo, weighted-namer, or FIX3 change. No tuning of v1 on burned cases.
**Date:** 2026-12-15. **Owner order:** design symbolic v2 bible, fresh test.
**Method:** world-author skill; evidence-bounded labels throughout.

## 0. What v1 established, and what it did not

OBSERVED (shadow report, burned sets): symbolic v1 texture 8/24 corpus,
3/6 pilot, 42/96 FIX2-fresh, against weighted namer 18/24, 6/6, 85/96.
Mean symbolic confidence ≈0.84 while often wrong. Falsification (a)
FAILED; v1 is bounded/killed as written and earns no claim.

OBSERVED: one law worked without tuning — L3 one-body-one-resonance
forbade bark→layered in both fresh bark cases, where the weighted namer
missed at 0.74/0.93. INFERRED: forbidden-story reasoning has a real edge
where the forbidden story is physically impossible, not merely unlikely.

OBSERVED failures, stated as mechanisms (not cases to patch):
1. Boolean atoms did not fire on real material they were meant for
   (stable-machine, sweep, continuous-bed conditions). Graded, temporal
   evidence was collapsed to yes/no at whole-file level.
2. The voice story explained too much: pitched + formant/syllabic/event
   atoms let voice absorb percussive, sparse, noise, tonal scenes. A story
   that explains everything forbids nothing.
3. Layered legality was co-occurrence (tonal + bass/repeater + bed), not
   independence. Drums, motors, rickshaw co-occur the same way.
4. SPACE and continuity were UNKNOWN by design and stayed UNKNOWN;
   whole-file features cannot stage a scene over time.
5. Residue rewarded broad templates: lower residue meant "a broad story
   absorbed the atoms", not "the right cause was found".
6. Confidence was consistency rescaled; it was never calibrated, so 0.84
   meant nothing about being right 84% of the time.

V2 rule of construction: every change below must follow from a physical
mechanism that would hold on material nobody has seen. Any rule whose only
justification is "it fixes a burned case" is forbidden in this bible.
Burned cases may illustrate a law; they may never set its parameters.

## 1. World borders and cast (unchanged in kind, sharpened in obligation)

Inside the world: one acoustic scene in one recording, staged over time
(windows), not one whole-file average. Outside / UNKNOWN by design: exact
identity, words/lyrics, intention/emotion, discarded format information.
Zero-identity law preserved: stories name kinds of physical process only.

Cast, each with capabilities, limits, and an energy budget:
- `BODY` resonating body: size class, material class, resonance modes.
- `EXCITER` strike / pluck / bow / breath / motor rotation / friction /
  turbulence / electrical hum. No exciter, no event (L1).
- `SPACE` enclosure and distance; may remain UNKNOWN, never invented.
- `BED` what never stops; three kinds distinguished by law (L6).
- `OFFSCREEN` in-world cause outside observation; named, not assumed away.

Actions `STRIKE / SUSTAIN / REPEAT / DECAY / SWEEP / STOP`, each with
preconditions and cost. A scene is a composition:
`scene = bed + Σ sources(body, exciter, action sequence) in space`.
Layers compose by rule; they never vote. "Layered" is a literal claim of
≥2 independent causes (L8), not a bucket.

Diegetic discipline: sources, actions, decays are diegetic. Scores,
confidence, residue, proof_state are non-diegetic narration and labelled
as such in every output. The system must not believe its own narration.

## 2. Graded evidence atoms (replacing boolean atoms)

### 2.1 Atom form

Every atom is a graded, temporal, uncertain quantity, never a boolean:

```
atom = (strength ∈ [0,1], support = fraction of windows where present,
        uncertainty ∈ [0,1], provenance = measurement + obligation id)
```

- Strength is a ramp over a measured quantity between two anchors.
  Anchors are set from the measurement's physical definition or from a
  disjoint synthetic calibration set named in the test manifest — never
  from burned-case outcomes. Anchor values are owner-visible and hashed
  in the manifest before any seed (§7).
- Missing measurement ⇒ atom is UNKNOWN (strength undefined, uncertainty
  1), never strength 0. Absence of measurement is not evidence of absence.
- Temporal support is mandatory: an atom present in 5% of windows and an
  atom present in 95% are different evidence, even at equal strength.
  Whole-file-only atoms are permitted only where the obligation table
  (§2.3) says the quantity is scene-level by definition (e.g. bed level).

### 2.2 Atom families

1. **Excitation atoms** — strike-ness (attack sharpness, crest, onset
   synchrony across bands), sustain-ness (continuous energy input),
   breath-ness (noise-excited resonance with phrase envelope), rotation
   (strict periodicity, cycle stability), turbulence (broadband,
   aperiodic, level-fluctuating).
2. **Resonance atoms** — pitched-body strength, harmonicity, formant
   presence, formant *movement*, inharmonic/metallic modes, bass-body,
   high-frequency body.
3. **Envelope atoms** — decay shape after excitation, event-train rate,
   regularity, phrase structure (energy grouping with breath gaps),
   sweep trajectory (continuous pitch/energy path vs discrete steps).
4. **Bed atoms** — bed level, bed continuity under events, bed spectrum,
   digital-silence floor, room-tone presence.
5. **Independence atoms** — separate onset sets, envelope decorrelation
   between bands/layers, separate pitch tracks, asynchronous stops.
   These exist because L8 cannot be judged from co-occurrence.
6. **Space atoms** — reverberation tail after stops, direct/reverberant
   balance proxy, stereo width/coherence where present. Weakest family;
   UNKNOWN is an acceptable, reported state (§5, L9).

### 2.3 Measurement obligations

Each atom names its feed and its bound before implementation. Existing
ministry features feed most atoms; v2 additionally obligates window-level
trajectories (pitch track, formant track, band envelopes, onset sets per
band) because v1's whole-file collapse is a diagnosed failure mechanism.
Any new measurement is a separate, audited implementation step with its
own parity/accuracy evidence; this design does not smuggle it in.
Unmapped measurement ⇒ declared non-diegetic or given an atom.
Unmapped atom ⇒ UNKNOWN until measured; it never decides a story.

## 3. Story grammar and specificity

A story is not a label with an atom shopping-list (v1's error). A story is
a staged scene with three evidence relations:

- **Required:** evidence the story *must* produce. Absence (measured, not
  UNKNOWN) strains or forbids the story.
- **Permitted:** evidence the story can produce without strain.
- **Forbidden:** evidence the story cannot produce; presence forbids it
  by named law.

Specificity rule: explanation credit is earned only by evidence the story
*predicts specifically*. Evidence permitted by almost every story earns
almost no credit. Formally, credit for an atom is weighted by its
specificity — how few legal stories require/permit it — fixed in the
manifest from the story grammar itself, not fitted to outcomes. This is
the mechanism that stops voice (or any broad story) absorbing everything:
broad permission becomes worthless, narrow correct prediction valuable.

Story set (texture vocabulary preserved): voice-like, voice-range,
percussive, sparse-events, noise-bed, bass-body, layered (≥2 independent
causes), sustained-pad, high-frequency tonal, high-frequency noise,
machine-cycle, mixed/UNKNOWN. Machine-cycle is named explicitly in v2
because v1 had no legal home for stable rotational excitation, so it
leaked into voice/bass; a world must give every real process a legal
story or it will be forced into a wrong one. Vocabulary change is a
design decision for owner ruling (§9), not silently assumed.

## 4. Complexity cost (Occam, priced)

Every story pays for what it posits:
- per source beyond the first, per layer beyond the bed,
- per action-type switch, per free parameter (e.g. an OFFSCREEN source,
  an unmeasured SPACE invoked to explain residue),
- per required atom left UNKNOWN (unpaid obligation).

Costs are fixed constants in the manifest, in the same units as
specificity-weighted explanation credit, chosen before the seed and
justified by the grammar (a second independent cause must earn its keep
by explaining evidence one cause cannot). A story wins only if its
specificity-weighted explained evidence exceeds runner-up by more than
the complexity difference; otherwise the output is the tied set with
UNKNOWN separation, not a forced winner. Forced choice between
indistinguishable stories was a v1 failure shape; v2 must be allowed to
say "these two stories cannot be separated on this evidence".

## 5. Laws v2

Each law: physical reason → forbidden story → measurement obligation →
counterexample that would refute the law. A law that cannot state its
refuting counterexample is narration, and is cut.

### L1 Excitation accounting
Reason: sound energy enters a body only through an exciter; sustained
energy needs continuous input. Forbids: sustained pitched energy with no
sustain-capable exciter story; events with no excitation. Obligation:
excitation atoms (§2.2.1) with temporal support. Refuted by: a real
scene where sustained resonance demonstrably continues with all exciters
measured absent and decay bound (L2) also violated — i.e. energy from
nowhere, which would break physics, not just this bible.

### L2 Decay and energy bound
Reason: after excitation stops, a body's energy decays at a rate bounded
by material and space; energy neither appears free nor vanishes instantly
without a stop mechanism. Forbids: endless ring with no sustain; instant
vanish of a large resonant body with no STOP action. Obligation: decay
envelope atoms per event/layer; stop detection. Refuted by: measured
decay rates for a material class repeatedly outside the bible's stated
bound on fresh material — the bound, not the case, is then revised in a
new bible version.

### L3 One body, one resonance (retained; it worked)
Reason: one body's partials share one excitation envelope. Forbids:
splitting one coherent decaying resonance into two sustained layers
(bark→layered). Obligation: envelope coherence across partials/bands;
independence atoms must be *absent* for the single-body story.
Refuted by: a single physical body demonstrably producing two
independently enveloped sustained resonances — then L3's scope, not its
exception list, must change.

### L4 Voice needs breath and phrase
Reason: a voice-like body is breath-excited: formants move as the tract
changes shape, energy groups into phrases with breath gaps, pitch is
controlled but not cycle-locked. Forbids: voice story for a stable,
cycle-locked, formant-static hum (machine→voice); equally forbids
denying voice where breath/phrase/formant-movement evidence is strong
merely because pitch is high or low. Obligation: formant-movement track,
phrase-envelope atom, pitch-track variability, breath-noise atom.
Refuted by: fresh voice-like scenes with measured static formants and no
phrase structure, or machine scenes with genuine phrase/formant movement
— either breaks the claimed physical separation.

### L5 Machine cycle stability
Reason: rotational/electrical excitation is periodic and stable over
cycles; its regularity is stricter and longer-lived than biological
repetition. Forbids: machine story for irregular, phrase-grouped trains;
voice/percussive stories must pay strain where cycle stability is high
and formant movement absent. Obligation: periodicity stability over
windows, cycle jitter, hum partial stability. Refuted by: fresh machine
scenes whose cycle stability overlaps biological repetition so completely
that no threshold in the manifest separates them — then L4/L5 merge into
one graded exciter axis in a new version, honestly bounded.

### L6 Bed taxonomy: padding ≠ scene silence ≠ event bed
Reason: a real space has a bed (room tone, ambience); digital silence is
a recording artefact; a continuous event bed (rain, frying, traffic) is a
source with its own excitation, not silence between events. Three bed
kinds, three stories. Forbids: sparse-events-in-silence where the bed is
digital padding (padding→sparse) *or* where a continuous event bed is
measured under the events; forbids noise-bed where bed is absent and
events are isolated. Obligation: bed level, bed continuity under events,
bed spectrum, event-bed excitation atoms — graded, so partial beds strain
rather than flip. Refuted by: fresh scenes where bed kind cannot be
separated from bed measurements at manifest anchors, or real scene
silence with bed indistinguishable from digital padding.

### L7 Trajectory vs strike
Reason: a continuous pitch/energy trajectory (SWEEP/SUSTAIN) and a train
of discrete strikes are different actions with different envelopes; a
swept resonance has no strike attacks to explain. Forbids: percussive
story where trajectory continuity is strong and strike atoms weak
(chirp→percussive), in any frequency band — band location is not an
action. Obligation: pitch-track continuity, attack sharpness per event,
envelope smoothness. Refuted by: fresh swept scenes with genuine strike
envelopes at each step (stepped excitation), which must then be a legal
hybrid story, not a percussive label by default.

### L8 Layered needs independence
Reason: two causes leave two fingerprints: separable onset sets,
decorrelated envelopes, separate pitch tracks, asynchronous stops.
Co-occurrence of tonal + bass + bed is one scene description, not two
causes. Forbids: layered story without positive independence evidence
above manifest strength; forbids single-source story where independence
evidence is strong and one body cannot produce it (L3's complement).
Obligation: independence atoms (§2.2.5) — this is v2's largest new
measurement obligation and must be audited before the fresh test.
Refuted by: fresh true-layered scenes with no measurable independence
signature, or single-source scenes with strong false independence —
either bounds L8 to the measurement's reach.

### L9 Space consistency, or UNKNOWN
Reason: layers in one scene share one space; reverberation/distance cues
must agree or the disagreement is itself evidence (composite recording,
offscreen source). Forbids: silently averaging close-dry and
far-reverberant layers into one scene story. Obligation: space atoms;
where unmeasured, SPACE = UNKNOWN and no story may spend it. Refuted by:
fresh single-scene recordings with persistently inconsistent space cues
from ordinary causes — then L9 becomes a reporting rule only.

### L10 Continuity over time
Reason: scene state changes only by legal actions; a source does not
teleport between textures window-to-window. Forbids: unexplained label
flips; every transition needs an action (start/stop/enter/exit) or is
flagged as residue. Obligation: window-level story staging, transition
accounting. Refuted by: fresh scenes where legal-action accounting
cannot explain transitions that listeners hear as continuous — the action
set is then incomplete, a bible defect to fix by version, not exception.

Meta-rules (not laws of sound, laws of the reasoner):
- **M1 Specificity:** credit only for specific prediction (§3).
- **M2 Complexity:** every posited cause pays (§4).
- **M3 No forced winner:** inseparable stories are reported as a tied set.
- **M4 UNKNOWN is a result:** residue and unmeasured obligations are
  output, never filled by narration.

## 6. Residue and confidence, redesigned

**Residue v2** (resistant to broad templates by construction):
```
residue = (specificity-weighted unexplained evidence mass
           + contradiction mass
           + unpaid-obligation mass)
          / total specificity-weighted evidence mass
```
Broad permission earns little credit (§3), so a broad story can no
longer buy low residue by absorbing atoms. Contradictions and UNKNOWN
obligations count against the story, not silently zero. Residue is
reported per case and per set, beside texture match, never instead of it.

**Confidence v2** is a calibrated probability or it is not printed as a
number. Inputs: specificity-weighted consistency, margin over runner-up
story, residue, law strain (graded, per law), obligation coverage
(fraction of required atoms actually measured). Hard caps: any story
straining a law above manifest strain, or with obligation coverage below
manifest floor, is capped below the high-confidence threshold regardless
of consistency — caps are named law violations, not tuned constants.
Calibration mapping is fitted on the sweep half only (§7), frozen, then
applied once to holdout. Reported with reliability: mean confidence vs
match rate, high-confidence miss count, confidence gap (match mean −
miss mean), and a binned calibration error. A confidence that cannot
survive those numbers is withdrawn to qualitative levels
(low/medium/high with stated meaning) in the report — honest bound,
not a fake probability.

## 7. Fresh-test protocol

### 7.1 Material: new only
No burned case (corpus24, pilot6, FIX2 fresh96, v1 shadow outputs) may
appear in scoring. Burned sets may be used only as a labelled regression
sanity check after holdout scoring, never for tuning, anchor-setting, or
bar-setting. Primary material: fresh synthetic scene fixtures, because
scene composition (bed kind, independence, trajectory, exciter kind) must
be known by construction to score forbidden stories honestly. A fresh
real-clip arm is optional and separate (§9); if run, it needs its own
rubric, its own seed, and burden-free sourcing — it is not smuggled into
the synthetic verdict.

### 7.2 Suite design
16 scene families × 8 = 128 fixtures; sweep 64 + holdout 64; each family
4 sweep + 4 holdout. Families pair every forbidden target with its legal
neighbour, so forbidding everything cannot pass:
1. bark-like short breath events (target: layered forbidden)
2. true layered: voice-like + independent bed/machine (layered legal)
3. stable machine hum (target: voice forbidden)
4. true voice-like phrase/formant movement (voice legal)
5. padded-silence sparse events (target: sparse-in-silence forbidden)
6. true sparse events in room tone (sparse legal)
7. continuous event bed + events (target: sparse forbidden, bed legal)
8. core-band chirp sweep (target: percussive forbidden)
9. true percussive train, pitched and unpitched (percussive legal)
10. stepped excitation hybrid (L7 boundary; legal story pre-named)
11. motor/rotation with cycle jitter (L5 boundary)
12. sustained pad, slow sweep (pad legal, voice strained)
13. bass body + repeater, single cause (layered forbidden)
14. two independent pitched bodies (layered legal, L8 positive)
15. noise bed, no events (noise legal, sparse/percussive forbidden)
16. high-frequency tonal + high-frequency noise pair (band ≠ action)

Ranges, labels, shape roster, atom anchors, specificity weights, complexity
costs, strain caps: owner-visible in full in the manifest, hashed before
any draw. Sweep/holdout ranges disjoint in each family's named mechanism
dimension with a stated gap; failure-neighbourhood coverage mandatory
(the mechanism values where v1/weighted naming failed must be inside the
holdout ranges, not retreated from). Identical shape/duration multisets
per half. Denominators fixed at 128/64/8/4; exclusion only pre-registered
technical criteria, replacement = next PRNG draw same slot, second
failure = miss. Seed derivation includes manifest hash + owner seed +
family + half + slot; owner seed given only after manifest hash is
reported and approved. No seed = no draw. No redraw, ever.

### 7.3 Procedure and gates
- **Stage 0:** manifest + generator spec + obligation audit plan hashed;
  owner approves and gives seed. No implementation tuning before this.
- **Stage 1:** sweep half generated; symbolic v2 and weighted namer both
  run on identical sweep material; confidence calibration mapping fitted
  on sweep only, frozen and hashed; probe verdict reported to owner.
  Rule/anchor/cost changes after sweep = new bible version, new manifest,
  new seed — sweep is then burned, not silently reused.
- **Stage 2:** holdout generated and scored exactly once, both systems,
  identical material. No tuning after holdout scoring; holdout is burned
  by scoring.
- Predictions, forbidden lists, residue, confidence sealed by hash before
  truth comparison within each stage.

### 7.4 Bars (pre-stated; all must pass to earn next stage)
Holdout (64), symbolic v2 vs weighted namer on identical material:
1. Texture: symbolic ≥48/64 AND symbolic ≥ weighted − 6. (Earns
   continuation, not replacement; replacement would need a later card
   with symbolic ≥ weighted.)
2. Forbidden targets: families 1,3,5,7,8,13,15 target stories forbidden
   in ≥24/28 target cases, with a legal story kept in every such case.
3. Legal neighbours: families 2,4,6,9,12,14 legal story kept (not
   forbidden, not forced mixed) in ≥20/24 cases. Forbidding everything
   fails here.
4. Residue v2: mean symbolic residue < mean weighted-label residue
   computed under the same specificity accounting, holdout and sweep
   separately.
5. Confidence: gap ≥0.10, high-confidence (≥0.75) misses ≤2, zero misses
   ≥0.90, binned calibration error ≤0.15. If confidence is withdrawn to
   qualitative (§6), this bar is failed, not waived.
6. Zero identity claims; UNKNOWN/tied-set rate reported, mixed/UNKNOWN
   ≤16/64 (anti-retreat: honesty may not become the whole answer).
7. No per-case exceptions; needing one = falsification, as in v1.

Falsification/kill: any bar missed ⇒ v2 bounded as written; report leads
with failures; no tuning on holdout; a v3 would be a new bible on new
material under a new seed, or the symbolic path stops. Passing earns
only: a replacement-candidate card (symbolic ≥ weighted bars, parity,
integration) for owner ruling. It earns no naming claim by itself and
does not start CORA.

### 7.5 Relation to FIX3
Parallel and independent. FIX3 manifest (`f29caa1b…`) awaits owner
approval + its own seed; symbolic v2 uses a separate manifest, separate
seed, separate gates. Neither test's material, ranges, or results may
tune the other. If FIX3 lands first, the weighted namer in §7.4 is the
landed version, named by commit in the symbolic manifest; if symbolic
runs first, the weighted comparator is the current uncommitted
implementation, named by diff hash. Interference either way = protocol
breach, reported as such.

## 8. Effort and risks

Design-to-verdict estimate: 6–8 sessions (obligation/measurement audit
incl. independence atoms 2, story enumerator + specificity/complexity
accounting 2, manifest/generator 1, sweep+calibration 1, holdout+report
1, buffer 1). Largest risks, named: independence measurement may not
separate true/false layered (L8 bound); formant-movement obligation may
be too weak on synthetic voice-like material (L4 bound); space atoms may
stay UNKNOWN, capping confidence honestly. Each risk has a pre-stated
bound outcome in §5/§7.4; none is resolved by lowering bars after seeing
results.

## 9. Owner decisions

1. Confirm/amend/stop this v2 bible (laws L1–L10, meta-rules M1–M4,
   graded atoms, specificity + complexity accounting).
2. Vocabulary: admit `machine-cycle` as a named story, or keep it inside
   existing labels with strain reporting?
3. Fresh real-clip arm: synthetic-only verdict first (recommended), or
   design a separate real arm now under its own rubric/seed?
4. Order vs FIX3: symbolic stage 0 in parallel, or FIX3 seed path first?
   Either way the gates stay separate; the seed for each is yours, given
   after its manifest hash.
