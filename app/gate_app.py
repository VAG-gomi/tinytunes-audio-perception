#!/usr/bin/env python3
"""App gate: end-to-end through HTTP API vs Rust CLI numbers.

Generates a tone WAV, starts the app server, posts the file,
polls ministries to done, checks summary/naming/choice and
all downloads, and that app naming equals CLI naming exactly.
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
        assert job["choice"].startswith("full file or constructed"), job
        assert all(s["state"] == "done" for s in job["stages"]), job["stages"]
        for kind in ["analysis", "ttp", "eye", "constructed", "proof"]:
            data = urllib.request.urlopen(
                f"http://127.0.0.1:{PORT}/api/jobs/{job_id}/download?kind={kind}").read()
            assert len(data) > 100, (kind, len(data))
        subprocess.run([str(BIN), "decode", str(wav_path),
                        str(tmp / "mono44.f32"), "44100", "1"],
                       check=True, capture_output=True)
        cli = json.loads(subprocess.run(
            [str(BIN), "naming", str(tmp / "mono44.f32")],
            check=True, capture_output=True, text=True).stdout)
        assert job["naming"] == cli, "app naming != CLI naming"
        print(f"app gate PASS: {len(job['stages'])} ministries done, "
              f"summary={job['summary']}, naming matches CLI exactly")
        return 0
    finally:
        server.terminate()


if __name__ == "__main__":
    raise SystemExit(main())
