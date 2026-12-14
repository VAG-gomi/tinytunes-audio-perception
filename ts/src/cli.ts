#!/usr/bin/env node
// TinyTunes TypeScript wrapper (steps 1-6 hybrid, complete).
// Calls the Rust core binary; JSON contract expands only (step 2 melody+rhythm, step 3 texture/peakiness/structure, step 4 split/lattice/partials/ttp modes, step 5 decode mode, step 6 naming/stereo/fingerprint/confidence/eye/npc/listening modes).
// Runs with Node >=22 type stripping, no build step, no deps.
import { spawnSync } from "node:child_process";
import { existsSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

interface Bands { bass: number; mid: number; treble: number }
interface WindowResult {
  bands: Bands; rms_db: number; sub_rms: number[]; picture: number[];
}
interface Melody { frame_sec: number; pitch_hz: number[]; source: string[]; contested?: boolean[] }
interface Rhythm {
  beats_sec: number[]; tempo_bpm: number | null;
  tempo_window: [number, number] | null;
}
interface Texture {
  separation: { window_sec: number; harmonic_fraction: number[];
    overall_harmonic_fraction: number | null };
  timbre: { window_sec: number; centroid_hz: (number | null)[];
    flatness: (number | null)[]; rolloff_hz: (number | null)[];
    median_centroid_hz: number | null; median_flatness: number | null;
    median_rolloff_hz: number | null };
}
interface Peakiness {
  window_sec: number; windows: number[][];
  peak_position_windows: number[][]; median: number | null;
}
interface Structure {
  sections: { start_sec: number; end_sec: number; label: string }[];
  arc: Record<string, unknown>[]; dynamic_range_db: number;
  self_check: { passed: boolean;
    checks: { name: string; passed: boolean; detail: string }[] };
  unknowns: { topic: string; what: string; evidence: string }[];
  unknowns_timeline: { start_sec: number; unknowns: string[] }[];
}
interface CoreResult {
  schema_version: string; sample_rate: number; window_seconds: number;
  engine: string; frequencies_hz: number[]; windows: WindowResult[];
  melody: Melody; rhythm: Rhythm;
  texture: Texture; peakiness: Peakiness; structure: Structure;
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
interface DecodeResult { engine: string; decoder: string;
  discards?: unknown; report?: unknown; discard_unknowns?: unknown;
  fallback_reason?: string; [key: string]: unknown }
interface Step4Result { engine: string; [key: string]: unknown }
const step4Modes: string[] = ["split", "lattice", "partials", "ttp-encode", "ttp-decode", "decode",
  "naming", "stereo", "fingerprint", "confidence", "eye", "npc", "listening"];
const input: string = process.argv[2] ?? "-";
const proc = step4Modes.includes(input)
  ? spawnSync(bin, process.argv.slice(2), { maxBuffer: 64 * 1024 * 1024 })
  : spawnSync(bin, [input], { maxBuffer: 64 * 1024 * 1024 });
if (proc.status !== 0) {
  process.stderr.write(proc.stderr);
  if (proc.stdout.length) process.stdout.write(proc.stdout);
  process.exit(proc.status ?? 1);
}
const result = JSON.parse(proc.stdout.toString()) as CoreResult | Step4Result | DecodeResult;
result.engine = "rust+typescript";
console.log(JSON.stringify(result));
