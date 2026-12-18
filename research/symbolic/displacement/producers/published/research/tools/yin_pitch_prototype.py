"""Gap 3 refinement: YIN pitch estimator + median filter on Kun (2026-12-10).

Owner order: "Refine the pitch estimator (YIN + median filter)."

The autocorrelation prototype measured pitch but was noisy: 30% of
adjacent-frame steps jumped more than 6 semitones, and octave errors
are its known weakness (the autocorrelation has strong peaks at 2x
and 3x the period, so it often picks a multiple of the true period).

YIN (de Cheveigne & Kawahara 2002) fixes that by construction.
It works on the DIFFERENCE function, not the autocorrelation:
  d(tau) = sum_t (x_t - x_{t+tau})^2
which is small when tau is a period (the signal repeats) and large
otherwise. The cumulative mean normalised difference function is:
  d'(tau) = d(tau) / ((1/tau) * sum_{j=1}^{tau} d(j))
The running-mean normalisation removes the trend that makes lag 0
dominate, so the FIRST dip below the threshold is the period — not
the strongest dip, the first one. Taking the first dip instead of
the global minimum is what kills octave errors: a multiple of the
period is a later dip, and the first dip is the fundamental.

The difference function is computed exactly from the FFT
autocorrelation plus cumulative energies:
  d(tau) = E(tau) + E'(tau) - 2*R(tau)
where R(tau) is the autocorrelation at lag tau, E(tau) is the energy
of x[0:N-tau] and E'(tau) is the energy of x[tau:N].

Threshold: 0.1 (the YIN default). If no local minimum of d' below
0.1 exists in the pitch range, the frame is unknown (unvoiced).
Confidence is reported as 1 - d'_min (1 = perfectly periodic).

Then a 5-frame (0.25 s) median filter in log-frequency is applied,
the same smoothing that fixed the autocorrelation track's
continuity. Both the raw YIN track and the smoothed track are
measured, so the filter's contribution is visible separately.

Frames: 0.1 s (1600 samples), 0.05 s hop, 50-800 Hz, silent frames
(< -60 dB RMS) unknown — the same frame scheme and silence rule as
the autocorrelation prototype, so the numbers are directly
comparable.

This is a workspace prototype, numpy only. The tool is untouched.

Run: python3 yin_pitch_prototype.py
"""

import json
import math

import numpy as np

KUN_F32 = "/home/hatch/workspace/tinytunes-work/kun-original-16k.f32"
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
THRESHOLD = 0.1


def yin_frame(frame, threshold=THRESHOLD):
    """Return (f0_hz or None, confidence 0-1, rms_db)."""
    rms = math.sqrt(float((frame ** 2).mean())) if frame.size else 0.0
    rms_db = 20.0 * math.log10(max(rms, 1e-7))
    if rms_db <= SILENCE_DB:
        return None, 0.0, rms_db
    x = frame - frame.mean()
    n = len(x)
    # Autocorrelation R(tau) via FFT (raw, unnormalised).
    nfft = 1 << int(math.ceil(math.log2(2 * n)))
    spec = np.fft.rfft(x, nfft)
    ac = np.fft.irfft(spec * np.conj(spec), nfft)[:n]
    # Cumulative energies for the difference function.
    sq = x * x
    c = np.cumsum(sq)
    total = c[-1]
    lags = np.arange(n)
    # E(tau) = energy of x[0:N-tau]; E'(tau) = energy of x[tau:N].
    e_first = np.where(lags < n, c[np.maximum(n - 1 - lags, 0)], 0.0)
    e_first = np.where(lags == 0, total, e_first)
    e_last = total - np.where(lags > 0, c[np.maximum(lags - 1, 0)], 0.0)
    d = e_first + e_last - 2.0 * ac
    d = np.maximum(d, 0.0)
    # Cumulative mean normalised difference function d'.
    cmnd = np.ones(n)
    csum = np.cumsum(d)
    tau = np.arange(1, n)
    cmnd[1:] = d[1:] / (csum[1:] / tau)
    # First local minimum of d' below the threshold, in the pitch range.
    seg = cmnd[LAG_MIN:LAG_MAX + 1]
    lag = None
    for i in range(1, len(seg) - 1):
        if seg[i] < threshold and seg[i] <= seg[i - 1] and seg[i] < seg[i + 1]:
            lag = i + LAG_MIN
            break
    if lag is None:
        return None, 0.0, rms_db
    conf = 1.0 - float(cmnd[lag])
    # Parabolic interpolation, shift clamped to +/-0.5 samples
    # (the same guard as the autocorrelation prototype: an unbounded
    # shift once gave a -135833 Hz "pitch").
    if 0 < lag < len(cmnd) - 1:
        a, b, c2 = cmnd[lag - 1], cmnd[lag], cmnd[lag + 1]
        denom = a - 2.0 * b + c2
        shift = 0.5 * (a - c2) / denom if denom != 0 else 0.0
        shift = max(-0.5, min(0.5, shift))
    else:
        shift = 0.0
    lag_f = lag + shift
    if lag_f <= 0:
        return None, 0.0, rms_db
    f0 = SAMPLE_RATE / lag_f
    if not (FMIN * 0.9 <= f0 <= FMAX * 1.1):
        return None, 0.0, rms_db
    return f0, conf, rms_db


