# Symbolic shadow rules v1 — frozen before per-case inspection

Date: 2026-12-15. Owner confirmed world bible. This file is hashed before
the prototype is run on burned sets. Any later rule change is a new version;
all sets re-run and both versions reported. No per-case exceptions.

## Scope and evidence

Shadow only. Existing ministry features only; no new measurement; weighted
namer and repo untouched. Sets: corpus-blind burned 24, owner pilot 6,
FIX2 fresh 96 (sweep 48 + holdout 48, both burned). Truth/texture expected
labels already published. Zero identity claims: output texture stories only.

## Evidence atoms (active when predicate true)

Thresholds are generic physical-story obligations chosen from the proposal,
not fitted to per-case outcomes in this run.

- `pitched_body`: pitch_presence >= 0.50 and partial_frac >= 0.55
- `formant_body`: vt_formant >= 0.30
- `syllabic_action`: syllabic_share >= 0.35
- `event_train`: onset_rate_per_sec >= 0.80 and env_cv >= 0.60
- `discrete_decay`: active_quiet_fraction >= 0.25 and env_cv >= 0.80
- `continuous_bed`: quiet_fraction <= 0.35 and env_cv <= 1.10
- `broadband`: flatness >= 0.35 or residual_frac >= 0.35
- `bass_body`: bands.bass >= 0.50
- `tonal_body`: partial_frac >= 0.70 and pitch_presence >= 0.50
- `sweep_action`: vt_movement >= 0.25 or pitch_movement_cents >= 300
- `regular_repeater`: onset_regularity >= 0.50 and onset_rate_per_sec >= 0.80
- `quiet_scene`: quiet_fraction >= 0.50
- `digital_padding`: bed_level_db <= -90 and quiet_fraction >= 0.50
- `hf_body`: above_core_share >= 0.50 or hf_tonal_share >= 0.50
- `stable_machine`: continuous_bed and onset_regularity >= 0.50 and
  vt_movement < 0.25 and vt_formant < 0.30 and syllabic_share < 0.35

Missing feature = atom inactive and named in UNKNOWN residue obligations.
SPACE is UNKNOWN in v1 (no reliable existing obligation); it never decides.

## Stories (existing texture vocabulary)

Each story lists atoms it explains. Consistency =
explained_active / active_atoms - 0.15 * contradictions - complexity,
complexity 0.03 for layered, else 0. Contradiction = active atom in the
story's contradiction set. Rank legal stories by consistency, then fewer
contradictions, then fixed story order below. If best consistency < 0.35 or
residue > 0.65, output mixed/UNKNOWN at confidence 0.50.

1. voice: explains pitched_body, formant_body, syllabic_action, event_train,
   discrete_decay, tonal_body, sweep_action. Contradicts stable_machine,
   broadband, bass_body, digital_padding.
2. voice_range: same as voice, plus hf_body. Contradicts stable_machine,
   broadband, bass_body, digital_padding.
3. percussive: explains event_train, discrete_decay, regular_repeater,
   broadband, bass_body. Contradicts formant_body, syllabic_action,
   continuous_bed, sweep_action.
4. sparse: explains discrete_decay, quiet_scene, event_train.
   Contradicts continuous_bed, broadband, digital_padding, regular_repeater.
5. noise: explains continuous_bed, broadband, event_train, bass_body.
   Contradicts pitched_body, formant_body, tonal_body, discrete_decay.
6. bass: explains bass_body, continuous_bed, regular_repeater, event_train,
   broadband. Contradicts formant_body, hf_body, quiet_scene.
7. layered: explains tonal_body, pitched_body, bass_body, event_train,
   regular_repeater, continuous_bed, formant_body, syllabic_action.
   Contradicts digital_padding, quiet_scene. Legal only under L3 below.
8. pad: explains tonal_body, pitched_body, continuous_bed, sweep_action.
   Contradicts event_train, discrete_decay, broadband, syllabic_action.
9. hf_tonal: explains hf_body, tonal_body, pitched_body, sweep_action,
   continuous_bed. Contradicts bass_body, broadband, event_train.
10. hf_noise: explains hf_body, broadband, continuous_bed, event_train.
    Contradicts tonal_body, pitched_body, bass_body.

Labels map to existing vocabulary exactly (voice, voice_range, percussive,
sparse, noise, bass, layered, pad, high-frequency tonal/noise above core).

## Laws as hard forbiddens

- L1 causality / L2 decay: percussive forbidden when tonal_body and
  sweep_action and continuous_bed are active (continuous swept resonance
  has no discrete strike/decay story). Named target: core-band chirp.
- L1 exciter: voice and voice_range forbidden when stable_machine active
  (no breath/formant/syllabic exciter story). Named target: motor hum.
- L3 one body one resonance: layered forbidden unless at least two
  independent-cause evidences coexist: (tonal_body or formant_body) AND
  (bass_body or regular_repeater) AND continuous_bed. One coherent pitched
  event train in a quiet scene cannot split into sustained layers.
  Named target: bark -> layered.
- L4 repeater: sparse forbidden when regular_repeater and continuous_bed
  active (regular train over a bed is not isolated events in silence).
- L5 bed continuity / padding: sparse forbidden when digital_padding active
  (digital silence floor is recording padding story, not scene silence).
  Named target: padded silence -> sparse. Legal sparse story must remain
  available when bed_level_db > -90.
- L7 energy honesty: no v1 decision (distance obligation UNKNOWN).
- L8 continuity: not scored in v1 whole-file shadow; named UNKNOWN.

Forbidden stories are reported with law name even when not top-ranked.
A named impossible story counts as forbidden only if that story is in the
forbidden list for the relevant burned case(s) AND a legal texture story
(not mixed) remains. Relevant cases are identified by published truth/shape
after the run, not used to choose thresholds: bark shapes in FIX2 fresh,
washing_machine in corpus24, padded_noise family / pouring_water+car_horn
padding aspect in burned sets, tonal chirp shapes in FIX2 fresh. If a named
shape is absent from a set, report absent, do not invent a case.

## Residue and confidence

UNKNOWN residue per case = active atoms not explained by best legal story /
active atoms (1.0 if no active atoms). Weighted-namer residue is computed
the same way by mapping its recorded/current label to the same story
template; mixed label explains no atoms (residue 1.0). This compares label
choices on identical evidence accounting.

Symbolic confidence = clamp(0.50 + 0.45 * consistency, 0.50, 0.95),
rounded 2dp; mixed = 0.50. Law strain is already in consistency via
contradictions/complexity; forbidden alternatives do not raise confidence.

## Falsification (pre-stated)

Bounded/killed if any holds:
(a) any named impossible story not forbidden while legal story kept;
(b) mean symbolic residue > mean weighted residue on any set
    (corpus24, pilot6, fresh96 separately);
(c) per-case exceptions needed (none allowed in v1; needing one = fail).
Texture match counts are reported but are not the sole verdict; passing
earns only fresh-holdout design under owner seed, no naming claim.
FIX3 and CORA unchanged either way.
