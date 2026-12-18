# TinyTunes v0.28.0 / v0.29.0 Gap Audit — Answers Before CORA

**Date:** 2026-12-14 · **Auditor:** Muse (subagent) · **No code changed, no commit.**
**Sources read fully:** all seven podcast scripts
(`~/workspace/podcasts/tinytunes-episode-*/script.txt`, 166 lines / 40 KB),
repo `~/workspace/tinytunes-audio-perception` at `4901940` (v0.29.0):
`ministries/*.py` headers and key bodies, `docs/examination-2026-12-13.md`,
`docs/ml-format.md`, `CHANGELOG.md`, `rust/README.md`, research report index.

## Owner law governing this audit

> "If we still keep them at CORA path an AI will learn only questions not
> answers." — owner, 2026-12-14
>
> "Keeping and being honest isn't always engineering. It's resolving with
> evidences like how I when said at past test 1–299 to get 64." — owner

Honest UNKNOWN was the right discipline for a measuring tool. It is the
wrong training signal for a learning machine. Every gap below therefore
gets one of three rulings, and every ruling gets an **evidence experiment**
(sweep / blind test / calibration, in the style of the 1–299 bin sweep that
found 64) with a **measurable pass bar fixed before running**.

## Classification key

- **MUST CHANGE in v0.29.x** — wrong, misleading, or blocks ML/CORA
  learning (a learner would absorb a falsehood or a question as if it were
  an answer).
- **SHOULD ADD** — a new answer channel: measurement that does not exist
  yet and can be built/proven.
- **RULE PERMANENT BOUND** — cannot be answered by this architecture;
  state it as a ruled bound with reason, so CORA learns the boundary as a
  fact, not as an open question.

## Summary counts

| Class | Count |
|---|---|
| MUST CHANGE in v0.29.x | 8 |
| SHOULD ADD | 7 |
| RULE PERMANENT BOUND | 5 |
| **Total gaps audited** | **20** |

---

## MUST CHANGE in v0.29.x (8)

### M1. Naming rules tuned on the test set — blind proof owed
- **Evidence:** Ep.4: "The rules were tuned on known cases… A blind naming
  test, on audio the rules have never seen, is still owed. The code says
  so." `ministries/naming.py:10-12` same confession.
  `docs/examination-2026-12-13.md` Stage 5: "rules were tuned on the same
  10 kinds used to check them, a 10 s solo-voice clip was misnamed 'dense
  bass-heavy ensemble', and no blind test on unseen audio has been run."
- **Why it blocks CORA:** naming labels are the training targets. Tuned-on-
  test labels teach CORA the tuning, not the world.
- **Experiment (blind protocol, already drafted, awaiting owner ruling):**
  freeze rules; owner supplies ≥10 unseen clips across kinds (noise first
  per owner ruling); predictions committed before reveal; score per kind.
- **Pass bar:** ≥80% texture-label agreement on blind set, zero
  identity claims; failures recorded per kind, not averaged away.
- **Effort order:** 1 (protocol exists; needs owner clips + ruling).

### M2. Confidence values uncalibrated — and naming has none
- **Evidence:** Ep.4: "Confidence weights are documented constants, still
  uncalibrated." `ministries/confidence.py:16,23-29`: fixed constants
  (picture 0.6, separation/timbre/peakiness 0.65, stereo base 0.65,
  discard weights 0.55/0.85/0.92). Examination Stage 5: "Naming — the
  field most likely wrong — carries no confidence value."
- **Why it blocks CORA:** CORA reinforcement would weight lessons by
  invented numbers. A confidence of 0.65 that means nothing teaches
  miscalibration as habit.
- **Experiment (calibration sweep):** run exam fixtures + blind set (M1);
  for each field, bin predictions by stated confidence, measure actual
  correctness rate per bin; refit constants to measured rates (like the
  bin sweep: try values, keep the ones evidence supports). Add naming
  confidence from feature-margin distance to nearest rule boundary.
- **Pass bar:** stated confidence within ±0.15 of measured correctness in
  every populated bin; naming confidence present on every name.
- **Effort order:** 2 (depends on M1 ground truth).

### M3. `.ttml` labels inherit unproven naming — ML export must carry proof state
- **Evidence:** `docs/ml-format.md`: `naming_label_ids` exported as ML
  labels with vocab in metadata; no field states labels are
  texture-level, tuned-on-test, blind-unproven. Gemini failure was
  description-without-construction; the inverse failure now possible:
  construction with labels an ML consumer trusts as ground truth.
- **Why it blocks CORA/ML:** any model (ours or Gemini-class) training on
  `.ttml` absorbs unproven labels silently.
