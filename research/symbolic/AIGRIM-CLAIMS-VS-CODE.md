# Aigrim claims vs code — how it can help TinyTunes, and modify-after-download plan

Repo read: `~/workspace/aigrim-fresh`, origin `https://github.com/VAG-gomi/aigrim.git`,
HEAD `ef2e2bd` (v0.4.0). Earlier audit was HEAD `804cb49` (v0.2.0); this pass
re-reads README/CHANGELOG claims against v0.4.0 code and re-runs the shipped
examples/tests locally. No TinyTunes integration, no TinyTunes training.

## Verdict in one line

The small claims are real (deterministic toy ML primitives that learn their
synthetic tasks); the big claims (2414x–20000x retrain, DistilGPT-2 dial,
"fastest", "provable") are cosmetic or non-reproducible from the repo as
shipped. For TinyTunes, Aigrim is a pattern donor — sweep discipline,
gradient-checking, tiny owned softmax/Adam, attention-over-units sketch,
weight-interpolation idea — not an engine to import. Yes: download, then
modify; the modify list below is exactly where claims fail.

## Claim by claim

### Proven (re-ran locally, this machine)

- **Deterministic seeded training, same seed same result** — `rng` xorshift
  `src/aigrim.js:3-6`; `npm test` determinism gate passes, identical loss.
  Bound: same-runtime determinism only. Transcendental float functions can
  differ across platforms; sweep `ms` timing is not deterministic; xorshift
  seed quality is weak. "Provable" is cosmetic — no proof artifact exists.
- **MLP/DeepMLP/SoftmaxMLP/Regressor/BigramLM learn** — test: xor/moons/
  circles accuracy 1.000, spiral 0.700 (bar 0.65); blobs 1.000; sin(x)
  regression MSE 0.00185; bigram generates. All train-set accuracy on
  synthetic 2-D data; no held-out evaluation anywhere in the APIs.
  Every classifier hard-codes 2 inputs (`x[0]`, `x[1]`, `src/aigrim.js:18-125`).
- **CNN shapes 100%** — `examples/cnn.mjs` accuracy 1. But kernels are fixed
  hand-set edge detectors (`cnnFeatures`, `src/aigrim.js:348-355`) summed to
  2 features; nothing learned in the conv layer, train-set only.
- **Analytic attention backprop, gradchecked** — independently re-checked
  here: analytic vs central finite-difference max relative error 0.0062
  (worst element gradient ~1e-8, i.e. numerical noise floor). Real.
  Transformer example: analytic train loss 2.306 -> 0.0096 vs numerical
  full train 2.306 -> 0.924. "~100x faster" (old commit message) is not
  timed in-repo; analytic-vs-numerical speedup is plausible by construction
  (1 backward vs 2×params forwards) but unmeasured as shipped.
- **Parallel sweep, deterministic merge** — `src/sweep.mjs:4-19` merges by
  config index; example re-ran: 1 worker 5789 ms, 2 workers 4412 ms,
  4 workers 4312 ms (1.34x at 4 workers on this machine), identical best
  config. Worker only trains 2-D MLP on synthetic datasets
  (`src/sweep-worker.mjs:3-8`); no seed/config/hash/failure recording
  beyond config+result+ms.
- **WeightSpace operations exist** — interpolate/taskVector/applyVector/
  merge/prune/quantize are plain correct array arithmetic
  (`src/aigrim.js:446-496`); `limits`/`safeApply` clamp alpha by tier
  (`500-511`, verified clamp 3 -> 0.75 for medium). The tier numbers are
  hard-coded constants with a comment citing measurements not in the repo.
- **Python xor/moons 100%** — re-ran, accuracy 1.0 both. But "bindings" is
  cosmetic: `python/aigrim.py` is a separate 44-line copy with Python
  `random`, different RNG stream — cross-language identical results are
  false by construction.
- **No dependencies, Node 18+** — true for JS entry. CI runs only
  `npm test` + datatypes + optimizers examples.

### Cosmetic / fails from a fresh clone

- **"Detention-native AI learning engine", "fastest for learning/small-medium
  nets/browser-edge"** — no comparator benchmark in repo; `benchmark()`
  measures only its own moons training samples/sec (385k here). "Fastest"
  is unmeasured. Browser-edge is half-true: core JS is dependency-free,
  but sweep uses Node `worker_threads` (not browser), WebGPU needs a
  browser, WASM is not loaded by the package.
- **2414x / 4976x / 2000x–20000x retrain** — not reproducible from the repo:
  `examples/gpt2-aigrim-retrain.mjs:4-5` reads absolute local paths
  `/home/hatch/workspace/slm/...` that do not exist in a clone (verified
  absent here). Even where it ran: TinyTransformer is vocab 50257 × d=2,
  single attention head, no positional encoding/LayerNorm/FFN/multi-layer
  (`src/aigrim.js:232-258`) — GPT-2 weights cannot load into that shape
  intact; baseline PPL 50274 ≈ vocab size = effectively untrained head.
  Train corpus is 6 sentences over ~15 words; the 7-token test sentence's
  words all appear in training. The ratio measures memorising a 15-word
  detention vocabulary from a random-head baseline, not LM improvement.
  "Held-out" is technically a different sentence, practically same words.
- **DistilGPT-2 medium-model dial (181x both-better, collapse alpha 3)** —
  no DistilGPT-2 code, weights, or measurement script in the repo at all
  (grep: README/CHANGELOG/comments only). Unverifiable as shipped;
  `WeightSpace.limits` tiers rest on it.
