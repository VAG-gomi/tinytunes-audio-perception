# TinyTunes speed ideas — metric mathematics scan of all your repos
Date: 2026-12-09. Read-only scan, six leaf agents, no code changed, no push.
Baseline: Kun Faya Kun, 470.5 s, 1,882 windows, 10.2 s total. For 120 s: Goertzel ~2.3 s of 4.5 s, RMS sum() ~0.9 s, ffmpeg decode ~1 s per 120 s.

## Plain-English summary
There is no ready-made fast audio maths hiding in your repos. No repo contains FFT, Goertzel, or any audio/DSP code. What your repos do contain are patterns, and two of those patterns are real, exact, and worth doing. The biggest possible gain is a different kind of idea — measure the expensive bands only where the sound actually changes — but that one trades exactness for speed, so it needs your ruling before anyone builds it. Everything else is either tiny, or breaks the stdlib-only rule, or was already tested and rejected.

What "metric mathematics" turned out to mean here: in your textbook repo, a metric is a distance — scalar d(x,y) = |x−y|, and for vectors, Euclidean distance ||u−v||, dot product, and cosine similarity. That maths cannot speed up Goertzel by itself — it adds a comparison on top of Goertzel, which still has to run to produce the numbers being compared. Its real use in TinyTunes is twofold: (1) use the distance between one window and the next to decide when a full measurement is worth doing (Idea 3), and (2) use a distance — max |ΔdB| across windows — as the yardstick for proving any speedup lost nothing.

Caution: the 120 s profile does not scale linearly to the full file (4.5 s × 470/120 ≈ 17.6 s, but the real total is 10.2 s — the profile itself adds overhead), so all time shares are approximate; re-time on the full Kun file before building anything.

## Top 5 ideas, ranked

### 1. Fuse the RMS pass into the first Goertzel pass — exact, ~20% saving
- Source: `~/workspace/image-reader-rust/src/main.rs` (single-pass accumulation) and `~/workspace/image-reader/reader.py` (the slow version: a separate sum() pass per channel).
- Mechanism: right now each 0.25 s window is walked many times — once to add up the squares for RMS loudness, then once per frequency (12 times) for Goertzel. Walk it once for the first frequency and add up the squares at the same time. The RMS number comes out of that first walk, free.
- What changes: the per-window loop only; no change to windows, frequencies, schema, or outputs.
- Expected effect: the RMS sum() costs ~0.9 s per 120 s (~20% of profiled time). Removing that separate pass should save roughly that share — of the order of 2 s on the full Kun file. Largest exact saving found.
- What could go wrong: nothing, if the squares are added in the same sample order as now — then the sum is bit-identical.
- Verification: run baseline vs. fused on Kun; compare all 1,882 windows' RMS and all 12 band powers; expect 0 differing windows.
- Muse's check (2026-12-09, after the scan): confirmed against the actual TinyTunes code — RMS really is a separate `sum(sample*sample ...)` pass in `analyze_audio`, before `_band_balance`, and each `_goertzel_power` call loops over the samples separately. So this idea is real, not dead.

### 2. Precompute the Goertzel trig coefficients once — exact, tiny but free
- Source: `~/workspace/qgrim-clean/QGRIM_ENGINE.py:67-69` — `PHASE_LUT`, used at lines 483 and 534; same hoisting in `_hadamard` and `_ry_gate`.
- Mechanism: Goertzel needs `2·cos(2πf/16000)` for each of the 12 frequencies. Compute the 12 numbers once at the start and look them up.
- What changes: a 12-entry table computed once; the recurrence itself is untouched.
- Expected effect: small — the cosines are 1,882 × 12 calls against ~90 million recurrence steps, likely well under 0.1 s on Kun. Free, but do not expect a big number.
- What could go wrong: nothing, if the table uses the identical formula — error bound exactly zero.
- Verification: Kun comparison, expect 0 differing windows.
- Muse's check: confirmed — `_goertzel_power` recomputes `omega` and the coefficient on every call, so the table is real, just small.

