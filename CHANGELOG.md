# TinyTunes changelog (chronological)

## 2026-12-09 — measurement foundation
- Single streaming decode; continuous Butterworth band balance.
- Sections from sustained level changes; adjacent same-label merge.
- Slice-stream onset detection; honest-unknown tempo.
- Dynamic range redefined (peak minus 5th percentile of sounding windows).
- Picture: 64 log-spaced bins (50–8000 Hz) per 0.25 s window.
- Arc: one measured part per section with change from previous.
- Self-check: seven invariants reported per run.

## 2026-12-10 — unknowns and attacks
- Stage 1 Unknowns: seven kinds per file plus per-window timeline.
- D2: per-slice RMS stored (`slice_rms_db`) so decoders can shape attacks.
- Reconstruction evidence (workspace): spread decoder accepted as
  stated limit; picture/bands trade-off mechanised.

## 2026-12-11 — settle the past
- Melody tracker (YIN + autocorrelation, Viterbi) built in.
- Separation measurement (holding/hitting balance from picture) built in.
- Timbre measurement (centroid/flatness/rolloff) built in.
- Blind-spot hunt fixes: tempo honesty guard, swell guard.
- D8 verification-gate bars ruled bar by bar; owner's ear is final bar.
- Phase prototypes: coherent phase picture 52.5% → 76.4%;
  harmonic locking trades picture for tonality. Neither close by ear.
- Attempt engine v1–v4: Monte Carlo paired channel evidence with
  active-shield accounting (workspace).

## 2026-12-12 — peakiness, government, split
- Peakiness channel built in (owner ruling); peak position added
  (owner ear: closer, 40%).
- Government architecture: coordinator + one-job ministries
  (core, bands, picture, peakiness, melody, rhythm, texture,
  structure), identical-output verified per migration.
- GitHub usability: README current, ministries packaged, v0.2.0.
- Geometric (harmonic lattice) grouping separates voice by owner
  ear; harmonica noise remains. Identity linking halves pitch jumps.
- Present → past → future (owner framing): past HPSS split used as
  development teacher; missing measurement named.
- Split ministry built into the tool: past HPSS holding/hitting
  method as a part of TinyTunes itself, pure Python, layers sum
  to the original. External denoiser experiment rejected by owner
  ear in favour of our own split.
- Owner listening defaults recorded (equalizer preset, volume 101%);
  they affect delivered listening audio, not file analysis.
- Research tools added to repo (`research/tools/`, 83 scripts) and open shipping decisions recorded, owner direction.
- Evidence reports added to repo (`research/reports/`), owner direction: codes and features from hearing Kun clearly are essential.
- Full setup completed in tool: partials, lattice, and listening ministries added with CLI flags, owner direction.
- Default EQ removed from the listening ministry (owner ear
  verdict 2026-12-12 evening: EQ was an extra problem colouring
  thin audio; removing it fixed that layer). Listening render is
  now clean: volume 101% + safety limiter only, no bass boost,
  hiss clean, or lowpass. Version 0.4.1.
- Stereo partials + residual built into the tool, replacing
  mono partials (owner direction 2026-12-12): 44.1 kHz stereo,
  top-128 peaks/channel/frame, 40-18,000 Hz, residual stored
  only as 96 log-band RMS levels and regenerated as shaped
  noise, pure Python. Owner ear: Weight of Reason segment
  "100% resembles original", Kun dense segment passes.
  Version 0.5.0.
- Adaptive frame in the partials ministry (owner ear pass
  2026-12-12): long frame (4096) vs short frame (1024) chosen
  per 1 s block by lower rebuild error, one stored choice bit
  per block, 50 ms crossfades. Fixes transient smearing and
  white-noise change (no delay was measured; smearing, not
  delay). Fast rhythm, white noise, and Kun pass by owner ear.
  Version 0.6.0.
- Smaller and faster (step 3, 2026-12-13): FFT plan cache
  (exact twiddles), seeded gaussian table for residual noise,
  residual bands 96 -> 48 and short-frame top-128 -> top-64
  (both measured SNR-neutral on fast/white/Kun/Weight).
  Stored-size estimate now reported per run. Version 0.6.1.
