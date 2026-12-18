"""Diagnose the 140 BPM misses and Kun's slice-peak explosion.
Scratch: for a fixture, print per-burst what happened; for Kun, count
candidates, slice peaks inside/outside candidates, and the rise
distribution of slice peaks.
"""
import math, statistics, subprocess, sys, tempfile, wave
from pathlib import Path
sys.path.insert(0, "/home/hatch/workspace/tinytunes-audio-perception")
from audio_perception import _BandFilters, _refine_onset_time, _stream_command, SAMPLE_RATE, WINDOW_SECONDS

SR = 16000
tmp = Path(tempfile.mkdtemp(prefix="onset-diag-"))

def energies_for(path):
    proc = subprocess.Popen(_stream_command(Path(path), None), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    filters = _BandFilters()
    energies, subs, starts = [], [], []
    start = 0.0
    try:
        while True:
            chunk = proc.stdout.read(4000 * 4)
            if not chunk:
                break
            samples = list(__import__("struct").unpack(f"<{len(chunk)//4}f", chunk))
            _, sum_sq, sub = filters.process_window(samples)
            rms = math.sqrt(sum_sq / len(samples))
            energies.append(20.0 * math.log10(max(rms, 1e-7)))
            subs.append(sub)
            starts.append(start)
            start += len(samples) / SAMPLE_RATE
    finally:
        proc.stdout.close(); proc.wait()
    return energies, subs, starts

def write_wav(path, samples, channels=1):
    frames = bytearray()
    for s in samples:
        frames.extend(int(max(-1.0, min(1.0, s)) * 32767).to_bytes(2, "little", signed=True))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(channels); w.setsampwidth(2); w.setframerate(SR); w.writeframes(bytes(frames))

def beats_sig(bpm, dur):
    out = [0.0] * int(SR * dur)
    t, n = 0.0, 0
    while t < dur - 0.01:
        start = int(t * SR)
        for i in range(int(0.08 * SR)):
            if start + i < len(out):
                out[start + i] = 0.8 * math.sin(2 * math.pi * 1000 * i / SR)
        n += 1; t += 60.0 / bpm
    return out, n

# --- 140 BPM: which test fails per burst? ---
sig, n = beats_sig(140, 10.0)
p = tmp / "b140.wav"; write_wav(p, sig)
e, s, st = energies_for(p)
print("140 BPM: 24 bursts, window energies and OLD-detector verdict per burst")
last = -10.0
detected = []
for i in range(1, len(e) - 1):
    prev = e[max(0, i - 4):i]
    base = statistics.mean(prev) if prev else e[i]
    is_peak = e[i] >= e[i-1] and e[i] >= e[i+1]
    rise = e[i] - base
    refr = st[i] - last >= 0.28
    verdict = "ONSET" if (is_peak and rise >= 2.5 and refr) else ""
    if verdict:
        detected.append(i); last = st[i]
    if rise >= 2.5:
        print(f"  win {i:2d} t={st[i]:5.2f} E={e[i]:7.2f} base={base:7.2f} rise={rise:6.2f} peak={is_peak} refr={refr} {verdict}")
print("detected windows:", detected, "count:", len(detected))

# --- Kun: candidate windows, slice peaks, rise distribution ---
e, s, st = energies_for("/home/hatch/workspace/user/files/Kun_Faya_Kun_0_28d8.mp3")
cands = set()
for i in range(1, len(e) - 1):
    base = statistics.mean(e[max(0, i - 4):i])
    if e[i] - base >= 2.5:
        cands.add(i)
print(f"\nKun: {len(e)} windows, {len(cands)} candidate windows (rise>=2.5 dB)")
times, dbs = [], []
for w, sub in enumerate(s):
    for k, v in enumerate(sub):
        times.append(st[w] + k * (WINDOW_SECONDS / len(sub)))
        dbs.append(20.0 * math.log10(max(v, 1e-7)))
peaks = []
for j in range(1, len(dbs) - 1):
    base = statistics.mean(dbs[max(0, j - 32):j])
    if dbs[j] >= dbs[j-1] and dbs[j] >= dbs[j+1] and dbs[j] - base >= 2.5:
        peaks.append((j, dbs[j] - base))
in_cand = sum(1 for j, _ in peaks if int(times[j] / 0.25) in cands)
print(f"Kun: {len(peaks)} slice peaks (V3), {in_cand} inside candidate windows")
rises = sorted(r for _, r in peaks)
for q in (0.1, 0.25, 0.5, 0.75, 0.9):
    print(f"  slice-peak rise p{int(q*100)}: {rises[int(q*(len(rises)-1))]:.2f} dB")
for thr in (2.5, 4, 6, 8, 10):
    print(f"  slice peaks with rise >= {thr} dB: {sum(1 for r in rises if r >= thr)}")
print("fixtures in", tmp)
