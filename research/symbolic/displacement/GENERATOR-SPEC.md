# Displacement prototype — generator spec (stage 0, v8 card)

Status: stage-0 artifact only. No seed given, no case drawn, no
generator code run against sweep/holdout material. Owner seed comes
only after MANIFEST.json hash is shown and approved. Synthetic-only;
real arm deferred (owner ruling 2026-12-16). Burned material excluded
absolutely: 8 listening cases, stack 13-seed material, symbolic v1/v2
sweeps, FIX2/FIX3 holdouts, pilot clips, every ESC-50 draw. No tuning
on any of it; ranges below are physical/design ranges, not fitted to
burned outcomes.

Amendment log:
- 2026-12-16, owner-approved 90x fast path (FASTPATH-BENCHMARK.md,
  SHA-256 `1b471706…`): input production amended in §8 to Rust
  semantic parity, comparators naming-only, candidate needed bundle
  with evidence dropped, and measured-based runtime caps. Families,
  ranges, surfaces, denominators, planted subsets, and all bars are
  unchanged. This amendment does not authorize a seed or draw; the
  amended manifest hash must still be shown and approved first.

## 1. Layout and denominators (fixed, never shrink)

- 16 families (§3) × 4 surfaces (§4) × 8 slots = **512 sweep** and
  **512 holdout**, scored separately. Per family 32/half, per surface
  128/half, forbidden families (1,3,5,7,9,11,13,15) 256/half, legal
  (2,4,6,8,10,12,14,16) 256/half.
- Slot = shape-group: 4 shapes/family × 2 replicates (r0, r1).
  Sweep split stratified: r0 slots = calibration half (256), r1 slots
  = admission half (256); every family×surface×shape appears in both
  halves exactly once. Calibration fits θ/Platt/filter parameters;
  admission admits channels/filters/connections; halves disjoint.
- Cross-surface groups (holdout): 128 family×shape-group units
  (16×8), each rendered on all 4 surfaces with identical underlying
  truth parameters except surface rendering; group id =
  family/shape/replicate. Bar 9 counts groups, not cases.
- Durations: multiset [6,8,8,10] s per shape, identical across
  families, surfaces, halves (slot duration fixed by shape index).
  Sample rate 44100 Hz stereo WAV (mono content duplicated only where
  family truth says mono; stereo truth recorded per case).
- Excluded cases (generator defect criteria §6) are scored as misses
  in every denominator, no replacement draws. Excluded >20/512
  holdout = generator failure verdict (bar 11).

## 2. Seed derivation (after manifest hash + owner seed only)

`sha256(manifest_sha256 || owner_seed || half || family || surface ||
shape || replicate || draw_index)` → uniform draws in declared ranges.
draw_index starts 0 and increments only for the planted-subset
derivations in §7, never for replacement. Ear cases: derivation
`sha256(manifest_sha256 || owner_seed || "ear" || family)` selects the
holdout shape-group whose A/B pair is used, one per family, narration
hashed before listening. No seed = no draw; no redraw; seed-searching
forbidden (destroys proof).

## 3. Families: truth, shapes, mechanism ranges

Mechanism dimension is the defining physical quantity; sweep and
holdout ranges are disjoint with a declared gap (extrapolation), so
calibration cannot memorize the holdout zone. Secondary parameters
(levels, exact frequencies inside family band, phases) uniform in the
secondary ranges, same both halves. Ground truth recorded per case:
family, shape, mechanism value, onset times (s), flow direction
(up/down/none/step-sign sequence), core gain dB, bed gain dB, layer
count, stereo truth, surface parameters.

