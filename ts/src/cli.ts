#!/usr/bin/env node
// TinyTunes TypeScript wrapper (steps 1-2 hybrid).
// Calls the Rust core binary; JSON contract expands only (step 2 adds melody+rhythm).
// Runs with Node >=22 type stripping, no build step, no deps.
import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

interface Bands { bass: number; mid: number; treble: number }
interface WindowResult {
  bands: Bands; rms_db: number; sub_rms: number[]; picture: number[];
}
interface Melody { frame_sec: number; pitch_hz: number[]; source: string[] }
interface Rhythm {
  beats_sec: number[]; tempo_bpm: number | null;
  tempo_window: [number, number] | null;
}
interface CoreResult {
  schema_version: string; sample_rate: number; window_seconds: number;
  engine: string; frequencies_hz: number[]; windows: WindowResult[];
  melody: Melody; rhythm: Rhythm;
}

const here: string = dirname(fileURLToPath(import.meta.url));
const candidates: string[] = [
  process.env.TINYTUNES_CORE_BIN ?? "",
  join(here, "../../rust/tinytunes-core/target/release/tinytunes-core"),
  join(here, "../../rust/tinytunes-core/target/debug/tinytunes-core"),
];
const bin: string | undefined = candidates.find((p) => p && existsSync(p));
if (!bin) {
  console.error(JSON.stringify({
    error: "rust core binary not found; build: cargo build --release --manifest-path rust/tinytunes-core/Cargo.toml",
  }));
  process.exit(2);
}
const input: string = process.argv[2] ?? "-";
const proc = spawnSync(bin, [input], { maxBuffer: 64 * 1024 * 1024 });
if (proc.status !== 0) {
  process.stderr.write(proc.stderr);
  process.exit(proc.status ?? 1);
}
const result = JSON.parse(proc.stdout.toString()) as CoreResult;
result.engine = "rust+typescript";
console.log(JSON.stringify(result));
