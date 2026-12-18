"""Gap 2 prototype: slice-RMS envelope on the spread reconstruction (2026-12-10).

Owner order: "Yes, start Gap 2 (attacks)."

The attack loss: the representation holds the spectrum and the
loudness constant inside each 0.25 s window, so sharp attacks are
smeared and the slice-level rises the onset detector needs are
weakened. Onsets fell from 477 to 466 and beat timing is 71.7%.

The tool already computes the RMS of each 31.25 ms slice (8 per
window) — that IS the onset detection stream — but it does not
store it in the JSON output. This prototype tests whether imposing
that envelope recovers the attacks, before proposing the tool
change (storing the slice RMS) that would make it a real decoder.

METHOD
------
* Compute the 31.25 ms slice RMS of the original (from the decoded
  mono 16 kHz audio, the same samples the tool measured) and of the
  spread reconstruction.
* Scale each slice of the reconstruction by
  (original slice RMS / reconstruction slice RMS), so the
  reconstruction's slice RMS matches the original's exactly.
  The window RMS is preserved exactly (it is the RMS of its slices).
* Silent slices (either side below -80 dB) are left alone (gain 1.0),
  so noise in silence is not amplified and nothing divides by ~0.
* Peak-normalise if needed, and print the gain (like the decoders).

WHY IT SHOULD WORK (and what it tests)
--------------------------------------
The onset detector reads ONLY the slice-RMS stream, and the tempo
is derived from the onset gaps. If the reconstruction's slice RMS
matches the original's exactly, the detector sees the identical
input, so the onsets and the tempo should be recovered exactly.
What it tests is whether the envelope alone carries the attacks —
the spectrum inside each window is still the spread decoder's, and
the per-slice gain is a slow (32 Hz) amplitude modulation that
creates sidebands, so the picture may degrade somewhat. The round
trip measures both.

This is a workspace prototype, numpy only. The tool is untouched.
The slice RMS here is computed from the original audio directly;
a real decoder would need the tool to store it (the D2 cost ruling).

Run: python3 apply_slice_envelope.py <orig.f32> <recon.wav> <out.wav>
  (orig.f32 is raw mono 16 kHz float32, as the capacitor makes it)
"""

import math
import struct
import sys

import numpy as np

SAMPLE_RATE = 16000
WINDOW_SEC = 0.25
N = int(SAMPLE_RATE * WINDOW_SEC)  # 4000 samples per window
SLICE = 500  # 31.25 ms
N_SLICES = N // SLICE  # 8
SILENCE_RMS = 10.0 ** (-80.0 / 20.0)  # below -80 dB: do not modulate


def read_f32_wav(path):
    with open(path, "rb") as fh:
        data = fh.read()
    idx = data.find(b"data")
    if idx < 0:
        raise ValueError(f"no data chunk in {path}")
    size = struct.unpack("<I", data[idx + 4:idx + 8])[0]
    return np.frombuffer(data[idx + 8:idx + 8 + size], dtype="<f4").astype(np.float64)


def slice_rms(samples):
    n_win = len(samples) // N
    s = samples[:n_win * N].reshape(n_win, N_SLICES, SLICE)
    return np.sqrt((s ** 2).mean(axis=2))  # (n_win, 8)


def main(orig_f32_path, recon_wav_path, out_path):
    orig = np.fromfile(orig_f32_path, dtype="<f4").astype(np.float64)
    recon = read_f32_wav(recon_wav_path)
    n_win = min(len(orig), len(recon)) // N
    orig = orig[:n_win * N]
    recon = recon[:n_win * N]
    o_rms = slice_rms(orig)
    r_rms = slice_rms(recon)
    gain = np.ones_like(o_rms)
    ok = (o_rms >= SILENCE_RMS) & (r_rms >= SILENCE_RMS)
    gain[ok] = o_rms[ok] / r_rms[ok]
    # report how much the envelope is being changed
    print(f"windows {n_win}, slices {n_win * N_SLICES}, "
          f"slices modulated {int(ok.sum())} of {n_win * N_SLICES}")
    print(f"gain: min {gain.min():.3f}, max {gain.max():.3f}, "
          f"median {float(np.median(gain)):.3f}")
    out = recon.reshape(n_win, N_SLICES, SLICE) * gain[:, :, None]
    out = out.reshape(-1)
    peak = float(np.max(np.abs(out))) if out.size else 0.0
    print(f"peak amplitude before normalisation {peak:.4f} (full scale is 1.0)")
    if peak > 1.0:
        g = 1.0 / peak
        out *= g
        print(f"normalised by {g:.4f} ({20.0 * math.log10(g):.2f} dB); peak now 1.0, nothing clipped")
    else:
        g = 1.0
        print("no normalisation needed (peak <= 1.0); gain 0.00 dB")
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
    main(sys.argv[1], sys.argv[2], sys.argv[3])
