# 600x feasibility — smoke only (2026-12-16)

Owner prefers 600x faster. Benchmark/design only on the 4 declared
4 s smoke fixtures. No seed, no draw, no tuning, no bars change,
**manifest NOT amended** (hash still `7fb89194…`). Experiments in
`/tmp/six` crate copy; repo untouched.

## 0. Target arithmetic (scaling stated honestly)

Python baseline 168 s is the per-4 s-smoke-equivalent sum
(A+B+C+re-analysis full flags). Suite cases average 8 s
(durations [6,8,8,10]), so baseline ≈336 s/avg case and
600x = **0.28 s wall per 4 s-equivalent = 0.56 s wall per avg
case**, producer total ≈9.6 min wall for 1024 cases.
Current approved path: 1.35 s CPU / ≈0.94 s wall (2 workers,
1.43x on the 1.5-CPU VM cap) per 4 s = 180x wall.
600x needs a further **3.4x wall**. Generator synthesis/surface
rendering and sub-tool/filter time are outside this producer
budget (see §5) — 600x here is producer-side only.

## 1. Measured component budget (glide, in-process, native build)

| component | ms | note |
|---|---|---|
| core peakiness (320 Goertzel) | 87–90 | serial recurrence per coeff |
| core picture rows (64 Goertzel) | 18 | same pattern |
| core melody framer | 19 | autocorr + lattice FFT |
| core bands + rest | ~6 | |
| connections all (rows shared) | 22 | formant 3.5, indep 3.0, lattice 6.2, split 1.3, phase 6.2, stereo 1.4 |
| naming_features once | 31 | FFT4096 spectra + pitch_track FFT16384 pairs |
| naming_json (whole+timeline) | 62 | timeline recomputes same audio |
| name_from_features x3 | 0.05 | formula is free |
| fingerprint | 25 | own pitch_track + FFT8192 spectra |
| stereo_json | 5 | |
| ml_export | 49 | own FFT2048 stereo partials, top-16 |
| ttp encode both-config trial+gain | 322 | short-only 185, long-only 208 |
| ttp encode short, no gain decode | 116 | incl. trial decode |
| ttp decode (NPC/gain) | 67 | process npc 137 with load/wav/proof |
| save_partials | 20 | quantize + stored zlib |
| decode views (3 processes) | 59 | mono16 resample 35 of it |

## 2. Exact wins (measured, no semantic change)

- **Goertzel across coefficients (SoA)**: peakiness 87→**4.2 ms**,
  picture 18→**1.3 ms**, f64, rows **identical** to scalar
  (maxdiff 0). The 320 recurrences are independent; autovectorised
  AVX-512 lanes do 8 at once. Applies to original + re-analysis
  core: saves ≈200 ms/case of the current 1.35 s. This was the
  single largest exact win left.
- **Shared naming features**: A published and C candidate
  `step6.rs` are byte-identical (same md5); B FIX3 is a superset
  (extra features from the same spectra/envelope/pitch, one
  tie-break difference in peak selection — compute both selections
  from shared magnitudes). One extraction (31 ms) + 3 formulas
  (0.05 ms) replaces 3x naming_json (186 ms). Producer identity
  preserved: each label from its own formula, features sealed
  per producer as manifest requires.
- **Timeline aggregation**: naming timeline windows partition the
  audio; whole-file features aggregate from per-window frame
  values instead of a second extraction. Saves 31 ms/producer run.
- **Single-process bundle**: shared decode views, core picture
  rows into connections (already the API), structs instead of
  JSON serialize/parse (ml_export currently re-parses analysis
  JSON), no f32/file round-trips, fingerprint shares naming
  pitch_track + spectra (25→~5 marginal), ml window/band-id
  cache. Startup was never the issue (~18 ms); duplicated
  measurement was.
- **Gain/NPC single decode**: quantize-dequantize in memory,
  decode once, reuse for gain + NPC rebuild + re-analysis input.
  Saves one 67 ms decode + load/wav round-trip. NPC provenance
  (rebuild from stored information only) preserved if the
  in-memory round-trip is exactly the .ttp quantization — parity
  gate required.
- **SoA FFT f64**: 4096 FFT 18.1→15.1 ms/200, 1024 15.4→14.7/800,
  max error vs current **0.0** (same arithmetic order per
  butterfly). ~15–20% on FFT-bound parts, exact.

## 3. Semantic wins (owner ruling + parity gate required)

