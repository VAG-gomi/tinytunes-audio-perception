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
MAX_SECONDS = 300.0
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


def _decode_mono(path: Path, max_seconds: float) -> list[float]:
    result = subprocess.run(
        [
            "ffmpeg", "-v", "error", "-i", str(path), "-t", f"{max_seconds:.3f}",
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


def analyze_audio(audio_path: str, max_seconds: float = MAX_SECONDS) -> dict[str, Any]:
    path = Path(audio_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")
    if path.stat().st_size > 512 * 1024 * 1024:
        raise ValueError("Audio file exceeds the 512 MB safety limit")
    bounded_seconds = max(1.0, min(float(max_seconds), MAX_SECONDS))
    samples = _decode_mono(path, bounded_seconds)
    window_size = int(SAMPLE_RATE * WINDOW_SECONDS)
    frames: list[dict[str, Any]] = []
    energies: list[float] = []

    for start in range(0, len(samples), window_size):
        chunk = samples[start : start + window_size]
        if len(chunk) < window_size // 2:
            break
        rms = math.sqrt(sum(sample * sample for sample in chunk) / len(chunk))
        rms_db = 20.0 * math.log10(max(rms, 1e-7))
        energies.append(rms_db)
        frames.append({
            "start_sec": round(start / SAMPLE_RATE, 3),
            "end_sec": round(min(len(samples), start + window_size) / SAMPLE_RATE, 3),
            "rms_db": round(rms_db, 2),
            "bands": _band_balance(chunk),
            "onset": False,
        })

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

    duration = min(bounded_seconds, len(samples) / SAMPLE_RATE)
    average_db = statistics.mean(energies) if energies else -120.0
    peak_db = max(energies) if energies else -120.0
    return {
        "schema_version": "tinytunes.audio-perception/v1",
        "source": {
            "path": str(path),
            "file_name": path.name,
            "file_size_bytes": path.stat().st_size,
            "duration_sec": round(duration, 3),
            "probed_duration_sec": _ffprobe_duration(path),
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
            result = analyze_audio(request["audio_path"], request.get("max_seconds", MAX_SECONDS))
            print(json.dumps({"ok": True, "result": result}), flush=True)
        except Exception as error:  # Keep connector failures machine-readable.
            print(json.dumps({"ok": False, "error": str(error)}), flush=True)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze authorized audio into structured perception data")
    parser.add_argument("audio_path", nargs="?", help="Path to an audio file")
    parser.add_argument("--max-seconds", type=float, default=MAX_SECONDS)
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
