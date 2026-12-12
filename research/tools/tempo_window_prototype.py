"""Prototype: tempo from the most rhythmic 60s window (stride 10s).
Scratch, no repo change. Tests which window-picking rule finds ~88-91 on
Kun while keeping the exam fixtures at 120/60/91.
"""
import json, math, sys, statistics, tempfile, wave
from pathlib import Path
sys.path.insert(0, "/home/hatch/workspace/tinytunes-audio-perception")
from audio_perception import analyze_audio

WIN = 60.0
STRIDE = 10.0
MIN_GAPS = 5

def fold(t):
    while t < 40:
        t *= 2
    while t > 220:
        t = round(t / 2)
    return t

def window_stats(beats, lo, hi, energies=None):
    b = [t for t in beats if lo <= t < hi]
    g = [y - x for x, y in zip(b, b[1:]) if 0.27 <= y - x <= 1.5]
    if len(g) < MIN_GAPS:
        return None
    med = statistics.median(g)
    mad = statistics.median([abs(x - med) for x in g])
    frac = sum(1 for x in g if abs(x - med) <= 0.10 * med) / len(g)
    # autocorrelation of the beat impulse train at lags 0.25..2.0s
    n = int((hi - lo) / 0.25)
    imp = [0.0] * max(n, 1)
    for t in b:
        i = int((t - lo) / 0.25)
        if 0 <= i < len(imp):
            imp[i] = 1.0
    m = sum(imp) / len(imp) if imp else 0.0
    den = sum((v - m) ** 2 for v in imp)
    best_r, best_lag = -1.0, None
    if den > 0:
        for lag_w in range(1, 9):
            num = sum((imp[i] - m) * (imp[i - lag_w] - m) for i in range(lag_w, len(imp)))
            r = num / den
            if r > best_r:
                best_r, best_lag = r, lag_w * 0.25
    return {
        "lo": lo, "hi": hi, "n_onsets": len(b), "n_gaps": len(g),
        "median_gap": round(med, 3), "tempo": fold(round(60.0 / med)),
        "rel_mad": round(mad / med, 3) if med else None,
        "frac_within_10pct": round(frac, 2),
        "mean_db": round(sum(energies[int(lo / 0.25):int(hi / 0.25)]) / max(1, int(hi / 0.25) - int(lo / 0.25)), 1) if energies else None,
        "autocorr_peak": round(best_r, 3) if best_lag is not None else None,
        "autocorr_lag": best_lag,
        "autocorr_tempo": fold(round(60.0 / best_lag)) if best_lag else None,
    }

def scan(name, beats, duration, energies=None):
    print(f"\n{name}: duration={duration}s onsets={len(beats)}")
    wins = []
    lo = 0.0
    while lo < duration:
        hi = min(lo + WIN, duration)
        if hi - lo >= 10.0:  # ignore tiny tail windows
            s = window_stats(beats, lo, hi, energies)
            if s:
                wins.append(s)
        lo += STRIDE
    # whole file as one window if shorter than 60s
    if duration <= WIN:
        wins = [window_stats(beats, 0.0, duration, energies)] if window_stats(beats, 0.0, duration, energies) else []
    for s in wins:
        print(f"  {s['lo']:6.0f}-{s['hi']:6.0f}s gaps {s['n_gaps']:2d} tempo {s['tempo']:3d} "
              f"rel_mad {s['rel_mad']:.3f} frac10 {s['frac_within_10pct']:.2f} mean {s['mean_db']} dB "
              f"acorr {s['autocorr_peak']}@{s['autocorr_lag']}s -> {s['autocorr_tempo']}")
    if wins:
        by_gaps = max(wins, key=lambda s: (s["n_gaps"], -s["rel_mad"]))
        by_frac = max(wins, key=lambda s: (s["frac_within_10pct"], s["n_gaps"]))
        by_acorr = max(wins, key=lambda s: (s["autocorr_peak"] if s["autocorr_peak"] is not None else -1, s["n_gaps"]))
        by_score = max(wins, key=lambda s: (s["n_gaps"] * s["frac_within_10pct"], s["n_gaps"]))
        by_loud = max(wins, key=lambda s: (s["mean_db"] if s["mean_db"] is not None else -999, s["n_gaps"]))
        print(f"  most gaps   -> {by_gaps['tempo']} BPM ({by_gaps['lo']}-{by_gaps['hi']}s)")
        print(f"  tightest frac-> {by_frac['tempo']} BPM ({by_frac['lo']}-{by_frac['hi']}s)")
        print(f"  best autocorr-> {by_acorr['autocorr_tempo']} BPM ({by_acorr['lo']}-{by_acorr['hi']}s, r={by_acorr['autocorr_peak']})")
        print(f"  gaps*frac    -> {by_score['tempo']} BPM ({by_score['lo']}-{by_score['hi']}s)")
        print(f"  LOUDEST     -> {by_loud['tempo']} BPM ({by_loud['lo']}-{by_loud['hi']}s, mean {by_loud['mean_db']} dB)")

kun = json.load(open("/home/hatch/workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json"))
scan("KUN", kun["beats_sec"], len(kun["timeline"]) * 0.25, [f["rms_db"] for f in kun["timeline"]])

SR = 16000
def write_wav(path, samples):
    frames = bytearray()
    for s in samples:
        frames.extend(int(max(-1.0, min(1.0, s)) * 32767).to_bytes(2, "little", signed=True))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(bytes(frames))
def beats_sig(bpm, dur):
    out = [0.0] * int(SR * dur)
    t = 0.0
    while t < dur - 0.01:
        start = int(t * SR)
        for i in range(int(0.08 * SR)):
            if start + i < len(out):
                out[start + i] = 0.8 * math.sin(2 * math.pi * 1000 * i / SR)
        t += 60.0 / bpm
    return out
tmp = Path(tempfile.mkdtemp())
for bpm, dur in [(120, 10.0), (60, 10.0), (90, 12.0)]:
    p = tmp / f"b{bpm}.wav"; write_wav(p, beats_sig(bpm, dur))
    r = analyze_audio(str(p))
    scan(f"EXAM {bpm} BPM", r["beats_sec"], len(r["timeline"]) * 0.25,
         [f["rms_db"] for f in r["timeline"]])
