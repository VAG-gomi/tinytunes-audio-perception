"""A4 stereo/full-band core decision sweep (job 5, 2026-12-14).

Question: should the core (16 kHz mono, 64-bin picture 50-8000 Hz)
widen to 22.05/32/44.1 kHz and/or a stereo picture? Naming already
hears 44.1 kHz mono; stereo/partials/ML already hear 44.1 kHz stereo.
So widening the core buys only core fields (picture, bands,
separation/timbre/peakiness from the picture, melody/rhythm inputs)
plus a relaxed naming core_bound gate -- it buys naming no new ears.

Pass bars FIXED BEFORE the sweep was run. Widen to the cheapest
variant meeting ALL of:
  B1 materiality (real music): above-8-kHz energy share >= 2% OR
     side-energy share >= 10% on BOTH Kun and Weight segments
     (the core currently discards a material share).
  B2 gate/naming benefit: >= 1 fixture's naming label or core_bound
     gate changes CORRECTLY against known truth, and none regresses
     (simulated by re-feeding naming features with the core Nyquist
     moved; naming rules themselves unchanged, per scope).
  B3 derived-field movement: separation overall harmonic fraction
     moves >= 0.05 absolute OR timbre median centroid moves >= 25%
     on a real fixture (beyond resampling jitter / redefinition).
  B4 cost: picture+peakiness Goertzel runtime and picture size
     each <= 2x the 16 kHz mono baseline.
Else stay narrow: keep full-band/stereo in the ministries that
already hear it, bounds named. A stay-narrow decision with numbers
is a passing answer (task card).

Variants: rate in {16000, 22050, 32000, 44100} x {mono, stereo}
picture. Picture keeps bin density (64 bins over 50-8000 Hz =
8.61 bins/octave) extended to Nyquist, so bins grow 64/68/73/77;
0.25 s windows as today. Mono downmix (L+R)/sqrt(2) mirrors
ministries.decoder. Resampling for the sweep picture is ideal
FFT lowpass (numpy, research only -- the shipped windowed-sinc
resampler costs ~1 min per 15 s channel-variant in pure Python
and would dominate the sweep); the 16 kHz mono picture is
validated against the shipped resampler + Goertzel row below,
which bounds the substitution. Picture magnitudes are
exact-frequency DFT (numpy, research only).
Runtime is the shipped pure-Python Goertzel picture+peakiness
kernel (6 Goertzel per bin: 1 picture + 5 peakiness subpoints),
timed on Kun windows, reported per audio-second.

Fixtures: Kun Faya Kun 75-90 s, Weight of Reason (with voice)
50-65 s (both 44.1 kHz stereo MP3, owned decoder), synthetic
stereo (L 440 Hz / R 660 Hz), antiphase (L 440 / R -440),
high-frequency (12 kHz both channels), each synthetic 4 s.
"""
from __future__ import annotations

import json
import math
import statistics
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from ministries.decoder import decode_audio, resample_channel  # noqa: E402
from ministries.naming import name_from_features, naming_features  # noqa: E402
from ministries.picture import (  # noqa: E402
    _picture_coefficients, _picture_frequencies, _picture_row)
from ministries.texture import _separation, _timbre  # noqa: E402

RATES = [16000, 22050, 32000, 44100]
KUN = Path("/home/hatch/workspace/user/files/Kun_Faya_Kun_0_28d8.mp3")
WEIGHT = Path("/home/hatch/workspace/your_files/"
              "weight-of-reason-with-voice.mp3")
BINS_PER_OCT = 63.0 / math.log2(8000.0 / 50.0)


def segment(path: Path, start: float, dur: float):
    samples, _ = decode_audio(path, 44100, 2, start + dur)
    n = int(dur * 44100)
    seg = samples[int(start * 44100) * 2:int(start * 44100) * 2 + 2 * n]
    return (np.array(seg[0::2]), np.array(seg[1::2]))


def synth(kind: str):
    t = np.arange(4 * 44100) / 44100.0
    if kind == "stereo":
        return (0.5 * np.sin(2 * np.pi * 440 * t),
                0.5 * np.sin(2 * np.pi * 660 * t))
    if kind == "antiphase":
        s = 0.5 * np.sin(2 * np.pi * 440 * t)
        return s, -s
    s = 0.5 * np.sin(2 * np.pi * 12000 * t)
    return s, s.copy()