- **Experiment:** none needed to detect — inspect header. Fix: metadata
  gains `label_proof_state` (texture-only / blind score / date),
  `confidence_calibration` state, per-tensor provenance. Verify spec-only
  decoder still rebuilds; verify a strict consumer can refuse unproven
  labels.
- **Pass bar:** every `.ttml` self-describes proof state; spec updated;
  parity Rust/Python exact as in v0.29.0 gate.
- **Effort order:** 1 (small, immediate).

### M4. Picture bar open — phase missing from JSON picture
- **Evidence:** Ep.6: "The gate is not fully passed. The picture bar
  stands open against the JSON-only decoder." Ep.3: "The picture stores
  smoothed magnitudes, not phase, so reconstruction from the picture
  alone can never be the original waveform." CHANGELOG 2026-12-11:
  coherent phase 52.5%→76.4%, harmonic locking trades picture for
  tonality, "neither close by ear."
- **Why it blocks CORA:** picture tensor is the main ML feature; if
  reconstruction from it cannot return the same hearing, CORA learns a
  representation that cannot close the round trip — the owner's gate.
- **Experiment (channel sweep, bins-sweep style):** sweep added channels
  against picture-row correlation: peakiness (have), peak position
  (have), phase-quantized at 2/3/4/6/8 bits, coherent-phase variants;
  measure rows ≥0.9 fraction per channel-bit cost on Kun/Weight/noise.
- **Pass bar:** D8 bar as ruled — 99% rows ≥0.9 — or measured proof of
  which channel reaches it at what size; bar never lowered.
- **Effort order:** 3 (research prototypes exist: phase_oracle,
  picture_phase_opt, coherent_decoder).

### M5. Tempo reads half-rate above 150 BPM; thresholds heuristic
- **Evidence:** Examination Stage 3: "tempo/section/onset thresholds
  (honest null on disagreement; >150 BPM reads half rate)."
  Ep.3: tempo null when evidence disagrees.
- **Why it blocks CORA:** a systematic wrong answer (half tempo) is worse
  than UNKNOWN — CORA would condition on false rhythm.
- **Experiment (tempo sweep):** generated click/pattern fixtures 40–240
  BPM in 5 BPM steps, several timbres; measure reported vs true; find
  exact failure boundary; test octave-correction rule (onset-density
  evidence) against sweep.
- **Pass bar:** correct within ±2 BPM or honest null across sweep; zero
  silent half/double readings.
- **Effort order:** 2 (fixtures cheap, ground truth by construction).

### M6. Melody: boxcar decimation + dominant-source switching
- **Evidence:** `ministries/melody.py:20-31`: 4× boxcar decimation to
  4 kHz; examination: "melody decimation boxcar is a poor anti-alias
  filter." Ep.4: "The melody follows the dominant pitch and can switch
  sources in polyphonic music." Pure 55 Hz sine misread recorded earlier.
- **Why it blocks CORA:** melody tensor is a label channel; source
  switches teach CORA that voices teleport.
- **Experiment:** (a) filter sweep — boxcar vs windowed-sinc decimation
  on pitch fixtures 40–2000 Hz incl. 55 Hz sine; measure cents error.
  (b) two-voice fixtures with known lines; measure switch rate with and
  without lattice-tracked assignment (lattice.py exists; identity linking
  "halves pitch jumps", CHANGELOG 2026-12-12).
- **Pass bar:** median cents error <10 on fixtures; switch rate halved
  again or bounded with per-frame source label in output.
- **Effort order:** 3.

### M7. Sections are loudness-only but named like structure
- **Evidence:** Ep.1 limitations: "Sections mark loudness changes, not
  musical structure." Ep.3: sections from ≥3 dB sustained ≥2 s.
  `confidence.py` sections basis: "loudness-only labels."
- **Why it blocks CORA:** section boundaries are segmentation targets;
  loudness segments taught as musical structure is a category error
  learned as fact.
- **Experiment:** join naming-timeline segments (5 s windows, v0.8.0)
  with loudness sections; measure boundary agreement on Kun/Weight
  against owner-marked or naming-change boundaries; sweep join rule
  (loudness-only vs naming-change vs both).
- **Pass bar:** boundaries within ±2.5 s of naming-change boundaries on
  tested songs, or field renamed `loudness_sections` everywhere
  (JSON, eye, .ttml) so the name stops lying.
- **Effort order:** 2 (rename is immediate; join is the real answer).

### M8. API/app asymmetry — smaller ear for agents; ML not in app/APK
- **Evidence:** Examination Stage 7: "naming/stereo/fingerprint/
  partials/eye are CLI-only; connector agents get a smaller ear."
  v0.29.0 bound: ML export not wired into app/APK (grep: no `ttml` in
  `app/`, `android/`, `api_server.py`, `client.py`).
