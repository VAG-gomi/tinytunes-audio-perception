"""Auto match capacitor for TinyTunes D1 (workspace, NOT part of the repo).

A new section that matches a reconstruction directly against the
original AUDIO — the actual sound, window by window — instead of
only through the tool's measurements of it. That is the information
the round trip cannot give on its own: where, and in which
frequencies, the reconstructed sound differs from the original
sound, measured independently of the tool.

What it does:
  * Per 0.25 s window, a 4000-point FFT (rectangular, the same
    window the tool's Goertzel uses) of the original and of the
    reconstruction, both as dB relative to full scale.
  * Spectral distance: mean |dB diff| and Pearson correlation of
    the two log-magnitude spectra, over bins where the original
    has energy (above -80 dB).
  * Per-band energy ratio (bass <250 Hz, mid 250-2000 Hz,
    treble >2000 Hz) in dB: the actual band balance of the sound,
    not the tool's filter measurement.
  * Waveform correlation (time domain) — expected to be low,
    because the tool is phase-blind; reported as evidence of that.
  * The worst and best windows, and an overall match score.

The "auto" part (--seeds): for a spread decoder, try several
random phase seeds, measure the mean spectral distance for each,
and rank them. The best seed is the one whose reconstruction is
closest to the original AUDIO. This is legitimate: the target is
the original audio, not the tool's measurement.

THE BOUNDARY (do not cross it):
  * The capacitor compares against the original audio and reports
    the mismatch. It does NOT inject the original's phases or
    spectrum into the reconstruction, and it does NOT tune the
    reconstruction to match the tool's own picture — that would
    make the gate bars meaningless (circular). Any adjustment it
    suggests must use only what the tool hears.
  * Picking the best seed is choosing among random draws by their
    distance to the original audio. It is a lottery, not a better
    representation; the gain is small and the report says so.

The tool itself is untouched; this is a workspace prototype, numpy
only. The original is decoded with the tool's own ffmpeg command
(mono 16 kHz float32), so the samples compared are the samples the
tool measured.

Usage:
  python3 auto_match_capacitor.py --orig <wav> --recon <wav>
  python3 auto_match_capacitor.py --decoder spread --seeds 0,1,2,3,4
      (build each seed's reconstruction and rank them by spectral distance)
  python3 auto_match_capacitor.py --orig <wav> --recon <wav> --report <md>
"""

import argparse
import json
import math
import os
import struct
import subprocess
import sys

import numpy as np

HOME = os.path.expanduser("~")
WORK = os.path.join(HOME, "workspace", "tinytunes-work")
YOUR_FILES = os.path.join(HOME, "workspace", "your_files")
REPO = os.path.join(HOME, "workspace", "tinytunes-audio-perception")
ORIG_MP3 = os.path.join(HOME, "workspace", "user", "files", "Kun_Faya_Kun_0_28d8.mp3")
ORIG_ANALYSIS = os.path.join(YOUR_FILES, "kun-faya-kun-tinytunes-analysis-full.json")
ORIG_F32 = os.path.join(WORK, "kun-original-16k.f32")

SAMPLE_RATE = 16000
N = 4000  # 0.25 s window
FLOOR_DB = -80.0  # a bin counts as sounding if the original is above this

DECODERS = {
    "v4": os.path.join(WORK, "reconstruct_from_experience.py"),
    "spread": os.path.join(WORK, "spread_decoder_prototype.py"),
    "spread2": os.path.join(WORK, "spread_decoder_dense.py"),
    "spread05": os.path.join(WORK, "spread_decoder_dense05.py"),
}


def read_f32_wav(path):
    """Read a mono 16 kHz IEEE-float WAV into a float64 array."""
    with open(path, "rb") as fh:
        data = fh.read()
    # find the "data" chunk (the header is 44 bytes in the files we write)
    idx = data.find(b"data")
    if idx < 0:
        raise ValueError(f"no data chunk in {path}")
    size = struct.unpack("<I", data[idx + 4:idx + 8])[0]
    start = idx + 8
    samples = np.frombuffer(data[start:start + size], dtype="<f4")
    return samples.astype(np.float64)


def ensure_original_f32():
    if os.path.exists(ORIG_F32):
        return ORIG_F32
    # the tool's own decode: mono 16 kHz float32
    cmd = ["ffmpeg", "-v", "error", "-i", ORIG_MP3,
           "-ac", "1", "-ar", str(SAMPLE_RATE), "-f", "f32le", ORIG_F32]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise SystemExit(f"ffmpeg decode failed: {r.stderr}")
    return ORIG_F32


