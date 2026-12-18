"""Prototype V5/V8 for the 140 BPM onset fix.
Scoreboard so far (140 BPM target 22-26, Kun old count 202 unground-truthed):
  OLD: 140->15, Kun 202.  V1 NMS win-starts: 16 / 231.  V2 refined refr,
  no peak: 21 / 246.  V3 slice peaks: 23 / 610.  V4a left-peak: 18 / 235.
  V4c no-peak refr 0.20: 21 / 286.  V4d slice +-4 max: 22 / 597.
New variants:
  V5: V3 slice peaks, but only peaks whose window is a candidate
      (window rise >= 2.5 dB). 140 bursts are all in candidate windows;
      Kun ripples outside candidates are dropped.
  V4dR: V4d (+-4 slice max) restricted to candidate windows.
  V8: no peak test, rise test, refractory 0.28 s measured on PEAK slice
      times (stable) while the reported onset is the walk-back time
      (first slice >= half peak). V2 lost 3 beats to walk-back jitter
      compressing gaps below 0.28 s; peak times do not jitter that way.
"""
import math, statistics, subprocess, sys, tempfile, wave
from pathlib import Path
sys.path.insert(0, "/home/hatch/workspace/tinytunes-audio-perception")
from audio_perception import _BandFilters, _refine_onset_time, _stream_command, SAMPLE_RATE, WINDOW_SECONDS

SR = 16000
tmp = Path(tempfile.mkdtemp(prefix="onset-v5-"))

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
    times, dbs, win = [], [], []
    for w, sub in enumerate(subs):
        for k, v in enumerate(sub):
            times.append(starts[w] + k * (WINDOW_SECONDS / len(sub)))
            dbs.append(20.0 * math.log10(max(v, 1e-7)))
            win.append(w)
    return times, dbs, win

def candidates(e):
    out = set()
    for i in range(1, len(e) - 1):
        if e[i] - statistics.mean(e[max(0, i - 4):i]) >= 2.5:
            out.add(i)
    return out

def walk_back(dbs, j):
    peak_db = dbs[j]
    k = j
    while k > 0 and dbs[k - 1] >= peak_db - 6.02:
        k -= 1
    return k

def detect_old(e, s, st):
    beats, last = [], -10.0
    for i in range(1, len(e) - 1):
        base = statistics.mean(e[max(0, i - 4):i])
        is_peak = e[i] >= e[i-1] and e[i] >= e[i+1]
        if is_peak and e[i] - base >= 2.5 and st[i] - last >= 0.28:
            beats.append(_refine_onset_time(st[i], s[i])); last = st[i]
    return beats

def detect_v5(e, s, st):
    cands = candidates(e)
    times, dbs, win = slice_stream(s, st)
    beats, last = [], -10.0
    for j in range(1, len(dbs) - 1):
        if win[j] not in cands:
            continue
        base = statistics.mean(dbs[max(0, j - 32):j])
        if dbs[j] >= dbs[j-1] and dbs[j] >= dbs[j+1] and dbs[j] - base >= 2.5:
            k = walk_back(dbs, j)
            if times[k] - last >= 0.28:
                beats.append(times[k]); last = times[k]
    return beats

def detect_v4dr(e, s, st, radius=4):
    cands = candidates(e)
    times, dbs, win = slice_stream(s, st)
    beats, last = [], -10.0
    for j in range(radius, len(dbs) - radius):
        if win[j] not in cands:
            continue
        base = statistics.mean(dbs[max(0, j - 32):j])
        if dbs[j] == max(dbs[j - radius:j + radius + 1]) and dbs[j] - base >= 2.5:
            k = walk_back(dbs, j)
            if times[k] - last >= 0.28:
                beats.append(times[k]); last = times[k]
    return beats

def detect_v8(e, s, st):
    # window candidates; peak slice time for suppression, walk-back for report
    beats, last_peak = [], -10.0
    for i in range(1, len(e) - 1):
        base = statistics.mean(e[max(0, i - 4):i])
        if e[i] - base >= 2.5:
            sub = s[i]
            peak_k = max(range(len(sub)), key=lambda k: sub[k])
            peak_t = st[i] + peak_k * (WINDOW_SECONDS / len(sub))
            if peak_t - last_peak >= 0.28:
                beats.append(_refine_onset_time(st[i], sub)); last_peak = peak_t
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

VARIANTS = {"OLD ": detect_old, "V5  ": detect_v5, "V4dR": detect_v4dr, "V8  ": detect_v8}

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
