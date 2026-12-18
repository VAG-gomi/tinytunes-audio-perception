# TinyTunes Trace-First Architecture — Mic-e-Mouse design

**Status:** DESIGN ONLY. No code, repo, or stack change authorised.
**Date:** 2026-12-16. **Owner proposal:** a physical device behaviour as
architecture inspiration — the optical mouse that has no microphone, yet
records voice because its camera sees the desk shake.
**Method:** EBI labels (SOURCE FACT / OBSERVED / INFERRED / UNKNOWN).
Every mapping below is labelled; a mapping is not evidence it works.

## 0. The idea in one paragraph

The mouse does not hear. It sees displacement: tiny camera frames of the
desk, frame-to-frame movement, a cursor trace. Voice is never in the
mouse — voice shakes the desk, the desk shakes the mouse, a trace
remains, and words are recovered by **inverting the trace**. TinyTunes
has been building the same behaviour without naming it: ministries are
the camera frames, partials are displacement peaks, residual is desk
noise, NPC reconstruction is the proof that sound comes back out of the
trace, proof_state is honesty about how much trace survived. Our naming
failures match the mouse's raw-data failures — mostly noise, non-uniform
sampling, nonlinear response, quantization — and we kept patching the
*label* while Mic-e-Mouse patches the *trace inversion*: calibrate the
surface, correct the sampling, filter the noise, reconstruct, then
recognize. This design makes that the architecture: **trace first,
reconstruction second, naming last** — naming from reconstructed sound
plus trace consistency, with UNKNOWN residue reported, never smoothed.

## 1. Source facts (Mic-E-Mouse, UC Irvine)

SOURCE FACT (paper/press, retrieved 2026-12-15):

- Optical mouse sensors can detect audio-induced surface vibrations;
  Mic-E-Mouse is a side-channel pipeline turning mouse displacement data
  into reconstructed speech. No microphone, no hardware modification.
- Raw extracted vibration is poor: non-uniform sampling, nonlinear
  frequency response, significant quantization.
- Pipeline: Wiener filtering + resampling correction + encoder-only
  spectrogram neural filtering (transformer-based, Whisper-inspired).
- Results: SNR improvement up to +19 dB; speech recognition roughly
  42–61% on AudioMNIST/VCTK; human listeners understood reconstructed
  words with low word-error in controlled conditions.
- Limits: needs high DPI (≥10,000) and high polling rate (≥4,000 Hz);
  4,000 Hz polling caps recoverable audio near 2,000 Hz (Nyquist);
  frequencies above ~1,700 Hz largely lost; surface material matters
  (smooth plastic ≈ double the recovery of rough cardboard); mouse
  mats/covers and noisy environments degrade it; speaker distance and
  volume bound it.
- It is an eavesdropping attack; responsible disclosure to 26 mouse
  manufacturers. TinyTunes borrows the *behaviour*, not the purpose:
  consenting analysis of audio the owner supplies.

Bound honesty: 42–61% recognition is partial recovery, not hearing.
Words came out *sometimes*. Any TinyTunes claim built on this must
carry the same bound shape.

## 2. Device → TinyTunes mapping

| Device part | Behaviour | TinyTunes counterpart | Label |
|---|---|---|---|
| Desk / surface | Medium that carries vibration; material sets transfer | Medium/channel: room, recording chain, codec, padding, bed | INFERRED mapping |
| Surface material (plastic vs cardboard) | Transfer function; calibration per surface | Per-medium calibration profile (room/codec/bed type) estimated before naming | INFERRED |
| Optical camera (16×16 / 32×32 px) | Thousands of tiny frames of the surface | Ministry windows: loudness, bands, picture bins, partials, onsets per window | OBSERVED (ministries exist) |
| Frame-to-frame displacement | Movement trace, not sound | Partials/trace: peak tracks, envelope movement, onset displacement | OBSERVED (partials exist) |
| Polling rate | Sampling ceiling; Nyquist bound | Window hop / analysis rate; named frequency ceiling | OBSERVED bound (16 kHz core) |
| DPI / sensitivity | Smallest detectable movement | Measurement resolution: quiet floor, peakiness, quantization of stored trace | OBSERVED bound (−50 dBFS floor) |
| Quantization + non-uniform sampling | Raw trace mostly noise | Residual, discards, UNKNOWN mass in every analysis | OBSERVED |
| Wiener filter | Denoise with known noise profile | Trace denoising against calibrated bed/noise profile | Candidate |
| Resampling correction | Fix irregular trace timing | Window/hop regularity correction; tempo/onset de-jitter | Candidate |
| Neural spectrogram filter | Learned inversion trace→speech | Learned trace→sound inversion (ML step), hallucination-guarded | Candidate, highest risk |
| Reconstructed speech | Proof the trace carried the voice | NPC reconstruction from TinyTunes information only | OBSERVED (exists, bounded) |
| Recognition 42–61% | Partial words, honest bound | Naming after reconstruction, proof_state labelled, words UNKNOWN until earned | Bound carried |

