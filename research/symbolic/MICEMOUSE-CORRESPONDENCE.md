# Mic-e-Mouse ↔ TinyTunes — correspondence audit

**Status:** ANALYSIS ONLY. No seed, draw, download, code, or manifest change.
**Date:** 2026-12-16. **Owner order:** before the seed, compare the real
Mic-e-Mouse story with TinyTunes split into general-knowledge parts;
TinyTunes resembles a virtual simulation of the normal mouse story, the AI
filter is the AI-inspired architecture, the ~1% FFmpeg, NPC, etc.; create a
temporary self-changeable skill to find each single cooperation, then run it.
**Skill used:** `~/workspace/custom-skills/micemouse-correspondence/SKILL.md`
v0.1-temporary. **Inputs:** `MICEMOUSE-DESIGN.md` (sha256 `ac878972…`),
stack `MANIFEST.json` v2 (sha256 `109a68b8…`), repo ministries/docs as read
2026-12-16. Labels: OBSERVED / SOURCE FACT / INFERRED / UNKNOWN (EBI).

**One-line verdict:** the correspondence is real at chain-shape level —
source shakes a surface, a camera-like sensor logs displacement, defects
dominate the raw trace, filters invert, reconstruction precedes recognition,
a human judges — and TinyTunes already contains most parts. It is **not**
identity: three links are BROKEN or INVERTED today (naming order, learned
filter absence, surface calibration absence), and several TinyTunes parts
have no mouse counterpart. Manifest v2 already contains the repairs for the
broken links as probationary trace parts TR1–TR3, so the audit result is
**CONFIRM manifest v2 as written; no amendment forced by this audit** —
with two named cautions for the owner before approving (§7). Correspondence
proves nothing about performance; the fresh test still decides.

---

## 1. Atomic split — real story (normal mouse, general knowledge)

| # | Part | One job | Hands to next | Fails as |
|---|---|---|---|---|
| D1 | Voice / speaker | Make air pressure waves | Vibration in air | Too quiet, too far |
| D2 | Air | Carry pressure to surfaces | Shaking desk top | Distance loss, room noise added |
| D3 | Desk / surface | Be shaken; material sets how faithfully | Surface displacement | Rough/cardboard eats signal; mat absorbs |
| D4 | Mouse body | Sit on desk, be shaken with it | Relative motion vs desk texture | Hand movement swamps voice shake |
| D5 | Optical camera (16×16/32×32 px) | Photograph desk texture thousands of times/sec | Tiny frames | Too slow/low-res = blind |
| D6 | DPI (sensitivity) | Smallest movement it can notice (≥10,000 needed) | Displacement resolution | Hair-thin shake below threshold = lost |
| D7 | Polling rate | How often frames/reports leave (≥4,000 Hz needed) | Time resolution; Nyquist ceiling ~2,000 Hz at 4,000 Hz | Above ~1,700 Hz largely lost |
| D8 | Frame comparison | Compare frame-to-frame, estimate movement | Displacement (dx, dy) per report | Quantization, non-uniform sampling |
| D9 | Cursor log / displacement stream | The recorded trace (mostly noise) | Raw trace to software | Noise dominates; nonlinear response |
| D10 | Wiener filter | Denoise with known noise profile | Cleaner trace | Wrong profile = signal eaten |
| D11 | Resampling correction | Fix irregular timing of reports | Regular-time signal | Timing error smears pitch |
| D12 | Neural spectrogram filter (AI) | Learned inversion trace→speech-like spectrogram | Reconstructed speech | Hallucinates plausible words not in trace |
| D13 | Reconstructed voice | Sound a human/recogniser can attempt | Audio | Partial: SNR +19 dB best case, still degraded |
| D14 | Words / recognition | Recogniser + human listeners | Text / understood words | 42–61% recognition; words sometimes |
| D15 | Limits & disclosure | Bound the claim; warn manufacturers | Honest bound | Overclaim = false security |

SOURCE FACT for D5–D15 numbers: UC Irvine Mic-E-Mouse paper/press as
recorded in MICEMOUSE-DESIGN.md §1. D1–D4 general knowledge + owner story.

## 2. Atomic split — TinyTunes (virtual mouse simulation)

