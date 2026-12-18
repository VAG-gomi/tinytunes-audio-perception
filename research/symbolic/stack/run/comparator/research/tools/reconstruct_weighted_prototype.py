"""D1 corrected prototype: fix the reconstruction's bass in the DECODER (2026-12-10).

The Hann fix was refuted: Hann moves the picture-implied bass only
0.624 -> 0.614, and the white-noise proof showed the "picture
implies bass" diagnostic was a category error (the picture's 64
log-spaced bins do not integrate band power). The reconstruction's
real bass shift (filters 0.371 -> 0.626) comes from the decoder: 64
point samples rebuilt as 64 tones, rescaled to the measured RMS.

Two decoder fixes, prototyped side by side on Kun:
- binwidth: weight each sine's amplitude by sqrt(bin_width / 4 Hz),
  so each sine's power approximates the spectrum's integral over the
  frequency interval its bin represents (geometric midpoints, edges
  at 50 and 8000 Hz). Correct for broadband content, wrong for pure
  tones (a tone at a bin gets inflated by its bin's width).
- bandforce: after building the sines from the picture, rescale the
  sines inside each band so the band's total power matches the
  timeline's per-window band shares (the tool's own filter
  measurement) times the window's total power. This uses the whole
  representation (picture + bands), not just the picture, and keeps
  the picture's shape inside each band.

Everything else is the v4 decoder (random seeded phases, 10 ms
crossfade, per-window RMS rescale, global peak normalisation, IEEE
float WAV). The tool is untouched; this script is workspace-only.

Run: python3 reconstruct_weighted_prototype.py <mode> <analysis.json> <out.wav>
  mode: binwidth | bandforce
"""

import json
import math
import struct
import sys

import numpy as np

SAMPLE_RATE = 16000
WINDOW_SEC = 0.25
N = int(SAMPLE_RATE * WINDOW_SEC)
FADE_SEC = 0.01
ENBW_HZ = 1.0 / WINDOW_SEC  # rectangular window: 4 Hz


def bin_widths(freqs: np.ndarray) -> np.ndarray:
    """Frequency interval each log-spaced bin represents (geometric midpoints)."""
    edges = np.empty(len(freqs) + 1)
    edges[0] = freqs[0]
    edges[-1] = freqs[-1]
    edges[1:-1] = np.sqrt(freqs[:-1] * freqs[1:])
    return np.diff(edges)


def band_mask(freqs: np.ndarray) -> np.ndarray:
    """0 = bass (<250 Hz), 1 = mid (250-2000 Hz), 2 = treble (>2000 Hz)."""
    return np.where(freqs < 250.0, 0, np.where(freqs <= 2000.0, 1, 2))


def main(mode: str, analysis_path: str, out_path: str) -> None:
    assert mode in ("binwidth", "bandforce"), mode
    with open(analysis_path) as fh:
        result = json.load(fh)
    freqs = np.array(result["picture"]["frequencies_hz"], dtype=np.float64)
    rows = result["picture"]["windows_db"]
    frames = result["timeline"]
    assert len(rows) == len(frames)

    widths = bin_widths(freqs)
    masks = band_mask(freqs)
    amp_factor = np.sqrt(widths / ENBW_HZ) if mode == "binwidth" else None

    rng = np.random.default_rng(0)
    t = np.arange(N, dtype=np.float64) / SAMPLE_RATE
    out = np.zeros(len(frames) * N, dtype=np.float64)
    fade = int(FADE_SEC * SAMPLE_RATE)
    ramp = np.arange(fade, dtype=np.float64) / fade
    last_sig = None

    for i, (frame, row) in enumerate(zip(frames, rows)):
        amps = 10.0 ** (np.array(row, dtype=np.float64) / 20.0)
        if mode == "binwidth":
            amps = amps * amp_factor
        elif mode == "bandforce":
            target_rms = 10.0 ** (frame["rms_db"] / 20.0)
            total_power = target_rms ** 2
            for b in range(3):
                sel = masks == b
                cur_power = float((amps[sel] ** 2).sum() / 2.0)
                share = frame["bands"][("bass", "mid", "treble")[b]]
                tgt_power = share * total_power
                if cur_power > 0.0 and tgt_power > 0.0:
                    amps[sel] *= math.sqrt(tgt_power / cur_power)
                elif tgt_power == 0.0:
                    amps[sel] = 0.0
        phases = rng.uniform(0.0, 2.0 * math.pi, size=len(freqs))
        sig = (amps * np.sin(2.0 * math.pi * freqs * t[:, None] + phases)).sum(axis=1)
        target_rms = 10.0 ** (frame["rms_db"] / 20.0)
        cur = math.sqrt(float((sig ** 2).mean()))
        if cur > 0.0:
            sig *= target_rms / cur
        else:
            sig[:] = 0.0
        start = i * N
        if i == 0:
            out[start:start + N] = sig
        else:
            out[start - fade:start] = out[start - fade:start] * (1.0 - ramp) + sig[:fade] * ramp
            out[start:start + N - fade] = sig[fade:]
        last_sig = sig

    if last_sig is not None:
        out[-fade:] = last_sig[-fade:]

    for i, frame in enumerate(frames):
        start = i * N
        target_rms = 10.0 ** (frame["rms_db"] / 20.0)
        seg = out[start:start + N]
        cur = math.sqrt(float((seg ** 2).mean())) if seg.size else 0.0
        if cur > 0.0 and target_rms > 0.0:
            seg *= target_rms / cur
        elif target_rms == 0.0:
            seg[:] = 0.0

    peak = float(np.max(np.abs(out))) if out.size else 0.0
    print(f"mode {mode}: windows {len(frames)}, peak before normalisation {peak:.4f}")
    if peak > 1.0:
        gain = 1.0 / peak
        out *= gain
        print(f"  normalised by {gain:.4f} ({20.0 * math.log10(gain):.2f} dB); peak now 1.0")
    data = out.astype("<f4").tobytes()
    header = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF", 36 + len(data), b"WAVE",
        b"fmt ", 16, 3, 1, SAMPLE_RATE, SAMPLE_RATE * 4, 4, 32,
        b"data", len(data),
    )
    with open(out_path, "wb") as fh:
        fh.write(header)
        fh.write(data)
    print(f"  wrote {out_path} (IEEE float WAV)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
