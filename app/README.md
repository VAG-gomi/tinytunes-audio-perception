# TinyTunes software app

Owner idea (2026-12-13): terminal one-by-one is pain; the
software places everything itself, then asks: **full file,
constructed audio made by TinyTunes, or the ML file (.ttml)?**

Local TypeScript shell over the Rust core. No cloud, no
accounts, no upload: the file stays on this machine. Node
stdlib only, zero dependencies. Progress by ministry is
visible; unknowns and confidence are shown, not hidden.

## One command to start

```bash
cargo build --release --manifest-path rust/tinytunes-core/Cargo.toml
node app/src/server.ts
# open http://127.0.0.1:8734
```

Or `cd app && npm start`. Port via `PORT=9000`. Rust binary
path override via `TINYTUNES_CORE_BIN`.

## Flow

1. Drag-drop or pick audio/video (WAV/FLAC/MP3/MP4-AAC owned
   decoders; unowned formats fail honestly with the reason).
2. One Run: decoder, core, naming, fingerprint, stereo,
   evidence, confidence, eye, ML export, partials `.ttp`, NPC
   ministries run in order with visible progress. Long files
   run async; the page polls status. The evidence stage
   (instrument evidence + voice presence, ranked scores,
   identity UNKNOWN) is honest about absence: if the core has
   no `evidence` mode yet, the stage shows as bound, the job
   continues, and the result carries `evidence_bound` instead
   of invented scores.
3. Results: hearing summary, naming with evidence, fingerprint,
   sections, evidence scores when measured (or the bound),
   confidence/unknowns/discards.
4. Final choice: **full file** (analysis JSON + `.ttp` + eye
   page), **constructed audio** (NPC rebuilt WAV + proof), or
   **ML file** (`out-ml.ttml`: ML tensors + compact construction
   partials for ML/AI-level work).

API: `POST /api/jobs?name=file.mp3` (raw body),
`GET /api/jobs/<id>` (summary plus `instrument_evidence` /
`voice_presence` when measured, `evidence_bound` when not, and
`ml_export`), `GET /api/jobs/<id>/download?kind=
analysis|ttp|eye|constructed|proof|ml`.

Gate evidence: `app/gate_app.py` runs the server, posts a
generated file, polls to done, checks the three-way choice,
all downloads including the ML `.ttml` (size matches the
reported `ml_export.file_bytes`, safetensors header parses),
the evidence stage done-or-bound honesty, and that naming
matches the Rust CLI exactly.
