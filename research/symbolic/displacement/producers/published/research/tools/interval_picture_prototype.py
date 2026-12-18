"""D1 follow-up prototype: tool-side picture change (2026-12-10).

Proposal (owner-confirmed to prototype): each picture bin reports
the power in its frequency interval, not the point density, so the
picture-implied bands equal the filters' bands.

Implementation, stated plainly: the point Goertzel power at bin i is
the spectral density times the window's effective bandwidth (4 Hz).
The interval power is the density times the bin's width w_i
(geometric midpoints, edges at 50 and 8000 Hz), so
interval_dB = point_dB + 10*log10(w_i / 4). The floor is applied to
the INTERVAL dB (after the correction), so silence stays silent.
The dB stays in the tool's convention (a sine of amplitude A at a
bin reads 20*log10(A) dB for the point measurement; the interval
value is the dB of the amplitude that would carry the interval's
power).

Checks:
 (1) Kun: new-picture implied bands vs the filters' bands.
 (2) White noise: new-picture implied bands vs the true shares.
 (3) Tones (100, 440, 3000 Hz): loudest bin still the nearest?
     Peak dB — does it exceed 0 dB (the picture's range)?
 (4) Round trip: rebuild Kun from the NEW picture with the CURRENT
     decoder, re-measure with the NEW picture, and run the tool on
     the reconstruction. Does the new picture come back (correlation,
     dB diff), and do the filter bands match?

Numpy is used here only (workspace prototype); the tool is untouched.
"""

import json
import math
import subprocess
import sys

import numpy as np

sys.path.insert(0, "/home/hatch/workspace/tinytunes-audio-perception")
import audio_perception as ap
from hann_picture_prototype import goertzel_rows, implied_bands

KUN_MP3 = "/home/hatch/workspace/user/files/Kun_Faya_Kun_0_28d8.mp3"
KUN_JSON = "/home/hatch/workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json"
ENBW_HZ = 4.0  # rectangular window, 0.25 s


def bin_widths(freqs: np.ndarray) -> np.ndarray:
    edges = np.empty(len(freqs) + 1)
    edges[0] = freqs[0]
    edges[-1] = freqs[-1]
    edges[1:-1] = np.sqrt(freqs[:-1] * freqs[1:])
    return np.diff(edges)


def point_power_rows(samples: np.ndarray, freqs: np.ndarray) -> np.ndarray:
    """Unfloored point Goertzel power per bin, per window (linear).

    Same recurrence as the tool, numpy-vectorised over bins. Returns
    the power (mag/(N/2))^2, i.e. the squared amplitude a sine at the
    bin would need — NOT floored, so silence is ~0, not -120 dB.
    """
    n = int(ap.SAMPLE_RATE * ap.WINDOW_SECONDS)
    nwin = len(samples) // n
    samples = samples[: nwin * n].reshape(nwin, n)
    coeffs = 2.0 * np.cos(2.0 * np.pi * freqs / ap.SAMPLE_RATE)
    norm = n / 2.0
    out = np.empty((nwin, len(freqs)))
    for i in range(nwin):
        s1 = np.zeros(len(freqs))
        s2 = np.zeros(len(freqs))
        for x in samples[i]:
            s = x + coeffs * s1 - s2
            s2 = s1
            s1 = s
        power = s1 * s1 + s2 * s2 - coeffs * s1 * s2
        mag = np.sqrt(np.maximum(power, 0.0))
        out[i] = (mag / norm) ** 2
    return out


def interval_db_rows(point_power: np.ndarray, widths: np.ndarray) -> np.ndarray:
    """Interval-power dB: point power x (width / ENBW), floored at -120."""
    interval_power = point_power * (widths / ENBW_HZ)[None, :]
    with np.errstate(divide="ignore"):
        db = 10.0 * np.log10(np.where(interval_power > 0.0, interval_power, 1.0))
    return np.maximum(np.where(interval_power > 0.0, db, ap.PICTURE_DB_FLOOR),
                      ap.PICTURE_DB_FLOOR)


