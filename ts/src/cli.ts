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
  // Share of onset windows supporting the selected tempo.
  // Missing/null support means tempo confidence is UNKNOWN.
  tempo_support_fraction?: number | null;
}
// Schema v2: confidence null = UNKNOWN (absent evidence),
// distinct from a measured numeric 0.0.  Never coerce to 0.
type ConfidenceLevel = "high" | "medium" | "low" | "unknown";
type ProofState = "measured" | "estimated" | "tuned-on-known" |
  "calibrated-on-fixtures" | "uncalibrated" | "unknown" | "blind-tested";
interface ConfidenceEntry {
  confidence: number | null; level: ConfidenceLevel;
  basis: string; proof_state: ProofState;
  content_confidence?: number | null;
  [key: string]: unknown;
}
interface ConfidenceBlock {
  loudness_bands?: ConfidenceEntry; tempo?: ConfidenceEntry;
  melody_pitch?: ConfidenceEntry; sections?: ConfidenceEntry;
  separation_timbre_peakiness?: ConfidenceEntry;
  picture?: ConfidenceEntry; stereo_space?: ConfidenceEntry;
  naming?: ConfidenceEntry;
  [key: string]: ConfidenceEntry | undefined;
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
interface ConnectionsField { schema: string; t0_sec: number; frame_sec: number;
  frames: number; coverage: number;
  unknown_spans: { start_sec: number; end_sec: number; reason: string }[];
  grade: string; grade_detail?: string; [key: string]: unknown }
interface Connections { schema: "tinytunes.connections/v1" | "tinytunes.connections/v2";
  producer: Record<string, unknown>;
  formant_track?: ConnectionsField; independence?: ConnectionsField;
  lattice_track?: ConnectionsField; split_spectra?: ConnectionsField;
  picture_phase?: ConnectionsField; stereo_fine?: ConnectionsField;
  omitted_fields?: string[] }
interface CoreResult {
  // v1 is historical only; new producers emit v2.
  schema_version: "tinytunes.audio-perception/v1" |
    "tinytunes.audio-perception/v2" | string;
  proof_state_schema?: "tinytunes.proof-state/v2" | string;
  confidence?: ConfidenceBlock;
  sample_rate: number; window_seconds: number;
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
  "naming", "stereo", "fingerprint", "confidence", "eye", "npc", "listening", "connections"];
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
