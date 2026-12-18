# 700x bundle report — single-process Rust producer (2026-12-16)

Owner ruling: "Build 700x bundle + frame ruling". Workspace only.
No seed, no draw, no bars/denominators/ranges/scoring change, no repo push.
Proof state unchanged: `tuned-on-known` / `calibrated-on-fixtures`.

## Deviations first

1. **700x not reached.** Measured actual: ~570x wall (2 workers) on
   8 s-equivalent cases, ~600x wall on 4 s smoke-equivalent, vs the
   168 s-per-4 s Python full-flags baseline. CPU-only speedup ~420x.
   The 700x figure was a projection (±25% declared); the bundle as
   built lands at the owner's preferred 600x neighbourhood on wall
   time, not 700x. No semantic cut was taken to chase the number.
2. **Frame-choice thresholds were set during construction** (owner
   approved the frame-ruling path, not numeric values). Final frozen
   values below were adjusted using declared smoke + synthetic
   agreement fixtures only; they require owner approval with the
   amended manifest hash before seed.
3. **Semantic changes declared** (not byte parity): .ttp frame choice
   by frozen rule instead of trial decoding; NPC gain from quantized
   decode; .ttml confidence tensor absent (evidence/confidence dropped
   per manifest v2); binary built `target-cpu=native` (CPU-specific,
   this VM only — rebuild + rehash required on other hardware).
4. Batch mode is the programme execution form (2 worker processes,
   each handling a chunk of cases) so gauss/kernel/twiddle caches
   amortize; single-case cold run is slower (~0.55 s per 4 s glide).

## What was built

`bundle/` — single Rust binary `tinytunes-bundle`, std-only, no deps.
Modes: `bundle <input> <prefix>`, `bundle-batch <manifest.tsv>`
(input TAB prefix per line, one summary JSON per line, failures as
error JSON and processing continues), `frame-trial <input>`
(agreement harness), plus inherited reference modes.

Per case, one owned decode (WAV/FLAC/MP3/MP4-AAC, FFmpeg fallback
refusal named), shared stereo44/mono44/mono16 views with f32
round-trip rounding, then: C core, C connections=all, A naming,
C naming (same object as A, sealed separately), B naming (frozen
FIX3 step6 with B rounding), C stereo, C fingerprint, C .ttp
(frozen frame rule), NPC rebuilt wav + proof from quantized .ttp
round-trip, C .ttml, re-analysis core+naming of rebuilt wav.
14 output files per case + summary JSON (decoder/discards/report,
frame choices with flux/env_cv/centroid, sizes, gain, stage timings).

Exact optimisations (arithmetic order preserved, parity-gated):
SoA Goertzel (picture/peakiness/connections rows), SoA FFT with
thread-local twiddle caches, naming magnitude/pitch frame cache
shared A/B/fingerprint, hann/kernel/band-id caches, peak selection
instead of full sort (same top set, tie rule preserved), in-memory
.ttp quantization round-trip (single pass, body bytes reused for
save), buffer reuse in encode/decode/ml loops.

- Build: `RUSTFLAGS="-C target-cpu=native" cargo build --release`
  (profile lto=true, codegen-units=1), cargo from `~/.cargo/bin`.