| # | Part | One job | Hands to next | Fails as |
|---|---|---|---|---|
| T1 | Source sound (voice/music/noise) | Be the event that shook something | Recorded waveform | Identity/words not in waveform alone |
| T2 | Recording chain + room ("air+desk" already happened) | Carry/colour the sound before file exists | Coloured, bedded audio | Room/codec colouration baked in, unknown |
| T3 | Audio file + codec (WAV/FLAC/MP3/MP4-AAC…) | Store waveform, lossy or not | Bytes | Codec discards; padding added |
| T4 | Own decoders (WAV/FLAC/MP3/AAC ministries) | Bytes→waveform, TinyTunes' own hands | Samples | HE-AAC/unowned profiles bounded |
| T5 | FFmpeg fallback (~1%) | Decode what own decoders don't own; listening render | Samples, honestly labelled `decoder: ffmpeg` | Claim "fully own" false while present; discards UNKNOWN |
| T6 | Ministries (bands, picture, rhythm, texture, melody, structure, stereo, peakiness, fingerprint, evidence…) | Each measures one aspect per window | Measurement field | Shape measured, content not |
| T7 | Windows / hop (16 kHz core) | Frame the sound in time | Frame rate of the virtual camera | Above 8 kHz not in core; transient smear |
| T8 | Partials (peak tracks) + residual bands | Store displacement-like peaks + leftover energy | `.ttp` trace | Phase/identity loss; residual regenerated as shaped noise |
| T9 | Bed / quiet measurement (quiet_fraction, bed_level_db) | Measure the desk the sound sits on | Surface clue | Absolute −50 dBFS floor; padded reads sparse |
| T10 | Naming weights / route competition | Score texture labels from measurements | Label + margin confidence | Boundary patches fail at edge (bark 0.93) |
| T11 | Stack (specialists S1–S4, vetoes V1–V3, arbiter) | Jurisdictions, strike impossible, no averaging | Governed label / tied / UNKNOWN | Untested on fresh material yet |
| T12 | AI filter (learned inversion) | — not built; excluded from first test by owner ruling | — | Absent: no learned trace→sound stage today |
| T13 | NPC reconstruction | Rebuild audio from TinyTunes information only, refuse original | Reconstructed audio + proof | Lossy; transient/noise/speech bounds named |
| T14 | Proof (proof_state, discards, unknowns) | State how much trace survived, what was thrown | Honest bound per claim | tuned-on-known until blind test earned |
| T15 | `.ttml` ML export | Tensors for ML consumers, provenance-labelled | Machine-readable trace | Strict consumers must refuse/downweight non-blind labels |
| T16 | App (TypeScript/Rust, Android code) | Human runs tool, chooses full/constructed/ML | Usable surface | Visibility lag historically |
| T17 | Owner ear | Final judge of reconstruction/naming | Verdict | One ear, bounded per test, not universal |

OBSERVED: T3–T11, T13–T16 exist in repo (ministries listing, README/STATUS,
manifest parts). T12 absent by design (manifest I5). T17 owner rulings.

## 3. One-to-one correspondence (device → TinyTunes)

