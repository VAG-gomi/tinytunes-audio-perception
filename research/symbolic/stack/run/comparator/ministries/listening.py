"""Listening ministry: clean listening render as a tool part.

Owner ruling (2026-12-12 evening): the default equalizer was
removed after the owner's ear found it was an extra problem
colouring already-thin audio; removing it fixed that layer.
The render is now clean: volume 101% and a safety limiter only.
No EQ, no bass boost, no hiss cleaning, no lowpass. One job:
render a listening version of a layer for the owner's ear.
This does not change file analysis; TinyTunes measures the
file itself.
"""
from __future__ import annotations

import shutil
import subprocess
from pathlib import Path

from ministries.decoder import (
    is_owned_aac, is_owned_flac, is_owned_mp3, is_owned_wav,
    render_listening_wav)

VOLUME_DEFAULT = 1.01


def listening_filters(volume: float = VOLUME_DEFAULT) -> list[str]:
    """The exact ffmpeg filter chain: clean, no colouring."""
    return ["aresample=44100", f"volume={volume}",
            "alimiter=limit=0.95"]


def listening_render(input_wav: str, output_mp3: str,
                     volume: float = VOLUME_DEFAULT) -> dict:
    if output_mp3.lower().endswith(".wav") and \
            (is_owned_wav(Path(input_wav).expanduser().resolve())
             or is_owned_flac(Path(input_wav).expanduser().resolve())
             or is_owned_mp3(Path(input_wav).expanduser().resolve())
             or is_owned_aac(Path(input_wav).expanduser().resolve())):
        return render_listening_wav(input_wav, output_mp3, volume)
    if shutil.which("ffmpeg") is None:
        raise ValueError(
            "listening render to MP3 needs FFmpeg (not installed); "
            "render to a .wav output from a WAV/FLAC/owned-MP3/owned-MP4-AAC "
            "input works "
            "without FFmpeg")
    filters = listening_filters(volume)
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", input_wav,
         "-af", ",".join(filters), output_mp3],
        capture_output=True, check=False)
    if proc.returncode != 0:
        raise ValueError("ffmpeg listening render failed: "
                         + proc.stderr.decode("utf-8", errors="replace").strip()[-400:])
    return {
        "method": "clean listening render: volume 101% default, "
                  "safety limiter; no EQ, no bass boost, "
                  "no hiss clean, no lowpass",
        "listening_mp3": str(Path(output_mp3)),
        "volume": volume,
    }
