"""D2 spread+envelope decoder (2026-12-10, owner ruling).

Builds the reconstruction from the tool's OWN output alone: the
4 Hz spread decoder (D1, accepted) plus the slice-RMS envelope
(Gap 2 prototype, verified), where the slice RMS comes from the
analysis JSON's `slice_rms_db` field — NOT from the original audio.

The tool stores the slice RMS (8 per-window 31.25 ms slice dB
values) in each timeline entry. This decoder reads them, converts
them to linear RMS, and scales each slice of the spread
reconstruction by (target slice RMS / reconstruction slice RMS),
so the reconstruction's slice RMS matches what the tool measured.
The window RMS is preserved exactly (it is the RMS of its slices).

METHOD
------
1. Build the spread reconstruction by running the spread prototype
   as a subprocess (its stdout is captured, not passed through, so
   this script's stdout carries exactly one `normalised by` line —
   the envelope step's — which the round-trip tool set parses).
2. Compute the slice RMS of the spread reconstruction (500-sample
   slices, 8 per window).
3. Scale each slice by (target / reconstruction), where the target
   is the JSON's slice_rms_db. Fix 3 (blind-spot hunt 2026-12-11):
   a silent target slice is scaled DOWN to the stored level, never
   left at gain 1.0 — leaving it leaked spread noise into gaps
   (fast-rhythm windows read 1.7 dB too loud, silence sections
   merged). Scaling up silence is still refused: when the target
   sounds but the reconstruction slice is silent, gain stays 1.0.
4. Peak-normalise if needed and print the gain.

The rounding of slice_rms_db to 2 decimals introduces at most
~0.01 dB of error in the imposed slice RMS — far below the 2.5 dB
rise the onset detector needs — so the onsets and tempo should
still be recovered exactly, as the Gap 2 prototype was.

Run: python3 spread_envelope_decoder.py <analysis.json> <out.wav>
(registered in the round-trip tool set as decoder `spread-envelope`)
"""

import json
import math
import os
import struct
import subprocess
import sys
import tempfile

import numpy as np

SAMPLE_RATE = 16000
WINDOW_SEC = 0.25
N = int(SAMPLE_RATE * WINDOW_SEC)  # 4000 samples per window
SLICE = 500  # 31.25 ms
N_SLICES = N // SLICE  # 8
SILENCE_RMS = 10.0 ** (-80.0 / 20.0)  # below -80 dB: do not modulate
SPREAD_PROTOTYPE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                "spread_decoder_prototype.py")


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


def write_f32_wav(path, samples):
    data = samples.astype("<f4").tobytes()
    header = struct.pack(
        "<4sI4s4sIHHIIHH4sI",
        b"RIFF", 36 + len(data), b"WAVE",
        b"fmt ", 16, 3, 1, SAMPLE_RATE, SAMPLE_RATE * 4, 4, 32,
        b"data", len(data),
    )
    with open(path, "wb") as fh:
        fh.write(header)
        fh.write(data)


def main(analysis_path, out_path):
    with open(analysis_path) as fh:
        result = json.load(fh)
    frames = result["timeline"]
    if not all("slice_rms_db" in f for f in frames):
        raise ValueError("analysis has no slice_rms_db — run the tool with the D2 build")
    target_db = np.array([f["slice_rms_db"] for f in frames], dtype=np.float64)
    target = 10.0 ** (target_db / 20.0)  # linear slice RMS the tool measured

    with tempfile.TemporaryDirectory() as tmp:
        spread_wav = os.path.join(tmp, "spread.wav")
        # Build the spread reconstruction; capture its stdout so this
        # script's stdout carries exactly one `normalised by` line.
        proc = subprocess.run(
            [sys.executable, SPREAD_PROTOTYPE, analysis_path, spread_wav],
            capture_output=True, text=True, check=True,
        )
        print("spread stage done")
        recon = read_f32_wav(spread_wav)

    n_win = min(len(recon), len(frames) * N) // N
    recon = recon[:n_win * N]
    target = target[:n_win]
    r_rms = slice_rms(recon)
    gain = np.ones_like(target)
    ok = (target >= SILENCE_RMS) & (r_rms >= SILENCE_RMS)
    gain[ok] = target[ok] / r_rms[ok]
    # Fix 3: silent target, sounding reconstruction — scale down
    # to the stored level (capped at 1.0, never amplify silence).
    leak = (target < SILENCE_RMS) & (r_rms > target)
    gain[leak] = np.minimum(1.0, target[leak] / np.maximum(r_rms[leak], 1e-12))
    # Mirror case found re-running the gate kinds: quiet target
    # (e.g. -66 dB near-silence) with a silent reconstruction slice
    # stayed too quiet when scale-up was refused outright. The
    # stored slice RMS says sound was there; match it, with the
    # gain capped so numerical floor noise is never blown up into
    # fake signal.
    quiet = (target >= SILENCE_RMS) & (r_rms < SILENCE_RMS) & (r_rms > 0)
    gain[quiet] = np.minimum(32.0, target[quiet] / r_rms[quiet])
    print(f"windows {n_win}, slices {n_win * N_SLICES}, "
          f"slices modulated {int(ok.sum())} of {n_win * N_SLICES}, "
          f"silent slices scaled down {int(leak.sum())}, "
          f"quiet slices scaled up {int(quiet.sum())}")
    print(f"envelope gain: min {gain.min():.3f}, max {gain.max():.3f}, "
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
        print("no normalisation needed (peak <= 1.0); gain 0.00 dB")
    write_f32_wav(out_path, out)
    print(f"wrote {out_path} (IEEE float WAV)")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