| # | family | shapes (4) | mechanism | sweep | holdout |
|---|---|---|---|---|---|
|1|machine-cycle|hum+pulse, motor wobble, cycle clicks+hum, load cycle|cycle jitter %|0.3–1.2|1.8–3.5|
|2|sustained-pad|chord drift, swell pad, harmonic drift, slow tremolo pad|sweep rate cents/s|5–25|35–70|
|3|stepped|step up, step down, step harmonics, step bass|step rate /s|1.5–3.5|4.5–7|
|4|swept|sweep up, sweep down, siren slow, glide harmonics|sweep extent oct|0.4–0.9|1.1–1.8|
|5|bark one-body|single burst train, double burst, descending bursts, breath bursts|burst duration s|0.15–0.40|0.50–0.95|
|6|layered two-body|voice-like+bed, tone+machine, two trains, pitched+noise layer|bed level rel dB|−30…−22|−20…−12|
|7|sparse-silence|sparse clicks, sparse tones, sparse pops, sparse hits (room tone bed)|room tone dBFS|−58…−50|−47…−40|
|8|sparse-padded/event-bed|padded clicks, padded tones (shape A); rain-bed drops, frying-bed pops (shape B)|padding fraction (A) / bed rel dB (B)|A 0.30–0.50, B −28…−21|A 0.60–0.85, B −19…−11|
|9|voice-glide|formant glide phrase, pitch+formant glide, syllabic glide, breathy glide|formant excursion ratio|1.30–1.70|1.10–1.22|
|10|static-hum|mains hum, harmonic hum, hum+slow AM, hum+room|formant excursion ratio|1.00–1.03|1.00–1.03 (same; defining absence)|
|11|clap/drum percussive|clap train, drum hits, pitched hits fast decay, click train|event rate /s|1.2–2.8|3.4–5.5|
|12|pitched bass-rhythmic|bass pulse, bass tone repeat, bass hum pulse, bass riff|bass f0 Hz|50–85|92–135|
|13|noise bed|pink bed, brown bed, bright bed, bandpassed bed|bed centroid Hz|700–1800|2400–4800|
|14|tonal-high chirp|chirp up, chirp down, chirp train, high glide|centre freq Hz|2600–4200|4600–6800|
|15|true mixed many-body|3 trains, voice+machine+bed, 2 pitched+noise, dense layers|rate ratio nearest pair|1.35–1.70|1.06–1.28|
|16|single dense body|dense harmonics one f0, dense chord one envelope, dense bass body, dense reed body|partial count|24–48|56–96|

Family 8 shapes balanced 50/50 padded vs event-bed within family
(card §4). Family 10 holdout range intentionally identical: the
defining truth is absence of movement; extrapolation there would
change the family definition, declared here pre-draw.
Secondary ranges (both halves): core level −20…−8 dBFS peak-normalised
per case to −3 dBFS ceiling; bed level relative −34…−10 dB where a
bed exists; f0 inside family band; stereo balance −0.6…0.6 where
stereo truth; onset jitter ≤2% except family 1 mechanism.

## 4. Surfaces (crossed with family, never confounded)

Every family×shape-group appears on every surface; surface parameters
disjoint sweep/holdout, not catastrophic (card S3):

- **clean:** no added bed/reverb/codec; gain only.
- **room:** exponential-decay noise IR convolution; sweep RT60
  0.25–0.55 s, wet −20…−14 dB; holdout RT60 0.70–1.10 s, wet
  −13…−8 dB.
- **padded-codec:** digital padding spans inserted at head/tail/gaps
  (fraction sweep 0.10–0.25, holdout 0.32–0.50 of duration) + AAC/MP3
  encode-decode round trip (sweep 128–192 kbps, holdout 64–96 kbps),
  encoder named in truth; padding spans recorded.
- **lossy:** encode-decode only, sweep 96–128 kbps + lowpass
  14–16 kHz, holdout 48–80 kbps + lowpass 9–12 kHz.

Surface truth (type + parameters + padding spans) recorded; surface
estimate channel may use decoder/discards/band-edge/padding inputs
only (§2D.7 independence from balance estimator).

## 5. Truth fields per case (generator output, sealed with predictions)

`case_id, half, family, shape, replicate, surface, duration_sec,
mechanism_value, onset_times_sec[], flow_direction, step_signs[],
core_gain_db, bed_gain_db, layer_count, stereo_truth, surface_params,
padding_spans[], planted_flags{inversion, wrong_story,
invented_movement}`. Truth sealed by hash before scoring each half;
predictions sealed before truth comparison.

## 6. Exclusion criteria (pre-registered; excluded = miss)

Synthesis peak >−1 dBFS after normalisation; duration mismatch
>0.05 s; NaN/exception; silent render (peak ≤−60 dBFS) outside
padding spans; codec round-trip failure. No other exclusion reason
may be invented after draw.

## 7. Planted subsets (declared derivations, numeric)

- **Planted inversion (sweep, bar 5 gate):** every calibration+
  admission case also rendered with core/bed gains swapped ±6 dB
  (truth direction recorded); detection direction ≥80% required
  before holdout balance bar counts. Renders are sweep-side only.
- **Planted wrong-story (holdout, bar 8):** derivation selects 128
  holdout cases (stratified 8/family) where a wrong story is planted
  into the arbiter; demotion ≥80%, false demotion on unplanted
  ≤15%.