- Naming ministry built into the tool (owner order
  2026-12-13): `--naming` names what is sounding from
  partials/residual/pitch/onset/band features, name INFERRED,
  evidence OBSERVED, identity UNKNOWN where evidence does not
  separate it. Texture names only. Version 0.7.0.
- Naming timeline (information-gap 1, owner 2026-12-13):
  `--naming` now also names every 5 s window and merges
  neighbours into segments, each evidence-labelled, so the
  song's story is provided, not one whole-file name.
  Version 0.8.0.
- Saved partials data ministry (information-gap 2, owner
  2026-12-13): `--partials-data-prefix` saves the partials
  information itself to `.ttp` (JSON header + compressed
  binary); `--decode-partials FILE.ttp` rebuilds audio from
  the saved information only. Exact float values, large file
  (~400-500 KB/s); quantization is a later step.
  Version 0.9.0.
- Stereo + full-band ministry (information-gap 3, owner
  2026-12-13): `--stereo` provides balance, correlation,
  width, treble shares above 8/12 kHz, and full-band
  centroid per 5 s window. Version 0.10.0.
- Harmonic fingerprint ministry (information-gap 4, owner
  2026-12-13): `--fingerprint` provides pitch, harmonics
  H1-H10, odd/even ratio, brightness, formant peak as
  naming evidence. Version 0.11.0.
- Confidence ministry (information-gap 5, owner
  2026-12-13): every analysis JSON now carries per-field
  confidence with stated basis (tempo coverage, YIN anchor
  share, section boundary sharpness, self-check).
  Version 0.12.0.
- Owner-eye ministry (information-gap 6, owner
  2026-12-13): `--eye-prefix` writes a self-contained HTML
  page showing picture, loudness arc, naming timeline, and
  confidence bars. Version 0.13.0.
- Published (owner ruling, 2026-12-13): MIT license,
  repository made public.
- Quantized .ttp v2 (owner, 2026-12-13): peak loudness/
  phase one byte each, neighbours ratio bytes, band levels
  log bytes; measured 3.4x smaller with SNR unchanged;
  v1 files still decode. Version 0.14.0.
- Decoder ministry step 1 (owner-confirmed task card,
  2026-12-13): TinyTunes owns WAV end to end — PCM
  8/16/24/32-bit and float32/64 decode sample-identical to
  FFmpeg at native rate/channels, header probe, anti-aliased
  windowed-sinc resampling (interior SNR 88.1 dB vs FFmpeg on
  the test sine), clean WAV listening render (volume 101% +
  limiter), discards report (empty for WAV), decoder named in
  JSON (`source.decoder`). Coordinator and ministries use the
  shared decode contract; FFmpeg remains fallback for other
  formats, with an honest error when it is absent. Design:
  `docs/own-decoder-design.md`. Version 0.15.0.
- Decoder step 2: FLAC (owner-confirmed task card,
  2026-12-13): native FLAC as the second DECODE program in
  the same instruction machine (`ministries/flac.py`) —
  STREAMINFO probe, frame headers, constant/verbatim/fixed/
  LPC subframes, Rice residual incl. escape partitions,
  left/side + right/side + mid/side decorrelation, wasted
  bits, CRC-8/16 verification (corruption reported, never
  silent wrong samples). Sample-identical to FFmpeg at
  native rate/channels (max diff 0.0; levels 0/5/8, mono/
  stereo/4-channel, 16/24-bit, real-song segment 30 s stereo
  decoded in 6.7 s, 4.5x realtime). Discards honestly empty;
  prediction structure (max LPC order, decorrelation modes,
  subframe kinds) reported in JSON. WAV and FLAC now need
  FFmpeg zero times; other formats keep the FFmpeg fallback
  with honest refusal when absent. Ogg-FLAC not owned.
  Version 0.16.0.