def median_filter_log(pitches, width=5):
    """Median filter in log2 frequency, ignoring NaN. Returns a new array."""
    logp = np.log2(pitches)
    n = len(logp)
    half = width // 2
    out = np.full(n, np.nan)
    for i in range(n):
        w = logp[max(0, i - half):i + half + 1]
        w = w[~np.isnan(w)]
        if w.size:
            out[i] = np.median(w)
    return 2.0 ** out


def continuity(pitches):
    """Median step and fractions within 1 / over 6 semitones, known frames only."""
    p = pitches[~np.isnan(pitches)]
    steps = np.abs(np.diff(12.0 * np.log2(p / 440.0)))
    return (float(np.median(steps)),
            100.0 * (steps <= 1.0).mean(),
            100.0 * (steps > 6.0).mean())


def main():
    import sys
    threshold = float(sys.argv[1]) if len(sys.argv) > 1 else THRESHOLD
    orig = np.fromfile(KUN_F32, dtype="<f4").astype(np.float64)
    n_frames = (len(orig) - FRAME) // HOP + 1
    pitches = []
    confs = []
    for i in range(n_frames):
        frame = orig[i * HOP:i * HOP + FRAME]
        f0, conf, _ = yin_frame(frame, threshold)
        pitches.append(f0)
        confs.append(conf)
    p = np.array([v if v is not None else np.nan for v in pitches], dtype=np.float64)
    confs = np.array(confs)
    known = ~np.isnan(p)
    med, within1, over6 = continuity(p)
    print(f"YIN raw: frames {n_frames}, pitch known {int(known.sum())} ({100.0 * known.mean():.1f}%), "
          f"unknown {int((~known).sum())}")
    print(f"  confidence: mean {confs[known].mean():.3f}, median {float(np.median(confs[known])):.3f}, "
          f"fraction >= 0.5: {100.0 * (confs[known] >= 0.5).mean():.1f}%")
    print(f"  pitch range: {np.nanmin(p):.1f} - {np.nanmax(p):.1f} Hz")
    semis = 12.0 * np.log2(p[known] / 440.0)
    nearest = np.round(semis).astype(int)
    vals, counts = np.unique(nearest, return_counts=True)
    order = np.argsort(-counts)[:8]
    print("  most common pitches (semitones from A4, count): " +
          ", ".join(f"{int(vals[i])} ({int(counts[i])})" for i in order))
    print(f"  continuity: median step {med:.2f} semitones, within 1 semitone {within1:.1f}%, "
          f"over 6 semitones {over6:.1f}%")
    # Smoothed track.
    ps = median_filter_log(p)
    known_s = ~np.isnan(ps)
    med_s, within1_s, over6_s = continuity(ps)
    print(f"YIN + median filter: pitch known {int(known_s.sum())} ({100.0 * known_s.mean():.1f}%)")
    print(f"  continuity: median step {med_s:.2f} semitones, within 1 semitone {within1_s:.1f}%, "
          f"over 6 semitones {over6_s:.1f}%")
    out = {
        "method": "yin",
        "threshold": threshold,
        "frame_sec": FRAME_SEC,
        "hop_sec": HOP_SEC,
        "fmin_hz": FMIN,
        "fmax_hz": FMAX,
        "pitch_hz": [None if np.isnan(v) else round(float(v), 2) for v in p],
        "pitch_hz_smoothed": [None if np.isnan(v) else round(float(v), 2) for v in ps],
        "confidence": [round(float(v), 3) for v in confs],
    }
    with open("/home/hatch/workspace/your_files/kun-pitch-track-yin.json", "w") as fh:
        json.dump(out, fh)
    print("wrote workspace/your_files/kun-pitch-track-yin.json")


if __name__ == "__main__":
    main()
