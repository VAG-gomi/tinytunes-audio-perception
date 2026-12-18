#!/usr/bin/env python3
"""Split ministry prototype (2026-12-12), pure Python, stdlib only.

Owner direction: turn the past HPSS method into a part of
TinyTunes itself. Same method as the two clear audios:
STFT, time-median holding, freq-median hitting, soft masks,
inverse STFT. No numpy/scipy: own radix-2 FFT and medians,
so it can live inside the stdlib-only tool. Speed measured.
"""
import cmath
import math
import os
import statistics
import struct
import subprocess
import sys
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 16000
WIN = 1024
HOP = 512
MED = 17


def fft(a, invert=False):
    n = len(a)
    j = 0
    for i in range(1, n):
        bit = n >> 1
        while j & bit:
            j ^= bit
            bit >>= 1
        j |= bit
        if i < j:
            a[i], a[j] = a[j], a[i]
    length = 2
    while length <= n:
        ang = 2 * math.pi / length * (1 if invert else -1)
        wlen = complex(math.cos(ang), math.sin(ang))
        for i in range(0, n, length):
            w = 1 + 0j
            half = length // 2
            for k in range(half):
                u = a[i + k]
                v = a[i + k + half] * w
                a[i + k] = u + v
                a[i + k + half] = u - v
                w *= wlen
        length <<= 1
    if invert:
        for i in range(n):
            a[i] /= n
    return a


def write_float_wav(path, samples):
    data = struct.pack("<%df" % len(samples), *samples)
    header = struct.pack("<4sI4s4sIHHIIHHH4sI", b"RIFF", 36 + len(data) + 2,
                         b"WAVE", b"fmt ", 18, 3, 1, SR, SR * 4, 4, 32, 0,
                         b"data", len(data))
    with open(path, "wb") as fh:
        fh.write(header)
        fh.write(data)


def main():
    seconds = float(sys.argv[1]) if len(sys.argv) > 1 else 15.0
    start_sec = 30.0
    raw = open(os.path.join(BASE, "tinytunes-work", "kun-original-16k.f32"), "rb").read()
    all_samples = struct.unpack("<%df" % (len(raw) // 4), raw)
    x = list(all_samples[int(start_sec * SR):int((start_sec + seconds) * SR)])
    t0 = time.time()
    window = [0.5 - 0.5 * math.cos(2 * math.pi * i / (WIN - 1)) for i in range(WIN)]
    frames = []
    starts = list(range(0, len(x) - WIN, HOP))
    for s in starts:
        seg = [complex(x[s + i] * window[i], 0.0) for i in range(WIN)]
        frames.append(fft(seg))
    bins = WIN // 2 + 1
    mag = [[abs(frames[f][b]) for b in range(bins)] for f in range(len(frames))]
    half = MED // 2
    nf = len(frames)
    # holding: median over time; hitting: median over frequency
    hold = [[0.0] * bins for _ in range(nf)]
    hit = [[0.0] * bins for _ in range(nf)]
    for f in range(nf):
        lo, hi = max(0, f - half), min(nf, f + half + 1)
        for b in range(bins):
            hold[f][b] = statistics.median(mag[g][b] for g in range(lo, hi))
    for f in range(nf):
        row = mag[f]
        for b in range(bins):
            lo, hi = max(0, b - half), min(bins, b + half + 1)
            hit[f][b] = statistics.median(row[lo:hi])
    outs = [[0.0] * (len(x) + WIN) for _ in range(2)]
    wsum = [0.0] * (len(x) + WIN)
    for f, s in enumerate(starts):
        for li in range(2):
            spec = [0j] * WIN
            for b in range(bins):
                h2 = hold[f][b] ** 2
                p2 = hit[f][b] ** 2
                mask = (h2 if li == 0 else p2) / (h2 + p2 + 1e-18)
                spec[b] = frames[f][b] * mask
                if 0 < b < WIN // 2:
                    spec[WIN - b] = spec[b].conjugate()
            seg = fft(spec, invert=True)
            for i in range(WIN):
                outs[li][s + i] += seg[i].real * window[i]
        for i in range(WIN):
            wsum[s + i] += window[i] ** 2
    names = ["split-holding-loud", "split-hitting-loud"]
    for li, name in enumerate(names):
        out = [outs[li][i] / wsum[i] if wsum[i] > 1e-8 else 0.0
               for i in range(len(x))]
        rms = math.sqrt(sum(v * v for v in out) / len(out)) or 1.0
        gain = 0.12 / rms
        out = [max(-0.95, min(0.95, v * gain)) for v in out]
        wav = os.path.join(BASE, "tinytunes-work", f"kun-segment-{name}.wav")
        write_float_wav(wav, out)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav,
                        os.path.join(BASE, "your_files", f"kun-segment-{name}.mp3")],
                       check=True)
    elapsed = time.time() - t0
    print(f"pure-python split: {seconds:.0f}s audio in {elapsed:.1f}s "
          f"({elapsed / seconds:.2f}x realtime), frames {nf}, bins {bins}")


if __name__ == "__main__":
    main()
