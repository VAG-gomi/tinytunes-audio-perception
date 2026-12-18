"""Bins sweep 1-199 — find the pure number of frequency bins.

For each N from 2 to 199 (N=1 is a single row: no frequency detail at all,
so no correlation is defined), build the picture of a dense 30 s Kun clip
(120-150 s, the full body) with N log-spaced Goertzel bins, 50-8000 Hz, and
record:
  - mean adjacent-bin correlation (dB tracks): how much neighbouring bins
    duplicate each other, averaged over the whole picture;
  - low-pair correlation: the same for the two lowest bins, the tightest
    spacing in a log grid, so the first place duplication appears.

Pre-registered readouts (fixed before running):
  - knee of each curve (max distance from the line between its endpoints):
    the point where duplication starts climbing steeply;
  - first N where the low-pair correlation reaches 0.80;
  - analytic check: log spacing at 50 Hz equals the 0.25 s window's
    ~4 Hz resolution (50 * (r - 1) = 4, r = (8000/50) ** (1/(N-1))).
The pure number is the knee where bins stop adding distinct information.
"""
import json
import math
import struct
import subprocess
import sys
from multiprocessing import Pool

SR = 16000
KUN = "/home/hatch/workspace/user/files/Kun_Faya_Kun_0_28d8.mp3"
WINDOWS = []


def log_freqs(count, lo=50.0, hi=8000.0):
    return [lo * (hi / lo) ** (i / (count - 1)) for i in range(count)]


def goertzel_power(window, freq):
    coeff = 2 * math.cos(2 * math.pi * freq / SR)
    s1 = s2 = 0.0
    for x in window:
        s = x + coeff * s1 - s2
        s2, s1 = s1, s
    return s1 * s1 + s2 * s2 - coeff * s1 * s2


def corr(a, b):
    ma = sum(a) / len(a)
    mb = sum(b) / len(b)
    num = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    den = math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
    return num / den if den else 0.0


def work(n):
    freqs = log_freqs(n)
    pic = [[math.sqrt(max(goertzel_power(w, f), 0.0)) for f in freqs] for w in WINDOWS]
    peak = max(max(row) for row in pic)
    db = [[20 * math.log10(max(v, 1e-7) / peak) for v in row] for row in pic]
    cols = list(zip(*db))
    adj = [corr(cols[i], cols[i + 1]) for i in range(n - 1)]
    return {"n": n, "mean_corr": sum(adj) / len(adj), "low_corr": adj[0]}


def knee(points):
    (x0, y0), (x1, y1) = points[0], points[-1]
    dx, dy = x1 - x0, y1 - y0
    norm = math.hypot(dx, dy)
    best, best_d = None, -1.0
    for x, y in points:
        d = abs(dy * x - dx * y + x1 * y0 - y1 * x0) / norm
        if d > best_d:
            best, best_d = x, d
    return best


def main():
    p = subprocess.run(
        ["ffmpeg", "-v", "error", "-ss", "120", "-i", KUN, "-t", "30",
         "-ac", "1", "-ar", "16000", "-f", "f32le", "pipe:1"],
        capture_output=True, check=True)
    n = len(p.stdout) // 4
    samples = struct.unpack(f"<{n}f", p.stdout)
    win = 4000
    global WINDOWS
    WINDOWS = [samples[i:i + win] for i in range(0, len(samples) - win + 1, win)]
    print(f"clip windows: {len(WINDOWS)} (120-150 s of Kun)", flush=True)

    with Pool(4) as pool:
        results = pool.map(work, range(2, 200))
    results.sort(key=lambda r: r["n"])
    out = "/home/hatch/workspace/tinytunes-work/bins_sweep_results.json"
    with open(out, "w") as f:
        json.dump(results, f)
    print(f"wrote {out}", flush=True)

    mean_pts = [(r["n"], r["mean_corr"]) for r in results]
    low_pts = [(r["n"], r["low_corr"]) for r in results]
    k_mean = knee(mean_pts)
    k_low = knee(low_pts)
    first_low_80 = next((r["n"] for r in results if r["low_corr"] >= 0.80), None)
    first_mean_80 = next((r["n"] for r in results if r["mean_corr"] >= 0.80), None)
    # Analytic: 50 * ((8000/50) ** (1/(N-1)) - 1) = 4
    n_analytic = 1 + math.log(160) / math.log(1 + 4 / 50)
    print(f"knee of mean-corr curve: N = {k_mean}")
    print(f"knee of low-pair curve:  N = {k_low}")
    print(f"first N with low-pair corr >= 0.80: {first_low_80}")
    print(f"first N with mean corr >= 0.80:     {first_mean_80}")
    print(f"analytic (lowest spacing = 4 Hz):   N = {n_analytic:.1f}")
    for n in (12, 24, 48, 64, 84, 96, 128, 160, 199):
        r = results[n - 2]
        print(f"  N={n:3d} mean_corr={r['mean_corr']:.3f} low_corr={r['low_corr']:.3f}")


if __name__ == "__main__":
    main()
