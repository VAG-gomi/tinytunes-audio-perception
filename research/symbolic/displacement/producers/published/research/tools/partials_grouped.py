#!/usr/bin/env python3
"""Partials grouping prototype (2026-12-12, owner ear diagnosis).

Mixed partials almost clear but voices mixed. Group partials by
harmonic family: melody F0 family vs other, decode layers with
phase continuity inside each family.
"""
import json
import math
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from attempt_engine import Decoder, write_wav, BASE, N, SLICE, N_SLICES, SILENCE_RMS
from phase_oracle import load_segment_samples
from partials_channel import measure_partials


def decode_grouped(decoder, orig, seed, partials):
    rng = np.random.default_rng(seed)
    n_win = len(decoder.frames)
    out = np.zeros(n_win * N)
    phases = {}
    t = np.arange(N) / 16000.0
    melody = orig["melody"]["pitch_hz"]
    for i, frame in enumerate(decoder.frames):
        frames_mel = melody[i * 5:(i + 1) * 5]
        f0 = float(np.median(frames_mel)) if frames_mel else 0.0
        sig = np.zeros(N)
        for freq, amp in partials[i]:
            family = "other"
            if f0 > 40:
                k = round(freq / f0)
                if k >= 1 and abs(freq - k * f0) / freq < 0.03:
                    family = "melody"
            key = (family, round(freq / 4.0))
            phase = phases.get(key, rng.uniform(0, 2 * math.pi))
            # gentle crossfade via amplitude ramp at window edges
            sig += amp * np.sin(2 * math.pi * freq * t + phase)
            phases[key] = phase + 2 * math.pi * freq * N / 16000.0
        target = 10.0 ** (frame["rms_db"] / 20.0)
        noise = rng.standard_normal(N)
        noise *= 0.15 * target / max(math.sqrt(float((noise ** 2).mean())), 1e-12)
        out[i * N:(i + 1) * N] = sig + noise
    target = np.array([[10.0 ** (db / 20.0) for db in f["slice_rms_db"]]
                       for f in decoder.frames])
    recon = out[:n_win * N].reshape(n_win, N_SLICES, SLICE)
    r_rms = np.sqrt((recon ** 2).mean(axis=2))
    gain = np.ones_like(target)
    ok = (target >= SILENCE_RMS) & (r_rms >= SILENCE_RMS)
    gain[ok] = target[ok] / r_rms[ok]
    leak = (target < SILENCE_RMS) & (r_rms > target)
    gain[leak] = np.minimum(1.0, target[leak] / np.maximum(r_rms[leak], 1e-12))
    out = (recon * gain[:, :, None]).reshape(-1)
    peak = float(np.max(np.abs(out)))
    if peak > 1.0:
        out *= 1.0 / peak
    return out


def main():
    orig = json.load(open(os.path.join(BASE, "tinytunes-work", "kun-segment-analysis-peak.json")))
    decoder = Decoder(orig)
    partials = measure_partials(load_segment_samples(), len(decoder.frames))
    audio = decode_grouped(decoder, orig, 0, partials)
    wav = os.path.join(BASE, "tinytunes-work", "kun-segment-partials-grouped.wav")
    write_wav(wav, audio)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-af", "volume=6.9dB",
                    os.path.join(BASE, "your_files", "kun-segment-partials-grouped.mp3")],
                   check=True)
    print("built grouped segment")


if __name__ == "__main__":
    main()
