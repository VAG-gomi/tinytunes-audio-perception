#!/usr/bin/env python3
"""Job 3 (2026-12-12): phase oracle ceiling test.

Rebuild the Kun quiet segment from stored picture magnitudes,
borrowing the original audio's true phase in decreasing amounts:
  full        true phase at every FFT bin, every window
  picture64   true phase only at the 64 picture frequencies,
              interpolated between (what storing phase in the
              tool at picture resolution would give)
  quant4      full phase quantized to 4 levels
  quant2      full phase quantized to 2 levels (sign only)
  coherent    no true phase (fixed random phase baseline)
Shield-accounted against the original segment. This measures
the ceiling: how much phase information clarity needs.
Oracle only: borrowed phase is not stored information.

Run: python3 phase_oracle.py
"""
import json
import math
import os
import subprocess
import sys
import tempfile

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from attempt_engine import Decoder, write_wav, TOOL, BASE, N, SLICE, N_SLICES, ENBW_HZ, SILENCE_RMS
from attempt_engine_v4 import shield_account

SEGMENT_WAV = os.path.join(BASE, "tinytunes-work", "kun-segment-30-90.wav")
SEGMENT_JSON = os.path.join(BASE, "tinytunes-work", "kun-segment-analysis.json")


def load_segment_samples():
    out = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", SEGMENT_WAV, "-ac", "1", "-ar", "16000",
         "-f", "f32le", "-"], capture_output=True, check=True)
    return np.frombuffer(out.stdout, dtype="<f4").astype(np.float64)


def decode_with_phase(decoder, true_phases, mode):
    rng = np.random.default_rng(0)
    coherent = rng.uniform(0.0, 2.0 * math.pi, size=len(decoder.fft_freqs))
    fade = 160
    ramp = np.arange(fade) / fade
    n_win = len(decoder.frames)
    out = np.zeros(n_win * N)
    last = None
    pic_freqs = decoder.freqs
    for i, (frame, row) in enumerate(zip(decoder.frames, decoder.rows)):
        density = (10.0 ** (np.array(row) / 10.0)) / (2.0 * ENBW_HZ)
        amps = np.zeros(len(decoder.fft_freqs))
        amps[decoder.valid] = np.sqrt(
            2.0 * density[decoder.bin_of_fft[decoder.valid]] * (16000 / N))
        tp = true_phases[i]
        if mode == "full":
            phases = tp
        elif mode == "picture64":
            # Sample true phase at picture frequencies, unwrap, interp.
            idx = np.clip(np.searchsorted(decoder.fft_freqs, pic_freqs), 0,
                          len(decoder.fft_freqs) - 1)
            sampled = np.unwrap(tp[idx])
            phases = np.interp(decoder.fft_freqs, pic_freqs, sampled)
        elif mode == "quant4":
            phases = np.round(tp / (math.pi / 2.0)) * (math.pi / 2.0)
        elif mode == "quant2":
            phases = np.round(tp / math.pi) * math.pi
        else:
            phases = coherent
        spec = np.zeros(N, dtype=np.complex128)
        spec[1:N // 2] = (amps[1:N // 2] * (N / 2.0)) * np.exp(1j * phases[1:N // 2])
        spec[N // 2 + 1:] = np.conj(spec[1:N // 2][::-1])
        sig = np.fft.ifft(spec).real
        start = i * N
        if i == 0:
            out[start:start + N] = sig
        else:
            out[start - fade:start] = out[start - fade:start] * (1 - ramp) + sig[:fade] * ramp
            out[start:start + N - fade] = sig[fade:]
        last = sig
    if last is not None:
        out[-fade:] = last[-fade:]
    for i, frame in enumerate(decoder.frames):
        start = i * N
        target = 10.0 ** (frame["rms_db"] / 20.0)
        seg = out[start:start + N]
        cur = math.sqrt(float((seg ** 2).mean()))
        if cur > 0 and target > 0:
            seg *= target / cur
    target = np.array([[10.0 ** (db / 20.0) for db in f["slice_rms_db"]]
                       for f in decoder.frames])
    recon = out[:n_win * N].reshape(n_win, N_SLICES, SLICE)
    r_rms = np.sqrt((recon ** 2).mean(axis=2))
    gain = np.ones_like(target)
    ok = (target >= SILENCE_RMS) & (r_rms >= SILENCE_RMS)
    gain[ok] = target[ok] / r_rms[ok]
    leak = (target < SILENCE_RMS) & (r_rms > target)
    gain[leak] = np.minimum(1.0, target[leak] / np.maximum(r_rms[leak], 1e-12))
    out = (recon * gain[:, :, None]).reshape(-1)
    peak = float(np.max(np.abs(out)))
    if peak > 1.0:
        out *= 1.0 / peak
    return out


def main():
    orig = json.load(open(SEGMENT_JSON))
    decoder = Decoder(orig)
    samples = load_segment_samples()
    n_win = len(decoder.frames)
    true_phases = []
    for i in range(n_win):
        seg = samples[i * N:(i + 1) * N]
        if len(seg) < N:
            seg = np.pad(seg, (0, N - len(seg)))
        true_phases.append(np.angle(np.fft.rfft(seg)))
    with tempfile.TemporaryDirectory() as tmp:
        for mode in ("coherent", "quant2", "quant4", "picture64", "full"):
            audio = decode_with_phase(decoder, true_phases, mode)
            wav = os.path.join(BASE, "your_files", f"kun-segment-oracle-{mode}.wav")
            write_wav(wav, audio)
            out = subprocess.run([sys.executable, TOOL, wav], capture_output=True,
                                 text=True, check=True)
            recon = json.loads(out.stdout)
            account = shield_account(orig, recon)
            print(mode, " ".join(
                f"{d} harvest {account[d]['harvest']:.3f} bleed {account[d]['bleed']:.3f}"
                for d in ("picture", "flatness", "yin", "bands", "onsets")),
                flush=True)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav,
                            "-codec:a", "libmp3lame", "-b:a", "96k",
                            wav.replace(".wav", ".mp3")], check=True)


if __name__ == "__main__":
    main()
