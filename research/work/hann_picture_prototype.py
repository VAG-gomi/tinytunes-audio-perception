"""D1 prototype: Hann-window the picture's Goertzel (2026-12-10).

Question: does windowing the picture's Goertzel bring the picture's
implied bands toward the Butterworth filters' bands? The round trip
showed the picture implies bass 0.624 while the filters measure
0.371 — rectangular-window leakage inflating the low bins.

Method: decode Kun exactly as the tool does, compute the picture
row two ways per window (rectangular = the tool today; Hann = the
proposed fix), and compare the picture-implied bands against the
filters' bands from the saved Kun analysis. The Hann variant windows
the samples once per window (w[n] = 0.5*(1 - cos(2*pi*n/(N-1)))) and
renormalises by sum(w)/2 instead of N/2 — a sine at a bin frequency
still reads its true amplitude. Numpy is used here only for speed
(workspace prototype); the tool stays stdlib-only, and the Hann
window in the tool would be one 4000-multiply pass per window.

Checks: (1) the numpy Goertzel matches the tool's _picture_row on
the first windows (faithfulness); (2) picture-implied bands for
rect vs Hann vs the filters; (3) tone-peak accuracy (the exam's
Bands Picture case) for both; (4) the pure-Python cost of the
windowing step.
"""

import json
import math
import subprocess
import sys
import time

import numpy as np

sys.path.insert(0, "/home/hatch/workspace/tinytunes-audio-perception")
import audio_perception as ap

KUN_MP3 = "/home/hatch/workspace/user/files/Kun_Faya_Kun_0_28d8.mp3"
KUN_JSON = "/home/hatch/workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json"


def decode(path: str) -> np.ndarray:
    cmd = ap._stream_command(ap.Path(path), None)
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype="<f4").astype(np.float64)


def goertzel_rows(samples: np.ndarray, freqs: np.ndarray, window: np.ndarray | None) -> np.ndarray:
    """Picture rows (dB) for all windows, numpy-vectorised over bins.

    samples: flat float array; windows of N = SAMPLE_RATE * 0.25.
    window: None (rectangular) or the Hann weights (length N).
    """
    n = int(ap.SAMPLE_RATE * ap.WINDOW_SECONDS)
    nwin = len(samples) // n
    samples = samples[: nwin * n].reshape(nwin, n)
    coeffs = 2.0 * np.cos(2.0 * np.pi * freqs / ap.SAMPLE_RATE)
    if window is not None:
        samples = samples * window
        norm = float(window.sum()) / 2.0
    else:
        norm = n / 2.0
    # Recurrence per bin, vectorised over bins: s = x + c*s1 - s2.
    s1 = np.zeros(len(freqs))
    s2 = np.zeros(len(freqs))
    rows = np.empty((nwin, len(freqs)))
    for i in range(nwin):
        s1 = np.zeros(len(freqs))
        s2 = np.zeros(len(freqs))
        for x in samples[i]:
            s = x + coeffs * s1 - s2
            s2 = s1
            s1 = s
        power = s1 * s1 + s2 * s2 - coeffs * s1 * s2
        mag = np.sqrt(np.maximum(power, 0.0))
        with np.errstate(divide="ignore"):
            db = 20.0 * np.log10(np.where(mag > 0.0, mag / norm, 1.0))
        rows[i] = np.maximum(np.where(mag > 0.0, db, ap.PICTURE_DB_FLOOR), ap.PICTURE_DB_FLOOR)
    return rows


def implied_bands(rows: np.ndarray, freqs: np.ndarray) -> tuple[float, float, float]:
    """Average per-window shares of picture power in the three bands."""
    power = 10.0 ** (rows / 10.0)
    bass = power[:, freqs < 250.0].sum(axis=1)
    mid = power[:, (freqs >= 250.0) & (freqs <= 2000.0)].sum(axis=1)
    treble = power[:, freqs > 2000.0].sum(axis=1)
    total = bass + mid + treble
    return (float((bass / total).mean()), float((mid / total).mean()), float((treble / total).mean()))