- **.ttp frame choice without trial decode** — the big one.
  Trial both configs = 322 ms; encode chosen config only ≈60–75 ms
  + shared gain/NPC decode. Smoke evidence: short won all 3
  non-silence fixtures (glide SNR 27.2 vs long 25.4; noise 1.6 vs
  −1.6; two-trains 20.0 vs 13.2); silence chose long (SNR −inf
  either way). But sustained-pad family is exactly where long
  historically wins (Kun/pad adaptive record), so short-only is
  **not** proposed. Options: (a) cheap stationarity/flatness
  feature per 1 s block, frozen pre-seed; (b) residual-power
  proxy error from encode_channel's already-computed residual
  bands (no decode). Either changes encoder decisions on some
  blocks → reconstruction and bar-8 trace inputs change in
  detail, not in meaning. Ruling + choice-agreement measurement
  on smoke + frozen rule in manifest required.
- **Packed FFTs** (real-input packing; L/R channels in one
  complex FFT): ~1.7–2x on ttp/ml/naming FFT parts, arithmetic
  reordering → last-ulp differences, rounded consumed fields
  expected identical but must be parity-gated. Semantic category.
- **f32 FFT/Goertzel**: FFT 4096 15.1→13.3 ms/200 (f32 max err
  2.4e-4 abs on max magnitude 956, rel ~2.5e-7); Goertzel f32
  4.2→3.9 ms. Small; reserve only, tolerance ruling required.
- **Drop ml_export/.ttml** (−49 ms): partial_phase_q is the
  consumed Tier B trace; connections picture_phase + .ttp
  partials could supply phase instead. Input-production change,
  ruling required. Not needed for 600x if frame choice approved.

## 4. Projected bundle (per 4 s case, CPU ms)

decode views ~25 (one decode + in-memory derive, resampler
vectorised) + core ~30 (Goertzel SoA, melody as-is) +
connections 22 + naming features once ~25 (SoA FFT) +
fingerprint marginal 5 + stereo 5 + ml ~40 (SoA) +
ttp encode chosen ~70 + save ~10 (quantize vectorised) +
gain/NPC decode ~55 (SoA) + re-analysis core+naming ~55
= **≈340 ms CPU → ≈240 ms wall** (2 workers, 1.43x)
= **≈700x wall**, producer ≈8 min/1024 avg cases.
Range honesty: components measured, bundle not built; dense
families heavier, silence cheaper; ±25% until built and
parity-gated. Without frame-choice ruling (trial both kept):
≈470 ms CPU → ≈330 ms wall = **≈510x**. Without any semantic
ruling but with exact wins + bundle: same ≈510x (frame choice
is the only semantic item in the projection).

Batch-across-cases SIMD was measured naive-interleaved and is
slower (stride kills autovectorisation); within-case SoA already
uses the lanes. Parallel ceiling is the 1.5-CPU VM cap: 2 workers
1.43x, more workers no gain. Explicit AVX-512 intrinsics might
add 10–20% on FFT but autovec is already close; not counted.

## 5. Outside the producer budget (not 600x-able by this path)

- **Generator**: synthesis + room convolution + AAC/MP3
  encode-decode round-trip for padded-codec/lossy surfaces
  (half the cases) runs per case before producers. Cross-surface
  groups share synthesis (render once, 4 surfaces) by design.
  Codec round-trip via external encoder will likely exceed the
  whole 0.56 s producer budget on those cases. Programme wall
  ≠ producer wall; 8 h cap still governs.
- **Analytic generator shortcut** (compute producer inputs from
  synthesis parameters): **rejected — cheating**. Producer must
  measure rendered audio; surface rendering (codec/room) breaks
  analyticity anyway, and truth parameters must never feed
  measurement. Bar-changing, not proposed.
- **Sub-tool + filters**: not built; learned-filter training cap
  2 h unchanged. Their time adds to programme wall.
- **.ttml-only reconstruction / dropping NPC, fingerprint,
  stereo**: bar-8/input meaning changes, not proposed silently.

## 6. Verdict

**600x producer-side is feasible** (≈700x projected, ≈510x
exact-only) with: single-process Rust bundle + Goertzel SoA +
shared naming features/timeline + gain/NPC single decode +
SoA FFT (exact, parity-gated) **plus one semantic ruling**:
.ttp frame choice by frozen feature/proxy instead of trial
decode. No bars, denominators, families, or scored outputs
change; encoder block choices and last-ulp representation may.
Required before seed: build bundle, parity gates per exact win
(byte/semantic vs current producers on smoke), frame-choice
agreement measurement, amend manifest input-production
(bundle binary hash, 2 workers, frozen choice rule, runtime
caps ~30 s/case → measured-based), rehash, owner approve + seed.
