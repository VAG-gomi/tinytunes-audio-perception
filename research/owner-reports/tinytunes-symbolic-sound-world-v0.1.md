# TinyTunes Symbolic Sound World — design proposal v0.1

**Status:** PROPOSAL, first design step. No code. No claim earned.
**Date:** 2026-12-15. **Method:** world-author skill (novelist continuity +
film-director scene logic) applied to TinyTunes naming.
**Owner ruling needed before any prototype** (see §10).

## 1. Why this exists

OBSERVED: three naming-fix rounds (corpus-blind fix, FIX2, FIX3 card) each
repaired boundaries and exposed the next. FIX2 solved clap (8/8 fresh, 4/4
holdout) and confidence saturation (clamp share 0%), then failed on
voice/layered/bass boundaries that card had frozen (fresh 85/96, holdout
39/48). INFERRED mechanism: the namer adds weighted clues (pitch presence,
onset rate, flatness, quiet fraction…) and the highest-scoring label wins.
That is correlation without causation — no representation of *what physical
story could produce this sound*.

SOURCE FACT (literature): human listeners appear to infer physical causes
(source intensity, distance via reverberation) when recognising environmental
sounds, not merely match acoustic patterns (Traer, Norman-Haignere &
McDermott, causal inference in environmental sound recognition). Film sound
practice likewise organises audio by cause and place: diegetic sound exists
inside the story world with in-world causes; a soundtrack is layered by job
(dialogue / effects / foley / ambience / music) with silence as an element.

Proposal: a **symbolic causal layer** beside the ministries. Ministries keep
measuring. The symbolic layer reasons over scenes: sources, actions,
materials, space, decay — and names by asking *which physical story can
produce this evidence, which stories are forbidden, and what stays UNKNOWN.*

## 2. The world (bible, draft)

**World borders.** Inside: one acoustic scene as captured by one recording.
Outside / UNKNOWN by design: exact identity (which dog, which instrument
brand), words/lyrics, intention/emotion, anything the recording discarded
(format discards already reported by existing ministries). Identity claims
remain forbidden — the world reasons about *kinds of physical process*, not
individuals. This preserves the zero-identity law every blind test held.

**Cast (sources).** A source is a body with capabilities and an energy
budget, not a label:
- `BODY` — a resonating body (vocal tract, drum skin, string, metal, wood,
  air column, machine housing). Properties: size class, material class,
  resonance modes (harmonic series present/absent, formant-like peaks).
- `EXCITER` — what puts energy in: strike, pluck, bow, breath/voice,
  motor rotation, friction, turbulent air/water, electrical hum.
- `SPACE` — enclosure/distance: dry-close, room, hall, outdoors; carries
  reverberation and bed.
- `BED` — what never stops in the scene (room tone, rain, engine idle,
  silence floor). The bed is a source with a job, not background noise.
- `OFFSCREEN` — a cause inside the world but outside observation; named
  when evidence implies a source the scene cannot locate.

**Actions (events).** `STRIKE` (impulsive excitation), `SUSTAIN` (continuous
excitation), `REPEAT` (event train with rate/regularity), `DECAY` (energy
loss after excitation ends), `SWEEP` (pitch/energy trajectory), `STOP`.
Every action has preconditions and cost: a strike needs an exciter and a
body; a sustain needs continuous energy; decay rate is bounded by material
and space — energy never appears for free and never vanishes instantly
without a stop mechanism.

**Layers (one job each, composed not voted).**
1. `BED` layer — the continuous floor of the scene.
2. `EVENT` layer — discrete excitations and their decays.
3. `VOICE-LIKE` layer — breath-excited resonant bodies with formant
   structure (texture claim only, never identity/words).
4. `MACHINE` layer — periodic/rotational excitation, hum, cyclic regularity.
5. `SPACE` layer — reverberation/distance evidence modifying all above.
A scene is a composition of layers. "Layered/mixed" stops being a bucket
label and becomes a literal claim: ≥2 layers with independent causes.

**Silence.** Absence is a state with rules: quiet between events is either
bed-only, decay-tail, or true silence floor — each with different evidence
obligations. (OBSERVED motivation: sparse route once measured clip padding
as quiet fraction; the world must distinguish padded silence from scene
silence by bed level, a distinction measurements already partly carry.)

