"""D1 overlap-add decoder (2026-12-10).

Owner order: "Try overlap-add (blend two windows)."

A different decoder approach, stepping outside the sine/spread
mixture (which cannot satisfy both the picture and the bands at
once — the equations only have a solution when a bin's width is
exactly 4 Hz). Instead of separate 0.25 s windows joined by a
10 ms crossfade, use overlapping windows: each moment of sound is
built from two adjacent windows, blended with a Hann window.

DESIGN
------
* Frames are 0.25 s long, hop 0.125 s (50% overlap), Hann window.
* Even frame 2i is centred on tool window i and uses picture row i.
* Odd frame 2i+1 is centred on the boundary between tool windows
  i and i+1 and uses the average of rows i and i+1 (linear power).
  The signal therefore interpolates smoothly between adjacent
  picture rows instead of jumping at the window edge.
* Each frame is built by the spread method (4 Hz FFT grid, each
  bin's power spread over its interval as sub-sines, random phases,
  seeded), rescaled to its target RMS, Hann-windowed, and
  overlap-added. The Hann weights sum to 1 at every point (COLA),
  so the amplitude is preserved where the frames agree.
* After the overlap-add, a per-window RMS rescale sets each 0.25 s
  window to the measured RMS, then one global peak normalisation
  (stated).

WHY IT MIGHT HELP (and the risk)
-------------------------------
The two overlapping frames have independent random phases, so
where they blend the fluctuation averages down — the wobble
should shrink and the picture should lift. The risk is the other
way: blending two windows smears sharp attacks, so the onsets
could get worse. The round trip measures both.

KNOWN LIMIT
----------
Only the transition regions are blended; at each window's centre
the signal is purely one frame. So the fluctuation reduction is
partial, not total. If the picture does not lift, the fluctuation
is not mainly a window-edge effect.

Numpy is used here only, in the workspace. The tool is untouched.

Run: python3 overlap_add_decoder.py <analysis.json> <out.wav> [--seed N]
"""

import argparse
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
HOP = N // 2  # 2000 samples = 0.125 s
ENBW_HZ = 4.0
SEED = 0


def interval_edges(freqs: np.ndarray) -> np.ndarray:
    edges = np.empty(len(freqs) + 1)
    edges[0] = freqs[0]
    edges[-1] = freqs[-1]
    edges[1:-1] = np.sqrt(freqs[:-1] * freqs[1:])
    return edges


def frame_signal(row_db, bin_of_fft, rng):
    """One 0.25 s frame from a picture row (the spread method)."""
    density = (10.0 ** (np.array(row_db, dtype=np.float64) / 10.0)) / (2.0 * ENBW_HZ)
    amps = np.zeros(N // 2 + 1)
    valid = bin_of_fft >= 0
    amps[valid] = np.sqrt(2.0 * density[bin_of_fft[valid]] * ENBW_HZ)
    phases = rng.uniform(0.0, 2.0 * math.pi, size=N // 2 + 1)
    spec = np.zeros(N, dtype=np.complex128)
    spec[1:N // 2] = (amps[1:N // 2] * (N / 2.0)) * np.exp(1j * phases[1:N // 2])
    spec[N // 2 + 1:] = np.conj(spec[1:N // 2][::-1])
    return np.fft.ifft(spec).real


def main(analysis_path: str, out_path: str) -> None:
    with open(analysis_path) as fh:
        result = json.load(fh)
    freqs = np.array(result["picture"]["frequencies_hz"], dtype=np.float64)
    rows = result["picture"]["windows_db"]
    frames = result["timeline"]
    assert len(rows) == len(frames), f"picture rows {len(rows)} != frames {len(frames)}"
    n_win = len(frames)

    edges = interval_edges(freqs)
    fft_freqs = np.arange(N // 2 + 1) * (SAMPLE_RATE / N)
    bin_of_fft = np.searchsorted(edges, fft_freqs, side="right") - 1
    bin_of_fft = np.where((fft_freqs >= edges[0]) & (fft_freqs <= edges[-1]),
                          bin_of_fft, -1)
    bin_of_fft[0] = -1
    bin_of_fft[-1] = -1

    # per-window RMS (linear) from the timeline
    rms = np.array([10.0 ** (f["rms_db"] / 20.0) for f in frames])

    # frame rows: even frame 2i -> row i; odd frame 2i+1 -> mean of rows i, i+1
    # (linear power). Frame j starts at j*0.125 s; j = 0 .. 2*n_win-1.
    n_frames = 2 * n_win - 1
    hann = 0.5 * (1.0 - np.cos(2.0 * math.pi * np.arange(N) / N))
    rng = np.random.default_rng(SEED)
    out = np.zeros((n_frames - 1) * HOP + N, dtype=np.float64)
    assert out.size == n_win * N, f"output {out.size} != {n_win * N}"

    for j in range(n_frames):
        if j % 2 == 0:
            i = j // 2
            row_db = rows[i]
            target_rms = rms[i]
        else:
            i = j // 2
            if i + 1 < n_win:
                p0 = 10.0 ** (np.array(rows[i], dtype=np.float64) / 10.0)
                p1 = 10.0 ** (np.array(rows[i + 1], dtype=np.float64) / 10.0)
                row_db = (10.0 * np.log10((p0 + p1) / 2.0)).tolist()
                target_rms = math.sqrt((rms[i] ** 2 + rms[i + 1] ** 2) / 2.0)
            else:
                row_db = rows[i]
                target_rms = rms[i]
        sig = frame_signal(row_db, bin_of_fft, rng)
        cur = math.sqrt(float((sig ** 2).mean()))
        if cur > 0.0:
            sig *= target_rms / cur
        else:
            sig[:] = 0.0
        start = j * HOP
        out[start:start + N] += sig * hann

    # per-window RMS rescale (same correction as the other decoders)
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
    print(f"frames {n_frames} (0.25 s, 50% overlap, Hann), "
          f"windows {n_win}, samples {out.size}, duration {out.size / SAMPLE_RATE:.3f} s")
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
    _p = argparse.ArgumentParser()
    _p.add_argument("analysis")
    _p.add_argument("out")
    _p.add_argument("--seed", type=int, default=0)
    _a = _p.parse_args()
    SEED = _a.seed
    main(_a.analysis, _a.out)
