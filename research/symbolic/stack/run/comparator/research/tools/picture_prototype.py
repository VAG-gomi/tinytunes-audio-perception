"""Picture prototype — time-frequency picture of Kun in stdlib-only Python.

Prototypes the Picture feature for TinyTunes before it goes into the tool:
Goertzel power at N log-spaced frequencies per 0.25 s window, rendered as a
grayscale PNG (dark = quiet, bright = loud), dB relative to the loudest bin.
Also times the full-file cost, and checks the picture against the known arc
(low end arrives ~80 s, dip ~340 s, fade at the end).
"""
import math
import struct
import subprocess
import sys
import time
import zlib

SR = 16000
KUN = "/home/hatch/workspace/user/files/Kun_Faya_Kun_0_28d8.mp3"


def log_freqs(count, lo=50.0, hi=8000.0):
    return [lo * (hi / lo) ** (i / (count - 1)) for i in range(count)]


def goertzel_power(window, freq):
    coeff = 2 * math.cos(2 * math.pi * freq / SR)
    s1 = s2 = 0.0
    for x in window:
        s = x + coeff * s1 - s2
        s2, s1 = s1, s
    return s1 * s1 + s2 * s2 - coeff * s1 * s2


def write_png_gray(path, rows, width, height):
    raw = b"".join(b"\x00" + bytes(row) for row in rows)

    def chunk(typ, data):
        c = struct.pack(">I", len(data)) + typ + data
        return c + struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 0, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    p = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", KUN, "-ac", "1", "-ar", "16000",
         "-f", "f32le", "pipe:1"],
        capture_output=True, check=True)
    n = len(p.stdout) // 4
    samples = struct.unpack(f"<{n}f", p.stdout)
    win = 4000
    windows = [samples[i:i + win] for i in range(0, len(samples) - win + 1, win)]
    print(f"windows: {len(windows)} ({len(samples) / SR:.1f} s)")

    for count in (12, 24):
        freqs = log_freqs(count)
        t0 = time.time()
        picture = []  # per window: list of magnitudes, low freq first
        for w in windows:
            picture.append([math.sqrt(max(goertzel_power(w, f), 0.0)) for f in freqs])
        dt = time.time() - t0
        print(f"{count} bins: Goertzel {dt:.2f}s for full Kun")

        # dB relative to the loudest bin in the whole picture, floor -60 dB.
        peak = max(max(row) for row in picture)
        rows = []
        for fi in range(count - 1, -1, -1):  # high freq at the top
            row = []
            for w in picture:
                db = 20 * math.log10(max(w[fi], 1e-7) / peak)
                v = int(max(0.0, min(1.0, (db + 60.0) / 60.0)) * 255)
                row.append(v)
            rows.append(row)
        out = f"/home/hatch/workspace/your_files/kun-picture-{count}.png"
        write_png_gray(out, rows, len(windows), count)
        print(f"  wrote {out}")

        # Readable render: one column per second (mean of 4 windows),
        # each bin row scaled to 20 px tall.
        nsec = int(len(windows) * 0.25) + 1
        cols = []
        for s in range(nsec):
            ws = picture[s * 4:(s + 1) * 4]
            if ws:
                cols.append([sum(w[fi] for w in ws) / len(ws) for fi in range(count)])
        big_rows = []
        for fi in range(count - 1, -1, -1):
            row = []
            for c in cols:
                db = 20 * math.log10(max(c[fi], 1e-7) / peak)
                row.append(int(max(0.0, min(1.0, (db + 60.0) / 60.0)) * 255))
            big_rows.extend([row] * 20)
        out2 = f"/home/hatch/workspace/your_files/kun-picture-{count}-readable.png"
        write_png_gray(out2, big_rows, nsec, count * 20)
        print(f"  wrote {out2} ({nsec}x{count * 20})")

        # Accuracy check against the known arc: mean low-bin dB
        # (bins below ~250 Hz) in 70-80 s vs 80-90 s, and the dip.
        def low_db(t0s, t1s):
            idx = [i for i in range(len(windows)) if t0s <= i * 0.25 < t1s]
            vals = []
            for i in idx:
                for fi, f in enumerate(freqs):
                    if f < 250:
                        vals.append(20 * math.log10(max(picture[i][fi], 1e-7) / peak))
            return sum(vals) / len(vals)

        print(f"  low-band mean dB 70-80s: {low_db(70, 80):.1f} | 80-90s: {low_db(80, 90):.1f} | dip 340-350s: {low_db(340, 350):.1f}")


if __name__ == "__main__":
    main()
