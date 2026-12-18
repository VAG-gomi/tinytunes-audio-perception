#!/usr/bin/env node
// TinyTunes software app (owner idea, 2026-12-13): terminal
// one-by-one is pain; the software places everything itself,
// then asks: full file, constructed audio made by TinyTunes,
// or the ML file (.ttml) for ML/AI-level work?
//
// Local only, no cloud, no accounts, no upload anywhere: the
// file stays on this machine. Node stdlib only, zero deps.
// Rust core does every ministry; this shell only orchestrates
// and shows progress honestly, unknowns and confidence visible.
import { spawn } from "node:child_process";
import { createServer } from "node:http";
import {
  createReadStream, existsSync, mkdirSync, readFileSync,
  statSync, writeFileSync,
} from "node:fs";
import { dirname, extname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { randomUUID } from "node:crypto";

const here = dirname(fileURLToPath(import.meta.url));
const root = join(here, "..", "..");
const candidates = [
  process.env.TINYTUNES_CORE_BIN ?? "",
  join(root, "rust/tinytunes-core/target/release/tinytunes-core"),
  join(root, "rust/tinytunes-core/target/debug/tinytunes-core"),
];
const bin = candidates.find((p) => p && existsSync(p));
if (!bin) {
  console.error("Rust core binary not found. Build it first:\n" +
    "  cargo build --release --manifest-path rust/tinytunes-core/Cargo.toml");
  process.exit(2);
}
const jobsDir = join(here, "..", ".jobs");
mkdirSync(jobsDir, { recursive: true });
const port = Number(process.env.PORT ?? 8734);

interface Stage { name: string; state: string; detail?: string }
interface Job {
  id: string; fileName: string; state: string; stages: Stage[];
  error?: string; result?: Record<string, unknown>;
}
const jobs = new Map<string, Job>();

function run(args: string[]): Promise<Record<string, unknown>> {
  return new Promise((resolve, reject) => {
    const proc = spawn(bin as string, args);
    let out = "", err = "";
    proc.stdout.on("data", (d) => { out += d; });
    proc.stderr.on("data", (d) => { err += d; });
    proc.on("error", reject);
    proc.on("close", (code) => {
      if (code !== 0) {
        reject(new Error(err.trim() || out.trim() || `exit ${code}`));
        return;
      }
      try { resolve(JSON.parse(out)); }
      catch { reject(new Error(`bad JSON from core: ${out.slice(0, 200)}`)); }
    });
  });
}

async function pipeline(job: Job, inputPath: string): Promise<void> {
  const dir = join(jobsDir, job.id);
  const stage = async (name: string, fn: () => Promise<unknown>) => {
    const s: Stage = { name, state: "running" };
    job.stages.push(s);
    try {
      const value = await fn();
      s.state = "done";
      return value;
    } catch (e) {
      s.state = "failed";
      s.detail = String((e as Error).message ?? e);
      throw e;
    }
  };
  try {
    // A5 shared decode contract, app form: exactly three
    // decodes -- 16 kHz mono, 44.1 kHz stereo, 44.1 kHz mono
    // -- written once as .f32 views; every ministry below
    // reads a shared view, none re-decodes the input. The
    // Python coordinator now matches (ministries/decoder.py
    // SharedDecodeCache, same three views).
    const dec16 = await stage("decoder ministry (mono 16 kHz)", () =>
      run(["decode", inputPath, join(dir, "mono16.f32"), "16000", "1"])) as Record<string, unknown>;
    await stage("decoder ministry (stereo 44.1 kHz)", () =>
      run(["decode", inputPath, join(dir, "stereo44.f32"), "44100", "2"]));
    await stage("decoder ministry (mono 44.1 kHz)", () =>
      run(["decode", inputPath, join(dir, "mono44.f32"), "44100", "1"]));
    const analysis = await stage(
      "core ministries (bands, picture, melody, rhythm, texture, peakiness, structure)",
      () => run([join(dir, "mono16.f32")])) as Record<string, any>;
    const naming = await stage("naming ministry", () =>
      run(["naming", join(dir, "mono44.f32")])) as Record<string, unknown>;
    const fingerprint = await stage("fingerprint ministry", () =>
      run(["fingerprint", join(dir, "mono44.f32")])) as Record<string, unknown>;
    const stereo = await stage("stereo ministry", () =>
      run(["stereo", join(dir, "stereo44.f32")])) as Record<string, unknown>;
    // Evidence ministry (instrument evidence + voice presence):
    // attempted honestly; if the core has no "evidence" mode yet
    // (or it refuses), the job continues and the result carries
    // evidence_bound instead of invented scores.
    let evidence: Record<string, unknown> | undefined;
    let evidenceBound: string | undefined;
    {
      const s: Stage = {
        name: "evidence ministry (instrument evidence + voice presence)",
        state: "running",
      };
      job.stages.push(s);
      try {
        evidence = await run(["evidence", join(dir, "mono44.f32")]);
        s.state = "done";
      } catch (e) {
        s.state = "bound";
        s.detail = String((e as Error).message ?? e);
        evidenceBound =
          "evidence ministry unavailable in this core build: " + s.detail +
          "; instrument_evidence/voice_presence UNKNOWN, not measured";
      }
    }

    const windows = analysis.windows as Record<string, any>[];
    const duration = windows.length * 0.25;
    const sounding = windows.filter((w) => w.rms_db > -60);
    const avgDb = sounding.length
      ? Math.round(100 * sounding.reduce((a, w) => a + w.rms_db, 0) / sounding.length) / 100
      : null;
    const sources = (analysis.melody.source as string[]) ?? [];
    const result: Record<string, unknown> = {
      schema_version: "tinytunes.audio-perception/v2",
      proof_state_schema: "tinytunes.proof-state/v2",
      engine: "rust+typescript app",
      source: {
        file_name: job.fileName, duration_sec: duration,
        decoder: dec16.decoder, discards: dec16.discards ?? [],
        decoder_report: dec16.report ?? {},
      },
      summary: {
        average_rms_db: avgDb,
        peak_rms_db: windows.length ? Math.max(...windows.map((w) => w.rms_db)) : null,
        dynamic_range_db: analysis.structure.dynamic_range_db,
        estimated_tempo_bpm: analysis.rhythm.tempo_bpm,
        tempo_window_sec: analysis.rhythm.tempo_window,
        tempo_support_fraction:
          analysis.rhythm.tempo_support_fraction ?? null,
        onset_count: (analysis.rhythm.beats_sec as unknown[]).length,
      },
      timeline: windows.map((w, i) => ({
        start_sec: i * 0.25, end_sec: (i + 1) * 0.25,
        rms_db: w.rms_db, bands: w.bands,
      })),
      picture: {
        frequencies_hz: analysis.frequencies_hz, window_sec: 0.25,
        windows_db: windows.map((w) => w.picture),
      },
      melody: {
        frame_sec: analysis.melody.frame_sec,
        pitch_hz: analysis.melody.pitch_hz, source: sources,
        yin_frames: sources.filter((s) => s === "yin").length,
        ac_only_frames: sources.filter((s) => s === "ac").length,
        interp_frames: sources.filter((s) => s === "interp").length,
      },
      rhythm: analysis.rhythm, texture: analysis.texture,
      peakiness: analysis.peakiness,
      sections: analysis.structure.sections, arc: analysis.structure.arc,
      self_check: analysis.structure.self_check,
      unknowns: [
        ...(analysis.structure.unknowns ?? []),
        ...(((dec16.discard_unknowns as unknown[]) ?? [])),
      ],
      unknowns_timeline: analysis.structure.unknowns_timeline,
      naming, fingerprint, stereo,
      discards: dec16.discards ?? [],
    };
    if (evidence) {
      // Pass through whatever the core measured; split the two
      // channels when present, keep any other shape whole.
      if (evidence.instrument_evidence !== undefined) {
        result.instrument_evidence = evidence.instrument_evidence;
      }
      if (evidence.voice_presence !== undefined) {
        result.voice_presence = evidence.voice_presence;
      }
      if (evidence.instrument_evidence === undefined &&
          evidence.voice_presence === undefined) {
        result.evidence = evidence;
      }
      if (evidence.evidence_bound !== undefined) {
        result.evidence_bound = evidence.evidence_bound;
      }
    } else if (evidenceBound) {
      result.evidence_bound = evidenceBound;
    }
    const resultPath = join(dir, "result.json");
    writeFileSync(resultPath, JSON.stringify(result));
    const confidence = await stage("confidence ministry", () =>
      run(["confidence", resultPath])) as Record<string, unknown>;
    // Join naming confidence (null stays UNKNOWN) so the
    // fixed-8 ML naming slot and result.json agree.
    const namingConfidence = (naming as Record<string, unknown>).confidence;
    if (namingConfidence !== undefined &&
        confidence && typeof confidence === "object") {
      (confidence as Record<string, unknown>).naming = namingConfidence;
    }
    result.confidence = confidence;
    writeFileSync(resultPath, JSON.stringify(result));
    const eye = await stage("eye ministry", () =>
      run(["eye", resultPath, join(dir, "out")])) as Record<string, unknown>;
    // ML ministry: rust ml-export <stereo44.f32> <analysis.json>
    // <prefix> writes <prefix>-ml.ttml (here out-ml.ttml).
    const ml = await stage("ML ministry (.ttml tensors + construction partials)", () =>
      run(["ml-export", join(dir, "stereo44.f32"), resultPath,
           join(dir, "out")])) as Record<string, unknown>;
    result.ml_export = ml;
    writeFileSync(resultPath, JSON.stringify(result));
    const ttp = await stage("partials ministry (.ttp information)", () =>
      run(["ttp-encode", join(dir, "stereo44.f32"), join(dir, "out")])) as Record<string, unknown>;
    const npc = await stage("NPC verifier (constructed audio from information alone)", () =>
      run(["npc", join(dir, "out-partials.ttp"), join(dir, "out")])) as Record<string, unknown>;
    result.eye = eye; result.partials_data = ttp; result.npc_proof = npc;
    writeFileSync(resultPath, JSON.stringify(result));
    job.result = result;
    job.state = "done";
  } catch (e) {
    job.state = "failed";
    job.error = String((e as Error).message ?? e);
  }
}

const downloads: Record<string, [string, string]> = {
  analysis: ["result.json", "application/json"],
  ttp: ["out-partials.ttp", "application/octet-stream"],
  eye: ["out-eye.html", "text/html"],
  constructed: ["out-npc-rebuilt.wav", "audio/wav"],
  ml: ["out-ml.ttml", "application/octet-stream"],
  proof: ["out-npc-proof.md", "text/markdown"],
  proof_json: ["out-npc-proof.json", "application/json"],
};

const server = createServer((req, res) => {
  const url = new URL(req.url ?? "/", "http://localhost");
  const send = (code: number, body: string, type = "application/json") => {
    res.writeHead(code, { "content-type": type });
    res.end(body);
  };
  if (req.method === "GET" && url.pathname === "/") {
    send(200, readFileSync(join(here, "..", "public", "index.html"), "utf8"),
      "text/html");
    return;
  }
  if (req.method === "POST" && url.pathname === "/api/jobs") {
    const name = (url.searchParams.get("name") ?? "audio").replace(/[^\w.\- ]/g, "_");
    const id = randomUUID().slice(0, 8);
    const dir = join(jobsDir, id);
    mkdirSync(dir, { recursive: true });
    const inputPath = join(dir, `input${extname(name) || ".bin"}`);
    const chunks: Buffer[] = [];
    req.on("data", (c) => chunks.push(c as Buffer));
    req.on("end", () => {
      writeFileSync(inputPath, Buffer.concat(chunks));
      const job: Job = { id, fileName: name, state: "running", stages: [] };
      jobs.set(id, job);
      void pipeline(job, inputPath);
      send(202, JSON.stringify({ id, state: job.state }));
    });
    return;
  }
  const m = url.pathname.match(/^\/api\/jobs\/([\w-]+)(\/download)?$/);
  if (req.method === "GET" && m) {
    const job = jobs.get(m[1]);
    if (!job) { send(404, JSON.stringify({ error: "unknown job" })); return; }
    if (m[2]) {
      const kind = url.searchParams.get("kind") ?? "";
      const entry = downloads[kind];
      if (!entry) { send(400, JSON.stringify({ error: "unknown kind" })); return; }
      const path = join(jobsDir, job.id, entry[0]);
      if (!existsSync(path)) {
        send(404, JSON.stringify({ error: "not ready" })); return;
      }
      res.writeHead(200, {
        "content-type": entry[1],
        "content-length": statSync(path).size,
        "content-disposition": `attachment; filename="${entry[0]}"`,
      });
      createReadStream(path).pipe(res);
      return;
    }
    const { result, ...rest } = job;
    send(200, JSON.stringify({
      ...rest,
      schema_version: result?.schema_version,
      proof_state_schema: result?.proof_state_schema,
      summary: result?.summary, naming: result?.naming,
      fingerprint: result?.fingerprint,
      stereo_windows: (result?.stereo as Record<string, unknown>)?.windows
        ? ((result?.stereo as Record<string, any>).windows as unknown[]).length
        : undefined,
      confidence: result?.confidence, unknowns: result?.unknowns,
      discards: result?.discards, sections: result?.sections,
      instrument_evidence: result?.instrument_evidence,
      voice_presence: result?.voice_presence,
      evidence: result?.evidence,
      evidence_bound: result?.evidence_bound,
      ml_export: result?.ml_export,
      choice: job.state === "done"
        ? "full file, constructed audio made by TinyTunes, or ML file (.ttml)?"
        : undefined,
    }));
    return;
  }
  send(404, JSON.stringify({ error: "not found" }));
});
server.listen(port, "127.0.0.1", () => {
  console.log(`TinyTunes software app: http://127.0.0.1:${port}`);
  console.log("Local only. Your file never leaves this machine.");
});