## 3. Laws (stated as what they forbid)

- **L1 Causality:** no event without an exciter; no sustain without
  continuous energy. Forbids: pitched energy appearing with no excitation
  story.
- **L2 Decay bound:** after excitation stops, energy decays at a rate the
  material/space allows. Forbids: instant vanish of a large resonant body;
  endless ring with no sustain.
- **L3 One body, one resonance story:** a single body's partials share one
  excitation envelope. Forbids: calling one coherent decaying resonance
  "two layers" — the bark≠layered rule (§5).
- **L4 Repetition needs a repeater:** a regular event train implies a
  repeating mechanism (body action or machine cycle); irregular trains
  imply a different story. Forbids: regularity evidence counting for a
  route while never counting against its neighbour (the FIX2 clap lesson,
  generalised).
- **L5 Bed continuity:** the bed persists under events unless masked;
  bed evidence under an event still constrains the scene. Forbids: noise
  route ignoring event evidence in its own bed (FIX2 boom lesson).
- **L6 Space consistency:** reverberation/distance cues must agree across
  layers in one scene, or the disagreement itself is reported. Forbids:
  one layer close-dry, another far-reverberant, silently averaged.
- **L7 Energy honesty:** loudness at the ear + distance cues bound source
  power; a tiny source cannot be both far and overwhelming. (SOURCE FACT:
  listeners use exactly this constraint.)
- **L8 Continuity:** scene state over time changes only by legal actions.
  A source cannot teleport between textures window-to-window without an
  action that explains the change; unexplained flips are flagged, not
  smoothed. (OBSERVED motivation: Kun/Weight window guards exist because
  flips were a real failure shape.)

## 4. Naming as story inference

Backward inference: given ministry evidence, enumerate candidate stories
(source + action + material + space + layer composition), score each by
**consistency** — how many laws it satisfies, how much evidence it explains,
how much it leaves unexplained — and report:
- the best story in texture language (existing vocabulary preserved),
- runner-up stories and what evidence separates them,
- forbidden stories that were ruled out and by which law,
- UNKNOWN residue: evidence no legal story explains.

Confidence comes from story consistency and separation, not from a margin
between label scores: a story that explains all evidence with no law strain
earns high confidence; a winner that leaves residue or strains a law is
capped by that strain. This is the symbolic analogue of FIX2's
counter-evidence caps — but the caps become law violations with names,
instead of tuned constants. INFERRED, not established: this should
generalise better than weights because laws are about the world, not the
fixture ranges. That inference is exactly what the prototype must test.

Diegetic discipline: story elements are diegetic (in-world causes);
confidence, scores, and proof_state are non-diegetic (our narration) and
labelled as such in output. The system must never present its narration as
a world fact.

## 5. Forbidden stories — worked examples

- **Bark ≠ layered.** OBSERVED: bark read "layered" at 0.93 confidence in
  FIX2 holdout. Story check: one short breath-excited event, one resonance,
  one decay envelope, repeated. L3 forbids splitting one coherent resonance
  into two sustained layers; L1 asks what second exciter sustains layer two.
  No legal layered story → layered is *forbidden*, not merely outscored.
  Voice-like texture story remains legal. Identity ("dog") stays UNKNOWN.
- **Motor hum ≠ voice.** OBSERVED history: washing machine was the only
  "voice-like" call in corpus-blind (0.95). Story check: machine layer —
  rotational periodicity, stable hum partials, no breath excitation, no
  formant movement. Voice story requires breath exciter + formant body;
  absent those, voice is forbidden, machine story explains all evidence.
- **Padded silence ≠ sparse events.** Bed level near digital silence with
  no room tone: scene-silence story is illegal (a real space has a bed);
  recording-padding is the legal story → sparse claim forbidden or capped.
- **Chirp in core band ≠ percussive.** OBSERVED: tonal chirps read
  percussive when carrier extrapolated into the core band. Story check:
  continuous pitch trajectory with sustained excitation is a SWEEP action;
  percussive story needs discrete strikes. L1/L2 forbid strike story
  without strike envelopes.