- **Why it blocks CORA/ML:** CORA section and external agents must consume
  the same ear the owner judges; two ears = two truths.
- **Experiment:** parity gate extension (app gate already forces naming
  equality, Ep.7): same file through CLI / API / app / APK paths,
  diff every field incl. `.ttml` bytes.
- **Pass bar:** field-for-field parity or documented bound per door;
  ML export reachable from app choice screen.
- **Effort order:** 2.

---

## SHOULD ADD (7) — new answer channels

### A1. Instrument-evidence channel beyond fingerprint blend
- **Evidence:** Ep.4 fingerprint: "Evidence for the namer, not instrument
  identification. On mixtures, the fingerprint is a blend."
- **Experiment:** solo-source fixture library (owner recordings / synth
  kinds); fingerprint distance matrix; sweep which harmonics/formant
  features separate kinds; only then mixture test.
- **Pass bar:** solo-kind separation ≥90% by nearest fingerprint;
  mixture output stays evidence-ranked list, never single identity.
- **Effort:** 4.

### A2. Voice-presence / voice-body channel (noises first, voices next)
- **Evidence:** owner ruling in naming.py: "noises first… voices can
  wait." Fingerprint formant 759 Hz on adhan + solo voice (Ep.4) is a
  measured seed.
- **Experiment:** formant/harmonic fixtures voice vs instrument vs pad;
  sweep formant-peak + odd/even thresholds; blind check on M1 set.
- **Pass bar:** voice-like presence ≥85% blind, identity still UNKNOWN.
- **Effort:** 4.

### A3. Compact construction: `.ttp`/`.ttml` size answer
- **Evidence:** Ep.5: `.ttp` 154 KB/s, "still larger than MP3… Proof of
  hearing first. Smallness second." Examination Stage 4: size is peak
  count not precision; ±0.25 s context duplication ~1.5× frames.
  `.ttml` full Kun 14.6 MB vs MP3 18.8 MB (v0.29.0) — progress, not
  codec-class.
- **Experiment (peak-count sweep, bins style):** top-K sweep
  K=8..128 × amp/phase bits 4..8 on Kun/Weight/noise; measure size vs
  SNR vs picture-row correlation; find knee like 64 bins.
- **Pass bar:** chosen operating point at measured knee; discards named;
  ear spot-check on rebuild at knee.
- **Effort:** 3.

### A4. Stereo/full-band core hearing (not by-request)
- **Evidence:** Ep.1: core mono 16 kHz, "nothing above eight thousand
  hertz in the core report"; Ep.3 stereo ministry by request, 5 s
  windows.
- **Experiment:** cost/benefit sweep — core at 16/22.05/32/44.1 kHz,
  mono vs stereo picture; measure naming/gate change vs runtime (Rust
  speed now affords it: partials 34.9×, decoders 24–46×).
- **Pass bar:** measured decision recorded; if widened, gates re-run,
  schema version bumped honestly.
- **Effort:** 3.

### A5. Shared decode contract + cache (8 decodes → 3)
- **Evidence:** Examination Stage 1–2: "each ministry privately owns its
  decode command… Proposed fix (not yet ordered): one shared decoding
  contract… 8 decodes become 3, identical views receive identical
  samples."
- **Why add:** identical samples per view is a correctness answer, not
  only speed — ministries currently could hear rounding-different audio.
- **Experiment:** implement cache keyed (rate, channels, limit); diff
  full JSON before/after on Kun/Weight; count decodes.
- **Pass bar:** byte-identical report, decode count ≤3.
- **Effort:** 2.

### A6. Wider NPC proof set (all-sound claim boundary)
- **Evidence:** Ep.6: "The NPC proof covers tested songs, not all
  sound." Ep.5: rebuild passes on two songs "is not a universal ear."
- **Experiment:** proof matrix across kinds: speech, noise, silence,
  transient, polyphonic, low-bitrate MP3, HE-AAC fallback file; NPC
  rebuild + gate numbers per kind; owner ear on subset.
- **Pass bar:** every kind either passes bars or carries named bound;
  no kind untested.
- **Effort:** 3.

### A7. CORA-ready answer dataset (the bridge itself)
- **Evidence:** owner law above; `.ttml` exists (v0.29.0) but carries
  unproven labels (M3) and no answer key.
- **Experiment:** build dataset from exam fixtures + blind set + proof
  matrix where ground truth is known by construction or owner verdict;
  each item: tensors + answer + proof state. This is what CORA
  conditions on — answers, with questions (UNKNOWN) labelled as boundary
  facts only.
