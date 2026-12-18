# TinyTunes Stacked-Methods Architecture — design

**Status:** DESIGN ONLY. No implementation, tuning, or repo change authorised.
FIX3 probe (seed 99) runs separately; nothing here touches it, tunes on it,
or may be tuned by it. **Date:** 2026-12-15.
**Owner order:** "try different different methods and we only will take only
the parts of many different working good materials and stack an one complete
piece made by many methods."
**Method:** world-author discipline + EBI labels (OBSERVED / INFERRED /
UNKNOWN). Every part below carries its evidence; a part without evidence is
a candidate, not a member.

## 0. The idea in one paragraph

No single method has earned the whole ear. The weighted namer is strong
where routes compete on measured texture; it is blind where a story is
physically impossible. Symbolic laws are strong exactly there — forbidding
— and weak as a complete namer, because a story that permits everything
absorbs everything. Sensors (formant movement, independence) separate
cleanly on calibration and have never been given a narrow job inside a
system. So the stack is not an average of methods. It is a **government of
jurisdictions**: each method rules only the question it has proven it can
answer, law vetoes strike impossible answers, and an arbiter resolves by
jurisdiction and specificity — never by voting soup. Disagreement that
cannot be resolved by rule becomes UNKNOWN or a tied set, reported, not
smoothed. Every part must pass an admission test on fresh material and an
ablation test (remove it; if nothing gets worse, it leaves). The stack is
complete because its parts cover different questions, not because any part
answers all questions.

## 1. Inventory — proven parts, with evidence

Evidence is quoted at its bound. "Proven" means measured on named material
under a pre-stated bar; it never means proven in general.

### 1.1 Admitted parts (evidence held)

| # | Part | Proven job | Evidence (OBSERVED) | Bound |
|---|---|---|---|---|
| P1 | Weighted route competition | Texture naming among competing routes | FIX2 fresh 85/96, burned 18/24, pilot 6/6; clap 8/8 fresh + 4/4 holdout, drum 8/8 + 4/4 | Synthetic-fixture strength; corpus-blind real clips 5/24 strict — real-world naming NOT proven |
| P2 | Margin-ramp confidence + counter-evidence caps (≤8) | Confidence that does not saturate | Clamp share 0% every FIX2 set (was 73–90%); distribution bar passed everywhere | Fixture-calibrated only; transfer to real clips unproven |
| P3 | Law L3 one-body-one-resonance (veto) | Forbid layered when one body explains the resonance | Forbade bark→layered in both fresh bark cases where weighted missed at 0.74/0.93, no tuning | n=2 named cases + law tests; generality UNKNOWN until fresh forbidden/legal pairs |
| P4 | Formant-movement sensor | Separate moving-formant voice from static hum | Calibration: voice atom 0.64 vs static hum 0.00, disjoint synthetic | Calibration only; never tested inside a system on fresh scenes |
| P5 | Independence sensor (band-envelope decorrelation + separate onsets) | Separate ≥2 independent causes from one body | Calibration: voice+bed 1.00, two trains 1.00 vs single bark 0.00, single bass 0.07 | Calibration only; same bound as P4 |
| P6 | Bed/quiet measurement (quiet_fraction, bed_level_db, duty-cycle) | Sparse vs bedded distinction; padding awareness | Pilot fix v0.28.2.0: pilot regression 6/6, fixtures 28/28 | Quiet floor absolute −50 dBFS; padded clips can still read sparse |
| P7 | Hard gates (HF/ultrasonic route gates) | Route material outside core band before competition | In production namer; HF labels hard-gated since v2 card | Fixed gate confidence 0.80 caused 2 of 3 FIX2 high-confidence misses — gate *routing* admitted, gate *confidence* not (see §2) |
| P8 | Ministry measurements (bands, tempo/beats, sections, melody, texture, peakiness, stereo, fingerprint) | The sensor layer everything else consumes | D8 bars largely met; Kun/Weight whole-file agreement held across fixes (87/94, 33/36) | Picture phase bound 85.18% vs 99% bar; identity/words UNKNOWN by design |
| P9 | NPC reconstruction proof | Prove representation carries the hearing: rebuild from TinyTunes information only, refuse original | Owner ear passed one 44.6 s video; Kun rebuild "more better then original" (that song only) | Transient/click loss bound; not identity, SNR −2.1 dB waveform |
| P10 | proof_state metadata | Honest claim labelling (tuned-on-known / calibrated-on-fixtures) | Wired job 1 v0.28.1.0; every verdict since carried it | A label, not evidence — it prevents overclaim, earns nothing itself |
| P11 | Python↔Rust parity discipline | Same answer both implementations, exact label+confidence+evidence | FIX2 parity exact on fresh sweep 48/48, old96 96/96, burned+pilot 30/30, Kun 94/94, Weight 36/36 | Applies to parts that ship in both; shadow parts parity-owed before shipping |