- **WASM ~2.2–2.9x identical accuracy** — Rust core is moons-only
  (`wasm/src/lib.rs:8-66`), mutable static result, not built/loaded/tested
  in CI, excluded from published package files. Speed claim unmeasured
  in-repo; "identical" would need same RNG sequence proof — generators
  look aligned but no parity test exists.
- **WebGPU matmul** — naive kernel, no tiling/shared memory, device+
  pipeline created per call, buffers never destroyed (`src/webgpu.js:26-59`);
  "CPU fallback identical" is float32-vs-float64, not bit-identical.
  Not used by any model/example/CI.
- **Adam as speed story** — own example refutes it on these tasks:
  epochs-to-99% SGD 5/1/3 vs Adam 84/11/25 (moons/xor/circles).
  Adam exists and works; it is not faster here.
- **API/type surface** — `docs/API.md` and `src/aigrim.d.ts` omit attention,
  TinyTransformer, CNN, WeightSpace, trainAdam; d.ts wrongly declares
  `DeepMLP extends MLP`. Package `files` excludes python/wasm/examples/
  tests/docs, so published package ≠ repo claims.

## How it can help TinyTunes (mapped)

1. **Speed / sweep** — the index-merged worker sweep is the right shape for
   parallel calibration/fixture/programme sweeps, after adding what
   TinyTunes law requires: config+seed+producer-hash recording, failure
   capture per config, all-results reporting (no best-only). Measured
   1.34x at 4 workers here — useful, not 700x. WASM/WebGPU routes are
   sketches; TinyTunes' Rust bundle already beats this surface.
2. **Attention** — causal single-head attention + verified analytic
   gradients is a readable reference for a future sequence organ over
   TinyTunes unit tokens / picture frames. Needs positional/time encoding,
   continuous feature embeddings (not token IDs), masks, UNKNOWN, and
   ear-grounded labels before it means anything for bark/bass grammar.
   The gradient-check discipline itself is directly borrowable now.
3. **Edge / browser** — dependency-free JS primitives could run a tiny
   owned classifier in the TinyTunes app/web surface later; today input
   dim is hard-coded 2, so nothing consumes TinyTunes features yet.
4. **Mini-AI reference** — SoftmaxMLP/Adam/manual backprop patterns for a
   tiny owned classifier over picture/displacement features, after
   generalization + validation split + calibration + UNKNOWN/abstention +
   serialization. Probabilities today are uncalibrated; train accuracy
   only — importing as-is would repeat the naming-before-grounding mistake.
5. **WeightSpace idea** — interpolate/task-vector/merge between two
   TinyTunes specialist models, prune/quantize for `.ttml` size, and
   `safeApply`-style clamped dials are genuinely interesting patterns.
   The tier limits must be re-measured on TinyTunes models; Aigrim's
   constants carry no authority. Quantize here is per-matrix int8 grid,
   returns floats (no actual byte packing) — idea only.
6. **Determinism habit** — seeded everything + determinism gate in tests
   matches TinyTunes manifest/seed discipline; borrow the gate, keep
   TinyTunes' stronger hash-chain.

Cannot help directly: naming truth, confidence/proof, fingerprint
identity, grammar grounding, ear verification, universality. No audio,
features, real classes, mixture, UNKNOWN, calibration, or held-out
protocol exists in the code.

## Modify after downloading — yes, this is the path

Download/fork locally (already at `~/workspace/aigrim-fresh`), modify in
the copy, never trust README numbers. Modification plan, in order:

1. **Claim hygiene first**: README numbers labelled measured-here /
   measured-elsewhere / projection; delete or re-measure 2414x–20000x and
   DistilGPT-2 sections; remove absolute paths from examples or ship the
   weight-conversion script + data provenance.
2. **Generalize input dimension** (MLP/DeepMLP/SoftmaxMLP/AdamMLP:
   `inputDim` parameter, feature-vector interface) — the single change
   that makes it TinyTunes-consumable. Add input validation (wrong length
   currently silently ignored / NaN; empty data divides by zero).
3. **Held-out protocol**: train/validation/test split in APIs, report
   held-out accuracy + calibration (ECE) + UNKNOWN/abstention option;
   stop reporting train accuracy as the headline.
4. **Tests for the untested surface**: gradcheck test in CI, Softmax,
   Adam, WeightSpace arithmetic + clamp, sweep determinism (same results
   1 vs 4 workers), CNN features. Fix d.ts (DeepMLP inheritance, missing
   exports) and API doc.
5. **Sweep hardening**: record seed/config/producer hash/failures; worker
   task pluggable beyond synthetic MLP; error propagation per config.
6. **Attention organ prep**: positional/time encoding, continuous-input
   embeddings, multi-head optional, masks — only under a TinyTunes card
   with ear-grounded labels, not as generic "transformer" upgrade.
7. **WASM/WebGPU**: either generalize + parity-test + CI-build, or demote
   to experiments folder. WebGPU: buffer destroy, pipeline cache, tiling
   before any speed claim. Python: rename to "Python port" or make true
   bindings with parity test.
8. **WeightSpace**: shape validation, real int8 packing with byte counts,
   limits re-measured per model family before any safety claim.

Each adoption into TinyTunes still needs its own card, held-out/ear bars,
calibration/UNKNOWN, and comparator vs current ensemble/rules. Aigrim
failure does not block TinyTunes; it just stays a pattern donor.

## Licence

MIT (`LICENSE`, copyright VAG-gomi / Grimelia Aure) — reuse/modify freely,
include copyright + permission notice. Owner's own repo, low risk.
Caution: downloaded model weights referenced by examples (tiny-gpt2,
DistilGPT-2) are not in the repo and carry their own licences — check
before any weight reuse; Aigrim's MIT covers Aigrim code only.
