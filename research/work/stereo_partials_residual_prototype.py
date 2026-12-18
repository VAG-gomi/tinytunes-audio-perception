"""Step-2 prototype: stereo full-band partials + residual.

Owner direction (2026-12-12): partials is the main part that
gives actual correct feedback; make it complete. Current tool
partials is mono 16 kHz, top-96, no residual. This prototype
keeps, per channel at 44.1 kHz:
  - top-K spectral peaks per frame (bin, complex value =
    frequency + amplitude + phase), full band to 18 kHz;
  - residual (everything not in the peaks) stored ONLY as
    log-band RMS levels per frame.
Decoder rebuilds partials from the stored peaks and regenerates
residual as shaped noise from the stored band levels (random
phase, seeded). The original fine residual spectrum and its
phase are NOT used in the rebuild.

Prototype only (numpy); a ministry version would need the pure
Python path and a speed budget. Segment first, owner ear judges.
"""
import json
import subprocess
import sys

import numpy as np

SR = 44100
FRAME = 4096
HOP = 1024
TOP_K = 128
FMIN, FMAX = 40.0, 18000.0
N_BANDS = 96
SEED = 7


def decode_segment(path, start, dur):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-t", str(dur),
           "-i", path, "-ac", "2", "-ar", str(SR), "-f", "f32le", "pipe:1"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    return x


def stft(x):
    win = np.hanning(FRAME)
    starts = range(0, len(x) - FRAME + 1, HOP)
    frames = np.stack([x[s:s + FRAME] * win for s in starts])
    return np.fft.rfft(frames, axis=1), win, list(starts)


def istft(spec, win, starts, length):
    frames = np.fft.irfft(spec, n=FRAME, axis=1) * win
    out = np.zeros(length + FRAME)
    norm = np.zeros(length + FRAME)
    w2 = win ** 2
    for i, s in enumerate(starts):
        out[s:s + FRAME] += frames[i]
        norm[s:s + FRAME] += w2
    ok = norm > 1e-8
    out[ok] /= norm[ok]
    return out[:length]


def band_edges():
    return np.geomspace(30.0, 20000.0, N_BANDS + 1)


def process_channel(x, rng):
    # pad both ends: ISTFT norm -> 0 at the edges would explode
    # masked/noise frames whose numerator is not proportional
    # to the window squared (measured peaks ~700x before fix)
    x = np.concatenate([np.zeros(FRAME), x, np.zeros(FRAME)])
    spec, win, starts = stft(x)
    freqs = np.fft.rfftfreq(FRAME, 1 / SR)
    mag = np.abs(spec)
    lo = np.searchsorted(freqs, FMIN)
    hi = np.searchsorted(freqs, FMAX)
    # local maxima
    is_peak = np.zeros_like(mag, dtype=bool)
    is_peak[:, 1:-1] = (mag[:, 1:-1] > mag[:, :-2]) & (mag[:, 1:-1] >= mag[:, 2:])
    is_peak[:, :lo] = False
    is_peak[:, hi:] = False
    # top-K peaks per frame by magnitude
    masked_mag = np.where(is_peak, mag, 0.0)
    kth = np.partition(masked_mag, -TOP_K, axis=1)[:, -TOP_K:-TOP_K + 1]
    keep_peak = is_peak & (mag >= kth) & (mag > 0)
    # partials keep peak bin +- 1 (window main lobe)
    keep = keep_peak.copy()
    keep[:, 1:] |= keep_peak[:, :-1]
    keep[:, :-1] |= keep_peak[:, 1:]
    partial_spec = np.where(keep, spec, 0.0)
    residual_spec_true = np.where(keep, 0.0, spec)
    # residual stored only as log-band RMS per frame
    edges = band_edges()
    band_id = np.clip(np.searchsorted(edges, freqs) - 1, 0, N_BANDS - 1)
    resid_power = np.abs(residual_spec_true) ** 2
    band_rms = np.zeros((spec.shape[0], N_BANDS))
    for b in range(N_BANDS):
        cols = band_id == b
        if cols.any():
            band_rms[:, b] = np.sqrt(resid_power[:, cols].mean(axis=1))
    # decoder: shaped noise from band RMS, random phase, seeded
    noise = (rng.standard_normal(spec.shape)
             + 1j * rng.standard_normal(spec.shape)) / np.sqrt(2)
    scale = band_rms[:, band_id]
    noise_spec = noise * scale
    noise_spec = np.where(keep, 0.0, noise_spec)
    partials = istft(partial_spec, win, starts, len(x))[FRAME:-FRAME]
    residual = istft(noise_spec, win, starts, len(x))[FRAME:-FRAME]
    stats = {
        "frames": int(spec.shape[0]),
        "mean_peaks": float(keep_peak.sum(axis=1).mean()),
        "partial_energy_frac": float(
            (np.abs(partial_spec) ** 2).sum() / (np.abs(spec) ** 2).sum()),
    }
    return partials, residual, stats


