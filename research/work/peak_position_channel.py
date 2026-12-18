#!/usr/bin/env python3
"""Peak-position channel paired test (2026-12-12).

Peakiness stores how concentrated each bin is; decoder sharpens
toward bin centre, guessing peak location. Candidate channel:
peak position inside bin interval (-1..1, log scale), measured
from original segment FFT. Paired ON (true position) vs OFF
(centre), same peakiness scale 1.0, identical seeds.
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
from shield import shield_account
from phase_oracle import load_segment_samples


def measure_position(decoder, samples):
    n_win = len(decoder.frames)
    pos = np.zeros((n_win, len(decoder.freqs)))
    for i in range(n_win):
        seg = samples[i * N:(i + 1) * N]
        if len(seg) < N:
            seg = np.pad(seg, (0, N - len(seg)))
        power = np.abs(np.fft.rfft(seg)) ** 2
        for b in range(len(decoder.freqs)):
            mask = np.where(decoder.bin_of_fft == b)[0]
            if len(mask) >= 2:
                j = mask[np.argmax(power[mask])]
                f = decoder.fft_freqs[j]
                lo, hi = decoder.edges[b], decoder.edges[b + 1]
                centre = math.sqrt(lo * hi)
                pos[i, b] = math.log(f / centre) / max(math.log(hi / centre), 1e-9) if f > 0 else 0.0
    return np.clip(pos, -1.0, 1.0)


def decode(decoder, seed, peakiness, position):
    rng = np.random.default_rng(seed)
    phases = rng.uniform(0.0, 2.0 * math.pi, size=len(decoder.fft_freqs))
    fade = 160
    ramp = np.arange(fade) / fade
    n_win = len(decoder.frames)
    out = np.zeros(n_win * N)
    edges = decoder.edges
    pos = np.zeros(len(decoder.fft_freqs))
    for j, f in enumerate(decoder.fft_freqs):
        b = decoder.bin_of_fft[j]
        if b >= 0 and f > 0:
            lo, hi = edges[b], edges[b + 1]
            centre = math.sqrt(lo * hi)
            pos[j] = math.log(f / centre) / max(math.log(hi / centre), 1e-9)
    last = None
    for i, (frame, row) in enumerate(zip(decoder.frames, decoder.rows)):
        density = (10.0 ** (np.array(row) / 10.0)) / (2.0 * ENBW_HZ)
        amps = np.zeros(len(decoder.fft_freqs))
        base = np.sqrt(2.0 * density[decoder.bin_of_fft[decoder.valid]] * (16000 / N))
        pk = peakiness[i][decoder.bin_of_fft[decoder.valid]]
        k = np.log(np.maximum(pk, 1.0))
        centre_pos = position[i][decoder.bin_of_fft[decoder.valid]]
        shape = np.exp(-k * (pos[decoder.valid] - centre_pos) ** 2)
        bins_valid = decoder.bin_of_fft[decoder.valid]
        for b in np.unique(bins_valid):
            mask = bins_valid == b
            rms = math.sqrt(float((shape[mask] ** 2).mean()))
            if rms > 0:
                shape[mask] /= rms
        amps[decoder.valid] = base * shape
        spec = np.zeros(N, dtype=np.complex128)
        spec[1:N // 2] = (amps[1:N // 2] * (N / 2.0)) * np.exp(1j * phases[1:N // 2])
        spec[N // 2 + 1:] = np.conj(spec[1:N // 2][::-1])
        sig = np.fft.ifft(spec).real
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
    peak_amp = float(np.max(np.abs(out)))
    if peak_amp > 1.0:
        out *= 1.0 / peak_amp
    return out


def main():
    n_seeds = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    orig = json.load(open(os.path.join(BASE, "tinytunes-work", "kun-segment-analysis-peak.json")))
    decoder = Decoder(orig)
    peakiness = np.maximum(np.array(orig["peakiness"]["windows"], dtype=float), 1.0)
    position = measure_position(decoder, load_segment_samples())
    print(f"position mean|pos| {np.abs(position).mean():.3f}", flush=True)
    centre = np.zeros_like(position)
    deltas = []
    with tempfile.TemporaryDirectory() as tmp:
        for seed in range(n_seeds):
            pair = {}
            for label, pos in (("off", centre), ("on", position)):
                audio = decode(decoder, seed, peakiness, pos)
                path = os.path.join(tmp, "attempt.wav")
                write_wav(path, audio)
                out = subprocess.run([sys.executable, TOOL, path],
                                     capture_output=True, text=True, check=True)
                pair[label] = shield_account(orig, json.loads(out.stdout))
            deltas.append({d: pair["on"][d]["harvest"] - pair["off"][d]["harvest"]
                           for d in pair["on"]})
            print(f"seed {seed + 1}/{n_seeds}", flush=True)
    print("\nPeak-position paired deltas:")
    for domain in deltas[0]:
        vals = [d[domain] for d in deltas]
        print(f"  {domain:9s} mean {statistics.mean(vals):+.3f} "
              f"positive {sum(1 for v in vals if v > 0.01)}/{len(vals)} "
              f"negative {sum(1 for v in vals if v < -0.01)}/{len(vals)}")


if __name__ == "__main__":
    main()
