#!/usr/bin/env python3
"""New measurement channel prototype (2026-12-12, owner approved).

Evidence: stored smoothed magnitudes are the ceiling; phase
invention routes refuted. Candidate new channel: per-window,
per-picture-bin PEAKINESS = peak power / mean power inside the
bin interval, measured from the original audio. It carries how
concentrated energy is inside each bin (harmonic peak vs flat
noise) without storing phase or fine magnitudes.

Decoder use: sharpen the spread density inside each bin
interval toward its centre in proportion to peakiness.
Paired ON (measured peakiness) vs OFF (peakiness = 1 flat),
identical seeds, shield-accounted. Kun quiet segment.

Run: python3 peakiness_channel.py [n_seeds]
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
from phase_oracle import load_segment_samples

SEGMENT_JSON = os.path.join(BASE, "tinytunes-work", "kun-segment-analysis.json")


def measure_peakiness(decoder, samples):
    n_win = len(decoder.frames)
    peak = np.ones((n_win, len(decoder.freqs)))
    for i in range(n_win):
        seg = samples[i * N:(i + 1) * N]
        if len(seg) < N:
            seg = np.pad(seg, (0, N - len(seg)))
        power = np.abs(np.fft.rfft(seg)) ** 2
        for b in range(len(decoder.freqs)):
            mask = decoder.bin_of_fft == b
            if mask.sum() >= 2:
                vals = power[mask]
                peak[i, b] = float(vals.max() / max(vals.mean(), 1e-18))
    return peak


def decode(decoder, seed, peakiness):
    rng = np.random.default_rng(seed)
    phases = rng.uniform(0.0, 2.0 * math.pi, size=len(decoder.fft_freqs))
    fade = 160
    ramp = np.arange(fade) / fade
    n_win = len(decoder.frames)
    out = np.zeros(n_win * N)
    last = None
    # Position of each FFT freq inside its bin interval, -1..1.
    edges = decoder.edges
    pos = np.zeros(len(decoder.fft_freqs))
    for j, f in enumerate(decoder.fft_freqs):
        b = decoder.bin_of_fft[j]
        if b >= 0:
            lo, hi = edges[b], edges[b + 1]
            centre = math.sqrt(lo * hi)
            pos[j] = (math.log(f / centre) / max(math.log(hi / centre), 1e-9)
                      if f > 0 else 0.0)
    for i, (frame, row) in enumerate(zip(decoder.frames, decoder.rows)):
        density = (10.0 ** (np.array(row) / 10.0)) / (2.0 * ENBW_HZ)
        amps = np.zeros(len(decoder.fft_freqs))
        base = np.sqrt(2.0 * density[decoder.bin_of_fft[decoder.valid]] * (16000 / N))
        # Sharpen: weight by exp(-k * pos^2), k from peakiness.
        pk = peakiness[i][decoder.bin_of_fft[decoder.valid]]
        k = np.log(np.maximum(pk, 1.0))
        shape = np.exp(-k * pos[decoder.valid] ** 2)
        # Energy-preserving per bin: normalise shape RMS within each bin.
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
    n_seeds = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    orig = json.load(open(SEGMENT_JSON))
    decoder = Decoder(orig)
    if os.environ.get("TOOL_PEAKINESS"):
        peak_doc = json.load(open(os.path.join(
            BASE, "tinytunes-work", "kun-segment-analysis-peak.json")))
        peakiness = np.array(peak_doc["peakiness"]["windows"], dtype=float)
        scale = float(os.environ.get("PEAK_SCALE", "0.5"))
        peakiness = np.maximum(peakiness, 1.0) ** scale
    else:
        samples = load_segment_samples()
        peakiness = measure_peakiness(decoder, samples)
    print(f"peakiness median {np.median(peakiness):.2f} "
          f"p90 {np.percentile(peakiness, 90):.2f} max {peakiness.max():.2f}",
          flush=True)
    flat = np.ones_like(peakiness)
    deltas = []
    with tempfile.TemporaryDirectory() as tmp:
        for seed in range(n_seeds):
            pair = {}
            for label, pk in (("off", flat), ("on", peakiness)):
                audio = decode(decoder, seed, pk)
                path = os.path.join(tmp, "attempt.wav")
                write_wav(path, audio)
                out = subprocess.run([sys.executable, TOOL, path],
                                     capture_output=True, text=True, check=True)
                pair[label] = shield_account(orig, json.loads(out.stdout))
            deltas.append({d: pair["on"][d]["harvest"] - pair["off"][d]["harvest"]
                           for d in pair["on"]})
            print(f"seed {seed + 1}/{n_seeds}", flush=True)
    print("\nPeakiness channel paired deltas (mean, sign):")
    for domain in deltas[0]:
        vals = [d[domain] for d in deltas]
        print(f"  {domain:9s} mean {statistics.mean(vals):+.3f} "
              f"positive {sum(1 for v in vals if v > 0.01)}/{len(vals)} "
              f"negative {sum(1 for v in vals if v < -0.01)}/{len(vals)}")


if __name__ == "__main__":
    main()