def resample_np(ch: np.ndarray, rate: int) -> np.ndarray:
    if rate == 44100:
        return ch
    spec = np.fft.rfft(ch)
    keep = int(len(ch) * rate / 44100)
    out = np.fft.irfft(spec[:keep // 2 + 1], n=keep)
    return out * (keep / len(ch))  # rfft is unnormalised


def picture_freqs(rate: int) -> list[float]:
    nyq = rate / 2.0
    bins = int(round(1 + BINS_PER_OCT * math.log2(nyq / 50.0)))
    ratio = (nyq / 50.0) ** (1.0 / (bins - 1))
    return [50.0 * ratio ** i for i in range(bins)]


def picture_rows(chans: list[np.ndarray], rate: int,
                 freqs: list[float]) -> list[list[list[float]]]:
    """Exact-frequency DFT picture per channel, shipped dB rule."""
    win = rate // 4
    n = np.arange(win)
    kernel = np.exp(-2j * np.pi * np.outer(freqs, n) / rate)
    out = []
    for ch in chans:
        rows = []
        for s in range(0, len(ch) - win + 1, win):
            mag = np.abs(kernel @ ch[s:s + win]) / (win / 2.0)
            db = np.where(mag > 0, 20 * np.log10(np.maximum(mag, 1e-12)),
                          -140.0)
            rows.append([round(float(max(v, -140.0)), 1) for v in db])
        out.append(rows)
    return out


def band_shares(left, right):
    """FFT power shares (44.1 kHz stereo, Hann 4096 hop 4096)."""
    mono = (left + right) / 2.0
    win = np.hanning(4096)
    power = np.zeros(2049)
    for s in range(0, len(mono) - 4096 + 1, 4096):
        power += np.abs(np.fft.rfft(mono[s:s + 4096] * win)) ** 2
    freqs = np.fft.rfftfreq(4096, 1 / 44100)
    total = power.sum() + 1e-18
    shares = {f"above_{int(hz)}": float(power[freqs >= hz].sum() / total)
              for hz in (8000, 11025, 16000)}
    shares["treble_2k"] = float(power[freqs >= 2000].sum() / total)
    mid = ((left + right) / 2.0)
    side = ((left - right) / 2.0)
    mp, sp = float((mid ** 2).mean()), float((side ** 2).mean())
    shares["side_share"] = sp / (mp + sp + 1e-18)
    rl = math.sqrt(float((left ** 2).mean()))
    rr = math.sqrt(float((right ** 2).mean()))
    shares["corr"] = float((left * right).mean() / (rl * rr + 1e-18))
    shares["mono_rms_db"] = 20 * math.log10(
        math.sqrt(float((((left + right) / math.sqrt(2)) ** 2).mean()))
        + 1e-12)
    shares["chan_rms_db"] = 20 * math.log10(max(rl, rr) + 1e-12)
    return shares


def goertzel_kernel_time(samples: list[float], rate: int,
                         freqs: list[float], channels: int) -> float:
    """Shipped picture+peakiness kernel: 6 Goertzel/bin/channel.

    Times whole 0.25 s windows (reps scaled to >= ~0.4 s) and
    returns seconds of compute per audio-second.
    """
    coeffs = [2.0 * math.cos(2.0 * math.pi * f / rate) for f in freqs]
    # peakiness subpoints have near-identical cost; 6x the bin set
    coeffs = coeffs * 6
    win = rate // 4
    window = samples[:win]
    ops = channels * len(coeffs) * win
    reps = max(1, int(8e6 // max(ops, 1)) + 1)
    best = None
    for _ in range(3):
        t0 = time.perf_counter()
        for _ in range(reps):
            for _ch in range(channels):
                for coeff in coeffs:
                    s1 = s2 = 0.0
                    for x in window:
                        s = x + coeff * s1 - s2
                        s2 = s1
                        s1 = s
        dt = time.perf_counter() - t0
        best = dt if best is None else min(best, dt)
    return best / (reps * 0.25)


def main() -> None:
    fixtures = {
        "kun_75_90": segment(KUN, 75, 15),
        "weight_50_65": segment(WEIGHT, 50, 15),
        "synth_stereo": synth("stereo"),
        "synth_antiphase": synth("antiphase"),
        "synth_highfreq12k": synth("highfreq"),
    }
    result: dict = {"fixtures": {}, "variants": {}}

    # Validate numpy DFT picture against shipped Goertzel (16k mono).
    left, right = fixtures["kun_75_90"]
    mono16 = resample_channel(
        list((left + right) / math.sqrt(2)), 44100, 16000)
    shipped = _picture_row(mono16[:4000],
                           _picture_coefficients(_picture_frequencies()))
    mine = picture_rows([np.array(mono16)], 16000,
                        _picture_frequencies())[0][0]
    result["picture_validation_max_db_diff"] = max(
        abs(a - b) for a, b in zip(shipped, mine))

    for name, (left, right) in fixtures.items():
        shares = band_shares(left, right)
        mono441 = list((left + right) / math.sqrt(2))
        feats = naming_features(mono441)
        entry = {"shares": shares,
                 # naming_audio_file overrides the mono-feature name
                 # when the decoder reports stereo-cancellation
                 # (corr ~ -1, both channels sounding).
                 "naming_now": (
                     "antiphase stereo, mono content UNKNOWN"
                     if shares["corr"] < -0.9
                     and shares["chan_rms_db"] > -60
                     else name_from_features(feats)["name"]),
                 "naming_features": {k: feats[k] for k in (
                     "above_core_share", "centroid_hz", "partial_frac",
                     "pitch_median_hz", "pitch_confidence")},
                 "gate_simulation": {}, "variants": {}}
        # B2: move only the core Nyquist in the gate; rules unchanged.
        for rate in RATES:
            f2 = dict(feats)
            f2["above_core_share"] = round(
                shares.get(f"above_{rate // 2}", 0.0), 4) \
                if rate != 44100 else 0.0
            # Centroid clause uses the CORE_NYQUIST_HZ constant in
            # shipped code; a widened core would move that constant
            # to the new Nyquist. Emulate the label effect: a
            # centroid below the new Nyquist no longer trips the
            # clause (map it under the old 8000 threshold); a
            # centroid at/above the new Nyquist still trips it.
            if rate > 16000 and (feats["centroid_hz"] or 0) < rate // 2:
                f2["centroid_hz"] = min(feats["centroid_hz"] or 0, 7999)
            entry["gate_simulation"][str(rate)] = \
                name_from_features(f2)["name"]
        for rate in RATES:
            freqs = picture_freqs(rate)
            stereo_chans = [resample_np(left, rate),
                            resample_np(right, rate)]
            for mode in ("mono", "stereo"):
                if mode == "mono":
                    chans = [(stereo_chans[0] + stereo_chans[1])
                             / math.sqrt(2)]
                else:
                    chans = stereo_chans
                rows = picture_rows(chans, rate, freqs)
                # Derived fields from the (first / mono) picture; for
                # stereo, energy-average the two channel pictures.
                if mode == "stereo":
                    p = (10 ** (np.array(rows[0]) / 10)
                         + 10 ** (np.array(rows[1]) / 10)) / 2
                    merged = [[round(float(max(v, -140.0)), 1)
                               for v in row]
                              for row in 10 * np.log10(np.maximum(p, 1e-14))]
                else:
                    merged = rows[0]
                _frac, overall = _separation(merged)
                timbre = _timbre(merged, freqs)
                peak_db = max(max(r) for r in merged)
                entry["variants"][f"{rate}_{mode}"] = {
                    "bins": len(freqs),
                    "separation_overall": (round(overall, 4)
                                           if overall is not None else None),
                    "timbre_median_centroid_hz":
                        timbre["median_centroid_hz"],
                    "timbre_median_rolloff_hz":
                        timbre["median_rolloff_hz"],
                    "picture_peak_db": peak_db,
                }
                if mode == "stereo":
                    a, b = np.array(rows[0]), np.array(rows[1])
                    mask = np.maximum(a, b) > -60
                    entry["variants"][f"{rate}_stereo"][
                        "lr_divergence_db"] = (
                        round(float(np.abs(a - b)[mask].mean()), 2)
                        if mask.any() else None)
        result["fixtures"][name] = entry

    # Runtime + size per variant (Kun window, shipped kernel).
    kun_mono = list((fixtures["kun_75_90"][0]
                     + fixtures["kun_75_90"][1]) / math.sqrt(2))
    base = None
    for rate in RATES:
        freqs = picture_freqs(rate)
        samples = list(resample_np(np.array(kun_mono), rate))
        for mode, ch in (("mono", 1), ("stereo", 2)):
            sec = goertzel_kernel_time(samples, rate, freqs, ch)
            if base is None:
                base = sec
            result["variants"][f"{rate}_{mode}"] = {
                "bins": len(freqs),
                "picture_values_per_sec": 4 * len(freqs) * ch,
                "goertzel_sec_per_audio_sec": round(sec, 3),
                "runtime_x_baseline": round(sec / base, 2),
                "size_x_baseline": round(
                    4 * len(freqs) * ch / (4 * 64), 2),
                "inner_iters_per_audio_sec": ch * len(freqs) * 6 * rate,
            }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
