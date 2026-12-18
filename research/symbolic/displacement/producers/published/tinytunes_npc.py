#!/usr/bin/env python3
"""TinyTunes NPC verifier bot.

Owner idea (2026-12-13): to verify TinyTunes heard an audio
as an ear for AI agents, it must give proofs, and Muse
creating the audio will not satisfy that. This separate tool
exists only for TinyTunes: with the information alone it
itself creates the full audio. It is an NPC bot: it never
hears the original, only reads what TinyTunes wrote.

Input: TinyTunes information only (.ttp saved partials, or
analysis JSON). Original audio files are refused by design.
Output: rebuilt WAV + proof report (JSON and Markdown)
naming what information was used and what was missing.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

AUDIO_EXTENSIONS = {
    ".mp3", ".wav", ".flac", ".ogg", ".m4a", ".aac", ".opus",
    ".mp4", ".mkv", ".webm", ".aiff", ".wma",
}
SAMPLE_RATE = 16000


def _refuse_audio(path: Path) -> None:
    if path.suffix.lower() in AUDIO_EXTENSIONS:
        raise ValueError(
            "NPC refuses original audio by design: give me only "
            "TinyTunes information (.ttp or analysis JSON). "
            "That refusal is the proof boundary.")


def _rebuild_from_ttp(path: Path, out_wav: Path) -> dict:
    from ministries.partials_data import decode_partials_file
    result = decode_partials_file(str(path), str(out_wav))
    return {
        "information_used": ["saved partials + residual band levels (.ttp)"],
        "information_missing": [
            "exact original phase beyond stored partials",
            "anything TinyTunes did not measure or store"],
        "decoder": result.get("method"),
    }


def _rebuild_from_json(path: Path, out_wav: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    picture = data.get("picture") or {}
    rows = picture.get("rows") or picture.get("windows_db") or data.get("picture_rows") or []
    freqs = picture.get("frequencies_hz") or picture.get("freqs") or []
    if not rows or not freqs:
        raise ValueError(
            "JSON has no picture rows/frequencies: NPC cannot "
            "rebuild from summary alone, and will not invent it.")
    window_sec = float(picture.get("window_sec", 0.25))
    samples: list[float] = []
    phases = [0.0] * len(freqs)
    for row in rows:
        n = int(window_sec * SAMPLE_RATE)
        seg = [0.0] * n
        for j, db in enumerate(row[:len(freqs)]):
            if db is None or db <= -100:
                continue
            amp = 10 ** (float(db) / 20.0) * 0.5
            freq = float(freqs[j])
            for i in range(n):
                seg[i] += amp * math.sin(
                    2 * math.pi * freq * i / SAMPLE_RATE + phases[j])
            phases[j] += 2 * math.pi * freq * n / SAMPLE_RATE
        samples.extend(seg)
    peak = max((abs(s) for s in samples), default=0.0)
    if peak > 0.95:
        samples = [s * 0.95 / peak for s in samples]
    from ministries.split import _write_float_wav
    _write_float_wav(out_wav, samples)
    return {
        "information_used": [
            f"picture rows ({len(rows)} windows x {len(freqs)} bins)"],
        "information_missing": [
            "phase (invented continuous, not measured)",
            "partials/residual detail (use .ttp for fuller rebuild)",
            "exact instruments and words (UNKNOWN in TinyTunes)"],
        "decoder": "NPC picture reconstruction from JSON only",
    }


def npc_rebuild(info_path: str, out_prefix: str) -> dict:
    path = Path(info_path).expanduser().resolve()
    _refuse_audio(path)
    if not path.is_file():
        raise FileNotFoundError(f"Information file does not exist: {path}")
    out_wav = Path(f"{out_prefix}-npc-rebuilt.wav")
    if path.suffix.lower() == ".ttp":
        detail = _rebuild_from_ttp(path, out_wav)
    elif path.suffix.lower() == ".json":
        detail = _rebuild_from_json(path, out_wav)
    else:
        raise ValueError(
            "NPC accepts only TinyTunes information: .ttp or .json")
    report = {
        "npc": "tinytunes-npc verifier bot",
        "proof_boundary": "original audio refused; rebuilt from "
                          "TinyTunes information alone",
        "input_information": str(path),
        "rebuilt_wav": str(out_wav),
        **detail,
        "judgement": "owner ear is the final bar; this report "
                     "does not claim the ear is complete",
    }
    Path(f"{out_prefix}-npc-proof.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8")
    md = [
        "# NPC proof report", "",
        f"- Input information: `{path.name}`",
        f"- Rebuilt audio: `{out_wav.name}`",
        f"- Proof boundary: {report['proof_boundary']}",
        "", "## Information used",
        *[f"- {x}" for x in detail["information_used"]],
        "", "## Information missing",
        *[f"- {x}" for x in detail["information_missing"]],
        "", f"Judgement: {report['judgement']}.", "",
    ]
    Path(f"{out_prefix}-npc-proof.md").write_text(
        "\n".join(md), encoding="utf-8")
    return report


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="tinytunes-npc",
        description="NPC verifier bot: rebuild full audio from "
                    "TinyTunes information alone, with proof report.")
    parser.add_argument("info_path",
                        help="TinyTunes .ttp or analysis JSON (never audio)")
    parser.add_argument("--out-prefix", default="npc-out")
    args = parser.parse_args(argv)
    try:
        report = npc_rebuild(args.info_path, args.out_prefix)
    except (ValueError, FileNotFoundError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
