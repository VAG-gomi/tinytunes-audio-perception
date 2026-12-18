#!/usr/bin/env python3
"""Job 2 (2026-12-12): separation given a real decoder role.

V4 evidence: separation channel carried near nothing because it
only scaled the harmonic blend. Stronger role: split synthesis
by the measured harmonic fraction per window.
  holding part (share h): coherent fixed phase (sustained)
  hitting part (share 1-h): fresh random phase every window
    (transient-like), slice envelope applied as usual
Separation OFF = constant h=0.5 for every window (same total
energy split, no measured information). Paired across seeds,
identical recipe otherwise. Shield-accounted deltas.

Run: python3 separation_role_test.py [segment] [n_seeds]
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
from attempt_engine import Decoder, write_wav, TOOL, BASE, N, SLICE, N_SLICES, ENBW_HZ, SILENCE_RMS
from attempt_engine_v4 import shield_account

RECIPE = {"alpha": 0.3, "alpha_bass": 1.0, "alpha_treble": 1.0,
          "harm_width": 0.0, "gamma": 1.0, "envelope": 1.0,
          "phase_drift": 0.0, "sep_use": 1.0, "fade_ms": 10.0,
          "seed": 0.0, "ch_melody": 1.0, "ch_picture": 1.0}


def decode_split(decoder, seed, use_separation):
    rng = np.random.default_rng(seed)
    base_phases = rng.uniform(0.0, 2.0 * math.pi, size=len(decoder.fft_freqs))
    fade = 160
    ramp = np.arange(fade) / fade
    n_win = len(decoder.frames)
    out = np.zeros(n_win * N)
    last = None
    for i, (frame, row) in enumerate(zip(decoder.frames, decoder.rows)):
        density = (10.0 ** (np.array(row) / 10.0)) / (2.0 * ENBW_HZ)
        import os
        const_h = float(os.environ.get("CONST_H", "0.5"))
        h = float(decoder.harm_frac[i]) if use_separation else const_h
        amps = np.zeros(len(decoder.fft_freqs))
        amps[decoder.valid] = np.sqrt(
            2.0 * density[decoder.bin_of_fft[decoder.valid]] * (16000 / N))
        sig = np.zeros(N)
        for share, phases in ((h, base_phases),
                              (1.0 - h, rng.uniform(0.0, 2.0 * math.pi,
                                                     size=len(decoder.fft_freqs)))):
            if share <= 0.0:
                continue
            spec = np.zeros(N, dtype=np.complex128)
            spec[1:N // 2] = (amps[1:N // 2] * (N / 2.0)) * np.exp(1j * phases[1:N // 2])
            spec[N // 2 + 1:] = np.conj(spec[1:N // 2][::-1])
            sig += np.fft.ifft(spec).real * math.sqrt(share)
        start = i * N
        if i == 0:
            out[start:start + N] = sig
        else:
            out[start - fade:start] = out[start - fade:start] * (1 - ramp) + sig[:fade] * ramp
            out[start:start + N - fade] = sig[fade:]
        last = sig
    if last is not None:
        out[-fade:] = last[-fade:]
    for i, frame in enumerate(decoder.frames):
        start = i * N
        target = 10.0 ** (frame["rms_db"] / 20.0)
        seg = out[start:start + N]
        cur = math.sqrt(float((seg ** 2).mean()))
        if cur > 0 and target > 0:
            seg *= target / cur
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
    segment = sys.argv[1] if len(sys.argv) > 1 else "kun-segment-analysis.json"
    n_seeds = int(sys.argv[2]) if len(sys.argv) > 2 else 20
    orig = json.load(open(os.path.join(BASE, "tinytunes-work", segment)))
    decoder = Decoder(orig)
    deltas = []
    with tempfile.TemporaryDirectory() as tmp:
        for seed in range(n_seeds):
            pair = {}
            for label, use in (("off", False), ("on", True)):
                samples = decode_split(decoder, seed, use)
                path = os.path.join(tmp, "attempt.wav")
                write_wav(path, samples)
                out = subprocess.run([sys.executable, TOOL, path],
                                     capture_output=True, text=True, check=True)
                pair[label] = shield_account(orig, json.loads(out.stdout))
            deltas.append({d: pair["on"][d]["harvest"] - pair["off"][d]["harvest"]
                           for d in pair["on"]})
            print(f"seed {seed + 1}/{n_seeds}", flush=True)
    print(f"\nSeparation role paired deltas on {segment} (mean, sign):")
    for domain in deltas[0]:
        vals = [d[domain] for d in deltas]
        print(f"  {domain:9s} mean {statistics.mean(vals):+.3f} "
              f"positive {sum(1 for v in vals if v > 0.01)}/{len(vals)} "
              f"negative {sum(1 for v in vals if v < -0.01)}/{len(vals)}")


if __name__ == "__main__":
    main()
