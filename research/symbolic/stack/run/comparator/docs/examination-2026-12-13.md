# TinyTunes examination — 2026-12-13

Eight-stage examination of the public main branch, proposed by
the owner and carried out stage by stage. Method note: this
examination inspects code, documentation, recorded experiments,
and CI results. It does not claim independent reproduction of
the audio experiments or listening to the resulting files;
the owner's ear remains the final bar.

Preliminary verdict, preserved throughout: TinyTunes has a
substantial implemented architecture, a documented research
history, and an automated test suite. The repository itself
also records unfinished verification. Both facts are kept;
neither a success nor a failure is manufactured.

## Stage 1–2: Architecture, FFmpeg boundary, coordinator

- Coordinator: one streaming FFmpeg decode, mono 16 kHz
  float32, read window by window, never held whole; plus one
  ffprobe duration call. This is the clean contract.
- Each optional ministry decodes again independently, holding
  the whole file: split and lattice mono 16 kHz (same view as
  coordinator), partials / partials-data / stereo at stereo
  44.1 kHz, naming and fingerprint mono 44.1 kHz, listening
  render one filter pass. Worst case all options on: **8
  decodes** + ffprobe + render.
- FFmpeg's role: format decoding/resampling only, called as
  an external program; no libraries linked, no code copied.
  Required for format universality, not for hearing; a WAV/PCM
  reader could replace it behind the same contract. LGPL/GPL
  terms do not attach to TinyTunes' MIT license because no
  FFmpeg binary is shipped.
- Performance: decode is fast; pure-Python measurement
  dominates. The sharper cost is memory (whole-file lists in
  ministries vs streaming coordinator).
- Consistency: deterministic, but ministries measure
  different views (16 kHz mono vs 44.1 kHz stereo); durations
  can differ by rounding; the 512 MB bound is enforced only
  in the coordinator. The decode boundary is implicit —
  each ministry privately owns its decode command.
- Proposed fix (not yet ordered): one shared decoding
  contract in `ministries/core.py` with an in-run cache keyed
  by (rate, channels, limit): 8 decodes become 3, identical
  views receive identical samples.

## Stage 3: Mathematical correctness of measurements

Sound: Butterworth bands (true 4th order, Q 0.5412/1.3066,
continuous state), Goertzel picture (correct normalisation,
density not integral — the documented picture/bands
trade-off), YIN via d(τ) = E + E′ − 2R with Viterbi tracking,
Fitzgerald median separation with Wiener masks on linear
power, stereo/fingerprint standard definitions.

Heuristic, defensible but not measurement: tempo/section/
onset thresholds (honest null on disagreement; >150 BPM
reads half rate), naming rule thresholds, confidence
formulas (chosen constants, uncalibrated).

Known weaknesses: melody decimation boxcar is a poor
anti-alias filter; separation/timbre/peakiness inherit the
picture's density definition, so their energy fractions are
not true acoustic energy fractions — internally consistent,
documented in pieces, nowhere in one place.

## Stage 4: Reconstruction and `.ttp` round-trip

Deliberately lossy by design. Stored: per-block adaptive
long/short frame choice (by reconstruction error), peak bins
with complex values at peak±1 (peak phase preserved, unlike
the JSON picture), 48 residual band RMS levels. Discarded:
residual waveform/phase/fine spectrum; residual returns as
seeded shaped noise normalised to stored levels.

Measured: Weight segment SNR 13.89/13.79 dB (13.88/13.78
quantized), fast rhythm 16.46/16.15, Kun 15.08/15.72
quantized; kinds from pad 26.87 to white noise 6.86 dB.
Partials-only SNR exceeds partials+residual while the
owner's ear passes the residual version — SNR punishes
regenerated noise for not being the original noise; the ear
rewards correct texture energy.

