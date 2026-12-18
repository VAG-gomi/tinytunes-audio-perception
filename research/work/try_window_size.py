"""Prototype: change the WINDOW size (picture frequency resolution, time smearing) (2026-12-10).

Owner order: "Yes, prototype changing the window and slice sizes."
This is a prototype only. The tool is untouched.

The window is the picture, bands and loudness step: 0.25 s (4000
samples). Its length sets two things at once — the frequency
resolution (ENBW = 1/window) and the time smearing (how fast a
change is tracked). This script measures both, at three window
sizes, without touching the tool.

1. TONE PEAK WIDTH: a single 440 Hz tone, Goertzel measured on a
   fine frequency grid (not just the 64 picture bins) at window
   sizes 0.125 / 0.25 / 0.5 s. The peak's width (the -6 dB width,
   the main lobe) should be ~1/window: 8 / 4 / 2 Hz. A longer
   window resolves closer frequencies; a shorter window cannot.
2. ATTACK SMEARING: Kun's sharpest attack (the largest slice-RMS
   rise), window RMS computed at 0.125 / 0.25 / 0.5 s around it.
   A longer window averages over more time, so the RMS rises more
   slowly and the attack looks later and softer; a shorter window
   tracks it sharply.

Note: the picture's 64 bins are log-spaced (~8.4% apart), so at
most frequencies the BIN spacing, not the window, limits what the
picture can separate. The window's ENBW matters most at low
frequencies, where the bins are only a few Hz apart.

Run: python3 try_window_size.py
"""

import json
import math

import numpy as np

KUN_F32 = "/home/hatch/workspace/tinytunes-work/kun-original-16k.f32"
KUN_JSON = "/home/hatch/workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json"
SAMPLE_RATE = 16000


def goertzel_db(samples, freqs):
    """Rectangular Goertzel magnitude in dB, same normalisation as the tool (N/2)."""
    n = len(samples)
    k = 2.0 * np.pi * freqs / SAMPLE_RATE
    coeff = 2.0 * np.cos(k)
    # Vectorised Goertzel over frequencies.
    s1 = np.zeros_like(freqs)
    s2 = np.zeros_like(freqs)
    for x in samples:
        s0 = x + coeff * s1 - s2
        s2, s1 = s1, s0
    power = s2 * s2 + s1 * s1 - coeff * s1 * s2
    mag = np.sqrt(np.maximum(power, 0.0)) / (n / 2.0)
    return 20.0 * np.log10(np.maximum(mag, 1e-6))


def main():
    # 1. Tone peak width.
    print("== tone peak width (440 Hz tone, amplitude 0.5) ==")
    freqs = np.arange(400.0, 481.0, 1.0)  # 1 Hz grid around 440
    for win_sec in (0.125, 0.25, 0.5):
        n = int(SAMPLE_RATE * win_sec)
        t = np.arange(n) / SAMPLE_RATE
        tone = 0.5 * np.sin(2.0 * np.pi * 440.0 * t)
        db = goertzel_db(tone, freqs)
        peak = float(db.max())
        # -6 dB width: the frequencies where the response falls 6 dB below the peak.
        above = freqs[db >= peak - 6.0]
        width = float(above[-1] - above[0]) if len(above) > 1 else 0.0
        print(f"  window {win_sec:.3f} s (ENBW {1.0 / win_sec:.0f} Hz): "
              f"peak {peak:.1f} dB, -6 dB width {width:.0f} Hz")
    print()
    # 2. Attack smearing on Kun.
    print("== attack smearing (Kun's sharpest slice-RMS rise) ==")
    orig = np.fromfile(KUN_F32, dtype="<f4").astype(np.float64)
    with open(KUN_JSON) as fh:
        result = json.load(fh)
    # Find the sharpest attack: the largest rise between adjacent 31.25 ms slices.
    frames = result["timeline"]
    slices_db = np.array([f["slice_rms_db"] for f in frames])  # (1882, 8)
    flat = slices_db.reshape(-1)
    rises = np.diff(flat)
    idx = int(np.argmax(rises))
    attack_t = (idx + 1) * 0.03125
    print(f"  sharpest attack at {attack_t:.2f} s, rise {rises[idx]:.1f} dB in one slice")
    # Window RMS around the attack at three window sizes, in 0.125 s steps.
    for win_sec in (0.125, 0.25, 0.5):
        n = int(SAMPLE_RATE * win_sec)
        # Windows centred on the attack, stepping by 0.125 s.
        vals = []
        for offset in (-0.25, -0.125, 0.0, 0.125, 0.25):
            centre = int(attack_t * SAMPLE_RATE + offset * SAMPLE_RATE)
            seg = orig[max(0, centre - n // 2):centre - n // 2 + n]
            rms = math.sqrt(float((seg ** 2).mean())) if seg.size else 0.0
            vals.append(f"{20.0 * math.log10(max(rms, 1e-7)):.1f}")
        print(f"  window {win_sec:.3f} s: RMS (dB) at -0.25/-0.125/0/+0.125/+0.25 s "
              f"around the attack: {' '.join(vals)}")


if __name__ == "__main__":
    main()
