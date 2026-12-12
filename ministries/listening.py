"""Listening ministry: owner listening setup as a tool part.

Owner defaults (2026-12-12): equalizer preset "ci mobile",
bass boost, hiss cleaning, volume 101%. One job: render a
listening version of a layer for the owner's ear. This does
not change file analysis; TinyTunes measures the file itself.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

EQ_BANDS = [
    (31, -3.7), (62, 0.7), (125, 0.5), (250, -5.7), (500, -5.9),
    (1000, -0.5), (2000, -5.3), (4000, 3.7), (8000, 1.2),
    (16000, -7.2),
]
VOLUME_DEFAULT = 1.01


def listening_render(input_wav: str, output_mp3: str,
                     volume: float = VOLUME_DEFAULT) -> dict:
    filters = ["aresample=44100"]
    for freq, gain in EQ_BANDS:
        filters.append(
            f"equalizer=f={freq}:width_type=o:width=1:g={gain}")
    filters += ["bass=g=3:f=100", "afftdn=nr=12:nf=-35",
                "lowpass=f=7500", f"volume={volume}",
                "alimiter=limit=0.95"]
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-y", "-i", input_wav,
         "-af", ",".join(filters), output_mp3],
        capture_output=True, check=False)
    if proc.returncode != 0:
        raise ValueError("ffmpeg listening render failed: "
                         + proc.stderr.decode("utf-8", errors="replace").strip()[-400:])
    return {
        "method": "owner listening setup: ci mobile EQ, bass boost, "
                  "hiss clean, volume 101% default",
        "listening_mp3": str(Path(output_mp3)),
        "volume": volume,
    }