def window_spectra(samples, n_windows):
    """Per-window log-magnitude spectra (dB re full scale), rectangular."""
    out = np.empty((n_windows, N // 2 + 1))
    for i in range(n_windows):
        seg = samples[i * N:(i + 1) * N]
        mag = np.abs(np.fft.rfft(seg))
        # a sine of amplitude A at a bin reads 20*log10(A) dB
        db = 20.0 * np.log10(np.maximum(2.0 * mag / N, 10.0 ** (-120.0 / 20.0)))
        out[i] = db
    return out


def pearson(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    if not den:
        return float("nan")
    return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / den


def match(orig_samples, recon_samples):
    """Direct audio-to-audio match, per window and overall.

    The reconstruction was globally normalised by a gain (its peak
    was scaled to 1.0), so its levels are shifted by that gain. The
    gain is estimated as the median per-window RMS ratio and removed
    before comparing, so the spectral distance and band ratios are
    the true mismatch, not the normalisation offset. (The same
    gain-removal the tool comparison does.)
    """
    n_windows = min(len(orig_samples), len(recon_samples)) // N
    o = orig_samples[:n_windows * N].reshape(n_windows, N)
    r = recon_samples[:n_windows * N].reshape(n_windows, N)
    # estimate and remove the global normalisation gain
    o_rms = np.sqrt((o ** 2).mean(axis=1))
    r_rms = np.sqrt((r ** 2).mean(axis=1))
    valid = (o_rms > 0) & (r_rms > 0)
    gain_db = float(np.median(20.0 * np.log10(r_rms[valid] / o_rms[valid])))
    r = r * (10.0 ** (-gain_db / 20.0))
    recon_samples = recon_samples * (10.0 ** (-gain_db / 20.0))
    o_spec = window_spectra(orig_samples, n_windows)
    r_spec = window_spectra(recon_samples, n_windows)
    freqs = np.fft.rfftfreq(N, d=1.0 / SAMPLE_RATE)

    band_masks = {
        "bass": freqs < 250.0,
        "mid": (freqs >= 250.0) & (freqs <= 2000.0),
        "treble": freqs > 2000.0,
    }

    per_window = []
    for i in range(n_windows):
        sounding = o_spec[i] > FLOOR_DB
        if sounding.sum() < 10:
            per_window.append(None)
            continue
        d = np.abs(r_spec[i][sounding] - o_spec[i][sounding])
        corr = pearson(o_spec[i][sounding].tolist(), r_spec[i][sounding].tolist())
        # per-band energy ratio from the linear magnitudes
        o_lin = 10.0 ** (o_spec[i] / 20.0)
        r_lin = 10.0 ** (r_spec[i] / 20.0)
        band_ratio = {}
        for name, mask in band_masks.items():
            eo = float((o_lin[mask] ** 2).sum())
            er = float((r_lin[mask] ** 2).sum())
            band_ratio[name] = 10.0 * math.log10(er / eo) if eo > 0 and er > 0 else float("nan")
        # waveform correlation and RMS ratio (time domain)
        wcorr = pearson(o[i].tolist(), r[i].tolist())
        orms = math.sqrt(float((o[i] ** 2).mean()))
        rrms = math.sqrt(float((r[i] ** 2).mean()))
        rms_ratio = 20.0 * math.log10(rrms / orms) if orms > 0 and rrms > 0 else float("nan")
        per_window.append({
            "window": i,
            "start_sec": round(i * 0.25, 2),
            "spectral_mean_abs_db": round(float(d.mean()), 2),
            "spectral_corr": round(corr, 3) if corr == corr else None,
            "band_ratio_db": {k: round(v, 2) for k, v in band_ratio.items()},
            "waveform_corr": round(wcorr, 3) if wcorr == wcorr else None,
            "rms_ratio_db": round(rms_ratio, 2) if rms_ratio == rms_ratio else None,
        })

    scored = [w for w in per_window if w is not None]
    overall = {
        "n_windows": n_windows,
        "windows_scored": len(scored),
        "gain_db_removed": round(gain_db, 2),
        "mean_spectral_mean_abs_db": round(
            sum(w["spectral_mean_abs_db"] for w in scored) / len(scored), 2) if scored else None,
        "mean_spectral_corr": round(
            sum(w["spectral_corr"] for w in scored if w["spectral_corr"] is not None)
            / max(1, sum(1 for w in scored if w["spectral_corr"] is not None)), 3) if scored else None,
        "mean_band_ratio_db": {
            k: round(sum(w["band_ratio_db"][k] for w in scored) / len(scored), 2)
            for k in ("bass", "mid", "treble")} if scored else {},
        "mean_waveform_corr": round(
            sum(w["waveform_corr"] for w in scored if w["waveform_corr"] is not None)
            / max(1, sum(1 for w in scored if w["waveform_corr"] is not None)), 3) if scored else None,
        "mean_rms_ratio_db": round(
            sum(w["rms_ratio_db"] for w in scored if w["rms_ratio_db"] is not None)
            / max(1, sum(1 for w in scored if w["rms_ratio_db"] is not None)), 2) if scored else None,
        "worst_windows": sorted(scored, key=lambda w: -w["spectral_mean_abs_db"])[:10],
        "best_windows": sorted(scored, key=lambda w: w["spectral_mean_abs_db"])[:5],
    }
    return overall, per_window


def run(cmd, cwd=None):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if r.returncode != 0:
        print(r.stdout)
        print(r.stderr, file=sys.stderr)
        raise SystemExit(f"command failed ({r.returncode}): {' '.join(cmd)}")
    return r.stdout


def main():
    ap = argparse.ArgumentParser(description="Auto match capacitor (TinyTunes D1)")
    ap.add_argument("--orig", help="original audio (WAV, mono 16 kHz float); default: Kun decoded")
    ap.add_argument("--recon", help="reconstruction WAV to match against the original")
    ap.add_argument("--decoder", help="registered decoder name (for --seeds)")
    ap.add_argument("--seeds", help="comma-separated phase seeds to try, e.g. 0,1,2,3,4")
    ap.add_argument("--report", help="Markdown report path (default: printed, not saved)")
    args = ap.parse_args()

    ensure_original_f32()
    orig_samples = np.fromfile(ORIG_F32, dtype="<f4").astype(np.float64)

    if args.seeds:
        if not args.decoder:
            ap.error("--seeds needs --decoder")
        decoder_path = DECODERS.get(args.decoder, args.decoder)
        seeds = [int(s) for s in args.seeds.split(",")]
        ranking = []
        for seed in seeds:
            wav = os.path.join(YOUR_FILES, f"kun-reconstruction-{args.decoder}-seed{seed}.wav")
            print(f"seed {seed}: synthesising ...")
            run(["python3", decoder_path, ORIG_ANALYSIS, wav, "--seed", str(seed)], cwd=WORK)
            recon_samples = read_f32_wav(wav)
            overall, _ = match(orig_samples, recon_samples)
            ranking.append((seed, overall["mean_spectral_mean_abs_db"],
                            overall["mean_spectral_corr"], wav))
            print(f"  seed {seed}: mean spectral distance "
                  f"{overall['mean_spectral_mean_abs_db']} dB, "
                  f"mean spectral corr {overall['mean_spectral_corr']}")
        ranking.sort(key=lambda t: t[1])
        print("\nranking by mean spectral distance (lower is closer to the original):")
        for seed, dist, corr, wav in ranking:
            print(f"  seed {seed}: {dist} dB, corr {corr}  ({wav})")
        print(f"\nbest seed: {ranking[0][0]} "
              f"({ranking[0][1]} dB). Run the round trip on it with:\n"
              f"  python3 round_trip.py --decoder {args.decoder} "
              f"--name {args.decoder}-seed{ranking[0][0]}")
        print("Note: picking the best seed is choosing among random draws; "
              "it is a lottery, not a better representation.")
        return

    if not args.recon:
        ap.error("--recon is required (or use --seeds)")
    recon_path = args.recon
    if recon_path.endswith(".mp3"):
        raise SystemExit("give the WAV, not the mp3 (the mp3 is lossy)")
    recon_samples = read_f32_wav(recon_path)
    overall, per_window = match(orig_samples, recon_samples)

    lines = [
        "# Auto match capacitor — direct audio-to-audio match",
        "",
        f"Original: Kun Faya Kun (decoded mono 16 kHz, the samples the tool measured).",
        f"Reconstruction: {recon_path}",
        "",
        "## Overall (per 0.25 s window, rectangular FFT, bins where the original is above -80 dB)",
        "",
        f"- Windows scored: {overall['windows_scored']} of {overall['n_windows']}",
        f"- Global normalisation gain removed: {overall['gain_db_removed']} dB "
        f"(estimated as the median per-window RMS ratio)",
        f"- Mean spectral distance: **{overall['mean_spectral_mean_abs_db']} dB** "
        f"(mean |dB diff| between the two log-magnitude spectra)",
        f"- Mean spectral correlation: **{overall['mean_spectral_corr']}**",
        f"- Mean per-band energy ratio (recon vs original, dB): "
        f"bass {overall['mean_band_ratio_db'].get('bass')}, "
        f"mid {overall['mean_band_ratio_db'].get('mid')}, "
        f"treble {overall['mean_band_ratio_db'].get('treble')}",
        f"- Mean waveform correlation: **{overall['mean_waveform_corr']}** "
        f"(low is expected: the tool is phase-blind)",
        f"- Mean RMS ratio: {overall['mean_rms_ratio_db']} dB "
        f"(should be near 0: the decoder rescales each window to the measured RMS)",
        "",
        "## Worst windows (largest spectral distance)",
        "",
    ]
    for w in overall["worst_windows"]:
        lines.append(
            f"- {w['start_sec']} s: {w['spectral_mean_abs_db']} dB, "
            f"corr {w['spectral_corr']}, bands {w['band_ratio_db']}, "
            f"waveform corr {w['waveform_corr']}")
    lines += ["", "## Best windows (smallest spectral distance)", ""]
    for w in overall["best_windows"]:
        lines.append(
            f"- {w['start_sec']} s: {w['spectral_mean_abs_db']} dB, "
            f"corr {w['spectral_corr']}, bands {w['band_ratio_db']}")
    lines += [
        "",
        "## Boundary",
        "",
        "This measures the sound itself, not the tool's measurements of it. "
        "It does not inject the original's phases or spectrum into the "
        "reconstruction, and it does not tune to the tool's own picture.",
        "",
    ]
    text = "\n".join(lines)
    if args.report:
        with open(args.report, "w") as fh:
            fh.write(text)
        print(f"wrote {args.report}")
    print(text)


if __name__ == "__main__":
    main()