def main() -> None:
    freqs = np.array(ap._picture_frequencies())
    n = int(ap.SAMPLE_RATE * ap.WINDOW_SECONDS)
    hann = 0.5 * (1.0 - np.cos(2.0 * np.pi * np.arange(n) / (n - 1)))

    x = decode(KUN_MP3)
    nwin = len(x) // n
    print(f"decoded {len(x)} samples, {nwin} windows")

    # (1) Faithfulness: numpy rect vs the tool's _picture_row, first 3 windows.
    coeffs = ap._picture_coefficients(list(freqs))
    worst = 0.0
    for i in range(3):
        tool_row = ap._picture_row([float(v) for v in x[i * n:(i + 1) * n]], coeffs)
        np_row = goertzel_rows(x[i * n:(i + 1) * n], freqs, None)[0]
        worst = max(worst, float(np.max(np.abs(np.array(tool_row) - np_row))))
    print(f"(1) numpy rect vs tool _picture_row, worst |dB diff| over 3 windows: {worst:.4f}")

    # (2) Picture-implied bands: rect vs Hann vs the filters.
    t0 = time.time()
    rect = goertzel_rows(x, freqs, None)
    t_rect = time.time() - t0
    t0 = time.time()
    hann_rows = goertzel_rows(x, freqs, hann)
    t_hann = time.time() - t0
    kun = json.load(open(KUN_JSON))
    frames = kun["timeline"]
    filt = {
        k: sum(f["bands"][k] for f in frames) / len(frames)
        for k in ("bass", "mid", "treble")
    }
    print(f"(2) filters (target):   bass {filt['bass']:.3f} mid {filt['mid']:.3f} treble {filt['treble']:.3f}")
    rb = implied_bands(rect, freqs)
    print(f"    rect picture:       bass {rb[0]:.3f} mid {rb[1]:.3f} treble {rb[2]:.3f}")
    hb = implied_bands(hann_rows, freqs)
    print(f"    Hann picture:       bass {hb[0]:.3f} mid {hb[1]:.3f} treble {hb[2]:.3f}")
    print(f"    rect bass error: {rb[0] - filt['bass']:+.3f}; Hann bass error: {hb[0] - filt['bass']:+.3f}")
    print(f"    (numpy timing only: rect {t_rect:.1f}s, Hann {t_hann:.1f}s for {nwin} windows)")

    # (3) Tone-peak accuracy: the exam's Bands Picture case, both methods.
    for f0 in (100.0, 440.0, 3000.0):
        t = np.arange(n) / ap.SAMPLE_RATE
        tone = 0.5 * np.sin(2.0 * np.pi * f0 * t)
        r_rect = goertzel_rows(tone, freqs, None)[0]
        r_hann = goertzel_rows(tone, freqs, hann)[0]
        nearest = int(np.argmin(np.abs(freqs - f0)))
        print(f"(3) tone {f0:.0f} Hz -> nearest bin {freqs[nearest]:.1f} Hz; "
              f"rect peak bin {freqs[int(np.argmax(r_rect))]:.1f} Hz ({r_rect.max():.1f} dB), "
              f"Hann peak bin {freqs[int(np.argmax(r_hann))]:.1f} Hz ({r_hann.max():.1f} dB)")

    # (4) Pure-Python cost of the windowing step (what the tool would pay).
    samples_list = [float(v) for v in x[:n]]
    t0 = time.time()
    for _ in range(nwin):
        _ = [a * b for a, b in zip(samples_list, [float(v) for v in hann])]
    print(f"(4) pure-Python windowing of {nwin} windows: {time.time() - t0:.2f}s "
          f"(the tool's picture pass today is ~25 s on Kun)")


if __name__ == "__main__":
    main()
