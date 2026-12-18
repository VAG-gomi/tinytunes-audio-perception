"""D1 spread-decoder prototype (2026-12-10, owner order).

Our own law, derived from mathematics and physics, not copied from
a paper. The papers were consulted, then doubted, then set aside;
this is built from first principles and judged by prototype numbers.

MATHEMATICS (derivation, stated plainly)
----------------------------------------
The picture row's dB_i is a POINT DENSITY measurement: a sine of
amplitude A at the bin reads 20*log10(A) dB. Its point power is
A^2/2, and the density is that power spread over the window's
equivalent noise bandwidth (ENBW = 4 Hz for the rectangular 0.25 s
window), so S_i = 10^(dB_i/10) / 8  (linear power per Hz).
The interval power is P_i = S_i * w_i, where w_i is the bin's
interval width (geometric midpoints, edges at 50 and 8000 Hz).

The one-sine-per-bin decoder concentrates P_i onto a line at the bin
frequency. That is the mirage: the next measurement reads the
concentrated line as a density and gets it wrong by sqrt(w_i/4).
The spread decoder instead realises the density S_i over the whole
interval, as many sub-sines, each carrying its share of the power:
a sub-sine in a sub-interval of width df carries power S_i*df, so
its amplitude is sqrt(2*S_i*df).

IMPLEMENTATION
--------------
The FFT grid for a 0.25 s window is exactly 4 Hz -- the ENBW -- so
each FFT bin IS a sub-sine with df = 4 Hz. For each window:
  * compute S_i from the picture row (point dB -> density);
  * for each FFT bin frequency f (0..8000 Hz, step 4 Hz), find the
    picture interval containing f and set the sub-sine amplitude
    a = sqrt(8*S_i)  (since 2*S_i*4 = 8*S_i);
  * FFT bins below 50 Hz get zero -- the picture says nothing there,
    same as the one-sine decoder, which has no sine below 50 Hz;
  * give each sub-sine a random phase (seeded, reproducible), build
    the Hermitian spectrum, and inverse-FFT to get the window.
Then, exactly as the one-sine decoder: per-window RMS rescale to the
measured RMS, 10 ms crossfade between windows, a second per-window
RMS rescale (the crossfade mixes neighbours), and one global peak
normalisation (stated, so the comparison allows for it).

KNOWN LIMITS (to be measured, not assumed)
------------------------------------------
* For a PURE TONE exactly at a bin, S_i is the tone's power spread
  over the ENBW, so P_i = S_i*w_i overstates the tone's power by
  w_i/4 (up to ~9x at wide bins). The spread decoder inherits the
  interval picture's tone behaviour; whether the aggregate on Kun
  still matches the filters is what the prototype measures.
* The re-measured density is right IN EXPECTATION: each Goertzel bin
  sees only ~2-3 sub-sines, so the per-bin magnitude fluctuates
  (chi-squared, ~2-3 dB std). The picture correlation and the band
  averages over 1882 windows are the judge.
* A tone becomes a narrowband noise cluster ~w_i wide: the measured
  picture and bands may survive while the tonal character changes.
  The owner's ear judges that; the numbers cannot.

Numpy is used here only, in the workspace. The tool is untouched.

Run: python3 spread_decoder_prototype.py <analysis.json> <out.wav>
"""

import json
import math
import struct
import sys

import numpy as np

sys.path.insert(0, "/home/hatch/workspace/tinytunes-audio-perception")
import audio_perception as ap
from interval_picture_prototype import bin_widths

SAMPLE_RATE = 16000
WINDOW_SEC = 0.25
N = int(SAMPLE_RATE * WINDOW_SEC)  # 4000 samples per window
ENBW_HZ = 4.0
FADE_SEC = 0.01
SEED = 0  # phase seed; --seed changes it (default 0 reproduces the original spread WAV)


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
    # FFT bin frequencies for a 0.25 s window: 0, 4, 8, ..., 8000 Hz.
    fft_freqs = np.arange(N // 2 + 1) * (SAMPLE_RATE / N)
    # Which picture interval each FFT bin falls in (-1 = below 50 Hz).
    bin_of_fft = np.searchsorted(edges, fft_freqs, side="right") - 1
    bin_of_fft = np.where((fft_freqs >= edges[0]) & (fft_freqs <= edges[-1]),
                          bin_of_fft, -1)
    bin_of_fft[0] = -1          # DC
    bin_of_fft[-1] = -1         # Nyquist (8000 Hz) -- set to zero
    n_below = int((bin_of_fft < 0).sum())
    print(f"FFT bins below 50 Hz (zeroed): {n_below} of {len(fft_freqs)}; "
          f"first picture interval [{edges[0]:.1f}, {edges[1]:.2f}] Hz holds "
          f"{int(((fft_freqs >= edges[0]) & (fft_freqs < edges[1])).sum())} FFT bin(s)")

    rng = np.random.default_rng(SEED)  # deterministic phases
    out = np.zeros(len(frames) * N, dtype=np.float64)
    fade = int(FADE_SEC * SAMPLE_RATE)
    ramp = np.arange(fade, dtype=np.float64) / fade
    last_sig = None

    for i, (frame, row) in enumerate(zip(frames, rows)):
        # Density S_i (linear power per Hz) from the point dB row.
        density = (10.0 ** (np.array(row, dtype=np.float64) / 10.0)) / (2.0 * ENBW_HZ)
        # Sub-sine amplitude per FFT bin: sqrt(2 * S_i * df), df = 4 Hz.
        amps = np.zeros(len(fft_freqs))
        valid = bin_of_fft >= 0
        amps[valid] = np.sqrt(2.0 * density[bin_of_fft[valid]] * (SAMPLE_RATE / N))
        phases = rng.uniform(0.0, 2.0 * math.pi, size=len(fft_freqs))
        # Hermitian spectrum: X[k] = (a*N/2) * exp(i*phi), X[N-k] = conj.
        spec = np.zeros(N, dtype=np.complex128)
        spec[1:N // 2] = (amps[1:N // 2] * (N / 2.0)) * np.exp(1j * phases[1:N // 2])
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
            out[start - fade:start] = out[start - fade:start] * (1.0 - ramp) + sig[:fade] * ramp
            out[start:start + N - fade] = sig[fade:]
        last_sig = sig

    if last_sig is not None:
        out[-fade:] = last_sig[-fade:]

    # Second per-window RMS rescale (same correction as the one-sine
    # decoder: the crossfade mixes a loud neighbour into a quiet
    # window's tail, so the RMS the tool will read is the blend's).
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
    import argparse
    _p = argparse.ArgumentParser()
    _p.add_argument("analysis")
    _p.add_argument("out")
    _p.add_argument("--seed", type=int, default=0,
                    help="random phase seed (default 0, reproduces the original spread WAV)")
    _a = _p.parse_args()
    SEED = _a.seed
    main(_a.analysis, _a.out)