### 1.2 Candidate parts (mechanism plausible, evidence not held)

| # | Candidate | Why it might work | What it must prove to enter |
|---|---|---|---|
| C1 | Bed-taxonomy veto (padding ≠ scene silence ≠ event bed) | v1 forbade corpus padding→sparse; failed fresh padded 7/8 because atom didn't fire | Fresh forbidden/legal pairs: padded-sparse refused, true sparse-room kept |
| C2 | Trajectory-vs-strike veto (sweep in any band ≠ percussive) | Physical: continuous excitation is not a strike | Fresh chirp pairs; trajectory atom barely fired in v2 sweep (0.09 mean) — sensor first |
| C3 | Machine-cycle specialist (cycle stability → machine, not voice) | Washing-machine→voice was v1's named failure; rotation is measurable | Fresh machine/voice pairs with formant sensor (P4) as co-witness |
| C4 | Residue as *reported* UNKNOWN mass | Honest incompleteness signal | Must correlate with being wrong on fresh material; v1/v2 residue passed while texture failed — residue as score is excluded (§2), residue as report is candidate |
| C5 | Story/tied-set output (ranked legal stories, forbidden by named law) | Explanation with causes; CORA answers-with-causes if ever earned | Only as explanation layer over admitted parts; never as the namer (v1/v2 both failed as namer) |

### 1.3 Excluded parts (failed; do not re-admit without new mechanism)

- **Symbolic story accounting as namer** — v1 8/24, 3/6, 42/96; v2 sweep
  13/64, voice-like won 31/64. Permission pays more than requirement
  costs; specificity credit did not fix it. Excluded as decision-maker.
  Laws survive only as vetoes (P3) and candidates (C1–C3).
- **Boolean whole-file atoms** — did not fire on real material (v1).
- **Broad story templates / residue-as-evidence** — lower residue meant
  absorption, not understanding (v1, repeated weaker in v2).
- **Law-strain / consistency confidence** — v1 mean 0.84 while often
  wrong; v2 gap 0.017. Confidence must be calibrated or withdrawn.
- **Fixed hard-gate confidence (0.80/0.85/0.90/0.95)** — produced
  high-confidence misses outside route competition (FIX2). Gates route;
  they do not get to be confident for free.
- **Voting/averaging ensembles of correlated methods** — untested here and
  structurally prone to double-counting the same measurement wearing
  different clothes (§5.3). The arbiter is jurisdictional, not electoral.

## 2. Stack architecture

```
L0  SENSORS (ministries P8 + bed/quiet P6 + formant P4 + independence P5)
      graded, temporal, uncertain; missing = UNKNOWN, never zero
        │
L1  SPECIALISTS (narrow jurisdiction, own evidence/confidence/UNKNOWN)
      S1 weighted route competition (P1+P2) — texture among routes
      S2 hard-gate router (P7) — out-of-band material, confidence earned
      S3 machine-cycle specialist (C3, candidate)
      S4 bed specialist (P6) — sparse / padded / event-bed / noise-bed
        │
L2  LAW VETOES (strike impossible answers; never name)
      V1 one-body-one-resonance (P3) — layered needs independence (P5)
      V2 bed-taxonomy (C1) · V3 trajectory-vs-strike (C2)  [candidates]
        │
L3  ARBITER (jurisdiction → veto → specificity → tied/UNKNOWN)
        │
L4  CONFIDENCE CALIBRATION (sweep-fitted, frozen, holdout-applied)
        │
L5  PROOF (proof_state P10, NPC reconstruction P9, parity P11,
            explanation: winner, runner-ups, vetoes by named law,
            UNKNOWN residue reported — C4/C5)
```

### 2.1 Layer contracts

- **L0 Sensors** output `(strength, support, uncertainty, provenance)`.
  A sensor never names. A sensor that cannot measure says UNKNOWN.
  Sensor anchors come from physical definition or disjoint calibration,
  owner-visible and hashed in the test manifest — never from burned
  outcomes.
- **L1 Specialists** each answer one question inside a declared
  jurisdiction and must be able to say "not mine" (abstain) and "mine but
  UNKNOWN". Each carries its own evidence list and its own confidence
  basis. A specialist that answers outside its jurisdiction is a defect,
  not versatility — that is the voice-absorbs-everything failure wearing a
  uniform.
- **L2 Vetoes** can only strike answers, never propose them. A veto fires
  on a named physical impossibility with a named sensor witness (V1 needs
  P5 independence below threshold *and* one-body resonance evidence). A
  veto that fires without its witness is disabled by construction.