- **Invented-movement (holdout, bar 6):** derivation selects 128
  holdout cases from static families (2,10,13,16; 32 each) rendered
  with planted movement mismatch in reconstruction; flag ≥80%.

## 8. Input production — owner-approved 90x fast path

Producer execution is Rust for all three producers, built once in
release mode from the exact producer trees named in MANIFEST.json.
Release-binary hashes and build commands are recorded and checked
before the first draw; a source or binary mismatch stops the
programme for report, never a silent substitution.

- **Comparators A and B: naming-only.** Each produces only its naming
  label, confidence, and naming features/provenance — the only scored
  comparator output. Their full analysis JSON, `.ttp`, `.ttml`,
  stereo, fingerprint, and evidence outputs are not produced, not
  consumed, and not scored. Comparator naming never feeds sub-tool
  channels; labels are sealed separately per case.
- **Candidate C: needed bundle only.** Rust core, `--connections=all`,
  naming, stereo, fingerprint, `.ttp` encode, and `.ttml` ml-export.
  The evidence ministry is dropped: not produced and not consumed by
  the sub-tool, filters, arbiter, or scoring. NPC rebuild is from the
  candidate `.ttp`; re-analysis of the rebuilt wav is Rust core +
  naming only.
- **Semantic parity, not byte parity.** Consumed fields must match the
  Python oracle semantics demonstrated on the declared smoke fixture:
  connections object, naming values, stereo, fingerprint, and picture
  rows identical; `.ttp` decoded NPC wav bit-identical; `.ttml`
  tensor payload bit-identical given the same analysis JSON. Allowed
  differences are only non-consumed representation details: `.ttp` /
  `.ttml` file bytes (compression/header formatting), melody
  frame-count/method strings, and evidence method/line strings
  (evidence is dropped in any case). A mismatch in any consumed field,
  or a producer exception, is a producer-compliance failure:
  stop-and-report incomplete. No silent Python fallback, no accepted
  approximate substitute, no denominator shrink.
- **Hashing:** every produced input file (wav, candidate JSON, `.ttp`,
  `.ttml`, rebuilt wav, re-analysis JSON, comparator naming JSON) is
  SHA-256 hashed with producer label recorded per case; inputs are
  never mixed across producers. Absence of comparator full outputs
  and candidate evidence is by this amendment, declared in every
  per-case record, never treated as UNKNOWN evidence.
- **Runtime:** benchmark basis is 1.86 s producer time on the 4 s
  smoke glide (90x vs the 168 s Python full-flags path), scaled to
  ≈3.72 s per average 8 s case and ≈1.1 h producer time for 1024
  cases; sub-tool/filter time is not in that estimate. Caps in
  MANIFEST.json: **30 s/case, 8 h total programme wall (including
  learned-filter training, itself capped at 2 h), 2 GB/process**,
  checkpoint per case, resume without redraw. Exceedance =
  stop-and-report incomplete, never redraw, shrink denominators, or
  drop arms silently. The caps are ceilings with headroom for the
  unbuilt sub-tool/filters, not the estimate.

Bars 1–14, denominators, ranges, and scoring are unchanged by this
fast path; only producer execution and non-scored outputs change.

## 9. What this spec does not authorize

No generation, draw, tuning, sub-tool code, or repo change. Stage 1
(generator + sub-tool build) starts only after owner seed gate:
amended manifest hash shown → owner approves hash → owner gives one
seed.

## 10. Amendment 2026-12-16 — 700x bundle + frame ruling (manifest v3)

Owner ruling: "Build 700x bundle + frame ruling". Producer execution
is now the single-process Rust bundle in `bundle/` (report
`BUNDLE-REPORT.md`): one owned decode per case, shared views,
candidate C core+connections+naming+stereo+fingerprint+.ttp+.ttml,
comparators A/B naming-only from the same process, NPC rebuild from
quantized .ttp round-trip, re-analysis core+naming. Execution form:
2 worker processes, batch mode (chunk of cases per process).
Binary built `RUSTFLAGS="-C target-cpu=native" cargo build --release`
(CPU-specific bound; rebuild + rehash on other hardware). Binary and
source-tree sha256 recorded in MANIFEST.json; mismatch before first
draw = stop-and-report.

Frozen .ttp frame-choice rule per 1 s block (mono mix): long only if
spectral flux <= 0.01 AND envelope CV <= 0.35 AND power centroid
<= 250 Hz; short otherwise; chosen config only, no trial decode.
Agreement: smoke 16/16 blocks, declared synthetic fixtures 38/40;
smoke reconstruction SNR identical to trial-decoding reference.
Semantic changes declared: frame rule, NPC gain from quantized
decode, .ttml confidence tensor absent (evidence dropped v2).

