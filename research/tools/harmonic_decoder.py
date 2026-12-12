#!/usr/bin/env python3
"""Phase prototype 2 (2026-12-11, owner order): harmonic locking.

Prototype 1 showed phase continuity moves the picture bar
(52.5% -> 76.4%) but does not restore tonality: within a window,
~2000 sub-sines with random relative phases sum to a
non-periodic waveform, so flatness stays high and YIN cannot lock.

Real tonal sound is periodic at the fundamental. This decoder
splits synthesis by the tool's own separation measurement:
  * Harmonic layer (share = harmonic_fraction): additive
    oscillators at k*f0, f0 = the window's tracked melody pitch,
    amplitude from the picture density at k*f0
    (A_k = sqrt(2 * S(k*f0) * f0)), phase continuous across
    windows, amplitude interpolated between windows.
  * Residual layer (share = 1 - harmonic_fraction): the coherent
    spread synthesis of prototype 1.
Layers are scaled by sqrt(share), summed, RMS-rescaled per
window, slice envelope applied (fix 3 handling), peak normalised.

Question: does harmonic locking restore tonality (flatness, YIN)
without losing the picture/bands/onsets the coherent decoder won?

Run: python3 harmonic_decoder.py <analysis.json> <out.wav>
"""
import json
import math
import struct
import sys

import numpy as np

SAMPLE_RATE = 16000
N = 4000
SLICE = 500
N_SLICES = 8
ENBW_HZ = 4.0
FADE = int(0.01 * SAMPLE_RATE)
SILENCE_RMS = 10.0 ** (-80.0 / 20.0)
MAX_HARMONIC = 120


def interval_edges(freqs):
    edges = np.empty(len(freqs) + 1)
    edges[0] = freqs[0]
    edges[-1] = freqs[-1]
    edges[1:-1] = np.sqrt(freqs[:-1] * freqs[1:])
    return edges