- Decoder step 3: MP3 with bounds (owner-confirmed task
  card, 2026-12-13): native MPEG-1/2/2.5 Layer III as the
  third DECODE program (`ministries/mp3.py`, algorithm and
  tables ported from minimp3 CC0, credited) after a measured
  judgement prototype. Mono/stereo/joint-MS, all rates incl.
  LSF, CBR/VBR, bit reservoir, CRC counted not verified.
  Measured SNR 116-123 dB vs FFmpeg (Kun 30 s real segment
  123.0 dB, Weight 30 s 123.4 dB; generated matrix in
  tests), delay/padding trimmed via Xing/LAME tag to align
  length exactly with FFmpeg, offset stated when no tag.
  Bounds never guessed: intensity-stereo frames, free
  format, and Layer I/II fall back to FFmpeg named in JSON
  (`source.decoder`), explicit error when FFmpeg absent.
  Discards REPORT real: bitrate mode/histogram, encoder
  bandwidth estimate, joint/MS shares, reservoir usage,
  block types, encoder delay. Speed honest: ~3.6x realtime
  stereo decode, ~2.1x end-to-end. WAV/FLAC/owned-MP3 now
  need FFmpeg zero times. Version 0.17.0.
- REPORT integration, design step 5 (owner-confirmed task
  card, 2026-12-13): decoder discards now bound the honesty
  fields (`ministries/discards.py`). Unknowns gain encoder-
  bandwidth / joint-stereo / low-bitrate entries with measured
  evidence; WAV/FLAC state lossless honestly; FFmpeg-fallback
  files state discards unknown. Confidence: bands/picture
  reduced when encoder bandwidth p95 cuts into the measured
  50-8000 Hz range or bitrate is low, new stereo_space field
  reduced by mid/side + intensity shares — every reduction
  states its discard evidence in the basis; weights documented,
  still uncalibrated evidence-strength. Naming evidence carries
  an encoder-shaped bound (name unchanged); eye page shows a
  discards summary line. No measurement changes; additive JSON.
  Version 0.18.0.
- NPC verifier bot added: separate tool rebuilds full audio from TinyTunes information alone and writes proof report; original audio refused by design (owner idea).
- Decoder step 4: MP4 demux + AAC-LC (owner order 2026-12-13,
  after Termux FFmpeg broke on his phone: surpass the FFmpeg
  dependence). Owned ISO-BMFF demux (`ministries/mp4.py`) and
  pure-Python AAC-LC decoder (`ministries/aac.py` +
  standard Huffman tables in `ministries/aac_tables.py`):
  SCE/CPE/LFE, all window sequences, pulse, TNS, PNS, M/S and
  intensity stereo, FFT IMDCT. Measured SNR 137.5 dB vs
  FFmpeg on the owner's camera video (1922 frames, stereo
  44.1 kHz 149 kbps), >130 dB generated matrix in tests,
  FFmpeg-hidden analysis identical. Bounds never guessed:
  HE-AAC SBR/PS, other profiles, gain control, coupling, PCE,
  960 frames, >2 channels, fragmented/encrypted MP4 fall back
  named in JSON. Discards REPORT: bitrate, encoder bandwidth,
  AAC tool counts. Speed honest: ~1.7x realtime stereo decode.
  Version 0.20.0.
- Rust+TypeScript hybrid step 1: std-only Rust core (contracts/bands/picture), TS wrapper, record/replay gate vs Python oracle, 12.3x measured on 60 s bands+picture (owner direction).
- Rust+TypeScript hybrid step 2 (v0.22.0): melody + rhythm ported to Rust, gate 7/7 exact pitch/beats, 10.5x full speed; rust-anything doctor/analyze recorded in rust/README.md.
- Rust+TypeScript hybrid step 3 (v0.23.0): texture, structure, peakiness ported to Rust, gate 7/7 (structure exact), TS contract expanded only.
- Rust+TypeScript hybrid step 4 (v0.24.0): split, stereo adaptive partials + .ttp, lattice ported to Rust; gate SNR >100 dB vs oracle, .ttp cross-decoded both ways, partials 44.6 s stereo Rust 5.5 s (34.9x on 5 s); stored-block zlib bound named.
- Rust+TypeScript hybrid step 5 (v0.25.0): decoders WAV/FLAC/MP3/MP4-AAC + resample + discards/discard-unknowns joined in std-only Rust; gate_step5 PASS lengths exact, SNR >=151 dB vs oracle, discards/unknowns parsed-equal, fallback named exit 3; decode speed FLAC 25x, MP3 46x, AAC 24x vs Python.
- Rust+TypeScript hybrid step 6 final pieces (v0.26.0): NPC verifier, naming, stereo, fingerprint, eye HTML, confidence, listening WAV render ported to std-only Rust; gate_step6 PASS synthetic + Kun15 (labels/evidence exact, confidence exact, NPC/listening SNR 999 dB gate cases, ~40x naming/stereo/fingerprint); listening MP3 bound FFmpeg-named exit 3; CLI parity list in rust/README.md.
- Software app (v0.27.0): local TypeScript app over Rust core, drag-drop, one Run, ministry progress, final choice full file vs constructed audio (NPC proof); zero deps, no upload; app gate PASS naming matches CLI exactly (owner idea).

