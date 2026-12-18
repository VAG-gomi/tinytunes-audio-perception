> **New here? Read [CURRENT.md](CURRENT.md) first** — live gate, proof labels ([PROOF.md](PROOF.md)), and what not to touch. This branch is a backup/working branch; published release is v0.28.2.0 on `main`.

# TinyTunes Audio Perception

![Python](https://img.shields.io/badge/python-3.10%2B-blue)
![Published version](https://img.shields.io/badge/published-0.28.2.0-green)
![Dependencies](https://img.shields.io/badge/python%20dependencies-none-brightgreen)
![External helper](https://img.shields.io/badge/external%20helper-FFmpeg-orange)
![License](https://img.shields.io/badge/license-MIT-blue)

**A measurement tool toward an ear — and an eye — for AI agents. Not yet ear software, not a universal or virtual ear: blind naming is unproven and identity/words remain UNKNOWN (see Verification status).**

Published release: v0.28.2.0 (zip + SHA, no APK asset). This local tree carries package version 0.29.0 in `pyproject.toml`; that version is unreleased and must not be read as the published version.

TinyTunes listens to an audio file the way a measuring instrument
does, and hands an AI agent structured information instead of raw
sound: loudness, band balance, a 64-bin spectral picture, beats,
tempo, sections and arc, melody pitch, holding/hitting separation,
timbre texture, peakiness, stereo space, harmonic fingerprint,
evidence-labelled naming with a timeline, per-field confidence,
honest unknowns, and a visual eye page for the human owner. It can
also rebuild audio from its own information (adaptive stereo
partials + residual) and save that information to a `.ttp` file
that rebuilds later without the original.

> TinyTunes works only as far as it can **show** that it works.
> Information it does not provide, an agent must not invent —
> so unknowns and confidence are first-class output, not errors.

This is deterministic DSP, not a transformer and not a
human-equivalent listener. It does not identify lyrics, people,
genre, emotion, or meaning. It never uploads audio.

## What it provides

| Information | Where | What it tells the agent |
|---|---|---|
| Summary + timeline | always | duration, loudness, dynamic range, tempo (or honest null), onsets |
| Picture | always | 64 log-spaced frequency bins (50–8000 Hz) per 0.25 s window |
| Sections + arc | always | sustained loudness parts and how each changes from the last |
| Melody | always | one tracked pitch per 50 ms, with per-frame source (yin/ac/interp) |
| Separation + timbre + peakiness | always | holding vs hitting balance, brightness/flatness/rolloff, energy concentration |
| Confidence | always | per-field confidence value, level, and stated basis |
| Unknowns | always | what the tool could not determine, with measured evidence |
| Naming + timeline | `--naming` | what is sounding, per 5 s window and merged segments, evidence-labelled |
| Stereo + full band | `--stereo` | balance, correlation, width, treble above 8/12 kHz, full-band centroid |
| Harmonic fingerprint | `--fingerprint` | median pitch, harmonics H1–H10, odd/even ratio, formant peak |
| Eye page | `--eye-prefix` | self-contained HTML: picture, arc, naming segments, confidence bars |
| Partials rebuild | `--partials-prefix` | stereo 44.1 kHz reconstruction WAV (adaptive long/short frames) |
| Saved information | `--partials-data-prefix` | quantized `.ttp` file; `--decode-partials` rebuilds from it alone |
| Split layers | `--split-prefix` | holding/hitting WAV layers that sum to the mono 16 kHz analysis view, not the original stereo/full-band file |
| Lattice layers | `--lattice-prefix` | geometric partial groupings (lattice-1, lattice-2, residual) |
| Connections fields | `--connections[=all\|formant,independence,lattice,split,phase,stereo]` | opt-in `tinytunes.connections/v1`: formant/independence/lattice tracks, split spectra, picture phase, fine stereo; null = UNKNOWN (docs/connections-schema.md) |

Naming is texture-level (voice-like, percussive, dense bass-heavy
sound, tonal bed, noise-like, sparse events) with every name
labelled by its evidence; exact instruments and words stay
`UNKNOWN` until the evidence earns them.

## Quick start

```bash
git clone https://github.com/VAG-gomi/tinytunes-audio-perception.git
cd tinytunes-audio-perception
python3 -m pip install .
tinytunes-audio-perception your-song.mp3 --naming --eye-prefix out
```

Then open `out-eye.html` in a browser to see what TinyTunes
provided, and read the JSON for the full information.

No install needed for a quick run from the clone:

```bash
python3 audio_perception.py your-song.mp3 --max-seconds 30 --naming
```

## Architecture: ministries

Government-style: a small coordinator plus one-job modules.
Only schema data crosses ministry borders, so each measurement
can be tested, fixed, or extended without disturbing the others.

```
audio_perception.py        coordinator + CLI + JSON schema
api_server.py              localhost HTTP API
client.py                  Python client SDK
ministries/
  core.py                  contracts
  bands.py  picture.py  peakiness.py     measurement
  rhythm.py structure.py melody.py       time and pitch
  texture.py split.py                    holding vs hitting
  partials.py partials_data.py           rebuild + saved .ttp
  lattice.py listening.py                layers + clean render
  naming.py stereo.py fingerprint.py     naming evidence
  evidence.py proof_state.py             evidence channels + proof labels
  confidence.py eye.py discards.py       honesty + owner view
  connections.py ml_export.py            opt-in connections fields + .ttml
  decoder.py + flac.py + mp3.py          owned WAV/FLAC/MP3/MP4-AAC
  mp4.py + aac.py + aac_tables.py        decode/
                                         probe/resample/render/report
tests/                     unittest suite (full run ~4 min)
research/                  90 Python prototype/research scripts + 50 evidence reports
docs/                      reconstruction bound, shipping decisions
examples/                  agent integration example
```

Pure Python standard library — zero Python dependencies.
WAV, FLAC, MP3 and MP4/AAC-LC are decoded by TinyTunes itself
(decoder ministry, steps 1-4 of `docs/own-decoder-design.md`):
WAV/FLAC sample-identical to FFmpeg, CRC-verified for FLAC;
MP3 (MPEG Layer III, algorithm lineage minimp3 CC0, credited
in `ministries/mp3.py`) is lossy and labelled reconstructed,
measured SNR 116-123 dB vs FFmpeg on real and generated
files. Probe, resampling, clean render, and a discards
report are included: empty for lossless formats, real for
MP3 (bitrate mode/histogram, encoder bandwidth estimate,
joint/MS stereo shares, bit-reservoir usage, block types,
encoder delay trimmed via Xing/LAME tag or stated when
absent). MP3 bounds, never guessed: intensity-stereo
frames, free format, and Layer I/II fall back to FFmpeg
named in the JSON (`source.decoder`), with an explicit
error when FFmpeg is absent; CRC is counted, not verified.
Speed, honestly: owned MP3 decode is ~3.6x realtime for
stereo 44.1 kHz in pure Python, so end-to-end MP3 analysis
is ~2.1x realtime — slower than FFmpeg decode, in exchange
for the discards information FFmpeg does not report.
REPORT integration (design step 5): discards now bound the
honesty fields — unknowns name encoder bandwidth / joint-
stereo / low-bitrate bounds (lossless stated, FFmpeg-fallback
discards unknown), confidence in bands/picture/stereo_space
is reduced with the discard evidence in its basis (documented
weights, still uncalibrated evidence-strength), naming
evidence carries an encoder-shaped bound, and the eye page
shows a discards summary line.
MP4/AAC-LC (step 4, owner order 2026-12-13 to surpass the
FFmpeg dependence his phone exposed): owned ISO-BMFF demux
(`ministries/mp4.py`: mp4a track, sample tables, edit-list
priming) plus a pure-Python AAC-LC decoder
(`ministries/aac.py`: SCE/CPE/LFE, long/start/short/stop
windows, Huffman spectral data, pulse, TNS, PNS, M/S and
intensity stereo, FFT IMDCT). Measured SNR 137.5 dB vs
FFmpeg on the owner's 44.6 s camera video (AAC-LC stereo
44.1 kHz, 149 kbps, 1922 frames) and >130 dB on generated
mono/stereo/video files; analysis of that video is identical
with FFmpeg hidden from PATH. Bounds, never guessed:
HE-AAC (SBR/PS), Main/SSR/LTP/ER/LD/ELD, gain control,
coupling elements, PCE config, 960-sample frames, >2
channels, fragmented/encrypted MP4 fall back to FFmpeg named
in the JSON, explicit error when FFmpeg is absent. Speed,
honestly: ~1.7x realtime stereo decode in pure Python
(44.6 s in ~26 s), slower than FFmpeg, in exchange for
independence and discards (bitrate, encoder bandwidth,
window sequences, M/S/intensity/PNS/TNS/pulse counts).
FFmpeg/FFprobe remains the fallback helper for other
formats (Ogg-FLAC, HE-AAC, the bounds above) and MP3
encoding/render; without it, WAV/FLAC/owned-MP3/owned
MP4-AAC-LC still work and unowned formats refuse honestly.

## Verification status (honest)

- Owner ear passes recorded for the partials reconstruction on
  real songs and test kinds (voice, adhan, fast rhythm, white
  noise, pad, stereo); the owner's ear is the final bar.
- Naming matches defensible texture names on the tested kinds.
  Blind naming is NOT proven: the owner 6-clip pilot FAILED 2/6
  strict (zero identity claims, clips burned), corpus-blind seed 7
  FAILED 5/24 strict, and later fixes are tuned-on-known regression
  only. A fresh blind test is still owed; proof_state stays
  `tuned-on-known`, confidence `calibrated-on-fixtures`.
- Reconstruction is close, not identical: residual noise is
  regenerated from stored band levels.
- The D8 verification gate's picture bar is not passed whole;
  the gate, its bars, and every ruling are in `research/reports/`.
- MIT licensed (owner ruling 2026-12-13).

## Requirements

- Python 3.10 or newer
- FFmpeg and FFprobe on `PATH` (only for formats TinyTunes
  does not own: HE-AAC, Ogg-FLAC, MP3/AAC bounds above;
  MP4/AAC-LC video needs neither)

## Install

```bash
python3 -m pip install .
```

The install creates the `tinytunes-audio-perception` command.

## Use once

```bash
tinytunes-audio-perception /authorized/path/song.mp3
```

Limit analysis to a bounded duration when needed:

```bash
tinytunes-audio-perception /authorized/path/song.mp3 --max-seconds 120
```

## Use as an agent connector

Run the JSON-line interface:

```bash
tinytunes-audio-perception --stdio
```

Send one request per line:

```json
{"tool":"analyze_audio","audio_path":"/authorized/path/song.mp3","max_seconds":120}
```

Each response contains `ok: true` and `result`, or `ok: false` and `error`. The result uses schema `tinytunes.audio-perception/v2` (v1 files are historical; see below) and contains `source`, `summary`, `timeline`, `picture`, `beats_sec`, `sections`, `arc`, `melody`, `separation`, `timbre`, `peakiness`, `self_check`, and `split` when `--split-prefix` is used, `unknowns`, `unknowns_timeline`, and `limitations`.

Schema v2 consumer impact: per-field `confidence` may be
`null` with `level: "unknown"` and `proof_state: "unknown"`
when evidence is absent; null is distinct from a measured
`0.0` and must not be coerced to zero.  Results carry
`proof_state_schema: "tinytunes.proof-state/v2"`; proof states
gain `estimated`/`unknown`, so enum-validating consumers may
need updating.  ML export is `tinytunes-ml/v3`: fixed-8
`confidence` F32[8] plus `confidence_unknown_mask` F32[8]
(mask 1 = null/absent/not-run, value 0.0; NaN forbidden).
Old v1 JSON/.ttml stay readable as historical with
mask-unknown, never reinterpreted as v2 honest UNKNOWN.

Connector hosts can launch the command as a local stdio tool. The caller remains responsible for authorization to read and analyze the audio path.

## HTTP API

Start the localhost API:

```bash
tinytunes-audio-perception-api --host 127.0.0.1 --port 8787
```

Endpoints:

- `GET /health` checks that the service is alive.
- `GET /v1/capabilities` returns the schema and safety bounds.
- `POST /v1/analyze` accepts `{"audio_path":"/authorized/song.mp3","max_seconds":120}` and returns the same structured result as the CLI.
- `GET /v1/analyze?audio_path=/authorized/song.mp3&max_seconds=120` is available for simple local clients.

The API binds to `127.0.0.1` by default. Keep it localhost-only unless you add an authenticated reverse proxy and an explicit network policy. The API performs bounded synchronous analysis for each request; it does not expose a public upload endpoint or stream raw audio.

## Python client SDK

The package includes `AudioPerceptionClient`, typed `AudioAnalysis` results, structured HTTP and connection errors, exponential retry handling for temporary failures, an agent-context formatter, and an OpenAI-style `analyze_audio` tool schema.

```python
from client import AudioPerceptionClient

client = AudioPerceptionClient("http://127.0.0.1:8787", timeout=30, retries=2)
analysis = client.analyze_file("/authorized/path/song.mp3", max_seconds=120)

print(analysis.summary)
print(analysis.agent_context())
```

For a generic function-tool dispatcher:

```python
result = client.dispatch_tool_call(
    "analyze_audio",
    {"audio_path": "/authorized/path/song.mp3", "max_seconds": 120},
)
```

The complete runnable integration is in `examples/agent_integration.py`. It performs a health check, reads capabilities, queries an audio file, prints concise agent context, and shows tool dispatch.

## How the numbers are measured

- **Bands:** each 250 ms window is passed through continuous 4th-order Butterworth filters (stdlib only, no FFT): bass is the energy below 250 Hz, treble above 2000 Hz, mid is the energy left over. The filters run across windows, so there is no per-window edge transient after the first few milliseconds. A tone exactly on a crossover (250 Hz or 2000 Hz) splits about half and half; that is crossover behaviour, not a bug. Windows at or below −60 dB report 0/0/0 — the filters hold state from the previous window, and without this a near-silent window can report a share above 1.0 — and no share ever exceeds 1.0.
- **Picture:** each 250 ms window is also measured at 64 log-spaced frequencies (50–8000 Hz) by Goertzel power, reported in dB relative to full scale — one row per window in the `picture` field. This is the tool's picture of the situation, not an image file. 64 is the finest count whose lowest bins still add distinct information: a 1–199 sweep found the lowest bins' duplication peaks at 63 and the 0.25 s window's ~4 Hz resolution binds at 67.
- **Onsets:** detected as peaks in the 31.25 ms slice-energy stream, not per 250 ms window — a slice is an onset when it is a local peak and rises at least 2.5 dB above the previous second's mean slice level. The reported time is the first slice reaching half the peak (the attack), so tempo is not quantised to 250 ms. Onsets closer than 0.40 s are treated as one event, so beats faster than 150 BPM read at half rate. (Per-window detection dropped the quieter of two beats in adjacent windows — at 140 BPM it found only 15 of 24.) Each timeline window also stores `slice_rms_db` — the RMS of each of its eight 31.25 ms slices in dB (same −140 dB floor as `rms_db`) — so a decoder can shape attacks from the tool's own output instead of holding the loudness constant inside a window.
- **Sections:** a new section starts only when the smoothed level (1 s moving average) stays at least 3 dB away from the current section's mean for 2 s. Each section is labelled by its own mean against the file peak: 12 dB or more below peak is quiet, within 3 dB is peak, otherwise steady. Adjacent sections that land on the same label are merged into one, so one quiet stretch reads as one section. Sections mark sustained loudness changes, not musical structure.
- **Arc:** one part per section, each with its measured loudness (mean and peak), band balance, onset count and rate, and the change from the previous part in dB and in bass share. The arc is a post-processing of the timeline and sections, so it costs no extra time. It names no musical structure — the labels and numbers are the tool's own.
- **Melody:** one tracked pitch per 50 ms frame, from a Viterbi line-following tracker over top-2 harmonic-lattice candidates (centre-aligned 4096-sample frame, candidate fundamentals 50-880 Hz scored by harmonic-lattice fit, strong 2x/3x harmonics suppressed; YIN/autocorrelation fallback only where no candidate exists) — in the `melody` field, with `pitch_hz`, a per-frame `source` (`yin` = YIN anchored, `ac` = autocorrelation filled, `interp` = neither) and `contested` flags. Semantics changed honestly in v0.28.1.0 job 3: this follows one candidate line through dominance changes in polyphonic music rather than reporting the dominant pitch, so which line it follows is a continuity choice, not a claim that the line is the melody; a contested frame (rival candidate at least half the score, >200 cents away) marks polyphony as unknown-choice, not resolved. Pitch estimation is stdlib-only (decimated to 4 kHz for YIN/autocorrelation; lattice peaks from the lattice ministry's measurement). It is a line, not a transcription: it names no notes, instruments, or words.
- **Separation:** the harmonic-percussive balance, measured from the Picture — in the `separation` field, one `harmonic_fraction` per window plus the file's `overall_harmonic_fraction` (energy-weighted). "Harmonic" is the holding part (a sustained note, steady across windows); "percussive" is the hitting part (a burst across frequencies); the percussive fraction is 1 minus the harmonic fraction. A median filter along time (5 windows) gives the holding part, a median filter along frequency (9 bins) gives the hitting part, and soft Wiener masks split each window's picture energy between them. The split is by behaviour, not by instrument — a harmonica holding a note and a voice holding a note are both harmonic — and it names no instruments. Because the Picture's windows are 0.25 s, transients repeating at the window rate read partly holding, and percussion under a loud sustained sound registers by its energy share. A held tone reads ~1.0 harmonic; irregular clicks read mostly percussive.
- **Timbre:** the spectral fingerprint of each window, measured from the Picture — in the `timbre` field, `centroid_hz`, `flatness` and `rolloff_hz` per window, plus the file's medians. The centroid is the frequency centre of mass (brightness); the flatness is the geometric over arithmetic mean power (near 0 tonal, near 1 noise-like); the rolloff is the frequency below which 85% of the picture energy sits. Silent windows are null. It is texture, not naming: it distinguishes holding from hitting (on a real song the holding part reads far more tonal than the hitting part) and its centroid is largely independent of the melody pitch, but it does not identify instruments — inside the holding part, voice, harmonium and strings are still blended.
- **Peakiness and peak position:** per window and picture bin, how concentrated the energy inside the bin is (peak power over median power across 5 sub-frequencies; near 1 flat noise, large harmonic peak) and where inside the bin the peak sits (-1..1). Added 2026-12-12 after paired Monte Carlo evidence that concentration structure carries reconstruction information the smoothed picture discards. It stores no phase and no fine magnitudes.
- **Self-check:** seven invariants the tool verifies over its own output every run — band shares in range, silent windows zero, timeline unbroken, onsets matching, sections covering, arc matching, picture shaped — each reported with pass or fail and the measured number behind it. A failure reports; it does not stop the run or change the numbers.
- **Unknowns (Stage 1):** seven kinds of unknown per file — tempo, content, fast beats, silent windows, picture range, sections, stereo space — each with the measured evidence from that file's own numbers; plus a per-window timeline listing only the windows that carry an unknown (silent, floor gap, picture edge). Naming the content of an unknown needs a hearer and is Stage 2, not this tool.
- **Tempo:** judged per 60-second window (10 s stride), not as one whole-file median. A window counts only when at least half its onset gaps fall within 10% of its median gap, and the tempo is reported only when the counting windows agree within 10 BPM. When they disagree — or none counts — `estimated_tempo_bpm` is null (unknown), never a blend of different feels. `tempo_window_sec` says which window the tempo came from.
- **Dynamic range:** peak loudness minus the 5th percentile of sounding windows (above −60 dB). Near-silence does not set the floor, so digital silence cannot inflate it.

## Quick check

```bash
tinytunes-audio-perception song.mp3 --split-prefix song | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['split'])"  # also writes song-holding.wav and song-hitting.wav (split ministry: HPSS holding/hitting layers, pure Python, layers sum to the mono 16 kHz analysis view (not the original stereo/full-band file); split by behaviour, not instrument)

tinytunes-audio-perception song.mp3 | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['summary']); print('peakiness median', d['peakiness']['median'])"
```

## Development

```bash
python3 -m unittest discover -s tests -v
```

There is no duration cap: by default the whole file is analysed in time order, in a single streaming decode, so a long file is never cut off. Pass `--max-seconds` (or `max_seconds`) only to limit an analysis to that many seconds from the start. The safety bound is 512 MB per file. The timeline uses 250 ms windows. Tempo is null when the file has no single steady beat; onset values are estimates and can be wrong for sparse or highly syncopated audio.

History: see `CHANGELOG.md` (chronological). Can another AI rebuild audio from only TinyTunes JSON? See `docs/reconstruction-from-tinytunes-info.md` — yes, an approximation; measured bound included.

Research prototypes (decoders, attempt engine, lattice, partials, gate): see `research/README.md`. Open shipping decisions: see `docs/shipping-decisions.md`.

## Full setup (all session features in the tool)

```bash
tinytunes-audio-perception song.mp3 \
  --split-prefix song --listen \
  --partials-prefix song --lattice-prefix song
```

Writes holding/hitting split layers, the holding layer as a
clean listening render (volume 101%, safety limiter, no EQ —
the default equalizer was removed 2026-12-12 by owner ear
verdict), adaptive stereo partials + residual reconstruction
(44.1 kHz, long frame top-128 peaks/channel, short frame top-64,
40–18000 Hz (not full band), residual stored as 48 log-band levels
and regenerated as shaped noise; long/short frame chosen per 1 s
block; owner ear pass on
Weight of Reason, Kun, adhan, fast rhythm, and white noise), and geometric lattice
layers (lattice-1, lattice-2, residual). All pure Python.
Research prototypes and chronological evidence reports are in
`research/`.


## Documentation

- `CHANGELOG.md` — chronological history, version by version
- `docs/reconstruction-from-tinytunes-info.md` — can another AI
  rebuild audio from only TinyTunes JSON? Measured bound included
- `docs/shipping-decisions.md` — MIT/public rulings
- `docs/ml-format.md` — .ttml v2 spec (independent-decoder complete)
- `docs/connections-schema.md` — opt-in connections/v1 output fields, frozen constants, UNKNOWN/coverage rules
- `docs/picture-phase-ruling.md` — picture phase sweep ruling (no channel, bar open)
- `docs/size-knee.md` — .ttml/.ttp size-knee sweep tables and rulings
- `docs/own-decoder-design.md` — design, steps 1–4 built
  (owned WAV/FLAC/MP3/MP4-AAC-LC above), later steps not built:
  owning the 1% of FFmpeg TinyTunes uses, QGRIM
  instruction-machine logic moved in, discards reported
- `docs/examination-2026-12-13.md` — eight-stage examination:
  architecture, FFmpeg boundary, mathematics, reconstruction,
  confidence/naming, tests vs evidence, API/security, limits
- `research/README.md` — prototypes and evidence reports index
- `CONTRIBUTING.md` — how changes earn their place here

## NPC verifier bot (proof without the builder)

```bash
tinytunes-npc song-partials.ttp --out-prefix proof
# or: tinytunes-npc analysis.json --out-prefix proof
```

A separate tool that exists only for TinyTunes: it refuses
original audio by design, receives only TinyTunes information,
itself creates the full rebuilt audio, and writes a proof
report naming what information was used and what was missing.
Owner ear remains the final bar.

## Rust+TypeScript hybrid (steps 1-6, complete)

Python remains the reference oracle. `rust/tinytunes-core`
(std-only Rust, no crates) ports core contracts, bands, and
picture ministries; `ts/` is a TypeScript CLI wrapper calling
the Rust binary, JSON contract unchanged, Node type stripping,
no build step. Behaviour recorded from Python
(`rust/record_cases.py`, `rust/cases/cases.jsonl`) and replayed
against Rust (`rust/gate.py`, tolerance bands 1e-4, picture
0.1 dB) following the rust-anything record/replay/gate method.
Measured step 1: 60 s bands+picture Python 12.6 s, Rust 1.0 s.
Later ministries port one unit at a time under the same gate.
Step 4 (v0.24.0): split (HPSS), stereo adaptive partials +
`.ttp` saved partials, and lattice ported to Rust
(`rust/gate_step4.py`): layer SNR >100 dB vs Python oracle on
synthetic + Kun segment, fractions/block choices exact, `.ttp`
cross-decoded both ways. Partials 44.6 s stereo: Rust 5.5 s
(Python 5 s alone 24.2 s, 34.9x on 5 s). Bound named: Rust
`.ttp` body uses stored-block zlib (valid, Python-loadable,
larger); reading implements full inflate.
Step 5 (v0.25.0): decoders WAV/FLAC/MP3/MP4-AAC + resample +
discards in Rust. Step 6 (v0.26.0, final pieces): NPC verifier
(refuses audio, .ttp/JSON rebuild, proof report), naming,
stereo, fingerprint, eye HTML, confidence, listening WAV
render ported to Rust (`rust/gate_step6.py` PASS: labels/
evidence exact, confidence exact, NPC/listening rebuild SNR
999 dB vs oracle on gate cases, naming+stereo+fingerprint
~40x). Bound named: listening MP3 render stays FFmpeg-named
(exit 3), WAV render owned. Full CLI parity list and what
remains Python-only: `rust/README.md`.

## Software app (one flow, no terminal one-by-one)

```bash
cargo build --release --manifest-path rust/tinytunes-core/Cargo.toml
node app/src/server.ts   # open http://127.0.0.1:8734
```

Drag-drop audio/video, one Run, ministries progress visible,
then choose: full file (analysis JSON + `.ttp` + eye page) or
constructed audio made by TinyTunes (NPC rebuilt WAV + proof).
Local only, zero dependencies. See `app/README.md`.

## Android APK

APK code exists in this tree (arm64 + armv7, minSdk 26), but by
owner ruling 2026-12-14 there is **no APK asset on GitHub**:
the published v0.28.2.0 release is full zip + SHA only. Do not
expect `tinytunes-v0.28.0.apk` (or any APK) in Releases.
Build instructions and honest bounds: `android/README.md`.

## ML export (toward a virtual ear — not earned yet)

```bash
tinytunes-audio-perception song.mp3 --naming --stereo --fingerprint --ml-export-prefix song
# Rust: tinytunes-core ml-export stereo44.f32 result.json song
```

Writes `song-ml.ttml` (format v2): safetensors-compatible
tensors (picture, melody, timeline, naming labels, confidence,
stereo, fingerprint) plus compact quantized construction
partials — top-16 peaks/frame/channel with neighbour-bin
ratios (`partial_neigh_q` I8) and 24 residual bands, the
size-knee point from `docs/size-knee.md` (same byte size as
v1 top-32 before the residual shrink, Kun SNR 5.85 -> 11.64 dB
in the sweep). Spec: `docs/ml-format.md`, complete enough for
an independent decoder with no TinyTunes code
(`research/tools/ml_spec_decoder.py`, reads v1 and v2).
Rebuild is construction/enhancement, not waveform identity.
Picture phase channel: ruled out by sweep, bar not lowered —
`docs/picture-phase-ruling.md`.
