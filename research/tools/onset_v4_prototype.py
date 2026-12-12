"""Prototype V4 variants for the 140 BPM onset fix.
V1 NMS on window starts: 140 -> 16, Kun 202 -> 231.
V2 refined-time suppression, no peak test: 140 -> 21, Kun 202 -> 246.
V3 slice peaks: 140 -> 23, Kun 202 -> 610 (ripples).
Diagnosis: 140 misses are (a) neighbour test poisoned by the NEXT burst
1.7 windows away, (b) window-start refractory (0.25 s < 0.28 s) killing
a burst whose window is 0.25 s after the previous onset's window.
Kun's slice peaks are a smooth rise continuum (p10 2.90 dB ... p90 8.68),
so no rise threshold separates true onsets from ripples.
Variants (all keep the 2.5 dB rise test against the 1 s baseline):
  V4a: left-only peak test + rise + refined-time refractory 0.28 s.
  V4c: no peak test + rise + refined-time refractory 0.20 s.
  V4d: slice peaks, max over +-4 slices, rise >= 2.5, refractory 0.28 s.
  V4e: V4a with refractory 0.20 s.
Winner must give 140 BPM 22-26, keep all other synthetics, and keep
Kun closest to 202 (the old count is unground-truthed, but a big jump
needs justification).
"""
import math, statistics, subprocess, sys, tempfile, wave
from pathlib import Path
sys.path.insert(0, "/home/hatch/workspace/tinytunes-audio-perception")
from audio_perception import _BandFilters, _refine_onset_time, _stream_command, SAMPLE_RATE, WINDOW_SECONDS

SR = 16000
tmp = Path(tempfile.mkdtemp(prefix="onset-v4-"))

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

def slice_stream(subs, starts):
    times, dbs = [], []
    for w, sub in enumerate(subs):
        for k, v in enumerate(sub):
            times.append(starts[w] + k * (WINDOW_SECONDS / len(sub)))
            dbs.append(20.0 * math.log10(max(v, 1e-7)))
    return times, dbs

def detect_old(e, s, st):
    beats, last = [], -10.0
    for i in range(1, len(e) - 1):
        base = statistics.mean(e[max(0, i - 4):i]) if i > 0 else e[i]
        is_peak = e[i] >= e[i-1] and e[i] >= e[i+1]
        if is_peak and e[i] - base >= 2.5 and st[i] - last >= 0.28:
            beats.append(_refine_onset_time(st[i], s[i])); last = st[i]
    return beats

def detect_v4a(e, s, st, refr=0.28):
    beats, last = [], -10.0
    for i in range(1, len(e) - 1):
        base = statistics.mean(e[max(0, i - 4):i])
        if e[i] >= e[i-1] and e[i] - base >= 2.5:
            r = _refine_onset_time(st[i], s[i])
            if r - last >= refr:
                beats.append(r); last = r
    return beats

def detect_v4c(e, s, st, refr=0.20):
    beats, last = [], -10.0
    for i in range(1, len(e) - 1):
        base = statistics.mean(e[max(0, i - 4):i])
        if e[i] - base >= 2.5:
            r = _refine_onset_time(st[i], s[i])
            if r - last >= refr:
                beats.append(r); last = r
    return beats

def detect_v4d(e, s, st, radius=4, refr=0.28):
    times, dbs = slice_stream(s, st)
    beats, last = [], -10.0
    for j in range(radius, len(dbs) - radius):
        base = statistics.mean(dbs[max(0, j - 32):j])
        window = dbs[j - radius:j + radius + 1]
        if dbs[j] == max(window) and dbs[j] - base >= 2.5:
            peak_db = dbs[j]
            k = j
            while k > 0 and dbs[k - 1] >= peak_db - 6.02:
                k -= 1
            if times[k] - last >= refr:
                beats.append(times[k]); last = times[k]
    return beats

def tempo_of(beats):
    gaps = [b - a for a, b in zip(beats, beats[1:]) if 0.27 <= b - a <= 1.5]
    if not gaps:
        return None
    t = round(60.0 / statistics.median(gaps))
    while t < 40: t *= 2
    while t > 220: t = round(t / 2)
    return t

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

VARIANTS = {
    "OLD ": detect_old,
    "V4a ": lambda e, s, st: detect_v4a(e, s, st, 0.28),
    "V4c ": lambda e, s, st: detect_v4c(e, s, st, 0.20),
    "V4d ": detect_v4d,
    "V4e ": lambda e, s, st: detect_v4a(e, s, st, 0.20),
}

def run(name, path, expect_count=None, expect_tempo=None):
    e, s, st = energies_for(path)
    line = f"{name:16s}"
    for label, fn in VARIANTS.items():
        b = fn(e, s, st)
        line += f" | {label}{len(b):3d}/{tempo_of(b)}"
    print(line + (f"   expect {expect_count}/{expect_tempo}" if expect_count else ""))

print("columns: variant onsets/tempo (old-median tempo, for comparison only)")
for bpm, dur, n in [(120, 10.0, 20), (60, 10.0, 10), (90, 12.0, 18), (75, 10.0, 13), (45, 16.0, 12), (140, 10.0, 24)]:
    sig, _ = beats_sig(bpm, dur)
    p = tmp / f"b{bpm}.wav"; write_wav(p, sig)
    run(f"{bpm} BPM", p, n, bpm)
sig, _ = beats_sig(120, 10.0)
st2 = []
for v in sig: st2 += [v, v]
p = tmp / "st.wav"; write_wav(p, st2, channels=2)
run("stereo 120", p, 20, 120)
trem = [0.3 * (0.5 + 0.5 * math.sin(2 * math.pi * 2 * i / SR)) * math.sin(2 * math.pi * 440 * i / SR) for i in range(int(SR * 4))]
p = tmp / "trem.wav"; write_wav(p, trem)
run("tremolo", p, 8, None)
p = tmp / "tone.wav"; write_wav(p, [0.35 * math.sin(2 * math.pi * 440 * i / SR) for i in range(int(SR * 2))])
run("tone", p, 0, None)
p = tmp / "sil.wav"; write_wav(p, [0.0] * int(SR * 2))
run("silence", p, 0, None)
run("Kun", "/home/hatch/workspace/user/files/Kun_Faya_Kun_0_28d8.mp3", 202, None)
print("fixtures in", tmp)