- Android APK: native shell over Rust core (arm64+armv7), offline one-flow app, debug-signed installable (owner direction).
- ML introduction step 1: safetensors-compatible .ttml export (description tensors + compact quantized construction partials), open spec docs/ml-format.md, spec-only independent decoder proof, Rust ml-export mode with exact tensor parity (v0.29.0).
- v0.28.1.0 fixes job 1 (fixes on v0.28 foundation, applied on current main after v0.29.0; history/tags not rewritten): proof-state metadata (audit M3) — naming labels carry tuned-on-known, confidence uncalibrated, per-tensor provenance in JSON + .ttml, Python/Rust parity, spec updated; blind naming protocol finalised docs/blind-naming-protocol.md awaiting owner approve/amend/leave + unseen clips (M1, not run). Owner law: answers before CORA/ML learns.
- v0.28.1.0 fixes job 2: tempo half-rate resolved by evidence — sweep 60-240 BPM clicks (5 BPM steps) showed 0.40 s refractory reading >150 BPM at half rate and slice quantization error; fast onset pass (0.20 s) accepted only on tight tempo support >=0.75 (Kun subdivisions support 0.54 and would double 91->184; clicks 1.0), inlier-mean gap only on tight support (Kun stays 91, beats 475); sweep within 2 BPM all steps, Python+Rust parity. Sections honesty (M7): every section carries section_basis=loudness, naming_story joined from naming timeline, story states musical structure UNKNOWN. Confidence calibration (M2): known-truth fixtures (research/tools/confidence_calibration.py, docs/confidence-calibration.md), bar stated within +-0.15 of measured per field — naming gains confidence (percussive rule before noise: clicks 180/220 misnamed fixed), picture/separation constants 0.60/0.65->0.86, sections boundary-jump index bug fixed, proof_state calibrated-on-fixtures (not blind-tested) in JSON/naming/.ttml, Python+Rust.
- v0.28.1.0 fixes job 3: melody Stage A+B — YIN CMND from lag 1, dip refined by parabolic interpolation on autocorrelation r, autocorrelation boundary peaks rejected (55 Hz sine no longer reads 800 Hz), 0.1-semitone Viterbi grid lambda 0.1; top-2 harmonic-lattice candidates per hop (centre-aligned 4096 frame, harmonic suppression) as Viterbi observations, YIN/AC fallback only with no candidate, contested[] rival-line marking; semantics honestly line-following, not dominant pitch. Fixture gates: alt-dominance switches <=6 (halved; prototype 0), median cents <10 single/two-voice, single-voice contested 0; Kun segment sanity (299 frames, median 123.5 Hz, contested 90.6%); Python+Rust parity exact (gate 7/7, melody deviation 0.0000 st). Picture phase ruled bound docs/picture-phase-ruling.md: stored phase at every depth incl. unquantized below 85.18% coherent baseline vs 99% bar, no channel implemented, bar not lowered, gap open. .ttml v2 size-knee docs/size-knee.md: K16 + partial_neigh_q I8 neighbour ratios at same byte size as v1 K32, Kun SNR 5.85 -> 11.64 dB (picture 0.9800), residual bands 48 -> 24 (-0.02 dB, ~4.0 KiB/s smaller); spec + independent decoder updated (reads v1+v2), Python/Rust tensor parity exact, discards/proof-state carried; .ttp RD ruling: unchanged, neighbour lever not adopted by analogy. Reconstruction envelope corrected (squared-window; v1 spec window-sum/2 scaled rebuilds ~1.5x and masked neighbour gain; Kun segment v1 6.75 / v2 same-size 16.12 / shipped 16.03 dB). No blind test run.
- v0.28.1.0 bug/glitch fix order (owner: glitches are root): G1 refractory — reported beat grid is the grid tempo came from, fast pass >=150 BPM support>=0.75, ultra pass >240 BPM support>=0.90 ceiling 360, clicks 60-300 exact counts/tempo within 2, Kun-subdivision guard 91; G3 aliasing — naming core-bound gate, majority power above 8 kHz never voice-like; G2 first-window false peak — first section shorter than 2 s hold merges; G7 onset at file start. B4/B5 naming silence/DC/ultrasonic/antiphase classes + audibility gate; B6/B10/G6 pitch-null schema (pitch_hz float-or-null, source none, median null; silence/clicks/impulse no invented pitch); B1/B2/B3/B11 crash->structured honest refusal, sample sanitisation discards (non-finite->0, clamp +-4.0, B8); G8 antiphase stereo-cancellation discard surfaced; G4 seam tail measured partial window, duration/timeline/sections end together, self-check tightened; B7 too-short explicit, empty self-check fails, no invented -120; B9 story distinguishes naming ran vs timeline too short; G5 silence floor -140 everywhere, quiet naming/bands consistent; B12 naming ~35% faster (10 s features 5.5->3.5 s), residual pure-Python bound documented, not claimed fixed. Python+Rust parity incl. pitch-null/sanitize/antiphase/refusal; 115 Python tests OK, cargo 30/30.
- v0.28.1.0 fixes job 4: app/API parity (M8) — API default full ear (naming/stereo/fingerprint/evidence on, ml_export opt-in with prefix/temp contract, unknown options refused, capabilities list options), client options pass-through, app ML stage + third choice "full file, constructed audio, or ML file (.ttml)?" with kind=ml download, gate asserts three-way choice + ML safetensors header + naming CLI equality. Instrument-evidence channel (A1): 8 family evidence scores ranked (pure-tone/flute, reed odd-harmonic, brass bright, string saw, percussive, noise, pad/bed, bass-heavy) on fingerprint+naming features, proof_state tuned-on-known, identity UNKNOWN, mixture-blend warning always; calibration research/tools/evidence_calibration.py bars fixed first: solo family top-1 24/24=100% (>=80%, above 90% A1 aim on synth only). Voice-presence channel (A2): formant/pitch/contested/movement/envelope/breath evidence, presence score thresholds 0.55/0.35 stated, identity/words UNKNOWN; decisive fixtures 27/31=87.1% (>=85%), misses honest unknown, silence/noise absent. CLI --evidence; Rust evidence mode parity exact scores on fixtures (bass55 diff 0.005; bound: no melody input in binary contract). Blind test still owed.
- Job 5 A5 shared decode contract + cache: one decode per (path/file identity, rate, channels, limit) inside a coordinator-opened scope (ministries/decoder.py SharedDecodeCache, contextvar-isolated per API request, planned-use eviction, report deep-copied per ministry, samples shared read-only). Full CLI report went from 10 decode calls (core/split/lattice 16 kHz mono, fingerprint/naming/evidence 44.1 kHz mono, partials/partials-data/stereo/ML 44.1 kHz stereo) to 3 decodes; API full parity likewise 3. Core-only runs keep the streaming never-held-whole path (scope opened only when another ministry decodes). Pass bar met: full JSON report byte-identical before/after on Kun 30 s segment (455,131 bytes, sha256 4dcd9123…) and Weight seg50-80 (444,879 bytes, sha256 80485c88…); decode count 3 by instrumented counting wrapper (tests/test_shared_decode.py). Rust app already decoded exactly the same three views to shared .f32 files; contract noted there, no Rust behaviour change. Bound: --max-seconds below 1 s keeps core limit max(1.0, …) vs ministries' raw limit as honestly different views (one extra decode, samples unchanged).
- Job 5 A4 stereo/full-band core decision (docs/core-width-decision.md, sweep research/tools/core_width_sweep.py): stay narrow — core remains 16 kHz mono, 64-bin 50-8000 Hz picture, no schema bump, no naming-rule change. Bars fixed first (materiality, naming/gate benefit, derived-field movement, cost <=2x); variants 16/22.05/32/44.1 kHz x mono/stereo on Kun/Weight + synthetics. Above-8-kHz energy 0.19%/0.09% on real music (rate widening fails materiality); stereo side share 39.4%/21.9% is real but already measured by stereo ministry/partials/ML. No correct naming/gate change at any width, and 32/44.1 kHz regresses the 12 kHz tone to voice-like (reopens G3); derived-field moves under bar / bin-grid artefacts; only 16k stereo (1.99x runtime, 2.00x size) and 22.05k mono (1.42x) pass cost, both fail benefit bars. Core blindness above 8 kHz / to placement stays a named bound; revisit only for a consumer needing per-window stereo/full-band picture, bar fixed first.
- Job 5 A6 wider NPC proof matrix (docs/npc-proof-matrix.md, research/tools/npc_proof_matrix.py): 8 kinds (speech-like synthetic, noise, silence, transient/clicks, polyphonic, low-bitrate MP3, HE-AAC fallback, tone/music), bars fixed first (D8 hearing bars + per-kind waveform bars, picture >=99% rows r>=0.9 held not lowered), NPC refuses original audio on all 7 fixture kinds and rebuilds from .ttp only. Result 2 PASS (polyphonic SNR 29.76 dB; low-bitrate MP3 27.67 dB, owned tinytunes-mp3 decode named), 6 named BOUNDs: transient/clicks real hearing loss (residual noise fills silent gaps, naming flips sparse-events -> percussive, gate 2/6), noise picture bound (mean r 0.8109), silence gate-artifact picture bound (rebuild exact silence), speech-like and tone/music section-label threshold flips at near-identical RMS, HE-AAC fixture unavailable locally (SBR/PS unowned, fallback named, not exercised, not a pass). Tempo unknown both sides on all kinds (proves nothing about tempo return); owner ear not run; synthetic fixtures only, no real speech/music/words claim.
- v0.28.2.0 blind-pilot naming fix (owner-confirmed task card,
  2026-12-14; fixes on v0.28 foundation applied on current main
  after v0.29.0, history/tags not rewritten, package version
  stays 0.29.0 as in v0.28.1.0): the 6-clip blind pilot FAILED
  >=5/6 (2/6 strict, 3/6 generous, zero identity claims) —
  rain/frying read sparse-events at 0.9 confidence, drum/
  scratching fell into generic mixed. Fix: duty-cycle features
  quiet_fraction (10 ms envelope frames below -50 dBFS) +
  bed_level_db; sparse requires quiet_fraction >= 0.5, onset
  <= 3/s, env_cv >= 1 with duty-cycle evidence; noise route
  widened by flatness >= 0.30; percussive fast-onset leg
  (onset >= 4/s, env_cv >= 0.62); margin-aware naming
  confidence (sparse/mixed never >0.75 without duty-cycle
  confirmation); thresholds swept on synthetic fixture families
  (research/tools/naming_fixture_sweep.py, 28/28 across rain/
  frying/drum/scratch/sparse/fan/rumble). LABEL BREAK:
  "dense bass-heavy ensemble" -> "dense bass-heavy sound",
  "tonal ensemble with rhythmic layer" -> "tonal layered sound
  with rhythmic layer"; ML naming vocabulary follows the labels,
  old .ttml keeps its stored vocabulary. Python+Rust parity
  exact on gate cases; pilot clips burned, now known regression
  6/6 tuned-on-known, NOT blind proof; fresh 12-clip blind test
  still owed, CORA learning still waits.

- Confidence/proof stage 2 (consumers, 2026-12-17, workspace
  only, inside unreleased 0.29.0 labelling): schema
  `tinytunes.audio-perception/v2` + `tinytunes.proof-state/v2`
  at API/app/android doors; confidence may be `null`
  (UNKNOWN, absent evidence) distinct from measured 0.0;
  eye/app/android render UNKNOWN; TS/client types null-safe;
  ML format `tinytunes-ml/v3` fixed-8 confidence +
  `confidence_unknown_mask` F32[8] (0.0+mask, NaN forbidden,
  naming slot always present with `naming_run` metadata);
  `tensor_proof_details_json` added, heuristic tensors
  `estimated`; old v1 JSON/.ttml readable as historical
  mask-unknown, never reinterpreted.  Consumer impact:
  float-assuming and enum-validating consumers may break
  loudly on null/new proof states.  Calibration tool scores
  evidence-present vs evidence-absent separately; no new
  calibrated/blind claim earned by this entry.