def decode(path: str) -> np.ndarray:
    cmd = ap._stream_command(ap.Path(path), None)
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype="<f4").astype(np.float64)


def main() -> None:
    freqs = np.array(ap._picture_frequencies())
    widths = bin_widths(freqs)
    print(f"bin widths: lowest {widths[0]:.2f} Hz, at 250 Hz ~{widths[19]:.1f} Hz, "
          f"at 2000 Hz ~{widths[44]:.1f} Hz, highest {widths[-1]:.1f} Hz")
    print(f"width correction 10*log10(w/4): lowest {10*math.log10(widths[0]/4):+.1f} dB, "
          f"highest {10*math.log10(widths[-1]/4):+.1f} dB")

    x = decode(KUN_MP3)
    n = int(ap.SAMPLE_RATE * ap.WINDOW_SECONDS)
    nwin = len(x) // n
    kun = json.load(open(KUN_JSON))
    frames = kun["timeline"]
    filt = {k: sum(f["bands"][k] for f in frames) / len(frames) for k in ("bass", "mid", "treble")}

    pp = point_power_rows(x, freqs)
    new_rows = interval_db_rows(pp, widths)
    old_rows = np.array(kun["picture"]["windows_db"], dtype=np.float64)

    # (1) Kun implied bands: old picture vs new picture vs filters.
    print(f"(1) filters (target): bass {filt['bass']:.3f} mid {filt['mid']:.3f} treble {filt['treble']:.3f}")
    print(f"    old picture implied: {tuple(round(v, 3) for v in implied_bands(old_rows, freqs))}")
    print(f"    NEW picture implied: {tuple(round(v, 3) for v in implied_bands(new_rows, freqs))}")

    # (2) White noise: new-picture implied bands vs true shares.
    rng = np.random.default_rng(0)
    noise = rng.standard_normal(30 * 16000) * 0.5
    npp = point_power_rows(noise, freqs)
    nnew = interval_db_rows(npp, widths)
    print(f"(2) white noise NEW picture implied: {tuple(round(v, 3) for v in implied_bands(nnew, freqs))} "
          f"(true 0.031/0.219/0.750)")

    # (3) Tones: loudest bin and peak dB, old vs new.
    for f0 in (100.0, 440.0, 3000.0):
        t = np.arange(n) / ap.SAMPLE_RATE
        tone = 0.5 * np.sin(2.0 * np.pi * f0 * t)
        tpp = point_power_rows(tone, freqs)[0]
        tnew = interval_db_rows(tpp[None, :], widths)[0]
        told = 10.0 * np.log10(np.where(tpp > 0, tpp, 1e-12))
        nearest = int(np.argmin(np.abs(freqs - f0)))
        print(f"(3) tone {f0:.0f} Hz (amp 0.5, true -6.0 dB): nearest bin {freqs[nearest]:.1f} Hz; "
              f"OLD peak bin {freqs[int(np.argmax(told))]:.1f} Hz ({told.max():.1f} dB); "
              f"NEW peak bin {freqs[int(np.argmax(tnew))]:.1f} Hz ({tnew.max():.1f} dB)")
    print(f"    NEW picture values above 0 dB on Kun: "
          f"{int((new_rows > 0.0).sum())} of {new_rows.size} (tool self-check requires <= 0.0)")
    print(f"    NEW picture silent windows (all -120): "
          f"{int((new_rows <= -119.9).all(axis=1).sum())} of {nwin} (old: "
          f"{int((old_rows <= -119.9).all(axis=1).sum())})")

    # Save the new-picture Kun JSON for the round-trip step (prototype input only).
    mod = dict(kun)
    mod["picture"] = {"frequencies_hz": [float(f) for f in freqs],
                      "windows_db": [[round(float(v), 1) for v in row] for row in new_rows]}
    with open("/home/hatch/workspace/your_files/kun-faya-kun-tinytunes-analysis-interval-picture.json", "w") as fh:
        json.dump(mod, fh)
    print("saved modified Kun JSON with NEW picture rows (prototype input only)")


if __name__ == "__main__":
    main()
