#!/usr/bin/env python3
"""App gate: end-to-end through HTTP API vs Rust CLI numbers.

Generates a tone WAV, starts the app server, posts the file,
polls ministries to done, checks summary/naming/choice (full
file / constructed audio / ML file) and all downloads including
the ML .ttml, and that app naming equals CLI naming exactly.
The evidence stage is honest either way: done with evidence
fields present, or bound with evidence_bound recorded — never
silently absent and never invented scores.
"""
import json
import math
import os
import struct
import subprocess
import time
import urllib.request
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIN = ROOT / "rust/tinytunes-core/target/release/tinytunes-core"
PORT = 8741


def main() -> int:
    tmp = Path("/tmp/tinytunes-app-gate")
    tmp.mkdir(exist_ok=True)
    wav_path = tmp / "tone.wav"
    with wave.open(str(wav_path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(44100)
        frames = b"".join(
            struct.pack("<hh", int(12000 * math.sin(2 * math.pi * 220 * i / 44100)),
                        int(12000 * math.sin(2 * math.pi * 220 * i / 44100)))
            for i in range(44100 * 6))
        w.writeframes(frames)
    env = dict(os.environ, PORT=str(PORT))
    server = subprocess.Popen(
        ["node", str(ROOT / "app/src/server.ts")], env=env,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        for _ in range(50):
            try:
                urllib.request.urlopen(f"http://127.0.0.1:{PORT}/", timeout=1)
                break
            except Exception:
                time.sleep(0.2)
        req = urllib.request.Request(
            f"http://127.0.0.1:{PORT}/api/jobs?name=tone.wav",
            data=wav_path.read_bytes(), method="POST")
        job_id = json.load(urllib.request.urlopen(req))["id"]
        job = {}
        for _ in range(120):
            job = json.load(urllib.request.urlopen(
                f"http://127.0.0.1:{PORT}/api/jobs/{job_id}"))
            if job["state"] in ("done", "failed"):
                break
            time.sleep(0.5)
        assert job["state"] == "done", job.get("error")
        assert job["choice"].startswith("full file"), job["choice"]
        assert "constructed audio" in job["choice"], job["choice"]
        assert "ML file" in job["choice"], job["choice"]
        for stage in job["stages"]:
            if "evidence" in stage["name"]:
                assert stage["state"] in ("done", "bound"), stage
            else:
                assert stage["state"] == "done", stage
        evidence_stage = next(
            s for s in job["stages"] if "evidence" in s["name"])
        if evidence_stage["state"] == "done":
            assert ("instrument_evidence" in job
                    or "voice_presence" in job
                    or "evidence" in job), job.keys()
        else:
            assert job.get("evidence_bound"), job.keys()
            assert "instrument_evidence" not in job, job.keys()
        downloads = {}
        for kind in ["analysis", "ttp", "eye", "constructed", "proof", "ml"]:
            data = urllib.request.urlopen(
                f"http://127.0.0.1:{PORT}/api/jobs/{job_id}/download?kind={kind}").read()
            assert len(data) > 100, (kind, len(data))
            downloads[kind] = data
        # ML download is the .ttml the ml_export stage reported,
        # safetensors-shaped: 8-byte LE header length + JSON header.
        assert job["ml_export"]["file_bytes"] == len(downloads["ml"]), job["ml_export"]
        header_len = int.from_bytes(downloads["ml"][:8], "little")
        header = json.loads(downloads["ml"][8:8 + header_len])
        assert isinstance(header, dict) and header, header
        analysis = json.loads(downloads["analysis"])
        assert analysis["schema_version"] == "tinytunes.audio-perception/v2", analysis.get("schema_version")
        assert analysis["proof_state_schema"] == "tinytunes.proof-state/v2"
        assert header["confidence_unknown_mask"]["shape"] == [8], header.get("confidence_unknown_mask")
        assert header["confidence"]["shape"] == [8]
        assert header["__metadata__"]["confidence_mask_state"] == "present"
        assert analysis["ml_export"]["file_bytes"] == len(downloads["ml"])
        if evidence_stage["state"] == "done":
            assert ("instrument_evidence" in analysis
                    or "voice_presence" in analysis
                    or "evidence" in analysis), analysis.keys()
        else:
            assert analysis.get("evidence_bound"), analysis.keys()
        subprocess.run([str(BIN), "decode", str(wav_path),
                        str(tmp / "mono44.f32"), "44100", "1"],
                       check=True, capture_output=True)
        cli = json.loads(subprocess.run(
            [str(BIN), "naming", str(tmp / "mono44.f32")],
            check=True, capture_output=True, text=True).stdout)
        assert job["naming"] == cli, "app naming != CLI naming"
        print(f"app gate PASS: {len(job['stages'])} stages "
              f"(evidence {evidence_stage['state']}), "
              f"ml {len(downloads['ml'])} bytes, "
              f"summary={job['summary']}, naming matches CLI exactly")
        return 0
    finally:
        server.terminate()


if __name__ == "__main__":
    raise SystemExit(main())
