#!/usr/bin/env python3
"""Synthesise the tracked melody as audio (workspace only; the tool is untouched).

Purpose: let the owner HEAR the melody the tracker found, so the melody
tracker results can be confirmed by ear. A single sine at the tracked pitch,
with loudness following the tool's window RMS, so the notes are heard at the
right loudness. If the tracker jumps to the wrong octave or the wrong source,
the owner will hear a wrong note.

Method:
  - One 50 ms frame per melody frame (9,409 frames, 0.05 s hop, 16 kHz).
  - Sine at the tracked pitch (from kun-melody-track.json).
  - Amplitude set so the frame's RMS equals the tool window's RMS
    (from kun-faya-kun-tinytunes-analysis-full.json, window containing the
    frame). Sine amplitude = sqrt(2) * rms_linear.
  - 2 ms linear fade in/out per frame to avoid clicks at pitch jumps.
  - Peak-normalise to 1.0 if needed; print the gain.
  - Write IEEE float WAV (same format as the other reconstructions).
Outputs:
  - workspace/your_files/kun-melody.wav
"""
import json
import math
import os
import struct

import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YOUR = os.path.join(BASE, "your_files")
SR = 16000
FRAME_SEC = 0.05
FRAME_SAMPLES = int(SR * FRAME_SEC)  # 800
FADE = int(0.002 * SR)               # 2 ms = 32 samples


def write_float_wav(path, samples, sr=16000):
    """IEEE float WAV (format code 3), mono."""
    n = len(samples)
    data = samples.astype("<f4").tobytes()
    header = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF", 36 + len(data), b"WAVE",
        b"fmt ", 18, 3, 1, sr, sr * 4, 4, 32,
        b"data", len(data),
    )
    # fmt chunk size 18 needs 2 extra bytes (cbSize = 0).
    header = struct.pack(
        "<4sI4s4sIHHIIHHH4sI",
        b"RIFF", 36 + len(data) + 2, b"WAVE",
        b"fmt ", 18, 3, 1, sr, sr * 4, 4, 32, 0,
        b"data", len(data),
    )
    with open(path, "wb") as fh:
        fh.write(header)
        fh.write(data)


def main():
    with open(os.path.join(YOUR, "kun-melody-track.json")) as fh:
        mel = json.load(fh)
    with open(os.path.join(YOUR, "kun-faya-kun-tinytunes-analysis-full.json")) as fh:
        kun = json.load(fh)

    n_frames = len(mel["pitch_hz"])
    timeline = kun["timeline"]
    # Window RMS per 0.25 s tool window; each window holds 5 melody frames.
    win_rms_db = np.array([w["rms_db"] for w in timeline])
    win_rms = 10.0 ** (win_rms_db / 20.0)

    out = np.zeros(n_frames * FRAME_SAMPLES, dtype=np.float64)
    # Phase-continuous synthesis: the phase carries across frames so there is
    # no click or roughness at a pitch jump. The first version reset the phase
    # to 0 at every frame, which made the spectrum spread (FFT peak at 100 Hz
    # for a 92.5 Hz note). Carrying the phase keeps the note clean.
    phase = 0.0
    for i in range(n_frames):
        f = mel["pitch_hz"][i]
        w = min(i // 5, len(win_rms) - 1)
        amp = math.sqrt(2.0) * float(win_rms[w])
        # A silent window (rms_db -140) gives amp ~ 1.4e-7: effectively silent.
        t = np.arange(FRAME_SAMPLES) / SR
        frame = amp * np.sin(phase + 2.0 * math.pi * f * t)
        phase = (phase + 2.0 * math.pi * f * FRAME_SEC) % (2.0 * math.pi)
        # 2 ms fade in/out per frame to avoid clicks at pitch jumps.
        fade = np.ones(FRAME_SAMPLES)
        fade[:FADE] = np.linspace(0.0, 1.0, FADE)
        fade[-FADE:] = np.linspace(1.0, 0.0, FADE)
        out[i * FRAME_SAMPLES:(i + 1) * FRAME_SAMPLES] = frame * fade

    peak = float(np.max(np.abs(out)))
    gain_db = 0.0
    if peak > 1.0:
        gain_db = 20.0 * math.log10(peak)
        out = out / peak
        peak = 1.0
    print(f"frames: {n_frames}, duration: {len(out)/SR:.2f} s")
    print(f"peak before normalisation: {peak if gain_db == 0.0 else float(np.max(np.abs(out)) * 10.0**(gain_db/20.0)):.4f}")
    print(f"normalised by {gain_db:.2f} dB" if gain_db else "no normalisation needed")
    print(f"peak after normalisation: {float(np.max(np.abs(out))):.4f}")
    # Average RMS of the melody audio (for a sanity check against Kun's -16.58 dB).
    rms = float(np.sqrt(np.mean(out ** 2)))
    print(f"melody audio average RMS: {20.0*math.log10(max(rms, 1e-12)):.2f} dB "
          f"(Kun original: -16.58 dB)")
    write_float_wav(os.path.join(YOUR, "kun-melody.wav"), out.astype(np.float32))
    print("wrote kun-melody.wav")


if __name__ == "__main__":
    main()
