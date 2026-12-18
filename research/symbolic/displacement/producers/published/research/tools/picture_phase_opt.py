#!/usr/bin/env python3
"""Picture-row phase optimization ceiling test (2026-12-12).

Iterative magnitude enforcement was refuted: smoothed density
erases peaks. Next approach: optimize sub-sine phases per
window directly against the stored picture row (the actual
measurement), starting from coherent phase.

Ceiling test on sample windows first: variables = phase per
4 Hz grid frequency; objective = squared dB error between
re-measured Goertzel row and stored row. Gradient by autograd-
free analytic form: Goertzel at bin f is linear in the complex
spectrum; use scipy L-BFGS with numerical gradient on a
reduced grid (every 4th frequency free, others coherent) to
keep it tractable, then measure row correlation gain.

Run: python3 picture_phase_opt.py
"""
import json
import math
import os
import sys

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from attempt_engine import Decoder, BASE, N, ENBW_HZ

SEGMENT_JSON = os.path.join(BASE, "tinytunes-work", "kun-segment-analysis.json")


def goertzel_row(samples, freqs, sr=16000):
    n = np.arange(len(samples))
    out = []
    for f in freqs:
        w = 2.0 * math.pi * f / sr
        coeff = 2.0 * math.cos(w)
        s0 = s1 = s2 = 0.0
        # Vectorised equivalent: DFT at exact frequency.
        c = np.sum(samples * np.exp(-1j * w * n))
        amp = 2.0 * abs(c) / len(samples)
        out.append(20.0 * math.log10(max(amp, 1e-6)))
    return np.array(out)


def main():
    orig = json.load(open(SEGMENT_JSON))
    decoder = Decoder(orig)
    rng = np.random.default_rng(0)
    coherent = rng.uniform(0.0, 2.0 * math.pi, size=len(decoder.fft_freqs))
    # Sample windows spread across the segment.
    window_ids = [20, 60, 100, 140, 180, 220]
    for wi in window_ids:
        row = np.array(decoder.rows[wi])
        density = (10.0 ** (row / 10.0)) / (2.0 * ENBW_HZ)
        amps = np.zeros(len(decoder.fft_freqs))
        amps[decoder.valid] = np.sqrt(
            2.0 * density[decoder.bin_of_fft[decoder.valid]] * (16000 / N))

        def synth(phases):
            spec = np.zeros(N, dtype=np.complex128)
            spec[1:N // 2] = (amps[1:N // 2] * (N / 2.0)) * np.exp(1j * phases[1:N // 2])
            spec[N // 2 + 1:] = np.conj(spec[1:N // 2][::-1])
            return np.fft.ifft(spec).real

        def row_err(phases):
            measured = goertzel_row(synth(phases), decoder.freqs)
            return float(np.mean((measured - row) ** 2)), measured

        base_err, base_row = row_err(coherent)
        base_corr = float(np.corrcoef(base_row, row)[0, 1])
        # Free variables: phase offsets at picture-bin centre frequencies,
        # interpolated across the grid (64 variables).
        idx = np.clip(np.searchsorted(decoder.fft_freqs, decoder.freqs), 0,
                      len(decoder.fft_freqs) - 1)

        def objective(offsets):
            full = coherent + np.interp(decoder.fft_freqs, decoder.freqs, offsets)
            err, _ = row_err(full)
            return err

        result = minimize(objective, np.zeros(64), method="Nelder-Mead",
                          options={"maxiter": 400, "xatol": 0.05, "fatol": 0.01})
        full = coherent + np.interp(decoder.fft_freqs, decoder.freqs, result.x)
        opt_err, opt_row = row_err(full)
        opt_corr = float(np.corrcoef(opt_row, row)[0, 1])
        print(f"window {wi}: coherent row corr {base_corr:.3f} err {base_err:.2f} -> "
              f"optimized corr {opt_corr:.3f} err {opt_err:.2f}", flush=True)


if __name__ == "__main__":
    main()
