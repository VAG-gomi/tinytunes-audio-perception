"""Two new measurement ministries admitted by CFAR card v2 (M1/M4), plus
picture-plane aggregation. Measurement only: no naming, no texture label.

1. Per-band slice energies: 31.25 ms slices x 8 log bands 50-8000 Hz,
   linear power domain (never dB averaging).
2. Formant-track + syllable-nucleus: per-frame F1/F2 spectral-envelope
   peaks (LPC-envelope cross-checked) and nucleus candidates from the
   formant-band envelope. Praat is not used (GPL oracle only per card;
   not available/needed here).
"""
import numpy as np
from scipy import signal

SR = 16000
SLICE = 500            # 31.25 ms at 16 kHz
NFFT = 1024
BAND_EDGES = np.geomspace(50.0, 8000.0, 9)   # 8 log bands
PICTURE_BINS = np.geomspace(50.0, 8000.0, 65)  # 64 log bins, 0.25 s rows


def slice_spectrogram(x, sr=SR):
    """Return (power[T,F], freqs[F]) for non-overlapping 31.25 ms slices."""
    x = np.asarray(x, dtype=np.float64)
    n = (len(x) // SLICE) * SLICE
    if n == 0:
        return np.zeros((0, NFFT // 2 + 1)), np.fft.rfftfreq(NFFT, 1.0 / sr)
    frames = x[:n].reshape(-1, SLICE) * np.hanning(SLICE)
    spec = np.fft.rfft(frames, n=NFFT, axis=1)
    power = (spec.real ** 2 + spec.imag ** 2) / (SLICE ** 2)
    return power, np.fft.rfftfreq(NFFT, 1.0 / sr)


def per_band_slice_energies(power, freqs):
    """NEW ministry 1: (T,8) linear power per log band."""
    out = np.zeros((power.shape[0], 8))
    for b in range(8):
        m = (freqs >= BAND_EDGES[b]) & (freqs < BAND_EDGES[b + 1])
        if m.any():
            out[:, b] = power[:, m].sum(axis=1)
    return out


def picture_rows(power, freqs):
    """Existing picture plane: 0.25 s rows (8 slices) x 64 log bins, power."""
    t = (power.shape[0] // 8) * 8
    if t == 0:
        return np.zeros((0, 64))
    agg = power[:t].reshape(-1, 8, power.shape[1]).mean(axis=1)
    out = np.zeros((agg.shape[0], 64))
    for b in range(64):
        m = (freqs >= PICTURE_BINS[b]) & (freqs < PICTURE_BINS[b + 1])
        if m.any():
            out[:, b] = agg[:, m].sum(axis=1)
    return out


def band_of_freq(f):
    b = int(np.searchsorted(BAND_EDGES, f) - 1)
    return min(7, max(0, b))


def bands_for_extent(f_lo, f_hi):
    return [b for b in range(8)
            if BAND_EDGES[b + 1] > f_lo and BAND_EDGES[b] < f_hi]


# ---------------------------------------------------------------- formants
def _lpc_envelope(frame_power, freqs, order=14):
    """LPC spectral envelope from a power spectrum (autocorr via irfft)."""
    # autocorrelation from power spectrum
    full = np.concatenate([frame_power, frame_power[-2:0:-1]])
    ac = np.fft.irfft(full)[:order + 1].real
    if ac[0] <= 0:
        return np.zeros_like(frame_power)
    # Levinson-Durbin
    a = np.zeros(order + 1); a[0] = 1.0
    e = ac[0]
    for i in range(1, order + 1):
        acc = ac[i] + np.dot(a[1:i], ac[i - 1:0:-1]) if i > 1 else ac[i]
        k = -acc / e if e > 0 else 0.0
        k = np.clip(k, -0.999, 0.999)
        a_new = a.copy()
        a_new[1:i] = a[1:i] + k * a[i - 1:0:-1]
        a_new[i] = k
        a = a_new
        e *= (1.0 - k * k)
        if e <= 0:
            break
    w = 2 * np.pi * freqs / SR
    # A(e^jw) via polynomial evaluation on unit circle
    z = np.exp(-1j * np.outer(w, np.arange(order + 1)))
    resp = np.abs(z @ a) ** 2
    return e / np.maximum(resp, 1e-12)


def formant_track(power, freqs, hop_slices=2, width_slices=4):
    """NEW ministry 2a: per-frame F1/F2 from smoothed spectral envelope.

    Frames are 125 ms (4 slices) hop 62.5 ms. Envelope = LPC envelope
    combined with heavily smoothed log spectrum; F1 = strongest envelope
    peak in 220-1000 Hz, F2 = strongest in max(700,F1+150)-2800 Hz.
    Returns dict of arrays: t, f1, f2, f1_prom_db, f2_prom_db, env_db.
    Prominence is peak height above the envelope median in-band (dB).
    """
    T = power.shape[0]
    starts = list(range(0, max(1, T - width_slices + 1), hop_slices))
    logf = np.log(np.maximum(freqs, 1.0))
    # smoothing kernel in log-freq (~0.35 octave)
    f1s, f2s, p1s, p2s, ts = [], [], [], [], []
    for s in starts:
        fp = power[s:s + width_slices].mean(axis=0)
        env = _lpc_envelope(fp, freqs)
        # smooth log envelope over ~9 bins to suppress harmonic ripple
        le = np.log(np.maximum(env, 1e-14))
        ker = np.hanning(9); ker /= ker.sum()
        le_s = np.convolve(np.pad(le, 4, mode='edge'), ker, mode='valid')
        def peak(lo, hi):
            m = (freqs >= lo) & (freqs <= hi)
            if not m.any():
                return 0.0, 0.0
            idx = np.where(m)[0]
            j = idx[np.argmax(le_s[idx])]
            prom = (le_s[j] - np.median(le_s[idx])) * 10.0 / np.log(10.0)
            return float(freqs[j]), float(prom)
        f1, pr1 = peak(220, 1000)
        f2, pr2 = peak(max(700.0, f1 + 150.0), 2800)
        f1s.append(f1); f2s.append(f2); p1s.append(pr1); p2s.append(pr2)
        ts.append((s + width_slices / 2) * SLICE / SR)
    return dict(t=np.array(ts), f1=np.array(f1s), f2=np.array(f2s),
                f1_prom=np.array(p1s), f2_prom=np.array(p2s))


def nucleus_candidates(band_power, sr=SR, min_sep_s=0.16, prom_db=3.0):
    """NEW ministry 2b: syllable-nucleus candidates.

    Envelope = power in bands covering ~250-3000 Hz (bands 2..5),
    smoothed over 3 slices; nuclei are peaks with prominence >= prom_db
    (in dB) separated by >= min_sep_s. Returns list of dicts with peak
    time, onset time (preceding envelope minimum / rise start), height.
    """
    env = band_power[:, 2:6].sum(axis=1)
    env_s = np.convolve(np.pad(env, 1, mode='edge'),
                        np.array([0.25, 0.5, 0.25]), mode='valid')
    db = 10 * np.log10(np.maximum(env_s, 1e-14))
    dist = max(1, int(min_sep_s * sr / SLICE))
    peaks, props = signal.find_peaks(db, distance=dist, prominence=prom_db)
    out = []
    for pk, prom in zip(peaks, props['prominences']):
        # onset: walk back to local minimum or -10 dB point
        j = pk
        while j > 0 and db[j - 1] <= db[j] + 0.5 and db[pk] - db[j] < 12:
            j -= 1
        out.append(dict(t_peak=float(pk * SLICE / sr),
                        t_onset=float(j * SLICE / sr),
                        prom_db=float(prom), level_db=float(db[pk])))
    return out, db


def periodicity_track(x, sr=SR, hop=1000, width=2000, fmin=55, fmax=700):
    """Normalized autocorrelation peak per 125 ms frame hop 62.5 ms.
    Returns (t, best_lag_hz, strength) arrays. Strength in [0,1]."""
    x = np.asarray(x, dtype=np.float64)
    starts = list(range(0, max(1, len(x) - width + 1), hop))
    lo, hi = int(sr / fmax), int(sr / fmin)
    ts, f0s, strs = [], [], []
    for s in starts:
        fr = x[s:s + width] - np.mean(x[s:s + width])
        fr = fr * np.hanning(width)
        ac = np.correlate(fr, fr, mode='full')[width - 1:]
        if ac[0] <= 0:
            ts.append((s + width / 2) / sr); f0s.append(0.0); strs.append(0.0)
            continue
        acn = ac / ac[0]
        seg = acn[lo:hi]
        j = int(np.argmax(seg)) + lo
        ts.append((s + width / 2) / sr)
        f0s.append(sr / j); strs.append(float(acn[j]))
    return np.array(ts), np.array(f0s), np.array(strs)


def formant_fit(frames_power, freqs, frame_t, f0, t_lo, t_hi):
    """Source-filter formant fit for one nucleus: grid-search F1/F2
    resonances + rolloff against the harmonic amplitude profile.
    Returns (f1, f2, fit_error) or (0,0,inf) if no frames."""
    sel = [i for i, t in enumerate(frame_t) if t_lo <= t <= t_hi]
    if not sel or not f0:
        return 0.0, 0.0, float('inf')
    logp = 10 * np.log10(np.maximum(frames_power, 1e-16))
    df = freqs[1] - freqs[0]
    hs = np.arange(1, 26); hf = hs * f0
    keep = hf < 4200; hs, hf = hs[keep], hf[keep]
    bins = np.clip(np.round(hf / df).astype(int), 0, len(freqs) - 1)
    prof = np.median(logp[np.ix_(sel, bins)], axis=0)
    w = np.clip((prof - prof.max() + 35) / 35, 0.05, 1.0)
    A = np.stack([np.ones_like(hs, dtype=float), -np.log2(hs)], axis=1)
    Aw = A * np.sqrt(w)[:, None]
    best = (float('inf'), 0.0, 0.0)
    for F1 in np.geomspace(240, 980, 26):
        g1 = np.exp(-0.5 * (np.log(hf / F1) / 0.42) ** 2)
        for F2 in np.geomspace(750, 2800, 32):
            if F2 < F1 + 150:
                continue
            g2 = 0.8 * np.exp(-0.5 * (np.log(hf / F2) / 0.42) ** 2)
            model = np.log10(0.25 + g1 + g2) * 10
            coef, *_ = np.linalg.lstsq(Aw, (prof - model) * np.sqrt(w),
                                       rcond=None)
            err = float(np.sum(w * (prof - (A @ coef + model)) ** 2))
            if err < best[0]:
                best = (err, float(F1), float(F2))
    return best[1], best[2], best[0]


def lpc_formant_sequence(x, nucleus_onsets, sr=SR):
    """Praat-style LPC formants per nucleus: downsample to 10 kHz,
    pre-emphasis, 25.6 ms frames, LPC order 12, root bandwidth gate.
    Returns [[f1,f2], ...] aligned with nucleus_onsets (zeros if none)."""
    from scipy import signal as _sig
    y = _sig.resample_poly(np.asarray(x, dtype=float), 5, 8) if sr == 16000 \
        else np.asarray(x, dtype=float)
    fs = 10000 if sr == 16000 else sr
    order, width, hop = 12, 256, 128
    out = []
    for ot in nucleus_onsets:
        vals = []
        for start in range(int((ot + 0.04) * fs),
                           int((ot + 0.32) * fs) - width, hop):
            if start < 0 or start + width > len(y):
                continue
            fr = y[start:start + width].copy()
            fr = np.append(fr[0], fr[1:] - 0.97 * fr[:-1]) * np.hanning(width)
            ac = np.correlate(fr, fr, 'full')[width - 1:width + order]
            if ac[0] <= 0:
                continue
            a = np.zeros(order + 1); a[0] = 1.0; e = ac[0]
            ok = True
            for i in range(1, order + 1):
                acc = ac[i] + np.dot(a[1:i], ac[i - 1:0:-1]) if i > 1 else ac[i]
                k = np.clip(-acc / e, -0.999, 0.999) if e > 0 else 0.0
                an = a.copy()
                an[1:i] = a[1:i] + k * a[i - 1:0:-1]; an[i] = k
                a = an; e *= 1 - k * k
                if e <= 0:
                    ok = False; break
            if not ok:
                continue
            cand = []
            for r in np.roots(a):
                if np.imag(r) <= 0.01:
                    continue
                f = np.arctan2(np.imag(r), np.real(r)) * fs / (2 * np.pi)
                bw = -np.log(abs(r)) * fs / np.pi
                if 180 < f < 4200 and bw < 600:
                    cand.append(float(f))
            cand.sort()
            if len(cand) >= 2:
                vals.append([cand[0], cand[1]])
        out.append([float(v) for v in np.median(vals, axis=0)]
                   if vals else [0.0, 0.0])
    return out
