"""Prototype V2: suppression on refined times, no neighbour test. (V1 NMS on window starts: 140 BPM 15->16 only, Kun 202->231.)
suppression (NMS) over candidates, before touching the repo.
Scratch: replicates the tool's decode+filter loop (importing its
_BandFilters/_refine_onset_time), then runs OLD and NEW detection on
the SAME energies for every exam onset fixture + Kun, and compares
onset counts (and tempos, which depend on the onsets).
OLD: window is an onset if energy >= both neighbours AND rise >= 2.5 dB
     AND >= 0.28 s after the last onset.
NEW: candidates are windows with rise >= 2.5 dB (same baseline); keep a
     candidate if no louder-or-equal candidate is within 0.28 s of it —
     i.e. sort candidates by energy descending, keep one if no kept onset
     is within 0.28 s. Adjacent bursts 0.43 s apart both survive; a burst
     split across two windows keeps only its louder half.
"""
import math, statistics, subprocess, sys, tempfile, wave
from pathlib import Path
sys.path.insert(0, "/home/hatch/workspace/tinytunes-audio-perception")
from audio_perception import _BandFilters, _refine_onset_time, _stream_command, SAMPLE_RATE, WINDOW_SECONDS

SR = 16000
tmp = Path(tempfile.mkdtemp(prefix="onset-proto-"))

def energies_for(path):
    """Decode + filter pass, replicating analyze_audio's loop; returns
    (energies, sub_energies, starts)."""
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

def detect_old(energies, subs, starts):
    beats, last = [], -10.0
    for i in range(1, len(energies) - 1):
        prev = energies[max(0, i - 4):i]
        base = statistics.mean(prev) if prev else energies[i]
        is_peak = energies[i] >= energies[i-1] and energies[i] >= energies[i+1]
        if is_peak and energies[i] - base >= 2.5 and starts[i] - last >= 0.28:
            beats.append(_refine_onset_time(starts[i], subs[i])); last = starts[i]
    return beats

def detect_new(energies, subs, starts):
    """V3: detect peaks in the 31.25 ms slice-energy stream (V2 refined-time
    suppression: 140 BPM 15->21, Kun 202->246 — the neighbour test was
    doing real work on swells, and refined-time jitter still compresses
    some 0.43 s gaps below 0.28 s). At slice resolution a burst is 2-3
    slices with one peak slice, two bursts 0.43 s apart are 14 slices
    apart, and a swell has one peak slice at its top — so the peak test
    keeps one onset per rise AND separates adjacent beats. Onset time =
    first slice reaching half the peak (walk back from the peak slice)."""
    times, dbs = [], []
    for w, sub in enumerate(subs):
        for k, v in enumerate(sub):
            times.append(starts[w] + k * (WINDOW_SECONDS / len(sub)))
            dbs.append(20.0 * math.log10(max(v, 1e-7)))
    beats, last = [], -10.0
    for j in range(1, len(dbs) - 1):
        prev = dbs[max(0, j - 32):j]
        base = statistics.mean(prev) if prev else dbs[j]
        is_peak = dbs[j] >= dbs[j - 1] and dbs[j] >= dbs[j + 1]
        if is_peak and dbs[j] - base >= 2.5:
            peak_db = dbs[j]
            k = j
            while k > 0 and dbs[k - 1] >= peak_db - 6.02:
                k -= 1
            if times[k] - last >= 0.28:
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

def run(name, path, expect_count=None, expect_tempo=None):
    e, s, st = energies_for(path)
    old, new = detect_old(e, s, st), detect_new(e, s, st)
    ok_old = (expect_count is None or abs(len(old) - expect_count) <= 2) and (expect_tempo is None or tempo_of(old) == expect_tempo or (tempo_of(old) is not None and expect_tempo is not None and abs(tempo_of(old) - expect_tempo) <= 5))
    ok_new = (expect_count is None or abs(len(new) - expect_count) <= 2) and (expect_tempo is None or (tempo_of(new) is not None and expect_tempo is not None and abs(tempo_of(new) - expect_tempo) <= 5))
    print(f"{name:28s} OLD onsets {len(old):3d} tempo {tempo_of(old)} | NEW onsets {len(new):3d} tempo {tempo_of(new)} | expect {expect_count} / {expect_tempo} | NEW {'PASS' if ok_new else 'FAIL'}")

for bpm, dur, n in [(120, 10.0, 20), (60, 10.0, 10), (90, 12.0, 18), (75, 10.0, 13), (45, 16.0, 12), (140, 10.0, 24)]:
    sig, _ = beats_sig(bpm, dur)
    p = tmp / f"b{bpm}.wav"; write_wav(p, sig)
    run(f"{bpm} BPM", p, expect_count=n, expect_tempo=bpm)
# stereo 120
sig, _ = beats_sig(120, 10.0)
st = []
for v in sig: st += [v, v]
p = tmp / "st.wav"; write_wav(p, st, channels=2)
run("stereo 120 BPM", p, expect_count=20, expect_tempo=120)
# tremolo
trem = [0.3 * (0.5 + 0.5 * math.sin(2 * math.pi * 2 * i / SR)) * math.sin(2 * math.pi * 440 * i / SR) for i in range(int(SR * 4))]
p = tmp / "trem.wav"; write_wav(p, trem)
run("soft tremolo", p, expect_count=8)
# steady tone + silence
p = tmp / "tone.wav"; write_wav(p, [0.35 * math.sin(2 * math.pi * 440 * i / SR) for i in range(int(SR * 2))])
run("steady tone", p, expect_count=0)
p = tmp / "sil.wav"; write_wav(p, [0.0] * int(SR * 2))
run("silence", p, expect_count=0)
# Kun
run("Kun Faya Kun", "/home/hatch/workspace/user/files/Kun_Faya_Kun_0_28d8.mp3", expect_count=202, expect_tempo=None)
print("fixtures in", tmp)
