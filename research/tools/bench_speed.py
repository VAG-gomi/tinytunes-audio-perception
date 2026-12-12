"""Clean speed verification for TinyTunes on Kun Faya Kun.
Scratch benchmark, no repo change. Measures:
  1. CLI wall time, 7 runs after 1 warm-up (what a caller experiences).
  2. In-process analyze_audio time, 3 runs (excludes interpreter start).
  3. ffmpeg decode alone, 3 runs (same decode the tool uses).
  4. cProfile breakdown of one analyze_audio run.
  5. System load before/after, to judge machine-variance claims.
"""
import cProfile
import io
import json
import os
import pstats
import subprocess
import sys
import time

sys.path.insert(0, "/home/hatch/workspace/tinytunes-audio-perception")
from audio_perception import analyze_audio, _stream_command
from pathlib import Path

KUN = "/home/hatch/workspace/user/files/Kun_Faya_Kun_0_28d8.mp3"
SCRIPT = "/home/hatch/workspace/tinytunes-audio-perception/audio_perception.py"


def loadavg():
    with open("/proc/loadavg") as f:
        return f.read().split()[:3]


def median(values):
    s = sorted(values)
    n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


print("CPUs:", os.cpu_count(), "| loadavg before:", loadavg())
print("file size:", Path(KUN).stat().st_size, "bytes")

# warm-up: page cache + ffmpeg binary + interpreter
subprocess.run([sys.executable, SCRIPT, KUN], capture_output=True, check=True)
print("warm-up done | loadavg:", loadavg())

cli_times = []
for i in range(7):
    t0 = time.perf_counter()
    r = subprocess.run([sys.executable, SCRIPT, KUN], capture_output=True, check=True)
    dt = time.perf_counter() - t0
    cli_times.append(dt)
    payload = json.loads(r.stdout)
    assert payload["summary"]["onset_count"] == 202, "Kun result changed mid-benchmark"
    print(f"CLI run {i + 1}: {dt:.3f}s")
print(f"CLI wall: median {median(cli_times):.3f}s min {min(cli_times):.3f}s "
      f"max {max(cli_times):.3f}s spread {max(cli_times) - min(cli_times):.3f}s")

inproc_times = []
for i in range(3):
    t0 = time.perf_counter()
    result = analyze_audio(KUN)
    dt = time.perf_counter() - t0
    inproc_times.append(dt)
    print(f"in-process run {i + 1}: {dt:.3f}s (tempo {result['summary']['estimated_tempo_bpm']}, "
          f"dynamic range {result['summary']['dynamic_range_db']})")
print(f"in-process: median {median(inproc_times):.3f}s")

decode_cmd = _stream_command(Path(KUN), None)
decode_times = []
for i in range(3):
    t0 = time.perf_counter()
    with open(os.devnull, "wb") as devnull:
        subprocess.run(decode_cmd, stdout=devnull, stderr=subprocess.DEVNULL, check=True)
    dt = time.perf_counter() - t0
    decode_times.append(dt)
    print(f"ffmpeg decode-only run {i + 1}: {dt:.3f}s")
print(f"decode-only: median {median(decode_times):.3f}s")
print(f"analysis (in-process minus decode): ~{median(inproc_times) - median(decode_times):.3f}s")
print(f"CLI overhead (CLI median minus in-process median): ~{median(cli_times) - median(inproc_times):.3f}s")
print("loadavg after:", loadavg())

# tempo window scan cost, direct
from audio_perception import _estimate_tempo
beats = result["beats_sec"]
t0 = time.perf_counter()
for _ in range(100):
    _estimate_tempo(beats, 470.516)
print(f"_estimate_tempo x100: {time.perf_counter() - t0:.4f}s total "
      f"(~{(time.perf_counter() - t0) / 100 * 1000:.3f} ms per call)")

# profile one run
profiler = cProfile.Profile()
profiler.enable()
analyze_audio(KUN)
profiler.disable()
stream = io.StringIO()
stats = pstats.Stats(profiler, stream=stream).sort_stats("cumulative")
stats.print_stats(15)
print("\n--- cProfile top 15 (cumulative) ---")
print(stream.getvalue())
