#!/usr/bin/env python3
"""TinyTunes audio-perception tool.

Reads an authorized audio file through ffmpeg and writes structured JSON. The
analysis is intentionally bounded and deterministic: it describes signal
features and timing, not lyrics, identity, emotion, or human experience.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import struct
import subprocess
import sys
from pathlib import Path
from typing import Any

SAMPLE_RATE = 16_000
WINDOW_SECONDS = 0.25
# No duration cap: analysis proceeds in time order, one chunk at a time,
# so a long file is analysed in full instead of being cut off at 300 s.
# CHUNK_SECONDS is a multiple of WINDOW_SECONDS, so no 0.25 s window is
# split across a chunk boundary.
CHUNK_SECONDS = 60.0
FREQUENCIES = (80, 120, 180, 250, 350, 500, 700, 1000, 1400, 2000, 3000, 4500)


def _ffprobe_duration(path: Path) -> float | None:
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        return max(0.0, float(result.stdout.strip()))
    except ValueError:
        return None


def _decode_mono_chunk(path: Path, start_sec: float, chunk_sec: float) -> list[float]:
    """Decode one time-ordered chunk (mono, 16 kHz) starting at start_sec.

    Only this chunk's samples are held in memory, so a long file does not
    need the whole decoded stream in memory at once.
    """
    result = subprocess.run(
        [
            "ffmpeg", "-v", "error", "-i", str(path),
            "-ss", f"{start_sec:.3f}", "-t", f"{chunk_sec:.3f}",
            "-ac", "1", "-ar", str(SAMPLE_RATE), "-f", "f32le", "pipe:1",
        ],
        capture_output=True,
        check=False,
    )
    if result.returncode != 0:
        message = result.stderr.decode("utf-8", errors="replace").strip()[-400:]
        raise ValueError(f"ffmpeg could not decode the audio: {message}")
    count = len(result.stdout) // 4
    return list(struct.unpack(f"<{count}f", result.stdout[: count * 4]))


def _goertzel_power(samples: list[float], frequency: float) -> float:
    omega = 2.0 * math.pi * frequency / SAMPLE_RATE
    coefficient = 2.0 * math.cos(omega)
    previous = 0.0
    previous2 = 0.0
    for sample in samples:
        current = sample + coefficient * previous - previous2
        previous2, previous = previous, current
    return max(0.0, previous2 * previous2 + previous * previous - coefficient * previous * previous2)


def _band_balance(samples: list[float]) -> dict[str, float]:
    powers = [(frequency, _goertzel_power(samples, frequency)) for frequency in FREQUENCIES]
    total = sum(power for _, power in powers) or 1.0
    bands = {
        "bass": sum(power for frequency, power in powers if frequency < 250),
        "mid": sum(power for frequency, power in powers if 250 <= frequency < 2000),
        "treble": sum(power for frequency, power in powers if frequency >= 2000),
    }
    return {name: round(value / total, 4) for name, value in bands.items()}


def _label_energy(rms_db: float, low: float, high: float) -> str:
    if rms_db <= low:
        return "quiet"
    if rms_db >= high:
        return "peak"
    return "steady"


def analyze_audio(audio_path: str, max_seconds: float | None = None) -> dict[str, Any]:
    """Analyse an audio file in time order, in full unless limited.

    max_seconds=None (the default) means the whole file: there is no
    duration cap. Passing max_seconds still limits the analysis to that
    many seconds from the start, as before. The 0.25 s windows are
    unchanged; only the decoding is chunked, 60 s at a time, in time
    order, so a long file is never cut off and never held whole in memory.
    """
    path = Path(audio_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")
    if path.stat().st_size > 512 * 1024 * 1024:
        raise ValueError("Audio file exceeds the 512 MB safety limit")
    probed = _ffprobe_duration(path)
    if max_seconds is not None:
        limit = max(1.0, float(max_seconds))
    elif probed is not None:
        limit = probed
    else:
        limit = None  # Unknown length: decode chunk by chunk until EOF.
    window_size = int(SAMPLE_RATE * WINDOW_SECONDS)
    frames: list[dict[str, Any]] = []
    energies: list[float] = []
    decoded_seconds = 0.0

    # Time-based sequence: one 60 s chunk after another, in time order.
    chunk_start = 0.0
    while limit is None or chunk_start < limit:
        chunk_len = CHUNK_SECONDS if limit is None else min(CHUNK_SECONDS, limit - chunk_start)
        samples = _decode_mono_chunk(path, chunk_start, chunk_len)
        if not samples:
            break
        decoded_seconds += len(samples) / SAMPLE_RATE
        for offset in range(0, len(samples), window_size):
            chunk = samples[offset : offset + window_size]
            if len(chunk) < window_size // 2:
                break
            rms = math.sqrt(sum(sample * sample for sample in chunk) / len(chunk))
            rms_db = 20.0 * math.log10(max(rms, 1e-7))
            energies.append(rms_db)
            start_sec = chunk_start + offset / SAMPLE_RATE
            frames.append({
                "start_sec": round(start_sec, 3),
                "end_sec": round(start_sec + len(chunk) / SAMPLE_RATE, 3),
                "rms_db": round(rms_db, 2),
                "bands": _band_balance(chunk),
                "onset": False,
            })
        chunk_start += len(samples) / SAMPLE_RATE
        if len(samples) < int(chunk_len * SAMPLE_RATE) - window_size:
            break  # Short chunk: reached the end of the file.

    if energies:
        low = statistics.quantiles(energies, n=4, method="inclusive")[0] if len(energies) > 1 else energies[0]
        high = statistics.quantiles(energies, n=4, method="inclusive")[2] if len(energies) > 1 else energies[0]
        for frame in frames:
            frame["energy"] = _label_energy(frame["rms_db"], low, high)

    beat_times: list[float] = []
    last_beat = -10.0
    for index in range(1, len(frames) - 1):
        energy = energies[index]
        previous = energies[max(0, index - 4) : index]
        baseline = statistics.mean(previous) if previous else energy
        is_peak = energy >= energies[index - 1] and energy >= energies[index + 1]
        if is_peak and energy - baseline >= 2.5 and frames[index]["start_sec"] - last_beat >= 0.28:
            frames[index]["onset"] = True
            beat_times.append(frames[index]["start_sec"])
            last_beat = frames[index]["start_sec"]

    intervals = [right - left for left, right in zip(beat_times, beat_times[1:]) if 0.27 <= right - left <= 1.5]
    tempo = round(60.0 / statistics.median(intervals)) if intervals else None
    if tempo is not None:
        while tempo < 40:
            tempo *= 2
        while tempo > 220:
            tempo = round(tempo / 2)

    sections: list[dict[str, Any]] = []
    for frame in frames:
        label = frame.get("energy", "steady")
        if not sections or sections[-1]["label"] != label:
            sections.append({"start_sec": frame["start_sec"], "end_sec": frame["end_sec"], "label": label})
        else:
            sections[-1]["end_sec"] = frame["end_sec"]

    duration = decoded_seconds
    average_db = statistics.mean(energies) if energies else -120.0
    peak_db = max(energies) if energies else -120.0
    return {
        "schema_version": "tinytunes.audio-perception/v1",
        "source": {
            "path": str(path),
            "file_name": path.name,
            "file_size_bytes": path.stat().st_size,
            "duration_sec": round(duration, 3),
            "probed_duration_sec": probed,
            "sample_rate_hz": SAMPLE_RATE,
            "channels": 1,
        },
        "summary": {
            "average_rms_db": round(average_db, 2),
            "peak_rms_db": round(peak_db, 2),
            "dynamic_range_db": round(max(0.0, peak_db - average_db), 2),
            "estimated_tempo_bpm": tempo,
            "onset_count": len(beat_times),
        },
        "timeline": frames,
        "beats_sec": [round(value, 3) for value in beat_times],
        "sections": sections,
        "limitations": [
            "Signal-level analysis only; it does not identify lyrics, people, genres, or emotions.",
            "Tempo and onset values are estimates and can be wrong for sparse or highly syncopated audio.",
            "The tool does not upload audio and should only be given files the caller is authorized to analyze.",
        ],
    }


def _run_stdio() -> int:
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            request = json.loads(line)
            if request.get("tool") not in (None, "analyze_audio"):
                raise ValueError("Unknown tool; use analyze_audio")
            result = analyze_audio(request["audio_path"], request.get("max_seconds"))
            print(json.dumps({"ok": True, "result": result}), flush=True)
        except Exception as error:  # Keep connector failures machine-readable.
            print(json.dumps({"ok": False, "error": str(error)}), flush=True)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze authorized audio into structured perception data")
    parser.add_argument("audio_path", nargs="?", help="Path to an audio file")
    parser.add_argument("--max-seconds", type=float, default=None,
                        help="Limit analysis to this many seconds from the start; omit for the full file")
    parser.add_argument("--stdio", action="store_true", help="Read JSON-line tool requests from stdin")
    args = parser.parse_args()
    if args.stdio:
        return _run_stdio()
    if not args.audio_path:
        parser.error("audio_path is required unless --stdio is used")
    print(json.dumps(analyze_audio(args.audio_path, args.max_seconds), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