- **L3 Arbiter** (§3) produces: winner or tied set or UNKNOWN; the
  jurisdiction path taken; every veto fired and its law; runner-ups.
- **L4 Calibration** maps arbiter margin/strain to probability, fitted on
  sweep only, frozen and hashed, applied to holdout. If calibration
  cannot separate right from wrong (gap bar), confidence is withdrawn to
  qualitative levels and that is a failed bar, not a waiver.
- **L5 Proof** labels the claim (proof_state), optionally reconstructs
  (NPC), and explains. Explanation is narration and labelled as such;
  the system must not believe its own narration.

### 2.2 Stacking order is dependency order

Sensors before specialists (evidence before opinion), specialists before
vetoes (there must be a proposed answer to strike), vetoes before arbiter
(the arbiter never resurrects a struck answer), calibration after arbiter
(it calibrates decisions, not sensors), proof last (it labels what was
earned). No layer reads a higher layer's output. This is the ministry
government the owner directed 2026-12-12, applied to methods: many parts,
one job each, borders expose dependencies.

## 3. Arbiter rules (not voting soup)

In fixed order; first rule that decides, decides; the path is reported.

1. **Jurisdiction.** Which specialist owns this question? Out-of-band
   material → S2 router's jurisdiction. Bed question → S4. Texture among
   core routes → S1. If no specialist owns it → UNKNOWN, named.
2. **Veto.** Any L2 veto striking the jurisdictional winner removes it;
   the next legal answer in that jurisdiction is considered. If all
   answers are struck → UNKNOWN with the laws named (that is information,
   not failure to decide).
3. **Specificity.** Where two specialists legitimately overlap (e.g. S1
   says voice-like, S3 says machine-cycle), the specialist whose evidence
   is more specific to the scene wins: specific = evidence few other
   answers permit (formant movement, cycle stability), not evidence
   everything permits (pitched, sustained). Specificity weights are
   computed from the jurisdiction grammar in the manifest, hashed before
   seed — the v2 lesson applied at arbiter level, where the competing set
   is small and named, instead of inside story accounting where it
   drowned.
4. **Disagreement → tied/UNKNOWN.** If specificity cannot separate within
   a pre-stated margin, output the tied set. Forcing a winner from a tie
   is how 0.93-confidence misses are manufactured.
5. **Confidence** comes only from L4 calibration of the arbiter margin,
   capped by any fired veto's strain and by UNKNOWN sensor mass in the
   winning jurisdiction. No specialist's raw confidence reaches the user.

Anti-soup guarantees: no averaging of labels, no weighted vote across
jurisdictions, no part may both propose and veto the same answer, and the
arbiter itself has no sensors — it cannot invent evidence.

## 4. Admission and ablation — how a part earns its place

Every part, admitted or candidate, is on probation at every fresh test.

- **Admission test (candidate → member):** on fresh sweep material the
  candidate must (a) improve its jurisdiction's score over the stack
  without it, (b) fire its veto/specialist claim on forbidden targets
  while keeping legal neighbours (paired cases, §6), and (c) not degrade
  any other jurisdiction beyond a pre-stated slack. All three, or it
  stays candidate.
- **Ablation test (member → stays):** remove the part, re-score the same
  fresh material. If the stack does not get worse in that part's
  jurisdiction by a pre-stated margin, the part is removed — it was
  decoration or double-counting. Ablation results are reported per part,
  every version. A stack that cannot show each part's contribution is a
  soup with good manners.
