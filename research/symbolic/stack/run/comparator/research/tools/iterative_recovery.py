#!/usr/bin/env python3
"""Iterative phase recovery prototype (2026-12-12, owner order).

Oracle finding: true phase + smoothed magnitudes does not
restore picture; magnitudes and phase must agree. Griffin-Lim
style iteration attacks both: alternate enforcing the stored
picture-density magnitude spectrum and waveform consistency
(overlap-add STFT), letting phase emerge from consistency.

Target magnitude per STFT frame comes only from stored picture
rows (density interpolated in time and frequency). No borrowed
phase, no original audio. Segment: Kun quiet 30-90 s.

Run: python3 iterative_recovery.py [iterations]
"""
import json
import math
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from attempt_engine import Decoder, write_wav, TOOL, BASE, ENBW_HZ, SILENCE_RMS, N, SLICE, N_SLICES
from attempt_engine_v4 import shield_account

SEGMENT_JSON = os.path.join(BASE, "tinytunes-work", "kun-segment-analysis.json")
SR = 16000
WIN = 1024
HOP = 256


def target_magnitudes(decoder, n_frames):
    """Magnitude spectrum per STFT frame from stored picture rows."""
    rows = np.array(decoder.rows)  # windows x 64, dB
    density = (10.0 ** (rows / 10.0)) / (2.0 * ENBW_HZ)
    fft_freqs = np.fft.rfftfreq(WIN, 1.0 / SR)
    # Interpolate log-density in frequency per picture window.
    log_d = np.log(np.maximum(density, 1e-18))
    spec_density = np.exp(np.array([
        np.interp(fft_freqs, decoder.freqs, log_d[i],
                  left=log_d[i, 0], right=log_d[i, -1])
        for i in range(len(rows))]))
    # Interpolate in time: picture window centers -> frame centers.
    win_times = (np.arange(len(rows)) + 0.5) * 0.25
    frame_times = (np.arange(n_frames) * HOP + WIN / 2.0) / SR
    mags = np.array([np.interp(frame_times, win_times, spec_density[:, j])
                     for j in range(spec_density.shape[1])]).T
    # Density -> STFT magnitude: power per bin = density * bin width;
    # Hann window energy factor ~0.375, magnitude scale sqrt(2*P)*WIN/2 approx.
    bin_width = SR / WIN
    mag = np.sqrt(2.0 * mags * bin_width) * (WIN / 2.0) * math.sqrt(0.375)
    mag[:, 0] = 0.0
    return mag


def istft(spec, length):
    window = np.hanning(WIN)
    out = np.zeros(length + WIN)
    norm = np.zeros(length + WIN)
    for i in range(spec.shape[0]):
        frame = np.fft.irfft(spec[i], WIN) * window
        start = i * HOP
        out[start:start + WIN] += frame
        norm[start:start + WIN] += window ** 2
    norm = np.maximum(norm, 1e-8)
    return (out / norm)[:length]


def stft(samples, n_frames):
    window = np.hanning(WIN)
    spec = np.empty((n_frames, WIN // 2 + 1), dtype=np.complex128)
    padded = np.pad(samples, (0, WIN))
    for i in range(n_frames):
        spec[i] = np.fft.rfft(padded[i * HOP:i * HOP + WIN] * window)
    return spec


def main():
    iterations = int(sys.argv[1]) if len(sys.argv) > 1 else 60
    orig = json.load(open(SEGMENT_JSON))
    decoder = Decoder(orig)
    length = len(decoder.frames) * N
    n_frames = int(math.ceil(length / HOP))
    target = target_magnitudes(decoder, n_frames)
    import os as _os
    if _os.environ.get("INIT") == "coherent":
        from attempt_engine import Decoder as _D
        genes = {"alpha": 0.0, "alpha_bass": 1.0, "alpha_treble": 1.0,
                 "harm_width": 0.0, "gamma": 1.0, "envelope": 1.0,
                 "phase_drift": 0.0, "sep_use": 1.0, "fade_ms": 10.0,
                 "seed": 0.0, "ch_melody": 1.0, "ch_picture": 1.0}
        init_audio = decoder.decode(genes)
        spec = stft(init_audio, n_frames)
        spec = target * np.exp(1j * np.angle(spec))
    else:
        rng = np.random.default_rng(0)
        phase = rng.uniform(-math.pi, math.pi, size=target.shape)
        spec = target * np.exp(1j * phase)
    for it in range(iterations):
        audio = istft(spec, length)
        spec = stft(audio, n_frames)
        spec = target * np.exp(1j * np.angle(spec))
        if (it + 1) % 20 == 0:
            print(f"iteration {it + 1}/{iterations}", flush=True)
    audio = istft(spec, length)
    # Per-window RMS + slice envelope from stored measurements.
    for i, frame in enumerate(decoder.frames):
        start = i * N
        tgt = 10.0 ** (frame["rms_db"] / 20.0)
        seg = audio[start:start + N]
        cur = math.sqrt(float((seg ** 2).mean()))
        if cur > 0 and tgt > 0:
            seg *= tgt / cur
    target_rms = np.array([[10.0 ** (db / 20.0) for db in f["slice_rms_db"]]
                            for f in decoder.frames])
    recon = audio[:len(decoder.frames) * N].reshape(-1, N_SLICES, SLICE)
    r_rms = np.sqrt((recon ** 2).mean(axis=2))
    gain = np.ones_like(target_rms)
    ok = (target_rms >= SILENCE_RMS) & (r_rms >= SILENCE_RMS)
    gain[ok] = target_rms[ok] / r_rms[ok]
    leak = (target_rms < SILENCE_RMS) & (r_rms > target_rms)
    gain[leak] = np.minimum(1.0, target_rms[leak] / np.maximum(r_rms[leak], 1e-12))
    audio = (recon * gain[:, :, None]).reshape(-1)
    peak = float(np.max(np.abs(audio)))
    if peak > 1.0:
        audio *= 1.0 / peak
    wav = os.path.join(BASE, "your_files", "kun-segment-iterative.wav")
    write_wav(wav, audio)
    out = subprocess.run([sys.executable, TOOL, wav], capture_output=True,
                         text=True, check=True)
    account = shield_account(orig, json.loads(out.stdout))
    print("iterative", " ".join(
        f"{d} harvest {account[d]['harvest']:.3f} bleed {account[d]['bleed']:.3f}"
        for d in ("picture", "flatness", "yin", "bands", "onsets")))
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav, "-codec:a",
                    "libmp3lame", "-b:a", "96k", wav.replace(".wav", ".mp3")],
                   check=True)


if __name__ == "__main__":
    main()