## 6. Measurement → symbol map (evidence obligations)

Existing ministries already measure most obligations; no new measurement is
proposed for v0.1. Each symbol names its feed and bound:

| Symbol | Fed by (existing) | Bound / note |
|---|---|---|
| EXCITER kind | onset rate, env_cv, crest, syllabic/regularity | strike vs sustain vs repeat separation is the known weak seam |
| BODY resonance | pitch presence/confidence, partials, formant evidence, band shares | harmonic vs inharmonic; size class only |
| DECAY | envelope shape, quiet fraction, bed level | decay-rate estimation accuracy UNKNOWN |
| SPACE | reverberation proxies, bed level, stereo/width where present | weakest obligation; may stay UNKNOWN often |
| BED | bed_level_db, quiet_fraction, flatness | padding vs room-tone distinction |
| REPEAT | onset regularity, tempo/beat evidence | regular vs irregular train |
| LAYERS | separation ministry (holding/hitting), band independence | layer count is inference, not measurement |
| CONTINUITY | window timeline naming, section boundaries | flip legality per L8 |

Unmapped measurements must be declared non-diegetic or given a symbol;
unmapped symbols (SPACE especially) carry UNKNOWN until measured.

## 7. Relation to current namer, FIX3, CORA

- **Current weighted namer:** untouched. Symbolic layer runs **shadow mode**
  in parallel, output compared, never replacing on elegance. Replacement
  only on proof under bars fixed before the run.
- **FIX3:** independent. FIX3 manifest (sha256 f29caa1b…) awaits owner
  approval + seed; this proposal neither touches it nor depends on it.
  If FIX3 lands, its ranges/bars remain the weighted namer's evidence.
  The symbolic layer must eventually face the same discipline: owner seed,
  fresh holdout, no grinding.
- **CORA:** answers-before-learning still governs. A symbolic story is an
  answer *with its cause attached* — the form CORA should eventually learn
  from, if earned. Nothing here authorises CORA work.

## 8. Gravity analogy — bounded

The analogy: gravity predicts unseen falling objects because one true
relation holds everywhere; weighted naming predicts only near its tuning
ranges. A causal sound world aims at relations true of sound itself
(excitation, resonance, decay), so unseen combinations compose legally.
Bound: sound scenes are far messier than falling bodies — many sources,
unknown spaces, recording artefacts. Laws here will be constraints with
UNKNOWN residue, not one equation. Anyone claiming a single law of hearing
is selling narration as world.

## 9. Smallest prototype + falsification

**Prototype (shadow only, no tuning):** implement story enumeration over
existing ministry evidence for the burned sets only — corpus-blind 24,
owner pilot 6, FIX2 fresh 96 (all burned, known answers). Rules written
from §3 laws *before* looking at per-case outcomes beyond the already-known
published results; no parameter fitting on these sets. Output per case:
best story, forbidden stories ruled out, UNKNOWN residue, confidence from
consistency. Compare against weighted namer results already recorded
(burned 18/24, pilot 6/6, FIX2 fresh 85/96).

**Falsification, stated before running:** the symbolic layer is bounded or
killed if, with no tuning, it (a) fails to forbid at least the named
impossible stories (bark→layered, hum→voice, padding→sparse) while keeping
their legal stories, or (b) explains strictly less evidence (higher UNKNOWN
residue) than the weighted namer on the same sets, or (c) needs per-case
rule exceptions to match — exceptions mean the bible is wrong, not that
cases are special. Passing shadow mode earns only the right to design a
fresh-holdout test under owner seed; it earns no naming claim.

**Effort estimate:** design-to-prototype 3–4 sessions (story schema +
enumerator + shadow harness + report), assuming ministry evidence is reused
as-is. UNKNOWN: decay/space obligation quality may force measurement work,
which would be a separate card.

## 10. Owner next ruling

1. Confirm/amend/stop this world bible draft (cast, laws, forbidden stories).
2. If confirmed: authorise shadow prototype as scoped in §9, or hold until
   FIX3 seed path completes first.
3. FIX3 approval + seed remains its own separate gate, unchanged by this
   proposal.