Measured producer actual: 798 ms CPU per average 8 s case warm
batch, ~10 min wall per 1,024 cases with 2 workers (~570x wall vs
168 s/4 s Python full-flags baseline; 700x projection not reached,
reported in BUNDLE-REPORT.md). Caps in MANIFEST.json v3: **10 s/case
wall, 4 h total programme wall (learned training cap 2 h within
total), 2 GB/process, 2 workers**, checkpoint per case, resume
without redraw, exceedance = stop-and-report incomplete.
Bars, denominators, families, ranges, surfaces, scoring unchanged.
Previous manifest sha256
`7fb891944aeaac1860eb3f857be01e28f6db5fd1562cfc2e95e1947417eb95ea`.

## 11. Amendment 2026-12-16 — PLR inventions (manifest v4)

Owner approved: "Amend inventions, rehash manifest", from
`PLR-THINKING-AUDIT.md` (quality-adjusted throughput, P+L+R,
Amdahl serial fines). Exact/cache/declare only; bars,
denominators, families, ranges, surfaces, scoring unchanged;
caps unchanged (10 s/case, 4 h total, learned cap 2 h within,
2 GB/process, 2 workers). Previous manifest sha256
`4e28345e83858abb2db85f01f46fa31fc857f440c9997d7d8c602cecdbd2f373`.

- **Planted forms declared.** Planted inversion (512 sweep
  renders): core-only producer form — bundle decode to mono16 +
  core JSON only (picture/balance/filter picture inputs); no
  connections/naming/stereo/fingerprint/.ttp/.ttml/NPC/
  comparators. Core JSON byte-identical to full-bundle core
  (smoke parity before first draw); any consumed filter feature
  absent from core form ⇒ full bundle form for that arm's
  planted check, declared per case, never UNKNOWN substitution.
  Invented-movement (128 holdout): full candidate bundle form
  identical to main cases; A/B naming not consumed/scored for
  planted subset. Wrong-story (128 holdout): arbiter-level only,
  no extra render/producer.
- **Channel-value cache exact.** Channels computed once per case,
  cached tensors + coverage/unknown masks, key =
  sha256(input hashes + channel code hash + theta hash).
  Admission/ablation/filter/arbiter read cache on exact key
  match only; permutation ablation = index shuffle of cached
  values (seed derivation in manifest), identical to recomputed
  permutation.
- **Generator stem sharing / codec batching where exact.**
  Cross-surface group synthesizes core/bed stems once, surfaces
  branch; planted inversion = gain-swap remix of retained
  pre-normalisation stems + same surface rendering; final
  normalisation unchanged. Room exact only identical IR/wet, no
  intermediate clipping/normalisation. Codec nonlinear: remix
  re-encoded; batch invocation only if byte-identical to
  separate invocations verified on declared smoke, else separate
  invocations. Stem-shared render must match independent render
  on smoke (sample-exact clean/room, byte-exact codec) or stem
  sharing disabled, deviation reported. Noise never reused
  across groups.
- **Numeric learned-training budget.** Adam lr 0.001, batch 256
  windows, max 300 epochs, early-stop patience 30 epochs,
  restore best-validation weights, deterministic seed derivation
  sha256(manifest_sha256||owner_seed||'learned-init').
  Calibration-half only, train once, weights frozen before
  admission — unchanged.
- **Sealed holdout overlap pipeline.** Holdout generation/
  production may overlap calibration/admission, hashed and
  sealed, never opened/inspected/scored/tuned on before probe
  gate passes; probe stop ⇒ sealed holdout discarded unspent,
  never reused; waste accepted; seal/access logged.
- **Lazy jurisdiction.** Required defining channels first;
  common channels only if min-gate/tie/arbiter needs them;
  full-vs-lazy equality verified on admission half before
  holdout scoring; mismatch ⇒ full computation, deviation
  reported.
- **Quality-adjusted reporting.** Per-stage wall+CPU, S_P, S_L,
  S_R, programme wall incl/excl ear, S_Q = S_time × (Q_new/Q_old),
  Q = bars 1–14 + ear; Q_old never ran ⇒ S_Q UNKNOWN unless
  defined before draw. Producer ratio (~570x) never reported as
  programme ratio (audit estimate ~165–230x machine end-to-end).
