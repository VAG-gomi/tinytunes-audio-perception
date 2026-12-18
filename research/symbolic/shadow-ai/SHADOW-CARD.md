# TinyTunes Shadow AI v0 — Card (written before scoring)

Date: 2026-12-16. Owner-confirmed same day. Owner's metaphor is law:
**shadow follows body, shadow cannot move body.** AI is the shadow of the
current work; nothing starts over, nothing built is thrown away. Owner's
reason: rules cannot name dog/cat identity because they were never taught;
a taught AI may bypass the naming grind; introducing a truly unknown name
may be impossible for a pure rule system.

## Body (unchanged, decides)
TinyTunes repo (GitHub main `fdf622f`, v0.28.2.0), displacement run8
record, run9 manifest v5 `66a83b08…`, min-gate jurisdiction, all bars.
Shadow work touches none of these. No commit/push/release, no seed, no
draw, no holdout, no CORA.

## Shadow (proposes, never decides)
- Input allowed: TinyTunes outputs only. For v0 the waveform-needing model
  receives **NPC reconstruction B audio only** (audio rebuilt from
  TinyTunes information), decoded to 16 kHz mono. Analysis JSON /
  displacement channels are recorded beside proposals where available.
- Input forbidden: original raw audio A. The scored runner contains no
  path to A files; input audit greps code/config for A-patterns.
  No original-audio ceiling run in v0 (clean design; ceiling would muddy
  whose ear is being measured).
- Output: ranked AudioSet label proposals, every one labelled INFERRED.
  Identity is never OBSERVED. Gate/UNKNOWN wins every disagreement;
  disagreements are logged, not resolved by the shadow.

## Model choice (criteria first, then pick)
Criteria: local only (no cloud upload of owner audio), permissive
licence, small (tens of MB max), CPU-runnable, identity labels present
(dog/cat-type), provenance stated.
Candidates checked 2026-12-16:
- **YAMNet** (Google, Apache-2.0): MobileNetV1 on log-mel, 521 AudioSet
  classes incl. Dog, Cat, Bark, Meow; ~3.7M params; ONNX waveform-in
  export 16,061,896 B. Scores are uncalibrated sigmoids (upstream README
  warning), not probabilities. **Picked: smallest defensible.**
  Artifact: `bragigmbh/yamnet-onnx` `yamnet_wave15600.onnx`,
  sha256 `eeb6971b…f727a3` (matches publisher listing), weights unchanged
  from Google `yamnet.h5` sha256 `13c33089…a1744`; class map sha256
  `cdf24d19…c6df2`. Front end inside graph; input 15600 samples
  (0.975 s @16 kHz), output [1,521] sigmoid scores.
- PANNs CNN14: mAP 0.431 vs YAMNet ~0.306 balanced mAP (stronger), but
  ONNX ~327 MB, weights CC BY 4.0, heavier CPU. Rejected for v0 size;
  named as promotion-candidate comparison later.
- CLAP / AST: larger, text-encoder or transformer stacks, heavier
  install; rejected for v0.
Training provenance: AudioSet (YouTube clips, ontology CC BY-SA 4.0).
Contamination bound: AudioSet-trained model may have seen public corpora
incl. ESC-50-like material during training; therefore known-case results
can never earn a blind claim, and any future proof needs fresh sounds
the model could not have memorized. Synthetic TinyTunes families are not
AudioSet classes; identity labels on them are resemblance proposals.

## Pre-stated scoring rules (frozen before any case is run)
- Windows: 15600-sample patches, hop 7800 (50% overlap), last partial
  patch zero-padded. Aggregation: **mean score per class over patches**
  is primary; max patch score reported beside it.
- Abstain rule: if top mean score < **0.30**, shadow proposal is
  UNKNOWN (abstain). 0.30 is a frozen v0 convention chosen before
  scoring because upstream gives no calibrated threshold; it is NOT
  fitted to these cases. Raw top-5 always reported so the threshold
  hides nothing. No threshold changes after seeing results in v0.
- Hallucination (v0 definition): a non-abstain top-1 identity label
  (animal/vehicle/instrument/voice-type specific source) on a case whose
  known truth is a synthetic family with no such source, OR top-1 label
  contradicting known truth family where a family mapping exists.
  Generic labels (Music, Noise, Silence, Tone-like) are story
  resemblance, judged separately from identity hallucination.
- UNKNOWN-should-hold: cases where body narration/gate said UNKNOWN or
  truth is synthetic-abstract; shadow naming a specific identity there
  counts against shadow, however confident.
- Tables: per case — truth family, body narration/gate story, owner ear
  verdict where available, shadow top-5 (mean, max), abstain or propose,
  agreement class: shadow-helps (names truth/resemblance body missed),
  shadow-agrees, shadow-hallucinates, shadow-abstains-correctly,
  shadow-abstains-misses.
- Cases v0 (known/burned only, no tuning): run8 ear 16 B
  reconstructions (truth family = family index; narration known;
  owner A/B + narration verdicts known) and micemouse-listening 8 B
  reconstructions (truth/stack/weighted/owner ear known). Total 24.
  ESC-50/pilot audio not used in v0 (contamination + private-only;
  synthetic burned cases suffice to test the shadow mechanism).

## Promotion gate (not authorized by v0)
Shadow may enter the gate only after: (1) v0 disagreement log reviewed
by owner; (2) a fresh card with bars fixed before draw; (3) fresh
manifest hashed and owner-approved, owner seed after hash; (4) fresh
sounds with contamination bound addressed; (5) UNKNOWN/abstain bars and
identity-hallucination cap pre-stated. Until then shadow output changes
no verdict, no narration, no proof label (`tuned-on-known` stands).

## Rollback / effort
Delete `workspace/tinytunes-symbolic/shadow-ai/` and the shadow venv;
body is byte-identical either way. Effort: one session build+run;
runtime/size actuals reported in the v0 report.