### 3. Trust-weighted adaptive measurement — the biggest gain, but it is not exact
- Source: `VAG-gomi/time-based-mind-model`, `nn/trust_replay.py` (trust = |TD-error| + ε, sample with probability ∝ trust^α, α=0.6), `layer15_trust_train.py`, `trust_replay_fast.py` (~3.2× measured vs. the naive buffer in `decisions_trust15.md`).
- Mechanism: spend the expensive measurement only where the sound is "surprising". Every window already gets a cheap RMS. Add a cheap 1–2 frequency probe; run the full 12-frequency Goertzel only when the RMS or the probe power has changed enough from the previous window; otherwise carry the previous window's band balance forward.
- What changes: a cheap probe + a threshold rule + carry-forward for steady windows. Onset/tempo/energy logic downstream is unchanged.
- Expected effect: the largest of any idea here — Goertzel is about half the time, and in steady passages most windows are near-identical to their neighbours. No measured number exists for TinyTunes; the 3.2× in the source repo is for a different (numpy) problem and must not be quoted as a TinyTunes gain.
- What could go wrong: a bass→treble swap at constant RMS and constant probe power would be missed entirely. There is no exact error bound on the unprobed bands — only an empirical one, measured after the fact. This sits on the boundary of the already-rejected "measure bands less often" class; it differs only in being adaptive/thresholded rather than uniform. Needs an explicit owner ruling before any work.
- Verification: run full vs. adaptive on Kun; report (a) count of windows whose bands differ at all, (b) max per-window band error in dB and which window, (c) whether summary, onset list, tempo, and energy labels change. The pass bar (e.g. max band error ≤ 0.5 dB and zero onset/tempo changes) must be set before running, not after seeing results.

### 4. Port the hot loop to Rust — measured precedent, but breaks stdlib-only
- Source: `~/workspace/image-reader-rust/src/main.rs` and `Cargo.toml`; timing in `~/workspace/image-work/CAMERA-PRODUCT-ALL-FINDINGS-2026-11-13.md:51` — "Rust v2 matches Python on core numbers; 3 images in 0.698 s vs ~6 s" (~8.6×). Python side: `~/workspace/image-reader/reader.py`.
- Mechanism: the Python reader loops over every pixel in interpreted Python; the Rust rewrite does the same maths in a compiled native loop. No parallelism, no SIMD, no algorithmic change — the speedup comes purely from removing per-element interpreter overhead. TinyTunes has the same shape.
- What changes: a small Rust helper (or Rust CLI reading the same ffmpeg PCM stream and emitting the same schema-v1 JSON) for the Goertzel + RMS loop only; ffmpeg decode unchanged.
- Expected effect: several × on the Goertzel+RMS portion, so the full Kun run could fall from 10.2 s to roughly 5–6 s. The only idea with a measured precedent of that size.
- What could go wrong: it breaks the stdlib-only Python constraint — needs a compiled binary, a Rust toolchain at build time, and a distribution story. Ports also drift: in the precedent, core numbers matched but dominant-colour lists did not match, because the two sides bucketed colours differently. A TinyTunes port would need the recurrence, RMS, dB conversion, and rounding reproduced exactly.
- Error bound: zero, if the Rust code does the same operations in the same order in f64. Any deviation must be stated as max |ΔdB| per band.
- Verification: run the Rust candidate on Kun; diff all 1,882 windows' RMS, all 12 Goertzel powers, bass/mid/treble, onsets, tempo, and energy sections; count differing windows.
- Note: `rust-ts-calculator-vectormind` itself contains no vector maths despite the name (`engine/src/lib.rs` is scalar add/sub/mul/div/pow/sqrt on f64) — the Rust precedent comes from image-reader-rust, not the calculator.
- Needs an owner decision first: is a compiled helper acceptable at all?

### 5. Pre-state the verification for every candidate — no speedup, makes the work better
- Source (several, method-only): `VAG-gomi/dev-lpair-diagnostic-evidence`, `spec/DEV-LPAIR-DIAG-SPEC-001.md:160` (M-K5) — a distance and threshold must be defined before collection; `VAG-gomi/grimchess-version-examination`, `COMPUTATION_METHOD.md` + `scripts/compare_pinned.py` — pin inputs to exact commits, every file by path + size + SHA-256, statuses BYTE-IDENTICAL / ADDED / REMOVED / MODIFIED; `VAG-gomi/pymon-witness`, `resources/method/performance-engine.md` §F3/F5/F7 — every test set must contain negative cases, and the suite run against a deliberately rule-ignoring baseline must score near-zero; `VAG-gomi/PROTOCOL_SINGULARITY-`, `multi-run benchmark.py` — report mean/min/max/std over repeated runs, not one lucky timing; `VAG-gomi/trilogy` family, LHE ledger and common random numbers — commit the prediction before the outcome, share the identical input stream between baseline and variant.
- Mechanism: before testing any speedup, write down (a) the exact distance you will compare with — e.g. max |ΔdB| across the 12 Goertzel powers per window, (b) the pass threshold, and (c) the pinned input (Kun Faya Kun file hash + current output JSON). Then run the differ against a deliberately-wrong variant first (e.g. windows shifted by one) and confirm it actually flags it. Time every candidate several times and report the spread.
- What changes: nothing in the tool — only how speed claims are judged.
- Expected effect: zero speedup, but it is what makes Ideas 1–4 trustworthy instead of "looks faster on one run". Cost is negligible.