- **Pass bar:** ≥100 items across kinds, 100% with known answer or ruled
  bound; zero unlabelled items.
- **Effort:** 5 (after M1/M2/A6 supply truth).

---

## RULE PERMANENT BOUND (5) — boundaries as facts

### B1. Words / lyrics / speaker identity / genre / emotion / meaning
- **Evidence:** Ep.1 limitations in every report; Ep.4: "Nothing here
  understands meaning."
- **Ruling:** permanent bound for the measurement architecture. These
  need language/world models TinyTunes deliberately is not. CORA learns:
  *this ear does not answer these* — a fact, not a question.
- **Revisit trigger:** only if owner orders a language-model chapter as
  separate ministry with own proof.

### B2. Residual waveform identity (regenerated shaped noise)
- **Evidence:** Ep.5: "The residual is regenerated noise, shaped
  correctly, but not the original noise. White noise rebuilds as
  different noise." Examination Stage 4: SNR punishes this, ear rewards
  texture.
- **Ruling:** permanent bound; enhancement/construction named, identity
  never claimed. Gate judges texture + hearing, not waveform SNR, for
  residual.
- **Revisit trigger:** none — information-theoretic: discarded fine
  spectrum cannot return.

### B3. Decoder ownership edges (HE-AAC SBR/PS, intensity MP3, Layer I/II,
free format, fragmented/encrypted MP4, Ogg-FLAC, >2ch AAC, gain
control, coupling, PCE, 960 frames)
- **Evidence:** Ep.2 bounds; `ministries/aac.py:13`, `decoder.py:11`,
  CHANGELOG v0.16–v0.20.
- **Ruling:** permanent bound unless a format becomes owner-needed
  (as MP4/AAC did when Termux broke). Fallback named in JSON is the
  answer; CORA learns the owned map as fact.
- **Revisit trigger:** owner file fails owned path in real use.

### B4. Split by behaviour, not instrument (HPSS leakage)
- **Evidence:** Ep.5: "A voice consonant leaks into hitting. A drum
  resonance leaks into holding… expected and honest."
- **Ruling:** permanent bound of median-mask method; layers sum to
  original exactly — that identity is the answer it gives.
- **Revisit trigger:** lattice/ML separation chapter (A1/A2 evidence
  first).

### B5. API loopback-only; APK showpiece; category = tool
- **Evidence:** Ep.7: server localhost by design and examination; APK
  showpiece, zips main; "A tool… Not ear software yet… Version numbers
  mark maturity, not size."
- **Ruling:** permanent until owner re-rules. Add startup warning for
  non-loopback bind (examination Stage 7 sharp edge) as small fix under
  M8, but the bound itself stands.

---

## Recommended sequence

Answers in dependency order — truth before calibration, calibration
before learning:

1. **M3** `.ttml` proof-state metadata (immediate, protects ML consumers)
2. **M1** blind naming test (owner clips + protocol ruling) — the truth source
3. **M5** tempo sweep + **M7** section rename/join (cheap wrong-answer fixes)
4. **M2** confidence calibration + naming confidence (uses M1 truth)
5. **A5** shared decode contract, **M8** API/app/APK parity + ML wiring
6. **M4** picture phase channel sweep (D8 bar), **A3** size knee sweep
7. **M6** melody filter/source answer, **A4** core hearing width decision
8. **A6** NPC proof matrix, **A1/A2** instrument/voice evidence channels
9. **A7** CORA-ready answer dataset → only then CORA section learns

## First job task card (ready)

**Job: M3 + M1 preparation — proof-state honesty in ML export, blind
protocol ready for owner ruling.**
- Target: `ministries/ml_export.py`, `docs/ml-format.md`, Rust ml-export
  parity; blind naming protocol document (draft exists) finalised for
  owner approve/amend/leave.
- Scope in: `label_proof_state`, `confidence_calibration`,
  per-tensor provenance in `.ttml` metadata; spec update; spec-only
  decoder re-proof; protocol card with clip count/kinds/scoring.
- Scope out: running blind test (needs owner clips), CORA code, naming
  rule changes.
- Gate: `.ttml` header self-describes proof state; Rust/Python tensor
  parity exact; spec-only rebuild SNR unchanged; CI green; deviations
  reported first.
- Owner decision needed: approve/amend/leave blind protocol; supply
  unseen clips when ready.

---

*Audit method note: every gap above traces to a podcast line, code
comment, or examination finding — quoted, not invented. Where the
podcasts and code disagree with later versions (e.g. `.ttml` size vs
`.ttp`), both numbers are stated with their version. Honest UNKNOWN
remains in the tool; this audit's job is to convert each UNKNOWN into
an answer, a channel, or a ruled bound before CORA learns from it.*
