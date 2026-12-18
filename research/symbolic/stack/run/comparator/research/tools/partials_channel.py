#!/usr/bin/env python3
"""Partials channel prototype (2026-12-12, owner direction).

Industry lesson, our way: store strongest spectral peaks per
window (exact freq + amplitude), decoder rebuilds clean
phase-continuous sines + shaped residual noise. Paired vs
peak-position decoder, identical seeds, shield-accounted.
"""
import json
import math
import os
import statistics
import subprocess
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from attempt_engine import Decoder, write_wav, TOOL, BASE, N, SLICE, N_SLICES, SILENCE_RMS
from shield import shield_account
from phase_oracle import load_segment_samples
from peak_position_channel import decode as peakpos_decode, measure_position

TOP_K = 48


def measure_partials(samples, n_win):
    partials = []
    window = np.hanning(N)
    for i in range(n_win):
        seg = samples[i * N:(i + 1) * N]
        if len(seg) < N:
            seg = np.pad(seg, (0, N - len(seg)))
        spec = np.fft.rfft(seg * window)
        mag = np.abs(spec) * 2.0 / window.sum()
        peaks = []
        for j in range(2, len(mag) - 2):
            if mag[j] > mag[j - 1] and mag[j] >= mag[j + 1] and mag[j] > 0.001:
                # parabolic interpolation
                a, b, c = mag[j - 1], mag[j], mag[j + 1]
                denom = a - 2 * b + c
                shift = 0.5 * (a - c) / denom if denom != 0 else 0.0
                freq = (j + shift) * 16000 / N
                amp = b - 0.25 * (a - c) * shift
                if 40 <= freq <= 8000:
                    peaks.append((float(freq), float(amp)))
        peaks.sort(key=lambda p: -p[1])
        partials.append(peaks[:TOP_K])
    return partials


def decode_partials(decoder, seed, partials, residual_frac=0.15):
    rng = np.random.default_rng(seed)
    n_win = len(decoder.frames)
    out = np.zeros(n_win * N)
    phases = {}
    t = np.arange(N) / 16000.0
    for i, frame in enumerate(decoder.frames):
        sig = np.zeros(N)
        for freq, amp in partials[i]:
            key = round(freq / 4.0)
            phase = phases.get(key, rng.uniform(0, 2 * math.pi))
            sig += amp * np.sin(2 * math.pi * freq * t + phase)
            phases[key] = phase + 2 * math.pi * freq * N / 16000.0
        # shaped residual noise: white noise scaled to residual share
        target = 10.0 ** (frame["rms_db"] / 20.0)
        cur = math.sqrt(float((sig ** 2).mean())) if len(sig) else 0.0
        noise = rng.standard_normal(N)
        noise *= residual_frac * target / max(math.sqrt(float((noise ** 2).mean())), 1e-12)
        sig = sig + noise
        # envelope slices
        start = i * N
        out[start:start + N] = sig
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
    n_seeds = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    orig = json.load(open(os.path.join(BASE, "tinytunes-work", "kun-segment-analysis-peak.json")))
    decoder = Decoder(orig)
    samples = load_segment_samples()
    partials = measure_partials(samples, len(decoder.frames))
    print(f"partials per window mean {statistics.mean(len(p) for p in partials):.1f}", flush=True)
    pk = np.maximum(np.array(orig["peakiness"]["windows"], dtype=float), 1.0)
    pos = measure_position(decoder, samples)
    deltas = []
    with tempfile.TemporaryDirectory() as tmp:
        for seed in range(n_seeds):
            pair = {}
            for label, audio in (
                ("off", peakpos_decode(decoder, seed, pk, pos)),
                ("on", decode_partials(decoder, seed, partials)),
            ):
                path = os.path.join(tmp, "attempt.wav")
                write_wav(path, audio)
                out = subprocess.run([sys.executable, TOOL, path],
                                     capture_output=True, text=True, check=True)
                pair[label] = shield_account(orig, json.loads(out.stdout))
                if seed == 0:
                    keep = os.path.join(BASE, "tinytunes-work", f"kun-segment-partials-{label}.wav")
                    write_wav(keep, audio)
                    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", keep,
                                    "-af", "volume=6.9dB",
                                    os.path.join(BASE, "your_files",
                                                 f"kun-segment-partials-{label}.mp3")],
                                   check=True)
            deltas.append({d: pair["on"][d]["harvest"] - pair["off"][d]["harvest"]
                           for d in pair["on"]})
            print(f"seed {seed + 1}/{n_seeds}", flush=True)
    print("\nPartials vs peak-position paired deltas:")
    for domain in deltas[0]:
        vals = [d[domain] for d in deltas]
        print(f"  {domain:9s} mean {statistics.mean(vals):+.3f} "
              f"positive {sum(1 for v in vals if v > 0.01)}/{len(vals)} "
              f"negative {sum(1 for v in vals if v < -0.01)}/{len(vals)}")


if __name__ == "__main__":
    main()