## Ideas considered and rejected
- Fixed-point Q4.12 quantisation (QGRIM, `QGRIM_ENGINE.py:386-394`): cheap in FPGA hardware, extra round()+clamp work in CPython — expected slower, adds error (~8e-4), no clean bound over 4,000 steps. Rejected.
- Numpy DFT-matrix speedup: 0.27 s vs 1.68 s for 400 windows, identical bands — about 6× on Goertzel. Owner said without numpy, so not proposed; recorded only so it is not re-discovered as new.
- Single-pass / running Goertzel across the whole file (CFHM recursive-decay analogue, `cfhm-software/src/cfhm/model.py`): same total work regrouped, and it leaks the previous window's tail unless reset — resetting makes it identical to current code. Rejected.
- Low-rank factorization, compute 2–3 frequencies, infer the rest (MAF, `maf-software/src/maf/model.py`): no audio basis for a fixed linear combination; error would have to be measured empirically. Rejected as speculation.
- Affine interpolation of skipped windows (textbook Order 8, `order8_affine_rule.py`): band power over time is not affine; error unbounded, worst at transients/onsets. Rejected.
- Lookup / cache of window results (textbook Orders 6–7): audio windows essentially never repeat exactly; any cheap key still requires Goertzel to produce the band vector being cached — circular. Expected hit rate ~0. Rejected.
- Multiprocessing Pool over windows: 2.03 s → 1.92 s for 120 s; sending 4,000 floats per window between processes costs almost as much as measuring them. Rejected.
- Downsampled proxy (image-reader): decimate before Goertzel changes the frequencies measured — aliasing. Rejected.
- Measuring bands less often, uniformly: no new evidence in any repo; the adaptive variant is Idea 3 and is the only form that might escape the rejection, subject to owner ruling.

## Honourable mentions (better, not faster)
- Clean-gap-only tempo (time-based-mind-model, `nn/wrapper.py`, `ScheduleModel`): exclude gaps where a missed onset is plausible (gap ≈ 2× the running median) and take the median over clean gaps only. More robust tempo, no speed gain. Risk: discarding genuine tempo-change gaps. Verify: onset list unchanged; compare tempo on Kun (currently 60 BPM).
- Stratified preview mode (time-based-mind-model, `trust_replay_fast.py`): an optional preview analysing one window per equal time segment and reporting approximate summary stats, with the exact full run as reference. Cheaper approximate mode, does not speed up the exact pipeline.
- Sufficient statistics + batch refit (LHE, `lhe-software/src/lhe/acquisition.py`): gain comes entirely from numpy broadcasting; in pure-Python loops the same algebra would be slower. Zero transfer under stdlib-only — recorded, not proposed.

## Repo-by-repo coverage (summary)
Read, with relevant idea or none: textbook-grounded-mathematical-capability-construction (scalar metric, vector norm/dot/cosine; affine interpolation rejected); time-based-mind-model (Idea 3, loop interchange, clean-gap tempo, stratified preview); universal-learning-model-template (method only, spike profiling); QGRIM_-ENGINE-.PY (Idea 2, trig LUT); QGRIM-RECORD (no new idea); msve-project (none — matrices are documentation tables, vectors are SHA-256 fixtures); msve-engine-prototype (none — Z3 checker, exhaustive search); trilogy, trilogy-toolkit (none); cfhm-software (recursive decay, rejected); maf-software (low-rank, rejected); lhe-software (sufficient statistics, numpy-only; verification method); pep-v5-creative-reasoning (none); soul (none, text only); pymon-witness (verification method, Idea 5); pymon-witness-soul-integration (none); pymon-witness-old (none, empty); reciter-build-forensic-repository (none, zero FFT hits); grimchess-f1-forensic / grimchess-research-archive / grimchess-old-forensic (verification method only); grimchess-version-examination (verification method, pinned SHA-256); rust-ts-calculator-vectormind (none — scalar f64 calculator, no vector maths); dev-lpair-diagnostic-evidence (verification method, Idea 5); PROTOCOL_SINGULARITY- (repeat timing, Idea 5); UNIFIED-ROBUST-CODER-PROTOCOL-v4.0- (none, placeholder tests); Instruction-Protocol-Engineering-Training-SystemV1 (none); Instruction-Protocol-Engineering-Training-System-V1 private (could not access, diskUsage 0); Master-Teacher (empty repo); core_neuron_progression_history.md. (effectively empty, README only); image-reader local (downsampled proxy rejected; separate passes = Idea 1 contrast); image-reader-rust local (Ideas 1 and 4).
Not read: `~/workspace/tinytunes-audio-perception` itself (per task — Ideas 1 and 2 were checked by Muse afterwards against the actual code); a handful of spec/prose files in MAF and the textbook repo's test/report/OCR directories, none of which any leaf found to contain DSP content.
