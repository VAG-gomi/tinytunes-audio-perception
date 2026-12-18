"""Gap 3 prototype: pitch tracking on Kun (2026-12-10).

Owner order: "Gap 3, the pitch prototype."

Gap 3 is "no instruments": pitch first, then timbre. Pitch is the
smaller step — a measurement, like the picture — and timbre is the
larger one. This prototype tests whether pitch can be measured
reliably on Kun, before anything is built into the tool.

METHOD
------
Autocorrelation pitch estimation, the standard first-principles
method. For each frame:
  * subtract the mean, apply a Hann window (to reduce edge effects);
  * compute the autocorrelation via FFT, normalised by the zero-lag
    value (so the peak is a confidence between 0 and 1);
  * find the highest peak in the lag range for 50-800 Hz
    (lags 20-320 samples at 16 kHz);
  * f0 = sample_rate / lag; confidence = the normalised
    autocorrelation at that peak.
Frames below -60 dB RMS are reported as pitch None (unknown),
the same silence threshold the tool uses — honest unknown, not a
guessed number.

FRAMES
------
0.1 s (1600 samples) with a 0.05 s hop (800 samples). That is finer
than the tool's 0.25 s window, because a melody can change note
inside a quarter second and the pitch must track it. The pitch
track is therefore at 20 Hz (one value per 50 ms).

VALIDATION (to be measured, not assumed)
----------------------------------------
1. Against the tool's own picture: the picture's peak bin per
   0.25 s window should be near the pitch or one of its harmonics
   (the picture measures the spectrum; the pitch is the fundamental).
2. Melody continuity: a real melody changes smoothly, not randomly
   — the pitch track should hold a note for several frames, then
   step to a nearby note, not jump wildly frame to frame.
3. The pitch distribution: the most common pitches should cluster
   on a scale (Kun is a tonal song), not spread evenly.

This is a workspace prototype, numpy only. The tool is untouched.

Run: python3 pitch_prototype.py
"""

import json
import math

import numpy as np

KUN_F32 = "/home/hatch/workspace/tinytunes-work/kun-original-16k.f32"
KUN_JSON = "/home/hatch/workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json"
SAMPLE_RATE = 16000
FRAME_SEC = 0.1
HOP_SEC = 0.05
FRAME = int(SAMPLE_RATE * FRAME_SEC)  # 1600 samples
HOP = int(SAMPLE_RATE * HOP_SEC)  # 800 samples
FMIN = 50.0
FMAX = 800.0
LAG_MIN = int(SAMPLE_RATE / FMAX)  # 20 samples
LAG_MAX = int(SAMPLE_RATE / FMIN)  # 320 samples
SILENCE_DB = -60.0


def pitch_frame(frame):
    """Return (f0_hz or None, confidence 0-1, rms_db)."""
    rms = math.sqrt(float((frame ** 2).mean())) if frame.size else 0.0
    rms_db = 20.0 * math.log10(max(rms, 1e-7))
    if rms_db <= SILENCE_DB:
        return None, 0.0, rms_db
    x = frame - frame.mean()
    x = x * np.hanning(len(x))
    nfft = 1 << int(math.ceil(math.log2(2 * len(x))))
    spec = np.fft.rfft(x, nfft)
    ac = np.fft.irfft(spec * np.conj(spec), nfft)[: len(x)]
    if ac[0] <= 0:
        return None, 0.0, rms_db
    ac /= ac[0]
    # Highest peak in the pitch lag range.
    seg = ac[LAG_MIN:LAG_MAX + 1]
    lag = int(np.argmax(seg)) + LAG_MIN
    # Parabolic interpolation for sub-sample lag (finer frequency).
    # The shift is bounded by +/-0.5 samples: when the three
    # autocorrelation values are nearly equal the denominator is near
    # zero and the raw shift blows up (it once gave a negative lag and
    # a -135833 Hz "pitch"), so clamp it and reject the frame if the
    # interpolated lag leaves the pitch range.
    if 0 < lag < len(ac) - 1:
        a, b, c = ac[lag - 1], ac[lag], ac[lag + 1]
        denom = a - 2.0 * b + c
        shift = 0.5 * (a - c) / denom if denom != 0 else 0.0
        shift = max(-0.5, min(0.5, shift))
    else:
        shift = 0.0
    lag_f = lag + shift
    if lag_f <= 0:
        return None, 0.0, rms_db
    f0 = SAMPLE_RATE / lag_f
    if not (FMIN * 0.9 <= f0 <= FMAX * 1.1):
        return None, 0.0, rms_db
    return f0, float(ac[lag]), rms_db


def main():
    orig = np.fromfile(KUN_F32, dtype="<f4").astype(np.float64)
    n_frames = (len(orig) - FRAME) // HOP + 1
    pitches = []
    confs = []
    for i in range(n_frames):
        frame = orig[i * HOP:i * HOP + FRAME]
        f0, conf, _ = pitch_frame(frame)
        pitches.append(f0)
        confs.append(conf)
    pitches = np.array([p if p is not None else np.nan for p in pitches], dtype=np.float64)
    confs = np.array(confs)
    known = ~np.isnan(pitches)
    print(f"frames {n_frames}, pitch known {int(known.sum())} ({100.0 * known.mean():.1f}%), "
          f"unknown {int((~known).sum())}")
    print(f"confidence: mean {confs[known].mean():.3f}, median {float(np.median(confs[known])):.3f}, "
          f"fraction >= 0.5: {100.0 * (confs[known] >= 0.5).mean():.1f}%")
    # Pitch distribution (known frames, in semitones from 440 Hz A4).
    semis = 12.0 * np.log2(pitches[known] / 440.0)
    print(f"pitch range: {np.nanmin(pitches):.1f} - {np.nanmax(pitches):.1f} Hz "
          f"({semis.min():.1f} to {semis.max():.1f} semitones from A4)")
    # Most common pitch classes (nearest semitone).
    nearest = np.round(semis).astype(int)
    vals, counts = np.unique(nearest, return_counts=True)
    order = np.argsort(-counts)[:8]
    print("most common pitches (semitones from A4, count): " +
          ", ".join(f"{int(vals[i])} ({int(counts[i])})" for i in order))
    # Continuity: fraction of adjacent known frames within 1 semitone.
    p = pitches[known]
    steps = np.abs(np.diff(12.0 * np.log2(p / 440.0)))
    print(f"adjacent-frame steps: median {float(np.median(steps)):.2f} semitones, "
          f"fraction <= 1 semitone {100.0 * (steps <= 1.0).mean():.1f}%, "
          f"fraction > 6 semitones {100.0 * (steps > 6.0).mean():.1f}%")
    # Save the track for the validation step.
    out = {
        "frame_sec": FRAME_SEC,
        "hop_sec": HOP_SEC,
        "fmin_hz": FMIN,
        "fmax_hz": FMAX,
        "pitch_hz": [None if np.isnan(v) else round(float(v), 2) for v in pitches],
        "confidence": [round(float(v), 3) for v in confs],
    }
    with open("/home/hatch/workspace/your_files/kun-pitch-track.json", "w") as fh:
        json.dump(out, fh)
    print("wrote workspace/your_files/kun-pitch-track.json")


if __name__ == "__main__":
    main()
