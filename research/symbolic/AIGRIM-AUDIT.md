# Aigrim read-only audit for TinyTunes

Repository: `~/workspace/aigrim-readonly`, origin `https://github.com/VAG-gomi/aigrim.git`, HEAD `804cb49`. Claims ignored; code only. No code changed, no training run.

## Verdict

Aigrim is a small deterministic teaching/reference collection of hand-written ML primitives, not an audio engine and not a drop-in mini-AI. Its useful value to TinyTunes is patterns: seeded reproducibility, analytic-gradient checking against finite differences, deterministic parallel sweep merge, simple Adam/softmax/attention/convolution implementations. It does not solve naming, confidence, fingerprint identity, grammar grounding, or ear verification.

## Real mechanisms

- Seeded xorshift RNG and synthetic 2-D datasets: `src/aigrim.js:3-17`.
- Binary MLP/DeepMLP with tanh, sigmoid, BCE, manual backprop: `src/aigrim.js:18-93`. Input dimension is hard-coded to 2 (`x[0]`, `x[1]`).
- Multi-class SoftmaxMLP, also 2-D input: `src/aigrim.js:95-125`.
- 1-D regressor: `src/aigrim.js:132-152`.
- Deterministic bigram counts/greedy generation: `src/aigrim.js:153-175`.
- Full-batch Adam for the 2-D MLP: `src/aigrim.js:177-212`.
- Scaled dot-product attention and a single-head causal TinyTransformer without positional encoding, LayerNorm, feed-forward block, or multi-head attention: `src/aigrim.js:222-258`.
- Transformer head/embedding training with attention treated fixed: `src/aigrim.js:259-289`; numerical-gradient full training: `src/aigrim.js:290-307`; analytic attention gradients: `src/aigrim.js:364-422`.
- Fixed-kernel conv2d/maxpool and two summed edge features: `src/aigrim.js:308-355`.
- Parallel worker sweep with results merged by config index: `src/sweep.mjs:4-19`; worker only trains 2-D MLP on synthetic datasets: `src/sweep-worker.mjs:3-8`.
- Naive WebGPU matmul plus CPU fallback: `src/webgpu.js:2-63`.
- Rust/WASM moons-only MLP trainer: `wasm/src/lib.rs:8-66`.
- Python is a separate 44-line XOR/moons MLP copy, not bindings to JS: `python/aigrim.py:4-44`.

## How it can help TinyTunes

1. **Mini-AI reference, after generalization.** Softmax/Adam/manual backprop patterns could inform a tiny owned classifier over TinyTunes picture/displacement features, but every classifier must first be generalized from 2 inputs to feature vectors, add validation/calibration/UNKNOWN, serialization, and class-balance handling. Current code cannot consume TinyTunes features.
2. **Gradient-check discipline.** Analytic gradients checked against finite differences (`src/aigrim.js:357-422`) is a reusable verification pattern for any future learned grammar/attention organ.
3. **Deterministic sweep discipline.** Index-merged worker results (`src/sweep.mjs:4-19`) can inform parallel calibration/fixture sweeps, provided configs, seeds, producer hashes, and failures are recorded; current sweep records none of that beyond config/result/time.
4. **Attention over units, conceptually.** Causal attention (`src/aigrim.js:240-252`) could become a sequence organ over bark/bass unit tokens or picture frames only after positional/time encoding, continuous feature embeddings, masks, UNKNOWN, and ear-grounded labels exist. Current token transformer does not ground symbols.
5. **Picture convolution, conceptually.** Conv/pool primitives (`src/aigrim.js:309-335`) are ordinary operations TinyTunes could implement in Rust, but fixed edge kernels and summed features (`348-355`) carry no audio meaning.
6. **Speed experiments.** WebGPU matmul/WASM trainer show routes, not measured TinyTunes speed. Naive matmul, no tiling/shared memory, no buffer destruction, and moons-only WASM mean no 700x or production claim follows.

## What it cannot help directly

- **Naming:** no audio input, features, real classes, mixture handling, identity, words, or UNKNOWN. Train-set accuracy only; no held-out evaluation in model APIs.
- **Confidence/proof:** sigmoid/softmax probabilities are uncalibrated; no reliability, margin, abstention, proof state, or absent-evidence handling.
- **Fingerprint:** no waveform/spectral identity, alignment, excerpt handling, near-duplicate logic, or hard-negative controls.
- **Grammar:** bigram counts and token attention do not define audible units, composition, invariance, falsifiers, or ear-shown symbols.
- **Ear/universality:** no listening protocol or human agreement mechanism.

## Cosmetics / dead or disconnected surface

- “Detention-native”, “provable”, “engine”, and speed language are presentation; code is toy-scale primitives.
- Python “bindings” are an independent partial copy with different RNG (`python/aigrim.py:2-15`), so cross-language identical results are not established.
- WASM and WebGPU are not used by the main JS models, examples, package entry, or CI. CI runs only npm test plus two examples (`.github/workflows/test.yml:10-12`).
- Type declarations omit attention, TinyTransformer, CNN functions, and sweep/WebGPU; `DeepMLP extends MLP` is declared (`src/aigrim.d.ts:11`) although implementation is a separate class (`src/aigrim.js:58`).
- API doc omits transformer/CNN/analytic training (`docs/API.md:1-9`).
- Package publishes only `src`, README, LICENSE, CHANGELOG (`package.json` files field), excluding Python, WASM, examples, tests, docs.
- Tests cover synthetic MLP accuracy/determinism only (`test/aigrim.test.mjs:3-15`); no tests for Softmax, Adam, transformer analytic gradients, CNN, sweep, WebGPU, or Python in CI.

## Risks

- Licence is MIT (`LICENSE`, `package.json` license MIT); reuse requires copyright/permission notice. Owner repository, low licence risk.
- Determinism is same-runtime seeded determinism, not proof: xorshift seed quality is weak, floating-point transcendental functions can vary by platform, sweep timing varies.
- No input validation: wrong feature length is silently ignored or produces NaN; empty data can divide by zero.
- Training APIs report training accuracy/loss, inviting overfit claims if copied into TinyTunes.
- WebGPU code allocates buffers without destroying them and creates device/pipeline per call (`src/webgpu.js:26-59`).
- WASM exposes a mutable static result (`wasm/src/lib.rs:61-66`) and only trains moons.

## Recommendation

Borrow patterns, not the engine: gradient-checking, deterministic index-merged sweeps, and tiny owned softmax/Adam reference. Do not import Aigrim as TinyTunes mini-AI, naming, confidence, fingerprint, or grammar authority. Any adoption needs a fresh card, generalized feature interface, held-out/ear bars, calibration/UNKNOWN, and comparison against current TinyTunes ensemble/rules.
