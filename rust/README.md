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
Step 4 (v0.24.0): split, partials (+.ttp), lattice in
`src/step4.rs`; binary modes split|lattice|partials|
ttp-encode|ttp-decode (f32le in, WAV/.ttp + JSON summary out),
TS wrapper passes modes through. Gate `rust/gate_step4.py`:
SNR >100 dB layers vs oracle (mixed + Kun15), fractions and
block choices exact, .ttp Python->Rust and Rust->Python both
cross-decoded. Python Random replicated (MT19937+gauss) so
residual noise matches oracle. Bound: Rust .ttp writes
stored-block zlib (larger, Python-loadable); inflate reader
is full RFC1951. Speed: partials 44.6 s stereo Rust 5.5 s;
5 s Python 24.2 s vs Rust 0.69 s = 34.9x.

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
Step 5 (v0.25.0): decoders WAV/FLAC/MP3/MP4-AAC + resample
+ discards/discard-unknowns joined, std-only Rust
(`src/dec_wav_flac.rs`, `dec_mp3.rs`, `dec_aac.rs`); binary
mode `decode <file> <out.f32> [rate] [channels]`, TS passes
through. Gate `rust/gate_step5.py` PASS: generated
WAV/FLAC/MP3/MP3-64k/AAC at 44100/2 and 16000/1 lengths
exact, SNR >=151 dB vs oracle (WAV/FLAC exact), discards and
discard-unknowns parsed-equal, MP2/garbage fallback exit 3
named, owner video 5 s SNR 152 dB, Rust full decode 1.27 s.
Speed vs Python decode: FLAC 25x, MP3 46x, AAC 24x native;
resampled mono 31-53x. Bounds preserved exactly (intensity/
free-format/Layer I-II MP3; HE-AAC/non-LC/fragmented/>2ch
AAC; unowned WAV codecs): fallback named, never guessed.
CI green is Python suite (workflow scope); cargo test local.

Next ready units after ministries: tinytunes_npc.py (83),
api_server.py (72), audio_perception.py (70). Bridge PyO3
suggested; we instead port ministry by ministry behind the
f32le/JSON contract, std-only Rust, no crates so far. That
deviation is deliberate: dependence was the original problem.

Step 6 (v0.26.0, final pieces): NPC verifier, naming, stereo,
fingerprint, eye HTML, confidence, listening in
`src/step6.rs` (+ `eye_template.html`, same template as
Python). Binary modes: `naming|fingerprint <mono44.f32>`,
`stereo <stereo44.f32>`, `confidence <result.json>`,
`eye <result.json> <prefix>`, `npc <info.ttp|json> <prefix>`,
`listening <input> <output.wav|mp3> [volume]`. TS wrapper
passes all modes through. Gate `rust/gate_step6.py` PASS:
synthetic tone/noise/clicks + Kun15 naming labels/evidence
exact (partial_frac tolerance 0.005: clicks tie-selection
diff 0.003), stereo/fingerprint within rounding, confidence
parsed-exact, eye same sections/segments/discards line,
NPC audio refused exit 2, JSON and .ttp rebuild SNR 999 dB
vs Python NPC (identical samples), proof fields equal,
listening WAV SNR 999 dB, MP3 bound exit 3 FFmpeg-named.
Speed naming+stereo+fingerprint: ~40x (Kun15 Python 26.1 s,
Rust 0.65 s). Bounds: naming encoder-shaped note joins only
with a source report (not in f32 contract); eye HTML data
JSON compact vs Python spaced (same sections/numbers);
listening MP3 stays FFmpeg-named, WAV owned.

## CLI parity (hybrid complete, v0.26.0)

Rust binary + TS wrapper cover: core analysis (bands,
picture, melody, rhythm, texture, peakiness, structure,
unknowns), split, lattice, partials, .ttp encode/decode,
decode WAV/FLAC/MP3/MP4-AAC + resample + discards +
discard-unknowns, naming + timeline, stereo, fingerprint,
confidence, eye HTML, NPC verifier, listening WAV render.
All std-only Rust, no crates; TS wrapper no deps.

Remains Python-only, honestly: the full
`audio_perception.py` coordinator CLI (one-command analysis
assembling every field + decoder fallback orchestration to
FFmpeg for unowned formats), `api_server.py`/`client.py`,
examples, research tools/reports, listening MP3 encode
(FFmpeg-named bound in both engines), and the Python oracle
itself, kept as reference. CI green is the Python suite
(workflow scope); cargo tests + gates run locally, recorded.
