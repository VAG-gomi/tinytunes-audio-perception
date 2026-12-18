# TinyTunes' own 1% — decoder design

Status: steps 1-3 BUILT (WAV v0.15.0, FLAC v0.16.0,
MP3 with bounds v0.17.0, 2026-12-13, owner-confirmed
task cards; MP3 judged by measured prototype first).
REPORT integration into unknowns/confidence (step 5)
remains unbuilt.
Produced by owner direction: think first, in podcast
two-voice form (builder + doubter), with the Modder v4
three-ways check (meta-cognition, paradoxical-cognitive,
asymmetry) running underneath. Original QGRIM repository
untouched; its logic is moved, not its code copied.

## 1. What the 1% is

TinyTunes asks FFmpeg for exactly four services:

1. **Decode** — any format to raw PCM samples.
2. **Resample** — to the rate each ministry needs
   (mono 16 kHz coordinator; stereo/mono 44.1 kHz ministries).
3. **Probe** — duration and stream facts.
4. **Render** — clean listening file (volume 101%, limiter).

Everything else in FFmpeg is never touched. "Our own
FFmpeg" therefore does not mean replacing FFmpeg. It means
owning these four services, format by format, behind one
contract — plus a fifth service FFmpeg never provides:

5. **Report discards** — what the format threw away
   (bandwidth cap, bitrate decisions, reconstructed vs
   exact samples), feeding the unknowns/confidence
   ministries. A listening decoder is silent about loss;
   a measuring decoder must not be.

## 2. Thinking record (three-ways)

### Meta-cognition — assumptions named
- "Replace FFmpeg" is the wrong goal; own four services.
- Decoding is not one problem: WAV is structure, FLAC is
  prediction, MP3 is psychoacoustic tables.
- MP3-first is unproven: real input-format distribution
  has never been measured. Measure before ordering formats.
- The dependency is not the format: a WAV file today still
  calls FFmpeg for all four services. Services first,
  formats second.
- Refutation condition: if owned services + WAV still leave
  typical inputs dependent on FFmpeg, the order was wrong.

### Paradoxical-cognitive — both truths kept
- FFmpeg is replaceable (narrow contract) AND irreplaceable
  (25 years of codec mathematics). Mechanism: replaceability
  is per-format; the boundary is replaceable today, each
  format is earned one at a time.
- Pure Python is too slow for MP3 AND TinyTunes already runs
  ~5x realtime by owner-accepted design. Mechanism: speed is
  a budget with a floor — decoding must not exceed analysis
  time; the floor is measured, not argued.

### Asymmetry — where information is uneven
- FFmpeg discards what it knew (frame boundaries, encoder
  decisions); report-discards harvests that asymmetry.
- FFmpeg decodes for listening (judged by ears); TinyTunes
  decodes for measuring (judged by numbers). A measuring
  decoder can report per-frame exactness/confidence — the
  confidence language moved inside the decoder.
- Stored vs discarded inside formats is the same asymmetry
  as magnitudes vs phase in the JSON picture. The decoder
  must never discard phase silently.

## 3. Hybrid logic

Three logics moved and combined; none copied as code:

- **From QGRIM:** instruction machine. Small named
  operations, exact state carried step to step, complex
  values with phase preserved, simulator must match the
  modelled thing exactly. Circuits change; the machine
  stays — here, formats change; the machine stays.
- **From TinyTunes:** ministries and honesty. The decoder
  is a ministry like any other: it provides information
  (samples + discards + confidence), labels what is exact
  vs reconstructed, and reports unknowns instead of hiding
  them.
- **From the format:** its own mathematics, earned per
  format (WAV structure, FLAC prediction/Rice coding,
  MP3 Huffman/IMDCT/filterbank if ever ordered).

The podcast two-voice logic is the thinking method that
produced this design and remains the review method for
each build step: builder proposes, doubter attacks,
evidence decides.

## 4. The instruction machine

One machine, five instructions, each with named inputs,
outputs, and a verification gate against FFmpeg:

| Instruction | Input | Output | Gate |
|---|---|---|---|
| OPEN | path | format, streams | matches ffprobe facts |
| PROBE | stream | duration, rate, channels | duration within 1 frame of ffprobe |
| DECODE | stream, frame range | PCM samples (float, phase-exact where format is exact), per-frame exactness label | sample-identical to FFmpeg for lossless formats; bounded error, measured, for lossy |
| RESAMPLE | samples, target rate/channels | resampled samples | aliasing measured; error vs FFmpeg bounded and reported |
| REPORT | decode record | discards: bandwidth cap, bitrate, exact/reconstructed spans | non-empty for lossy, honestly empty for lossless |

Rules:
- State is explicit and carried exactly (QGRIM discipline);
  no hidden global state between instructions.
- Phase is never discarded silently; any loss is labelled.
- A new format is a new DECODE program. If format two is
  not easier than format one, the language was decoration
  and the design has failed its own check.
- FFmpeg remains the fallback behind the same contract:
  owned decoder first, FFmpeg when present for unowned
  formats, honest refusal ("this format needs FFmpeg")
  when absent. No silent quality change between paths:
  the JSON records which decoder produced the samples.

## 5. Order of earning

1. **PROBE + RENDER (WAV out) + RESAMPLE** — services,
   format-independent. After this step a WAV input needs
   FFmpeg zero times once step 2 lands; resample quality
   is the main risk and is measured against FFmpeg.
2. **WAV DECODE** — proves the machine end to end;
   sample-identical gate.
3. **FLAC DECODE** — proves format two is easier;
   prediction + Rice coding; sample-identical gate
   (lossless), discards report honestly empty.
4. **Measure, then judge MP3** — prototype speed and
   error on real files before any commitment; Huffman
   tables and joint-stereo rules are the cost, transforms
   are not. AAC/Opus/video containers: not in scope
   unless separately ordered.
5. **REPORT integration** — discards and per-frame
   exactness flow into unknowns/confidence fields.

Each step: task card, owner confirmation, baseline tests,
smallest change, layered verification (unit, sample-identity
vs FFmpeg, owner ear where sound changes), reversible
handover. Modder v4 governs every build step.

## 6. Honest bounds

- This design removes the FFmpeg download only for owned
  formats; MP3/AAC/video users still need FFmpeg until
  (unless) those formats are earned.
- Pure-Python speed is a measured budget with a floor,
  not a philosophy.
- Sample-identity is achievable for lossless formats;
  lossy decoding can only be bounded-error, because
  decoders legitimately differ in rounding.
- Steps 1-2 are built and verified sample-identical;
  the rest remains thinking, preserved so building, when
  ordered, starts from it.