| Device | Cooperation (hands what to whom) | TinyTunes | Labels | Type | Loss at hand-off |
|---|---|---|---|---|---|
| D1 Voice | Shakes air; everything downstream is its trace | T1 Source sound | SOURCE/OBSERVED | SHAPE-ONLY | TinyTunes source is wider than voice (music/noise); words not guaranteed present |
| D2 Air | Carries, adds room noise, loses with distance | T2 Recording chain + room | INFERRED | SHAPE-ONLY | Already happened before file; TinyTunes cannot re-measure distance/volume |
| D3 Desk/surface + material | Material = transfer function; plastic ≈2× cardboard | T2/T9 bed, room/codec colouration, padding (TR1 virtual surface) | INFERRED | SHAPE-ONLY | Surface not yet calibrated as a stage; bed used as clue, not correction (repair = TR1) |
| D4 Mouse body | Passive body shaken by desk; hand = interference | T3 File as passive carrier; **no body** | INFERRED | MISSING-IN-SOFTWARE (body) | No physical coupling; file doesn't shake, it *records* shaking. Core simulation difference |
| D5 Camera frames | Thousands of tiny photos/sec of texture | T6+T7 Ministries per window | OBSERVED parts, INFERRED map | SHAPE-ONLY | Windows measure summaries, not raw texture; frame content already abstracted |
| D6 DPI | Smallest noticeable movement | Quiet floor −50 dBFS, peakiness, stored-trace quantization | OBSERVED bound | SCALE-MISMATCH | Absolute floor: quiet real events under floor = invisible, like sub-DPI shake |
| D7 Polling rate | Report rate caps recoverable frequency (Nyquist) | T7 16 kHz core, window hop | OBSERVED bound | EXACT (bound shape) | >8 kHz outside core; transient timing smeared — same law, different numbers |
| D8 Frame comparison | Frame-to-frame → displacement | T8 Partials: peak movement frame-to-frame | OBSERVED parts, INFERRED map | SHAPE-ONLY | Partials track spectral peaks, not spatial displacement; phase largely discarded |
| D9 Cursor log (mostly noise) | Raw trace handed to filters | T8 `.ttp` partials+residual; analysis JSON | OBSERVED | SHAPE-ONLY | Residual stored as band levels, regenerated as shaped noise — trace is summarised, not raw |
| D10 Wiener filter | Denoise vs known noise profile | TR2 classical Wiener-style denoise (candidate, in manifest) | INFERRED | MISSING-IN-SOFTWARE today | Not built yet; manifest tests it probationary |
| D11 Resampling correction | Fix non-uniform report timing | TR2 hop/sampling correction; tempo/onset de-jitter | INFERRED | MISSING-IN-SOFTWARE today | Window timing is uniform by construction — defect differs (see §6) |
| D12 Neural AI filter | Learned inversion, Whisper-inspired | T12 **absent, excluded first test** | OBSERVED absence | MISSING-IN-SOFTWARE (deliberate) | The device's strongest stage is the one TinyTunes refuses first — hallucination guard |
| D13 Reconstructed voice | Proof trace carried voice; input to recognition | T13 NPC reconstruction | OBSERVED | EXACT (role) | NPC currently proof-stage; TR3 promotes it into naming path |
| D14 Words/recognition 42–61% | Partial words, honest bound | T10/T11 texture naming; words UNKNOWN | OBSERVED bound | CLAIM-RISK | Naming texture ≠ recognising words; quoting 42–61% for TinyTunes would be corruption |
| D15 Limits/disclosure | Bound claim, warn makers | T14 proof_state/discards/unknowns | OBSERVED | EXACT (role) | Proof_state tuned-on-known; bound honest but not yet blind-earned |

## 4. Reverse: TinyTunes parts with NO COUNTERPART (extras)