The mapping's centre: **the trace is the primary object.** Sound is
inferred from trace; naming is inferred from reconstructed sound and
checked back against the trace. Today TinyTunes names from trace
features directly and reconstructs only as proof. This design reverses
the order.

## 3. Architecture — trace-first ear

```
T0  VIRTUAL SURFACE
    estimate the medium: bed level/type, room/codec colouration,
    padding, noise profile → surface profile + uncertainty
        │
T1  DISPLACEMENT FIELD
    ministry windows as camera frames; partial tracks, envelope
    movement, onset displacement as a trace field over time×frequency
    graded, uncertain; missing = UNKNOWN, never zero
        │
T2  TRANSFER CALIBRATION
    correct the trace for the surface: bed subtraction profile,
    frequency-response tilt, sampling/hop correction, quantization
    bounds named per band (what this surface cannot carry)
        │
T3  TRACE DENOISING / INVERSION
    Wiener-style denoise against T0 noise profile; optional learned
    spectrogram inversion behind hallucination guards (§7)
        │
T4  RECONSTRUCTION
    NPC rebuilds sound from calibrated trace only, refuses original;
    reconstruction quality measured (SNR, band/picture agreement,
    owner ear) — reconstruction is a stage, not only a proof
        │
T5  NAMING
    name from reconstructed sound (weighted/stack specialists run on
    reconstruction) + trace consistency check: does the winning name
    predict the trace we actually saw? Disagreement → tied/UNKNOWN
        │
T6  RESIDUE + PROOF
    UNKNOWN residue = trace mass reconstruction cannot explain;
    proof_state, discards, surface profile, parity — reported
```

### 3.1 Layer contracts

- **T0 Virtual surface** answers only: what medium carried this?
  Output: bed profile, colouration tilt, padding estimate, noise
  profile, each with uncertainty. It never names content. A wrong
  surface estimate must degrade confidence, not silently bias naming —
  surface uncertainty propagates to T5.
- **T1 Displacement field** is the existing ministry layer, reframed:
  windows are frames, partials are displacement. Contract unchanged
  from stack L0: `(strength, support, uncertainty, provenance)`,
  missing = UNKNOWN.
- **T2 Transfer calibration** is new as a named stage. Today bed/quiet
  and duty-cycle measurements exist (stack P6) but are consumed as
  naming clues. Here they become a *correction*: subtract the desk
  before reading the writing on it. Every correction is bounded and
  logged; a band the surface cannot carry (above polling ceiling,
  below quantization floor) is marked unrecoverable, not guessed.
- **T3 Denoising/inversion** has two tiers with different risk:
  (a) classical Wiener-style filtering against the T0 profile —
  deterministic, auditable, parity-friendly; (b) learned inversion —
  powerful, hallucination-prone, admitted only behind §7 guards and
  its own ablation. Tier (a) ships first; tier (b) is a candidate.
- **T4 Reconstruction** promotes NPC from proof to pipeline stage.
  Reconstruction quality is measured per case; poor reconstruction
  caps naming confidence mechanically. This is the mouse lesson:
  recognition accuracy followed reconstruction SNR.
- **T5 Naming** runs existing specialists (weighted route competition,
  stack jurisdictions/vetoes) on the *reconstructed* sound, then a
  trace-consistency check: simulate/estimate the trace the winning
  name would leave on this surface; mismatch beyond bound demotes to
  tied/UNKNOWN. Naming never sees the original directly in this
  architecture — that is the discipline, and its cost (§8).
- **T6 Residue** is reported UNKNOWN mass: trace energy unexplained by
  reconstruction. Residue is a report, not a score (v1/v2 lesson:
  residue-as-evidence rewarded absorption).

### 3.2 What changes psychologically in the files

- Ministries stop being "features for a classifier" and become a
  camera: frames of a shaking surface. Their job is trace fidelity.
- Bed/quiet stops being a naming clue and becomes surface calibration.
- NPC stops being only a verifier and becomes the inversion stage
  whose quality gates naming.
- proof_state gains a surface term: claim = trace quality × surface
  calibration × reconstruction agreement, each named.
- UNKNOWN gains a physical meaning: trace mass the surface ate
  (quantization, polling ceiling, rough material) — bounded, located
  in time×frequency, not a shrug.

## 4. How it attacks the named failures (mechanism, INFERRED)

