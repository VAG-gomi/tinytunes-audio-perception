# TinyTunes Audio Perception

A small, local audio-perception tool for AI agents: an ear and eye built from measurement. Give it an authorized audio file and it returns structured signal observations: duration, loudness, bass/mid/treble balance, onset cues, estimated tempo, energy sections and arc, a 64-bin spectral picture, melody pitch, harmonic/percussive separation, timbre texture, peakiness and peak position, an optional holding/hitting split, a self-check, and honest unknowns.

Architecture (2026-12-12): government-style ministries. A small coordinator (`audio_perception.py`) plus one-job modules in `ministries/` (core contracts, bands, picture, peakiness, melody, rhythm, texture, structure, split, partials, lattice, listening, naming). Only schema data crosses ministry borders, so each measurement can be tested, fixed, or extended without disturbing the others.

This is deterministic DSP, not a transformer or a human-equivalent listener. It does not identify lyrics, people, genre, emotion, or meaning. It does not upload audio.

## Requirements

- Python 3.10 or newer
- FFmpeg and FFprobe on `PATH`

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

Each response contains `ok: true` and `result`, or `ok: false` and `error`. The result uses schema `tinytunes.audio-perception/v1` and contains `source`, `summary`, `timeline`, `picture`, `beats_sec`, `sections`, `arc`, `melody`, `separation`, `timbre`, `peakiness`, `self_check`, and `split` when `--split-prefix` is used, `unknowns`, `unknowns_timeline`, and `limitations`.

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
- **Melody:** one tracked pitch per 50 ms frame, from a Viterbi tracker over YIN anchors (weight 1.0) and autocorrelation coverage (weight 0.3), with a transition cost of 0.5 per semitone of jump — in the `melody` field, with `pitch_hz` and a per-frame `source` (`yin` = anchored, `ac` = filled from the autocorrelation, `interp` = interpolated by continuity alone). Pitch is estimated stdlib-only: the audio is decimated 4× to 4 kHz, Hann-windowed, and the autocorrelation and YIN's difference function are computed directly (YIN's difference from the autocorrelation by d(τ) = E(τ) + E′(τ) − 2R(τ)). The analysis frame is 0.1 s with a 0.05 s hop, the prototype's frame scheme. The melody follows the dominant pitch and can switch sources in polyphonic music; it names no notes, instruments, or words. It is a melody, not a transcription.
- **Separation:** the harmonic-percussive balance, measured from the Picture — in the `separation` field, one `harmonic_fraction` per window plus the file's `overall_harmonic_fraction` (energy-weighted). "Harmonic" is the holding part (a sustained note, steady across windows); "percussive" is the hitting part (a burst across frequencies); the percussive fraction is 1 minus the harmonic fraction. A median filter along time (5 windows) gives the holding part, a median filter along frequency (9 bins) gives the hitting part, and soft Wiener masks split each window's picture energy between them. The split is by behaviour, not by instrument — a harmonica holding a note and a voice holding a note are both harmonic — and it names no instruments. Because the Picture's windows are 0.25 s, transients repeating at the window rate read partly holding, and percussion under a loud sustained sound registers by its energy share. A held tone reads ~1.0 harmonic; irregular clicks read mostly percussive.
- **Timbre:** the spectral fingerprint of each window, measured from the Picture — in the `timbre` field, `centroid_hz`, `flatness` and `rolloff_hz` per window, plus the file's medians. The centroid is the frequency centre of mass (brightness); the flatness is the geometric over arithmetic mean power (near 0 tonal, near 1 noise-like); the rolloff is the frequency below which 85% of the picture energy sits. Silent windows are null. It is texture, not naming: it distinguishes holding from hitting (on a real song the holding part reads far more tonal than the hitting part) and its centroid is largely independent of the melody pitch, but it does not identify instruments — inside the holding part, voice, harmonium and strings are still blended.
- **Peakiness and peak position:** per window and picture bin, how concentrated the energy inside the bin is (peak power over median power across 5 sub-frequencies; near 1 flat noise, large harmonic peak) and where inside the bin the peak sits (-1..1). Added 2026-12-12 after paired Monte Carlo evidence that concentration structure carries reconstruction information the smoothed picture discards. It stores no phase and no fine magnitudes.
- **Self-check:** seven invariants the tool verifies over its own output every run — band shares in range, silent windows zero, timeline unbroken, onsets matching, sections covering, arc matching, picture shaped — each reported with pass or fail and the measured number behind it. A failure reports; it does not stop the run or change the numbers.
- **Unknowns (Stage 1):** seven kinds of unknown per file — tempo, content, fast beats, silent windows, picture range, sections, stereo space — each with the measured evidence from that file's own numbers; plus a per-window timeline listing only the windows that carry an unknown (silent, floor gap, picture edge). Naming the content of an unknown needs a hearer and is Stage 2, not this tool.
- **Tempo:** judged per 60-second window (10 s stride), not as one whole-file median. A window counts only when at least half its onset gaps fall within 10% of its median gap, and the tempo is reported only when the counting windows agree within 10 BPM. When they disagree — or none counts — `estimated_tempo_bpm` is null (unknown), never a blend of different feels. `tempo_window_sec` says which window the tempo came from.
- **Dynamic range:** peak loudness minus the 5th percentile of sounding windows (above −60 dB). Near-silence does not set the floor, so digital silence cannot inflate it.

## Quick check

```bash
tinytunes-audio-perception song.mp3 --split-prefix song | python3 -c "import json,sys; d=json.load(sys.stdin); print(d['split'])"  # also writes song-holding.wav and song-hitting.wav (split ministry: HPSS holding/hitting layers, pure Python, layers sum to the original; split by behaviour, not instrument)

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
(44.1 kHz, top-128 peaks/channel, long/short frame chosen
per 1 s block, residual as shaped noise; owner ear pass on
Weight of Reason, Kun, adhan, fast rhythm, and white noise), and geometric lattice
layers (lattice-1, lattice-2, residual). All pure Python.
Research prototypes and chronological evidence reports are in
`research/`.