| TinyTunes part | Device counterpart | Meaning |
|---|---|---|
| T4 Own decoders | NO COUNTERPART | Mouse has no codec; desk vibration needs no decoding. Extra = TinyTunes must first *un-store* sound before its virtual camera sees it. Strength (own hands) and burden. |
| T5 FFmpeg ~1% fallback | NO COUNTERPART | The 1% outside helper. Mouse pipeline is fully the researchers'; TinyTunes claim must always carry "except FFmpeg-labelled cases". Small part, big claim consequence — correctly labelled in output (`decoder: ffmpeg`, discards UNKNOWN). |
| T11 Stack government (jurisdictions/vetoes/arbiter) | NO COUNTERPART | Mic-e-Mouse has one pipeline, no parliament. Extra = TinyTunes' own invention (owner stacked-methods order). Analogy neither supports nor refutes it; ablation decides. |
| T15 `.ttml` ML export | NO COUNTERPART | Mouse trace is consumed by its own filter only. Extra = TinyTunes hands trace to *other* AIs; provenance labelling is the honesty mechanism. |
| T16 App | NO COUNTERPART (weak echo: attacker's software) | Purpose inverted: mouse software is covert eavesdropping; app is owner-consented analysis. CLAIM-RISK if purpose analogy ever quoted. |
| T14 proof_state per-field | Partial: D15 | Finer-grained than device disclosure; extra discipline, keep. |
| Naming weights tuned on fixtures (T10 history) | NO COUNTERPART | Device filter trained on clean speech (D12) is the nearest echo, but weights ≠ learned inversion. Do not merge rows. |

## 5. Device parts with NO COUNTERPART (missing in TinyTunes)

| Device part | TinyTunes status | Meaning |
|---|---|---|
| D4 Physical body coupling | Absent by nature (virtual simulation) | TinyTunes simulates the mouse; it is not shaken. Every "surface" is inferred from the recording, never touched. TR1 uncertainty must carry this. |
| D12 Learned neural filter | Excluded first test (I5) | If classical TR2+TR3 fail, the device story suggests the learned tier is where recovery jumps — and where hallucination enters. Separate card, as designed. |
| Hand-movement interference (D4 failure) | Partial echo: loud foreground swamping bed | No explicit "hand" model; mixed/layered failures may be this shape. INFERRED, untested. |
| Speaker distance/volume as variables | UNKNOWN in file | Device bounds recovery by distance; TinyTunes cannot know original distance. Surface profile must not pretend to. |

## 6. Cooperation chains and broken links

**Chain A — capture:** D1→D2→D3→D4→D5→D8→D9 maps to
T1→T2→T3→T4/T5→T6/T7→T8. Links STRONG at ends (source, trace),
WEAK in middle: TinyTunes capture already happened (recording), so its
"camera" photographs a *recording of shaking*, one generation removed.
**Broken link A1:** no body (D4) — simulation, not coupling. Bound, not
repairable; TR1 surface uncertainty is the honest carrier.

**Chain B — defects:** quantization + non-uniform + nonlinear (D8/D9) maps
to residual/discards/UNKNOWN + floor/ceiling bounds (T8/T9/T14). STRONG
shape match: raw trace mostly not-signal in both. **Weak link B1:**
non-uniform timing defect barely exists in TinyTunes (uniform windows);
its timing defect is transient smear instead. TR2's resampling half may
therefore earn little — ablation will say; do not pre-claim it.

**Chain C — inversion:** D10→D11→D12→D13 maps to TR2→(absent)→T13.
**Broken link C1:** learned tier absent by ruling — deliberate, named.
**Broken link C2 (today):** naming order inverted vs device. Device:
reconstruct → recognise. TinyTunes today: name from trace features,
reconstruct only as proof. TR3 is exactly the repair; manifest ablates
the order itself (name-from-original arm). This is the audit's most
important row: the analogy's centre is currently backwards in the code,
and manifest v2 tests flipping it.

**Chain D — judgement:** D13→D14→D15 maps to T13→T10/T11→T14→T17.
STRONG role match, with owner ear (T17) an extra final judge the device
story has only as listener study. **Claim-risk link D1:** words (D14)
vs texture names (T10) — different finish lines. Zero-identity and
words-UNKNOWN bars in manifest v2 correctly refuse the upgrade.

**Chain E — surface:** D3 material→recovery rate maps to surfaces
clean/room-coloured/padded-codec (manifest I7) with per-surface bar.
STRONG as test design; WEAK as physics (rendered surfaces ≠ materials).
Per-surface collapse bound (25 points or named bound) is the right shape.

## 7. Implications for manifest v2 (`109a68b8…`)

**CONFIRM — no amendment forced by this audit.** Reasons, row by row:

1. Broken link C2 (naming order) → TR3 + order-ablation already in manifest.
2. Missing D10/D11 (Wiener/resampling) → TR2 classical-only, probationary.
3. Missing D3 calibration → TR1 virtual surface + uncertainty propagation.
4. Absent D12 learned tier → excluded by I5, hallucination falsification
   (score up + consistency down kills trace parts) already written.
5. Claim-risk D14 words → zero identity, words UNKNOWN, original bars
   unchanged (+4/44 synthetic, +3/9 real).
6. Surface chain E → I7 three surfaces, per-surface bar present.
7. Comparator B frozen snapshot → untouched by analogy; audit gives no
   reason to weaken the opponent.

**Two cautions to carry into approval (not amendments):**

- **Caution 1 (B1):** TR2's resampling-correction half maps to a defect
  TinyTunes mostly doesn't have. Expect TR2's value, if any, from Wiener
  denoise. Ablation wording already separates removal of TR2 whole;
  verdict should not credit "resampling" without evidence.
- **Caution 2 (A1/D4):** "virtual surface" is inferred, never touched.
  Real-arm surface is TR1-estimated and unlabelled (manifest already
  states this). Any future claim must say *estimated surface*, never
  *the surface*.

**What this audit does NOT prove:** that TR1–TR3 work, that naming beats
weighted-alone, that reconstruction-gated naming helps, or that words/
identity are nearer. It proves only that manifest v2 tests the parts the
real story says matter, in the order the real story uses, with the
device's strongest-but-dangerous part (learned filter) honestly excluded
and its absence named. Seed decision remains owner's, after hash approval
with I1–I8.

## 8. Skill self-review (per skill §7–§8)

First run exposed no rule flaw requiring change; Caution 1 came from the
mismatch taxonomy (SCALE/defect-shape) working as intended. Skill stays
v0.1-temporary. Review trigger unchanged: after manifest v2 fresh-test
verdict or 2026-01-16, owner rules KEEP / AMEND / RETIRE.
