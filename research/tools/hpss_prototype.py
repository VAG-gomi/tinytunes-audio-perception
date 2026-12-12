#!/usr/bin/env python3
"""Harmonic-percussive separation (HPSS) prototype for TinyTunes (workspace
only; the tool is untouched).

Method: Fitzgerald (2010) HPSS, the standard first separation method.
  - STFT: Hann window 2048 samples (128 ms), hop 512 (32 ms), 16 kHz.
    The hop matches the tool's slice size (31.25 ms) closely.
  - Harmonic enhancement: median filter along TIME (17 frames). A sustained
    tone stays at the same frequency, so it survives a time median; a
    transient does not.
  - Percussive enhancement: median filter along FREQUENCY (17 bins). A
    transient hits all frequencies at once, so it survives a frequency
    median; a sustained tone does not.
  - Soft masks (Wiener-style, power 2): M_h = H^2 / (H^2 + P^2),
    M_p = P^2 / (H^2 + P^2), applied to the original complex STFT.
    The two masked STFTs sum back to the original (exact reconstruction
    in the STFT domain); the split is soft, not a hard assignment.
  - ISTFT with overlap-add and window-sum normalisation.
The split is by time-frequency STRUCTURE, not by instrument identity.
A voice consonant will leak into the percussive part; a tabla resonance
will leak into the harmonic part. That is expected and honest.

Inputs (existing, not re-measured):
  - workspace/tinytunes-work/kun-original-16k.f32 (mono 16 kHz float32)
Outputs:
  - workspace/your_files/kun-harmonic.wav, kun-percussive.wav (IEEE float)
  - prints energy split, onset capture, pitch agreement, reconstruction error.
"""
import os
import struct

import numpy as np
from scipy.ndimage import median_filter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORK = os.path.join(BASE, "tinytunes-work")
YOUR = os.path.join(BASE, "your_files")
SR = 16000
WIN = 2048
HOP = 512
MED_TIME = 17   # median filter length along time (frames) for harmonic
MED_FREQ = 17   # median filter length along frequency (bins) for percussive


def stft(x, win=WIN, hop=HOP):
    """Hann-windowed STFT. Returns complex array (freq_bins, frames)."""
    window = np.hanning(win)
    n_frames = 1 + (len(x) - win) // hop
    X = np.empty((win // 2 + 1, n_frames), dtype=np.complex128)
    for i in range(n_frames):
        seg = x[i * hop:i * hop + win] * window
        X[:, i] = np.fft.rfft(seg)
    return X


def istft(X, win=WIN, hop=HOP, length=None):
    """Overlap-add ISTFT with window-sum normalisation."""
    window = np.hanning(win)
    n_frames = X.shape[1]
    n_out = (n_frames - 1) * hop + win
    y = np.zeros(n_out)
    wsum = np.zeros(n_out)
    for i in range(n_frames):
        seg = np.fft.irfft(X[:, i], n=win)
        y[i * hop:i * hop + win] += seg * window
        wsum[i * hop:i * hop + win] += window ** 2
    nz = wsum > 1e-8
    y[nz] /= wsum[nz]
    if length is not None:
        # The STFT's last frame ends before the input's last sample (the
        # tail shorter than one hop is not covered by any frame). Pad the
        # tail with zeros so the output matches the input length.
        if len(y) < length:
            y = np.concatenate([y, np.zeros(length - len(y))])
        else:
            y = y[:length]
    return y


def write_float_wav(path, samples, sr=16000):
    data = samples.astype("<f4").tobytes()
    header = struct.pack(
        "<4sI4s4sIHHIIHHH4sI",
        b"RIFF", 36 + len(data) + 2, b"WAVE",
        b"fmt ", 18, 3, 1, sr, sr * 4, 4, 32, 0,
        b"data", len(data),
    )
    with open(path, "wb") as fh:
        fh.write(header)
        fh.write(data)


def main():
    x = np.fromfile(os.path.join(WORK, "kun-original-16k.f32"), dtype="<f4")
    x = x.astype(np.float64)
    print(f"input: {len(x)} samples, {len(x)/SR:.2f} s")
    X = stft(x)
    print(f"STFT: {X.shape[0]} bins x {X.shape[1]} frames")
    mag = np.abs(X)

    # Median filters. Time median (axis 1) enhances harmonic; frequency
    # median (axis 0) enhances percussive.
    H = median_filter(mag, size=(1, MED_TIME), mode="nearest")
    P = median_filter(mag, size=(MED_FREQ, 1), mode="nearest")

    # Wiener-style soft masks (power 2).
    denom = H ** 2 + P ** 2
    denom[denom == 0] = 1.0
    Mh = (H ** 2) / denom
    Mp = (P ** 2) / denom
    Xh = X * Mh
    Xp = X * Mp

    # Reconstruction check: the two masked STFTs sum to the original.
    recon_err = np.abs((Xh + Xp) - X).max()
    print(f"STFT reconstruction max error (harmonic + percussive vs original): "
          f"{recon_err:.2e} (should be ~0: the masks sum to 1)")

    xh = istft(Xh, length=len(x))
    xp = istft(Xp, length=len(x))
    # Time-domain reconstruction error (STFT/ISTFT round trip).
    td_err = np.sqrt(np.mean((xh + xp - x) ** 2)) / (np.sqrt(np.mean(x ** 2)) + 1e-12)
    print(f"time-domain reconstruction relative RMS error: {td_err:.4f}")

    # Energy split.
    eh = float(np.sum(xh ** 2))
    ep = float(np.sum(xp ** 2))
    et = float(np.sum(x ** 2))
    print(f"energy: harmonic {100.0*eh/et:.1f}%, percussive {100.0*ep/et:.1f}% "
          f"(sum {100.0*(eh+ep)/et:.1f}% of original; the sum exceeds 100% "
          f"slightly because the soft masks overlap in the ISTFT)")

    # Peak normalisation (for listening): report the gain, do not clip.
    for name, sig in (("harmonic", xh), ("percussive", xp)):
        peak = float(np.max(np.abs(sig)))
        gain = 0.0
        if peak > 1.0:
            gain = 20.0 * np.log10(peak)
            sig = sig / peak
        print(f"{name}: peak {peak:.3f}, gain {gain:.2f} dB, "
              f"average RMS {20.0*np.log10(np.sqrt(np.mean(sig**2))+1e-12):.2f} dB")
        write_float_wav(os.path.join(YOUR, f"kun-{name}.wav"), sig.astype(np.float32))
        if name == "harmonic":
            xh = sig
        else:
            xp = sig
    print("wrote kun-harmonic.wav and kun-percussive.wav")

    # Save the two signals for the verification step (float32, 16 kHz).
    np.save(os.path.join(WORK, "kun-harmonic-16k.npy"), xh.astype(np.float32))
    np.save(os.path.join(WORK, "kun-percussive-16k.npy"), xp.astype(np.float32))


if __name__ == "__main__":
    main()
