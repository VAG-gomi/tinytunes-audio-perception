"""Scratch spectrogram for deep-listening analysis (NOT part of TinyTunes).

Uses numpy only for this one-off analysis. The tool itself stays
stdlib-only per the owner's direction. Reads the mp3 through ffmpeg,
computes an STFT, renders time (x) vs log-frequency (y) to PNG.
"""
import subprocess
import sys

import numpy as np

SRC = "/home/hatch/workspace/user/files/Kun_Faya_Kun_0_28d8.mp3"
SR = 16000
WIN = 2048
HOP = 1024


def decode(path, limit=None):
    cmd = ["ffmpeg", "-v", "error", "-i", path]
    if limit is not None:
        cmd += ["-t", f"{limit:.3f}"]
    cmd += ["-ac", "1", "-ar", str(SR), "-f", "f32le", "pipe:1"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32)


def stft_db(samples):
    window = np.hanning(WIN)
    n_frames = 1 + max(0, (len(samples) - WIN) // HOP)
    spec = np.empty((n_frames, WIN // 2 + 1), dtype=np.float32)
    for i in range(n_frames):
        frame = samples[i * HOP:i * HOP + WIN] * window
        spec[i] = np.abs(np.fft.rfft(frame))
    spec = 20 * np.log10(spec + 1e-6)
    return spec


def log_freq_image(spec, fmin=50.0, fmax=8000.0, height=720, width=1920):
    freqs = np.fft.rfftfreq(WIN, 1 / SR)
    targets = np.logspace(np.log10(fmin), np.log10(fmax), height)
    # nearest-bin lookup for each target frequency
    idx = np.searchsorted(freqs, targets)
    idx = np.clip(idx, 0, spec.shape[1] - 1)
    img = spec[:, idx]  # (frames, height)
    # downsample time to width by block mean
    n = img.shape[0]
    per = n / width
    out = np.empty((width, height), dtype=np.float32)
    for x in range(width):
        a, b = int(x * per), max(int((x + 1) * per), int(x * per) + 1)
        out[x] = img[a:b].mean(axis=0)
    return out.T  # (height, width), low freq at bottom -> flip later


def colorize(db, lo=-70.0, hi=0.0):
    # dB relative to the loudest bin in the whole spectrogram, so the
    # range means the same thing on every render.
    db = db - db.max()
    t = np.clip((db - lo) / (hi - lo), 0.0, 1.0)
    # black -> deep purple -> red -> orange -> yellow -> white
    stops = np.array([
        [0.0, 0.0, 0.0],
        [0.23, 0.0, 0.42],
        [0.62, 0.0, 0.10],
        [0.95, 0.35, 0.0],
        [1.0, 0.85, 0.15],
        [1.0, 1.0, 0.95],
    ])
    pos = np.array([0.0, 0.25, 0.5, 0.7, 0.88, 1.0])
    rgb = np.empty(t.shape + (3,), dtype=np.uint8)
    for c in range(3):
        rgb[..., c] = (np.interp(t, pos, stops[:, c]) * 255).astype(np.uint8)
    return rgb


def write_png(rgb, path):
    import struct
    import zlib

    h, w, _ = rgb.shape
    raw = b"".join(b"\x00" + rgb[y].tobytes() for y in range(h))

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, level=6))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    samples = decode(SRC)
    print(f"decoded {len(samples)} samples = {len(samples)/SR:.1f}s")
    spec = stft_db(samples)
    img = log_freq_image(spec)
    img = np.flipud(img)  # low frequencies at the bottom
    rgb = colorize(img)
    write_png(rgb, "/tmp/kun-spectrogram.png")
    print("wrote /tmp/kun-spectrogram.png", rgb.shape)
    # opening zoom: first 90 s
    cut = int(90 * SR)
    spec2 = stft_db(samples[:cut])
    img2 = np.flipud(log_freq_image(spec2))
    write_png(colorize(img2), "/tmp/kun-spec-opening.png")
    print("wrote /tmp/kun-spec-opening.png")


if __name__ == "__main__":
    main()