def write_wav(path, x):
    # 16-bit PCM stereo via ffmpeg pipe
    raw = x.astype("<f4").tobytes()
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ar", str(SR),
           "-ac", "2", "-i", "pipe:0", path]
    subprocess.run(cmd, input=raw, check=True)


def metrics(orig, rec):
    err = orig - rec
    snr = 10 * np.log10((orig ** 2).sum() / max((err ** 2).sum(), 1e-20))
    def hf_frac(x):
        s = np.abs(np.fft.rfft(x.mean(axis=1))) ** 2
        f = np.fft.rfftfreq(len(x), 1 / SR)
        return float(s[f > 8000].sum() / s.sum())
    def stereo_corr(x):
        return float(np.corrcoef(x[:, 0], x[:, 1])[0, 1])
    return {
        "snr_db_vs_original": round(float(snr), 2),
        "rms_db_original": round(float(20 * np.log10(np.sqrt((orig ** 2).mean()))), 2),
        "rms_db_rebuilt": round(float(20 * np.log10(np.sqrt((rec ** 2).mean()))), 2),
        "energy_above_8k_frac_original": round(hf_frac(orig), 5),
        "energy_above_8k_frac_rebuilt": round(hf_frac(rec), 5),
        "stereo_corr_original": round(stereo_corr(orig), 3),
        "stereo_corr_rebuilt": round(stereo_corr(rec), 3),
    }


def main():
    src, start, dur, out_prefix = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]
    x = decode_segment(src, start, dur)
    rng = np.random.default_rng(SEED)
    chans, stats = [], []
    partial_chans = []
    for ch in range(2):
        p, r, st = process_channel(x[:, ch], rng)
        partial_chans.append(p)
        chans.append(p + r)
        stats.append(st)
    rec = np.stack(chans, axis=1)
    partial_only = np.stack(partial_chans, axis=1)
    # match RMS to original segment (decoder gain, stated)
    gain = np.sqrt((x ** 2).mean()) / np.sqrt((rec ** 2).mean())
    rec *= gain
    pgain = np.sqrt((x ** 2).mean()) / np.sqrt((partial_only ** 2).mean())
    partial_only *= pgain
    write_wav(f"{out_prefix}-original.wav", x)
    write_wav(f"{out_prefix}-stereo-partials-residual.wav", rec)
    write_wav(f"{out_prefix}-stereo-partials-only.wav", partial_only)
    frames_per_sec = SR / HOP
    floats_per_sec = frames_per_sec * 2 * (TOP_K * 3 + N_BANDS)
    report = {
        "segment_start_sec": start, "segment_dur_sec": dur,
        "sample_rate": SR, "channels": 2, "frame": FRAME, "hop": HOP,
        "top_k_per_channel": TOP_K, "freq_range_hz": [FMIN, FMAX],
        "residual_bands": N_BANDS,
        "channel_stats": stats,
        "decoder_gain_db": round(float(20 * np.log10(gain)), 2),
        "stored_floats_per_sec_estimate": int(floats_per_sec),
        "stored_kb_per_sec_raw_float32": round(floats_per_sec * 4 / 1024, 1),
        "metrics_partials_plus_residual": metrics(x, rec),
        "metrics_partials_only": metrics(x, partial_only),
        "honest_bound": "residual phase/fine spectrum regenerated as "
                        "shaped noise; stored size is large vs JSON",
    }
    print(json.dumps(report, indent=1))


if __name__ == "__main__":
    main()
