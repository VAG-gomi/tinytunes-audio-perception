"""D1 spread-decoder refinement: even denser sub-sine spacing (0.5 Hz) (2026-12-10).

Owner order: "Try even denser spacing (0.5 Hz)."

The 4 Hz spread decoder (spread_decoder_prototype.py) passes the
bands but the picture is capped at 67% by the random-phase
fluctuation: each Goertzel bin sees only ~2-3 sub-sines, so the
re-measured density wobbles by ~5.7 dB std. This refinement puts
the sub-sines every 2 Hz instead of every 4 Hz, so each bin sees
~4-5 contributors and the wobble shrinks. Expected: the picture
correlation lifts toward 85-90%, probably not 99%.

MATHEMATICS (same derivation, denser grid)
------------------------------------------
Density S_i from the point picture row (S_i = 10^(dB_i/10) / 8,
power per Hz; ENBW = 4 Hz). A sub-sine in a sub-interval of width
df carries power S_i*df, amplitude sqrt(2*S_i*df). Here df = 2 Hz,
so the amplitude is sqrt(4*S_i).

IMPLEMENTATION (the fast, exact way)
------------------------------------
A 0.5 Hz grid over a 0.25 s window would need sub-sines that do not
complete an integer number of cycles in the window, so the FFT
grid (4 Hz) cannot give it. Instead, build each window as a slice
of a 2 s signal: a 32000-point IFFT has a 0.5 Hz grid, and any
4000-sample slice of it is exactly the sum of those sub-sines over
0.25 s (a sine is a sine at any time origin; the phases are random
anyway). The IFFT computes the sum in microseconds, so the full
Kun run takes seconds, not the ~15 minutes the explicit
sine-by-sine sum would need. Mathematically identical to the
explicit sum -- the IFFT is only the arithmetic, not a different
signal.

Per window: build the Hermitian 8000-point spectrum (sub-sines at
2 Hz from 50 to 7998 Hz, amplitudes sqrt(4*S_i) from the picture
interval containing each grid frequency, random phases, seeded;
below 50 Hz and at Nyquist: zero), IFFT, take the first 4000
samples. Then exactly as the 4 Hz decoder: per-window RMS rescale
to the measured RMS, 10 ms crossfade, second per-window RMS
rescale, one global peak normalisation (stated).

KNOWN LIMITS (to be measured, not assumed)
------------------------------------------
* Denser spacing reduces the phase-noise part of the fluctuation
  only. Systematic effects (tone overstatement, the last-bin
  Nyquist zeroing) do not shrink. If the picture stays capped,
  the cap is systematic, not noise -- and that is itself a finding.
* A tone still becomes a narrowband noise cluster ~w_i wide.

Numpy is used here only, in the workspace. The tool is untouched.

Run: python3 spread_decoder_dense.py <analysis.json> <out.wav>
"""

import json
import math
import struct
import sys

import numpy as np

sys.path.insert(0, "/home/hatch/workspace/tinytunes-audio-perception")
import audio_perception as ap
from interval_picture_prototype import bin_widths  # noqa: F401  (kept for parity)

SAMPLE_RATE = 16000
WINDOW_SEC = 0.25
N = int(SAMPLE_RATE * WINDOW_SEC)  # 4000 samples per window
N_FFT = 32000  # 2 s -> 0.5 Hz grid
ENBW_HZ = 4.0
DF_HZ = 0.5
FADE_SEC = 0.01


def interval_edges(freqs: np.ndarray) -> np.ndarray:
    edges = np.empty(len(freqs) + 1)
    edges[0] = freqs[0]
    edges[-1] = freqs[-1]
    edges[1:-1] = np.sqrt(freqs[:-1] * freqs[1:])
    return edges


def main(analysis_path: str, out_path: str) -> None:
    with open(analysis_path) as fh:
        result = json.load(fh)
    freqs = np.array(result["picture"]["frequencies_hz"], dtype=np.float64)
    rows = result["picture"]["windows_db"]
    frames = result["timeline"]
    assert len(rows) == len(frames), f"picture rows {len(rows)} != frames {len(frames)}"

    edges = interval_edges(freqs)
    # 0.5 Hz grid for the 32000-point FFT: k = 0..16000 -> 0..8000 Hz.
    grid_freqs = np.arange(N_FFT // 2 + 1) * (SAMPLE_RATE / N_FFT)
    bin_of_grid = np.searchsorted(edges, grid_freqs, side="right") - 1
    bin_of_grid = np.where((grid_freqs >= edges[0]) & (grid_freqs <= edges[-1]),
                           bin_of_grid, -1)
    bin_of_grid[0] = -1   # DC
    bin_of_grid[-1] = -1  # Nyquist (8000 Hz) -- set to zero
    n_sub = int((bin_of_grid >= 0).sum())
    print(f"sub-sines per window: {n_sub} (0.5 Hz grid, 50-7998 Hz); "
          f"first picture interval holds "
          f"{int(((grid_freqs >= edges[0]) & (grid_freqs < edges[1])).sum())} sub-sine(s)")

    rng = np.random.default_rng(0)  # deterministic phases
    out = np.zeros(len(frames) * N, dtype=np.float64)
    fade = int(FADE_SEC * SAMPLE_RATE)
    ramp = np.arange(fade, dtype=np.float64) / fade
    last_sig = None

    for i, (frame, row) in enumerate(zip(frames, rows)):
        density = (10.0 ** (np.array(row, dtype=np.float64) / 10.0)) / (2.0 * ENBW_HZ)
        amps = np.zeros(len(grid_freqs))
        valid = bin_of_grid >= 0
        amps[valid] = np.sqrt(2.0 * density[bin_of_grid[valid]] * DF_HZ)
        phases = rng.uniform(0.0, 2.0 * math.pi, size=len(grid_freqs))
        spec = np.zeros(N_FFT, dtype=np.complex128)
        spec[1:N_FFT // 2] = (amps[1:N_FFT // 2] * (N_FFT / 2.0)) * np.exp(1j * phases[1:N_FFT // 2])
        spec[N_FFT // 2 + 1:] = np.conj(spec[1:N_FFT // 2][::-1])
        full = np.fft.ifft(spec).real
        sig = full[:N]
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

    # Second per-window RMS rescale (same correction as the other
    # decoders: the crossfade mixes a loud neighbour into a quiet
    # window's tail).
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
    print(f"windows {len(frames)}, samples {out.size}, duration {out.size / SAMPLE_RATE:.3f} s")
    print(f"peak amplitude before normalisation {peak:.4f} (full scale is 1.0)")
    if peak > 1.0:
        gain = 1.0 / peak
        out *= gain
        print(f"normalised by {gain:.4f} ({20.0 * math.log10(gain):.2f} dB); peak now 1.0, nothing clipped")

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
    print(f"wrote {out_path} (IEEE float WAV)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
