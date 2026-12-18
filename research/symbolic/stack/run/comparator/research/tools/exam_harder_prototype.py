"""Prototype new harder-exam fixtures BEFORE adding them to the exam.
Scratch: builds each candidate fixture, runs the tool, prints result
vs ground truth. A fixture only enters the exam if the tool matches
its ground truth here (tolerances are then fixed in the exam script
before the exam runs); a mismatch is a finding, not a tuning cue.
"""
import math, sys, tempfile, wave
from pathlib import Path
sys.path.insert(0, "/home/hatch/workspace/tinytunes-audio-perception")
from audio_perception import analyze_audio

SR = 16000
tmp = Path(tempfile.mkdtemp(prefix="exam-proto-"))

def write_wav(path, samples, channels=1):
    frames = bytearray()
    for s in samples:
        v = max(-1.0, min(1.0, s))
        frames.extend(int(v * 32767).to_bytes(2, "little", signed=True))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(channels); w.setsampwidth(2); w.setframerate(SR); w.writeframes(bytes(frames))

def sine(freq, dur, amp=0.35):
    return [amp * math.sin(2 * math.pi * freq * i / SR) for i in range(int(SR * dur))]

def beats(bpm, dur, burst_hz=1000.0, burst_dur=0.08, amp=0.8):
    out = [0.0] * int(SR * dur)
    t, n = 0.0, 0
    while t < dur - 0.01:
        start = int(t * SR)
        for i in range(int(burst_dur * SR)):
            if start + i < len(out):
                out[start + i] = amp * math.sin(2 * math.pi * burst_hz * i / SR)
        n += 1
        t += 60.0 / bpm
    return out, n

def check(name, got, expected, ok):
    print(f"[{'PASS' if ok else 'FAIL'}] {name} | expected {expected} | got {got}")

# new tempos
for bpm, dur, n_exp in [(75, 10.0, None), (140, 10.0, None), (45, 16.0, None)]:
    sig, n = beats(bpm, dur)
    p = tmp / f"b{bpm}.wav"; write_wav(p, sig)
    r = analyze_audio(str(p))
    t = r["summary"]["estimated_tempo_bpm"]
    check(f"{bpm} BPM tempo", t, f"{bpm} +-5", t is not None and abs(t - bpm) <= 5)
    check(f"{bpm} BPM onset count", r["summary"]["onset_count"], f"{n} +-2", abs(r["summary"]["onset_count"] - n) <= 2)

# two-tempo file -> None
sig120, _ = beats(120, 65.0)
sig60, _ = beats(60, 65.0)
p = tmp / "twotempo.wav"; write_wav(p, sig120 + sig60)
r = analyze_audio(str(p))
check("two-tempo (120 then 60) tempo", r["summary"]["estimated_tempo_bpm"], "None", r["summary"]["estimated_tempo_bpm"] is None)

# long steady 120 BPM, 130 s -> 120
sig, n = beats(120, 130.0)
p = tmp / "long120.wav"; write_wav(p, sig)
r = analyze_audio(str(p))
t = r["summary"]["estimated_tempo_bpm"]
check("130 s steady 120 BPM tempo", t, "120 +-5", t is not None and abs(t - 120) <= 5)
check("130 s steady 120 BPM window", r["summary"]["tempo_window_sec"], "60 s window", r["summary"]["tempo_window_sec"] is not None and r["summary"]["tempo_window_sec"][1] - r["summary"]["tempo_window_sec"][0] == 60.0)

# stereo: identical channels
stereo_sine = []
for v in sine(440, 2.0, amp=0.35):
    stereo_sine += [v, v]
p = tmp / "stereo_sine.wav"; write_wav(p, stereo_sine, channels=2)
r = analyze_audio(str(p))
exp = 20 * math.log10(0.35 / math.sqrt(2))
check("stereo sine duration", r["source"]["duration_sec"], "2.0 +-0.05", abs(r["source"]["duration_sec"] - 2.0) <= 0.05)
check("stereo sine windows", len(r["timeline"]), "8", len(r["timeline"]) == 8)
check("stereo sine RMS (same as mono)", round(r["summary"]["average_rms_db"], 2), f"{exp:.2f} +-1", abs(r["summary"]["average_rms_db"] - exp) <= 1.0)
sig, n = beats(120, 10.0)
stereo_beats = []
for v in sig:
    stereo_beats += [v, v]
p = tmp / "stereo_beats.wav"; write_wav(p, stereo_beats, channels=2)
r = analyze_audio(str(p))
t = r["summary"]["estimated_tempo_bpm"]
check("stereo 120 BPM tempo", t, "120 +-5", t is not None and abs(t - 120) <= 5)
check("stereo 120 BPM onsets", r["summary"]["onset_count"], f"{n} +-2", abs(r["summary"]["onset_count"] - n) <= 2)

# stereo: beat in left channel only, silence in right -> mono mix halves amplitude (-6 dB), tempo still 120
stereo_one = []
for v in sig:
    stereo_one += [v, 0.0]
p = tmp / "stereo_one.wav"; write_wav(p, stereo_one, channels=2)
r = analyze_audio(str(p))
t = r["summary"]["estimated_tempo_bpm"]
check("stereo one-channel 120 BPM tempo", t, "120 +-5", t is not None and abs(t - 120) <= 5)

# Kun real-song checks
kun = analyze_audio("/home/hatch/workspace/user/files/Kun_Faya_Kun_0_28d8.mp3")
check("Kun tempo is None", kun["summary"]["estimated_tempo_bpm"], "None", kun["summary"]["estimated_tempo_bpm"] is None)
check("Kun dynamic range", kun["summary"]["dynamic_range_db"], "21.56 +-1", abs(kun["summary"]["dynamic_range_db"] - 21.56) <= 1.0)
print("fixtures in", tmp)