- **Bark → layered (0.93, three rounds).** One body shaking one desk
  leaves one coherent displacement family: partial tracks move
  together, onsets share one envelope. Layered requires two
  independent displacement families (independence sensor, stack P5:
  single bark 0.00 vs layered 1.00 on calibration). Trace-first makes
  this structural: reconstruction from one family cannot produce two
  independent sources; naming layered would fail trace consistency.
  Weighted patches failed because a cap condition missed the shape;
  coherence is a property of the trace, not a threshold on clues.
- **True mixed extrapolation (failed both FIX3 slots).** Two sources =
  two displacement families at different rates/registers. T1 field
  separates families before naming; T4 reconstructs both; T5 names
  mixed only if both families survive reconstruction. Pad energy
  leaving the bass band stops mattering because family separation is
  by coherence, not band energy.
- **Voice vs machine (washing machine → voice).** Machine = perfectly
  periodic displacement, cycle-stable, formant-static. Voice =
  quasi-periodic with breath/phrase/formant movement (P4: 0.64 vs
  0.00 calibration). On a desk, the machine's trace repeats exactly;
  the voice's never does. T2 calibration removes bed hum colouration
  first, so stability is measured on the source, not the surface.
- **Padded silence → sparse.** Padding is a surface property (T0):
  digital silence bed vs room-tone bed vs event bed are different
  desks. Calibrating the surface first means sparse is judged on
  events above the desk, not on padding fraction. (v1 forbade corpus
  padding; fresh padded failed 7/8 because the atom never fired —
  here bed taxonomy is a stage with its own measurement, not an atom.)
- **Core-band chirp → percussive.** A sweep is continuous displacement
  trajectory across frames; a strike is impulsive displacement with
  decay. Trajectory-vs-strike (stack C2) becomes visible in the T1
  field as path vs point. Reconstruction of a chirp cannot be
  percussive; trace consistency demotes the percussive name.

Each is INFERRED until fresh forbidden/legal pairs measure it. The
architecture's claim is narrower than "it will work": these failures
are trace-shape failures, and this is the first design that reads
trace shape before naming.

## 5. Relation to the stack — sensor layer or whole architecture?

Two placements, **not decided here** (owner decision, §9):

- **Placement A — inside the stack.** Trace-first becomes stack L0/L1:
  T0–T4 feed calibrated trace + reconstruction to existing
  specialists/vetoes/arbiter. Stack manifest stage 0 already exists
  (`stack/MANIFEST.json` sha `dae8dde7…`, comparator amendment owed
  after FIX3). Cost: manifest amendment naming trace parts, ablation
  per part. Benefit: stack bars/ablation discipline already designed;
  weighted comparator A/B stays clean.
- **Placement B — whole architecture.** Trace-first replaces the
  naming order entirely; stack specialists survive only inside T5.
  Cost: new manifest, new bars, stack stage-0 work partially
  superseded. Benefit: no double architecture; naming-from-original
  path retired, which is the psychological change the owner named.

Comparator A/B naming is pending either way: weighted-alone (current
uncommitted FIX3-failed code, diff to be frozen/named) vs stack vs
trace-first must be named in the test manifest before any seed. This
design does not choose; it requires the choice be explicit and hashed.