Quantization v2: log-byte loudness (floor 1e-4 of frame
max), phase byte (~1.4°), neighbour ratio bytes clipped
±1.98, log-byte bands; 3.4× smaller, SNR unchanged to
0.01 dB. Remaining size 94–239 KB/s is peak count, not
precision: an information format, not a distribution codec.
Weaknesses: ±0.25 s context duplication (~1.5× frames
stored), encoder-oracle frame choice.

## Stage 5: Confidence, naming, unknowns

- Unknowns: strongest part. Stage-1 unknowns computed from
  the file's own numbers with measured evidence, plus a
  per-window timeline. The tool reports the boundary of its
  own knowledge as data.
- Naming: INFERRED names, OBSERVED evidence, UNKNOWN
  identity — label discipline correct. But rules were tuned
  on the same 10 kinds used to check them, a 10 s solo-voice
  clip was misnamed "dense bass-heavy ensemble", and no
  blind test on unseen audio has been run. Defensible claim:
  texture naming on tested kinds, not proven generality.
- Confidence: exposes weak tempo/melody with stated basis,
  but values are uncalibrated evidence-strength, not
  probability of correctness. Naming — the field most likely
  wrong — carries no confidence value.

## Stage 6: Tests versus experimental evidence

Three layers, not to be conflated:

1. **Tests:** 36 tests, CI green. Regression guards on
   synthetic ground truth; prove implementation stability,
   not truth on real music. Many ministry checks bundled in
   one test; newer ministries covered by small assertions.
2. **Exam and gate:** pre-fixed tolerances, failures
   recorded, blind-spot hunt on seven kinds found real
   defects unit tests missed. Genuine experimental evidence.
3. **Ear verdicts:** final bar by owner ruling; passes and
   failures recorded alike. Cannot be automated or
   inherited.

Green CI beside an open D8 gate is the design working, but
may be misread as "verified"; the README honest-status
section is the mitigation. Missing layer: independent
reproduction — every experiment was run by the builder.

## Stage 7: API, client, security

Three doors (CLI, stdio JSON-lines, localhost HTTP), one
schema; typed client with retries and tool dispatch.
Asymmetry: naming/stereo/fingerprint/partials/eye are
CLI-only; connector agents get a smaller ear.

Security defaults correct: loopback bind, restricted CORS,
no upload endpoint, body cap, no shell subprocess. Sharp
edge by design: unauthenticated arbitrary `audio_path`
read — intended on localhost, an unauthenticated file-read
and compute service if exposed; warned in docs, not
prevented or warned in code at startup. GET analyze leaks
paths into logs. Client 30 s timeout is short for full
songs; retry duplicates server work.

## Stage 8: Limitations and completion criteria

Limitations: (1) phase missing from JSON picture, D8
picture bar held at 99% and gate open; (2) naming
blind-unproven; (3) confidence uncalibrated, naming
uncovered; (4) redundant implicit decodes; (5) API
asymmetry and loopback-only safety; (6) `.ttp` size and
context duplication; (7) no independent reproduction,
owner has not yet run the tool.

Three finish lines:

- **Published tool (reached 2026-12-13):** public, MIT, CI
  green, visitor-ready, honest status.
- **Verified ear (not reached):** blind naming test passed,
  owner-run confirmed, confidence calibrated or renamed,
  shared decode contract, API parity or documented bound.
- **Universal Virtual ear (owner's final definition, not
  reached):** D8 gate passes whole including picture bar
  (requires storing/recovering phase), round trip returns
  same hearing and naming, owner's ear hears no loss. Only
  then the verification paper and the earned name.

## Verdict

TinyTunes is a substantial implemented architecture (18
ministries), a documented research history (83 prototypes,
50 reports, refutations kept), an automated test suite with
green CI, and an evidence discipline — unknowns as data,
confidence with basis, a gate bar refused rather than
lowered — most audio projects do not attempt. It is also,
by its own records, unfinished: phase missing, naming
blind-unproven, confidence uncalibrated, independence
untested. Neither fact cancels the other.