- Binary sha256: `1102e0a469c668ef2f9013d0de49c949e496877330fd9ec435483b9d4625d487`
- Source tree sha256 (bundle/Cargo.toml + bundle/src/*):
  `fffa4ae59d81efd4e09df6df3e85f2f5d033cd07edc39f9eda9be95c9baf05a5`

## Parity gates (declared smoke fixtures, 4 s each)

Reference producers: A published extract (built to /tmp), B frozen
FIX3 binary, C connections-clean binary; reference views via C
decode mode .f32 files. Harness: `bundle_parity.py`,
results `bundle-out/parity/parity-results.json`.

All 4 fixtures (glide_stereo, silence_mono, two_trains_stereo,
noise_stereo), every check identical:

- core C byte-identical; connections C object-identical;
  naming A, B, C object-identical (incl. B rounding/features);
  stereo C, fingerprint C identical;
  re-analysis core byte-identical, naming identical
  (after exact f32 rebuilt-wav round-trip fix).
- .ttml: every tensor payload identical vs reference ml-export
  given declared analysis construction (picture rows, frequencies,
  melody pitch, timeline, naming, stereo, fingerprint);
  construction tensors (partial_bin/amp_q/phase_q/neigh_q,
  residual_band_q) identical. Confidence tensor absent in both
  (dropped by ruling).
- NPC rebuilt wav identical to reference ttp-decode of the bundle
  .ttp (quantized provenance exact).
- Reconstruction SNR vs original identical to trial-decoding
  reference on all smoke fixtures: glide 27.35 dB, silence inf,
  two_trains 20.24 dB, noise 3.15 dB.

## Frame-choice frozen rule + agreement

Per 1 s block body, mono mix: spectral flux (2048 FFT, hop 1024,
Hann, mean normalised magnitude change), envelope CV (10 ms RMS),
power centroid. **Long only if flux <= 0.01 AND env_cv <= 0.35 AND
centroid <= 250 Hz; short otherwise.** Empty block: long.
Chosen config encoded only; no trial decode.

Agreement vs trial-decoding encoder (`frame-trial`):
- Smoke: 16/16 blocks agree.
- Declared synthetic agreement fixtures (10 x 4 s, feasibility only,
  never programme material): 38/40 blocks agree.
  Disagreements: sparse silent block (rule long, trial short),
  mixed pad+claps block 3 (rule short, trial long; SNR equal
  20.33 vs 20.32 dB).
- History: flux-only rule chose long for sustained pad/stepped and
  lost ~8 dB SNR vs trial (24.16 vs 32.72; 20.64 vs 28.24).
  Centroid condition fixed both; static hum (centroid 129.9 Hz)
  still long, matching trial, SNR 29.11 vs 29.04 dB.

## Benchmark actual (this VM, 1.5 shared CPU)

Batch mode, warm (caches amortized), mean of last 8 of 12:

- 4 s smoke cases: 378 ms CPU/case (glide 462, silence 274,
  two_trains 345, noise 455).
- 8 s cases (smoke concatenated x2, benchmark only): 798 ms
  CPU/case (glide 912, silence 557, two_trains 762, noise 965).
- 2 workers, 12x8 s: wall 7.15 s vs 9.75 s single worker
  (1.36x wall factor on this VM).
- Producer estimate 1,024 average 8 s cases: ~13.6 min CPU,
  ~10 min wall with 2 workers.
- Speedup vs 168 s/4 s Python baseline: ~420x CPU, ~570x wall
  (8 s-equivalent), ~600x wall (4 s-equivalent). Baseline included
  evidence/full flags for all producers; bundle is the declared
  needed-inputs form (comparators naming-only, evidence dropped),
  so the ratio is producer-path speedup, not identical-work speedup.
- Outside producer budget: generator codec round-trips and
  sub-tool/filter time; programme caps govern total.

## Manifest amendment (v3)

Bundle identity + hashes, 2 workers batch execution, frozen frame
rule + thresholds, semantic changes above, caps per-case 10 s wall,
total programme 4 h wall (learned training cap 2 h within total),
memory 2 GB/process, producer estimate ~0.17 h/1,024 cases.
Bars, denominators, families, ranges, surfaces, planted subsets,
scoring unchanged. Previous manifest sha256
`7fb891944aeaac1860eb3f857be01e28f6db5fd1562cfc2e95e1947417eb95ea`
recorded in amendment log.

## Stop gate

Owner approves amended manifest hash + interpretations I1-I7,
then gives one seed. No seed/draw/tuning/sub-tool programme
before that. Silence is not confirmation.
