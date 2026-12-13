# Rust+TypeScript hybrid

Python remains the reference oracle. Rust ports are checked
against recorded Python behaviour (rust-anything method:
record, replay, diff, gate). TypeScript wraps the Rust binary;
JSON contract unchanged.

Step 1 (v0.21.0): core + bands + picture, gate 6/6, 12.3x.
Step 2: melody + rhythm, gate 7/7, 10.5x.
Step 3 (v0.23.0): texture (separation+timbre), structure
(sections/arc/self-check/unknowns/dynamic range), peakiness
+ peak position. Gate 7/7: texture/peakiness within rounding
tolerance, structure exact. Unknowns recorded source=None:
discard unknowns need decoder report, join at decoder step.

## rust-anything doctor / analyze (2026-12-13, step 2)

Doctor (rust-anything 6.0.0): cargo, node, python3, cc OK.
Missing required for its own gate: rustfmt, clippy, Codex
mcp/skill setup. Optional missing: go/ruby/java/php/dotnet/
swift/wasm/Android toolchains, sandbox. We use our recorded
replay gate (`rust/gate.py`) plus cargo test; rustfmt/clippy
absence is recorded honestly, not hidden.

Analyze recommendation: 1 package, 115 source files, 16332
lines, 7 units; 4 ready, 2 caution, 1 blocked. `ministries/`
is pick 1 (leaf, wave 0) but caution: 6609 lines, readiness
0, risks string slicing x178, integer overflow x96, division
x93, number semantics x276, hash order in rhythm.py:107.
Next ready units after ministries: tinytunes_npc.py (83),
api_server.py (72), audio_perception.py (70). Bridge PyO3
suggested; we instead port ministry by ministry behind the
f32le/JSON contract, std-only Rust, no crates so far. That
deviation is deliberate: dependence was the original problem.
