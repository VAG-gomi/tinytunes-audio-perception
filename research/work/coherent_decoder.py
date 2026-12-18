#!/usr/bin/env python3
"""Phase prototype 1 (2026-12-11, owner order): coherent-phase spread decoder.

The accepted spread decoder draws fresh random phases every
0.25 s window. Real tonal sound does not: its phase is continuous.
On the 4 Hz FFT grid every sub-sine completes an integer number
of cycles per 0.25 s window, so holding each frequency's phase
fixed across windows IS phase-continuous synthesis — the same
oscillators keep sounding, only their amplitudes follow the
picture. Everything else is identical to the accepted decoder:
density spread, per-window RMS rescale, 10 ms crossfade, slice
envelope (with fix 3 silence handling), peak normalisation.

Question: does phase continuity alone restore tonality (flatness,
YIN frames), move the picture rows, and change what the ear hears?

Run: python3 coherent_decoder.py <analysis.json> <out.wav>
"""
import json
import math
import struct
import sys

import numpy as np

SAMPLE_RATE = 16000
N = 4000          # samples per 0.25 s window
SLICE = 500       # samples per 31.25 ms slice
N_SLICES = 8
ENBW_HZ = 4.0
FADE = int(0.01 * SAMPLE_RATE)
SILENCE_RMS = 10.0 ** (-80.0 / 20.0)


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
    edges = interval_edges(freqs)
    fft_freqs = np.arange(N // 2 + 1) * (SAMPLE_RATE / N)
    bin_of_fft = np.searchsorted(edges, fft_freqs, side="right") - 1
    bin_of_fft = np.where((fft_freqs >= edges[0]) & (fft_freqs <= edges[-1]),
                          bin_of_fft, -1)
    bin_of_fft[0] = -1
    bin_of_fft[-1] = -1
    valid = bin_of_fft >= 0

    # THE CHANGE: phases drawn once per frequency, held all file.
    # Variants: random (default), zero, linear (align at centre).
    import os
    variant = os.environ.get("PHASE_VARIANT", "random")
    if variant == "zero":
        phases = np.zeros(len(fft_freqs))
    elif variant == "linear":
        phases = -2.0 * math.pi * fft_freqs * (N / 2) / SAMPLE_RATE
    else:
        rng = np.random.default_rng(0)
        phases = rng.uniform(0.0, 2.0 * math.pi, size=len(fft_freqs))
    phase_factor = np.exp(1j * phases)

    out = np.zeros(len(frames) * N, dtype=np.float64)
    ramp = np.arange(FADE, dtype=np.float64) / FADE
    last_sig = None
    for i, (frame, row) in enumerate(zip(frames, rows)):
        density = (10.0 ** (np.array(row, dtype=np.float64) / 10.0)) / (2.0 * ENBW_HZ)
        amps = np.zeros(len(fft_freqs))
        amps[valid] = np.sqrt(2.0 * density[bin_of_fft[valid]] * (SAMPLE_RATE / N))
        spec = np.zeros(N, dtype=np.complex128)
        spec[1:N // 2] = (amps[1:N // 2] * (N / 2.0)) * phase_factor[1:N // 2]
        spec[N // 2 + 1:] = np.conj(spec[1:N // 2][::-1])
        sig = np.fft.ifft(spec).real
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
            out[start - FADE:start] = out[start - FADE:start] * (1.0 - ramp) + sig[:FADE] * ramp
            out[start:start + N - FADE] = sig[FADE:]
        last_sig = sig
    if last_sig is not None:
        out[-FADE:] = last_sig[-FADE:]

    for i, frame in enumerate(frames):
        start = i * N
        target_rms = 10.0 ** (frame["rms_db"] / 20.0)
        seg = out[start:start + N]
        cur = math.sqrt(float((seg ** 2).mean())) if seg.size else 0.0
        if cur > 0.0 and target_rms > 0.0:
            seg *= target_rms / cur
        elif target_rms == 0.0:
            seg[:] = 0.0

    # Slice envelope, same as the accepted decoder incl. fix 3.
    target = np.array([[10.0 ** (db / 20.0) for db in f["slice_rms_db"]]
                       for f in frames])
    n_win = len(frames)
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