Recommendation (INFERRED, owner's call): Placement A first — trace
parts enter as probationary stack members with ablation; if T4/T5
consistency earns its keep on fresh material, Placement B becomes a
replacement-candidate card with evidence, not a leap.

## 6. Fresh test protocol

Discipline carried from FIX2/FIX3/stack: owner-visible ranges/labels,
manifest hashed, owner seed after hash, disjoint sweep/holdout,
denominators fixed, holdout scored once, no tuning after, zero
identity claims, synthetic and real arms judged separately, never
averaged.

### 6.1 Material

- Synthetic arm: scene families covering the five named failures with
  forbidden/legal pairs (bark-like single body vs true layered;
  machine cycle vs voice-like; padded vs true sparse; chirp vs
  strike; mixed two-family vs single-family), plus regression
  families (clap, drum, tonal, noise bed). Ranges disjoint from
  symbolic v2 and stack synthetic ranges.
- Real arm: remaining ESC-50 classes as in stack stage 0 (17 classes,
  zero owner burden, not corpus-blind, bass exhausted) or a new
  corpus under new rubric — owner decision. Real arm is mandatory:
  85/96 synthetic vs 5/24 real is the standing warning, and
  Mic-e-Mouse itself is a real-surface result.
- Surface variation is a test dimension, not a nuisance: same source
  scenes rendered through ≥3 surfaces (clean, room-coloured,
  padded/codec-degraded) — calibration must hold naming across
  surfaces or bound where it cannot.

### 6.2 Bars (pre-stated, holdout)

- Naming: trace-first ≥ weighted-alone + named margin on identical
  material (margin fixed in manifest; stack used +4 synthetic /
  +3 real — reuse or re-justify), and ≥ absolute floor per arm.
- Forbidden/legal pairs: forbidden refused with legal kept ≥ stated
  fraction per pair family; forbidding everything cannot pass.
- Reconstruction: SNR/band/picture agreement bars per arm; naming
  confidence mechanically capped when reconstruction misses its bar —
  cap behaviour itself tested.
- Trace consistency: winning-name trace mismatch demotes correctly on
  planted mismatch cases (name forced wrong → consistency must catch
  ≥ stated fraction).
- Confidence: gap ≥0.10, high-confidence misses ≤ stated count, zero
  ≥0.90 misses, calibration error ≤0.15, or confidence withdrawn as
  failed bar.
- Residue honesty: residue correlates with error on holdout
  (pre-stated correlation/sign test) or residue reported as
  uninformative — either outcome named, neither waived.
- Zero identity claims; words UNKNOWN unless a separate words bar is
  designed and passed (not in this test).

### 6.3 Ablation (every part on probation)

Remove one part at a time on sweep, confirm on holdout reporting:
no T2 calibration; no T3 denoise; naming from original instead of
reconstruction (the order itself is ablated); no trace-consistency
check; learned inversion tier off/on if present. A part whose removal
worsens nothing leaves the architecture. Complexity budget carried
from stack: ≤6 specialists, ≤4 vetoes, plus ≤3 trace stages beyond
existing ministries/NPC.

### 6.4 Falsification

Trace-first as written is bounded/killed if any of: naming does not
beat weighted-alone by the named margin on either arm; reconstruction
bars pass while naming fails (trace carried sound but naming order
added nothing); naming-from-original ablation matches naming-from-
reconstruction (the reversal is overhead); surface variation collapses
naming and calibration cannot bound it; learned inversion improves
scores while trace consistency worsens (hallucination signature, §7).
Passing earns only a replacement-candidate card. No naming claim, no
blind-tested label, no CORA start.

## 7. Risks

- **ML filter hallucination (highest).** Mic-e-Mouse's neural filter
  was trained on clean speech; it can invent plausible words the trace
  never carried. In TinyTunes that is corruption in SOUL terms:
  full-sounding answer on surface reading. Guards: learned tier off
  by default; when on, trace-consistency check is mandatory and its
  mismatch rate is a bar; reconstruction from learned tier is labelled
  proof_state `learned-inversion`, never merged with classical trace;
  ablation must show learned tier improves naming *and* consistency.
- **Words bound.** Source result is 42–61% recognition under
  controlled conditions. TinyTunes words/identity remain UNKNOWN;
  this architecture does not earn words by analogy.
- **Reconstruction ceiling.** Polling/DPI analogue: 16 kHz core,
  −50 dBFS floor, picture phase bound 85.18% vs 99% bar. Trace-first
  cannot recover what the camera never saw; T2 must name
  unrecoverable bands instead of letting T5 guess into them.
- **Surface mis-estimation.** Wrong desk profile biases every later
  stage. Mitigation: surface uncertainty propagates; planted wrong-
  surface cases in test; calibration ablation.
- **Cost/latency.** Reconstruction in the naming path adds compute;
  runtime bar vs current baseline in manifest.
- **Purpose drift.** The source is an eavesdropping attack. TinyTunes
  use is owner-supplied audio analysis only; no covert capture
  feature is designed or authorised here.

## 8. Effort and sequencing (estimate, not promise)

- Stage 0: manifest (families, surfaces, ranges, bars, comparator
  naming, ablation list) hashed → owner approve + seed. 1 session.
- Stage 1: T0/T2 calibration + T3 classical denoise prototype on
  sweep; reconstruction-gated naming probe. 2–3 sessions.
- Stage 2: T5 consistency check + specialists on reconstruction;
  sweep bars + ablations. 2 sessions.
- Stage 3: holdout once, real arm, report. 1–2 sessions.
- Learned inversion tier: separate card, only if classical trace
  earns it. Not estimated here.
Total ≈6–8 sessions to verdict, comparable to stack. Placement A
reuses stack stage-0 material and may shorten stage 0.

## 9. Owner decisions

1. Placement A (trace parts inside stack) or B (trace-first whole
   architecture)? Recommendation: A first, B by evidence.
2. Comparator naming: weighted-alone frozen code vs stack vs
   trace-first — which A/B arms in the first test?
3. Real arm source: remaining 17 ESC-50 classes (bounded, zero
   burden) or new corpus/rubric now?
4. Learned inversion tier: excluded from first test (recommended) or
   included behind §7 guards?
5. Surface set: which ≥3 surfaces (clean / room / padded-codec
   proposed) — amend or confirm?

No seed is asked for in this design. Seed comes after manifest hash,
as always: your number, given after lock-in, is what stops the exam
being chosen by the examined.