def main(analysis_path, out_path):
    result = json.load(open(analysis_path))
    freqs = np.array(result["picture"]["frequencies_hz"], dtype=np.float64)
    rows = result["picture"]["windows_db"]
    frames = result["timeline"]
    melody = result["melody"]["pitch_hz"]
    harmonic_fraction = result["separation"]["harmonic_fraction"]
    edges = interval_edges(freqs)
    fft_freqs = np.arange(N // 2 + 1) * (SAMPLE_RATE / N)
    bin_of_fft = np.searchsorted(edges, fft_freqs, side="right") - 1
    bin_of_fft = np.where((fft_freqs >= edges[0]) & (fft_freqs <= edges[-1]),
                          bin_of_fft, -1)
    bin_of_fft[0] = -1
    bin_of_fft[-1] = -1
    valid = bin_of_fft >= 0

    rng = np.random.default_rng(0)
    phase_factor = np.exp(1j * rng.uniform(0.0, 2.0 * math.pi, size=len(fft_freqs)))

    n_win = len(frames)
    spread = np.zeros(n_win * N, dtype=np.float64)
    harmonic = np.zeros(n_win * N, dtype=np.float64)
    ramp = np.arange(FADE, dtype=np.float64) / FADE
    t = np.arange(N, dtype=np.float64) / SAMPLE_RATE
    osc_phase = np.zeros(MAX_HARMONIC + 1)   # phase per harmonic number
    prev_amps = np.zeros(MAX_HARMONIC + 1)
    last_sig = None

    for i, (frame, row) in enumerate(zip(frames, rows)):
        density = (10.0 ** (np.array(row, dtype=np.float64) / 10.0)) / (2.0 * ENBW_HZ)
        import os
        alpha = float(os.environ.get("HARMONIC_ALPHA", "1.0"))
        h = harmonic_fraction[i] * alpha

        # Residual: coherent spread.
        amps = np.zeros(len(fft_freqs))
        amps[valid] = np.sqrt(2.0 * density[bin_of_fft[valid]] * (SAMPLE_RATE / N))
        spec = np.zeros(N, dtype=np.complex128)
        spec[1:N // 2] = (amps[1:N // 2] * (N / 2.0)) * phase_factor[1:N // 2]
        spec[N // 2 + 1:] = np.conj(spec[1:N // 2][::-1])
        sig = np.fft.ifft(spec).real * math.sqrt(max(0.0, 1.0 - h))
        start = i * N
        if i == 0:
            spread[start:start + N] = sig
        else:
            spread[start - FADE:start] = spread[start - FADE:start] * (1.0 - ramp) + sig[:FADE] * ramp
            spread[start:start + N - FADE] = sig[FADE:]
        last_sig = sig

        # Harmonic layer: oscillators at k*f0.
        f0_frames = melody[i * 5:(i + 1) * 5] or [220.0]
        f0 = float(np.median(f0_frames))
        f0 = min(max(f0, 40.0), 1000.0)
        k_max = min(MAX_HARMONIC, int(8000.0 / f0))
        ks = np.arange(1, k_max + 1)
        harm_freqs = ks * f0
        # Density at harmonic frequencies via picture intervals.
        bins = np.searchsorted(edges, harm_freqs, side="right") - 1
        bins = np.clip(bins, 0, len(freqs) - 1)
        harm_amps = np.zeros(MAX_HARMONIC + 1)
        harm_amps[1:k_max + 1] = np.sqrt(2.0 * density[bins] * f0) * math.sqrt(max(0.0, h))
        # Amplitude interpolation across the window (prev -> current).
        amp_ramp = prev_amps[1:k_max + 1][:, None] + \
            (harm_amps[1:k_max + 1] - prev_amps[1:k_max + 1])[:, None] * (t / t[-1])[None, :]
        phase = osc_phase[1:k_max + 1][:, None] + 2.0 * math.pi * harm_freqs[:, None] * t[None, :]
        harmonic[start:start + N] = (amp_ramp * np.cos(phase)).sum(axis=0)
        osc_phase[1:k_max + 1] = (osc_phase[1:k_max + 1] +
                                  2.0 * math.pi * harm_freqs * (N / SAMPLE_RATE)) % (2.0 * math.pi)
        prev_amps = harm_amps
    if last_sig is not None:
        spread[-FADE:] = last_sig[-FADE:]

    out = spread + harmonic
    # Per-window RMS rescale, then slice envelope (fix 3 handling).
    for i, frame in enumerate(frames):
        start = i * N
        target_rms = 10.0 ** (frame["rms_db"] / 20.0)
        seg = out[start:start + N]
        cur = math.sqrt(float((seg ** 2).mean())) if seg.size else 0.0
        if cur > 0.0 and target_rms > 0.0:
            seg *= target_rms / cur
        elif target_rms == 0.0:
            seg[:] = 0.0
    target = np.array([[10.0 ** (db / 20.0) for db in f["slice_rms_db"]]
                       for f in frames])
    recon = out[:n_win * N].reshape(n_win, N_SLICES, SLICE)
    r_rms = np.sqrt((recon ** 2).mean(axis=2))
    gain = np.ones_like(target)
    ok = (target >= SILENCE_RMS) & (r_rms >= SILENCE_RMS)
    gain[ok] = target[ok] / r_rms[ok]
    leak = (target < SILENCE_RMS) & (r_rms > target)
    gain[leak] = np.minimum(1.0, target[leak] / np.maximum(r_rms[leak], 1e-12))
    quiet = (target >= SILENCE_RMS) & (r_rms < SILENCE_RMS) & (r_rms > 0)
    gain[quiet] = np.minimum(32.0, target[quiet] / r_rms[quiet])
    out = (recon * gain[:, :, None]).reshape(-1)
    print(f"windows {n_win}, slices modulated {int(ok.sum())}, "
          f"scaled down {int(leak.sum())}, scaled up {int(quiet.sum())}")

    peak = float(np.max(np.abs(out))) if out.size else 0.0
    print(f"peak amplitude before normalisation {peak:.4f}")
    if peak > 1.0:
        g = 1.0 / peak
        out *= g
        print(f"normalised by {g:.4f} ({20.0 * math.log10(g):.2f} dB); peak now 1.0")
    else:
        print("no normalisation needed; gain 0.00 dB")

    data = out.astype("<f4").tobytes()
    header = struct.pack("<4sI4s4sIHHIIHH4sI", b"RIFF", 36 + len(data), b"WAVE",
                         b"fmt ", 16, 3, 1, SAMPLE_RATE, SAMPLE_RATE * 4, 4, 32,
                         b"data", len(data))
    with open(out_path, "wb") as fh:
        fh.write(header)
        fh.write(data)
    print(f"wrote {out_path} (IEEE float WAV)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