- **Complexity budget:** total parts, total vetoes, and total arbiter
  rules are capped in the manifest (proposed: ≤6 specialists, ≤4 vetoes,
  arbiter rules fixed at §3's five). A new part enters only by admission
  test *and* budget room — by replacing or merging, named. This is the
  cap-budget discipline (≤8) generalised from confidence caps to methods.
- **Failure isolation:** a part that fails its jurisdiction on fresh
  material is bounded or removed without touching other parts; the stack
  degrades to UNKNOWN in that jurisdiction, never to a neighbour's guess.
  One part's failure must not be able to corrupt another's evidence —
  sensors are read-only shared, opinions are not.

## 5. Interfaces and anti-double-counting

### 5.1 Part interface (every specialist/veto, no exceptions)

```
input:  sensor bundle (L0 outputs + provenance)
output: jurisdiction claim | abstain | UNKNOWN
        evidence: [(sensor, strength, specificity)]
        confidence basis: margin within jurisdiction
        vetoes fired: [(law, witness sensor, strength)]   (L2 only)
```

### 5.2 Correlation registry

Methods that read the same sensors are correlated by construction: S1
(weighted) and S3 (machine-cycle) both read pitch stability; P4 formant
and S1 voice route both read harmonic structure. The manifest carries a
**correlation registry**: for each pair of parts sharing a sensor, the
shared sensor is named and the arbiter's specificity step counts that
evidence once. Double-counting the same measurement as two independent
witnesses is the ensemble version of believing your own narration.

### 5.3 What stacking must never become

- A vote among methods that share sensors (correlated applause).
- A story layer that re-scores everything (v1/v2 failure).
- A confidence average (confidence is calibrated once, at L4, or withdrawn).
- A patch shelf: a part whose only justification is a burned case is
  forbidden; burned cases illustrate, fresh material judges.

## 6. Fresh test protocol

New material, new manifest, new owner seed. Nothing burned is re-judged;
nothing in FIX3's sweep/holdout is touched, and FIX3 results may not tune
this stack (and vice versa) — separate manifests, seeds, gates.

- **Material:** synthetic scene families (forbidden target + legal
  neighbour pairs, as v2: bark/layered, machine/voice, padded/sparse-room,
  chirp/percussive, plus each specialist's jurisdiction pairs) **and** a
  real-clip arm. Honesty rule: synthetic pass earns a synthetic claim
  only. The weighted namer's 85/96 synthetic vs 5/24 real is the standing
  warning; a stack that only tests synthetic has proven the easy half.
  Real arm: fresh corpus/rubric under the corpus-blind discipline
  (rubric hashed, owner seed, predictions sealed before truth), sized so
  the owner carries no collection burden.
- **Manifest:** families, ranges, labels, acceptable sets, sensor anchors,
  specificity weights, correlation registry, complexity budget, bars —
  all owner-visible, hashed before seed. Sweep/holdout disjoint mechanism
  ranges with failure-neighbourhood coverage; identical shape/duration
  multisets; denominators fixed; exclusion technical-only with
  next-draw replacement; holdout scored once; no tuning after.
- **Bars (pre-stated, holdout):**
  1. Stack texture ≥ weighted-alone on identical material **+ a named
     margin** (stacking must beat its best part, or it is overhead).
  2. Forbidden targets refused with legal neighbour kept ≥ pre-stated
     fraction per veto (each veto judged on its own pairs).
  3. Per-part ablation: every member's removal worsens its jurisdiction
     by ≥ pre-stated margin; any part failing ablation is removed and
     the stack re-stated without it (that is a result, not a failure of
     the test).
  4. Confidence gap ≥0.10, high-confidence misses ≤ pre-stated count,
     zero ≥0.90 misses, calibration error ≤0.15 — or confidence withdrawn
     and bar failed honestly.
  5. Zero identity claims; UNKNOWN/tied rate ≤ pre-stated cap (honesty
     must not become retreat).
  6. Real arm reported separately with its own bar; synthetic and real
     verdicts never averaged into one number.
- **Falsification:** if the stack does not beat weighted-alone by the
  margin, or vetoes refuse legal neighbours as often as forbidden
  targets, or ablation shows parts contributing nothing, the stack as
  written is bounded — parts return to candidate, weighted namer stands
  alone, no claim. Passing earns a replacement-candidate card only; no
  naming claim, no CORA start, proof_state unchanged until a fresh blind
  test is earned under its own protocol.

## 7. Relation to FIX3 and CORA

- FIX3 (seed 99) judges the weighted namer's voice/layered/bass
  boundaries. If FIX3 lands, S1's evidence updates and this stack's
  manifest must name the landed commit as its weighted comparator before
  its seed — the I4 rule from symbolic v2, carried over. If FIX3 fails,
  S1 stands as-is and the stack tests against it honestly.
- Neither test tunes the other. A part admitted here does not enter the
  product namer without its own card, parity (P11), and release discipline
  (zip+SHA, no APK, CI green, remote=local).
- CORA still waits for answers. If the stack ever earns fresh-material
  verdicts, its explanations (winner, vetoes by law, tied sets, UNKNOWN
  residue) are answers-with-causes — the form CORA should learn from.
  Until then they are narration, labelled as such.

## 8. Effort and owner decisions

Effort estimate: stage 0 manifest + correlation registry (1 session),
specialist/veto implementation in shadow (2–3), sweep + ablation (1–2),
holdout + report (1). Total 5–7 sessions, parallel-safe with FIX3.

Owner decisions before stage 0:
1. Confirm/amend/stop this stack design.
2. Real-clip arm in the first fresh test (recommended) or synthetic-only
   verdict first with real arm as its own later protocol.
3. Complexity budget numbers (≤6 specialists, ≤4 vetoes proposed).
4. Whether candidate vetoes C1–C3 enter stage 0 as candidates to be
   admission-tested, or P3-only veto layer first.
