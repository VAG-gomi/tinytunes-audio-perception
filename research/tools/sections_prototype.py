"""Prototype for the sections fix — scratch, no repo change.
Algorithm: smooth energies (1 s moving average), cut a new section when the
smoothed level stays >= 3 dB away from the current section's mean for
4 consecutive windows (1 s). Label by section mean vs file peak.
"""
import json, math, sys
sys.path.insert(0, "/home/hatch/workspace/tinytunes-audio-perception")
from audio_perception import analyze_audio

def segment(energies):
    n = len(energies)
    if n == 0:
        return []
    # 1 s moving average (4 windows), causal-ish centred: use trailing mean of up to 4
    sm = []
    for i in range(n):
        w = energies[max(0, i - 3):i + 1]
        sm.append(sum(w) / len(w))
    cuts = [0]
    sec_start = 0
    sec_mean = sm[0]
    run = 0  # consecutive windows >= 3 dB from section mean
    for i in range(1, n):
        if abs(sm[i] - sec_mean) >= 3.0:
            run += 1
        else:
            run = 0
        if run >= 4:
            cut = i - 3  # first window of the sustained shift
            cuts.append(cut)
            sec_start = cut
            sec_mean = sum(sm[sec_start:i + 1]) / (i + 1 - sec_start)
            run = 0
        else:
            # running mean of the current section
            sec_mean = sum(sm[sec_start:i + 1]) / (i + 1 - sec_start)
    cuts.append(n)
    peak = max(energies)
    out = []
    for a, b in zip(cuts, cuts[1:]):
        mean = sum(energies[a:b]) / (b - a)
        if peak <= -60.0:
            label = "quiet"
        elif peak - min(energies) < 3.0:
            label = "quiet" if mean <= -40.0 else "steady"
        elif mean <= peak - 12.0:
            label = "quiet"
        elif mean >= peak - 3.0:
            label = "peak"
        else:
            label = "steady"
        out.append((round(a * 0.25, 2), round(b * 0.25, 2), label, round(mean, 1)))
    return out

# exam fixtures: rebuild step + silence the same way the exam does
import wave, tempfile
from pathlib import Path
SR = 16000
def write_wav(path, samples):
    frames = bytearray()
    for s in samples:
        frames.extend(int(max(-1.0, min(1.0, s)) * 32767).to_bytes(2, "little", signed=True))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(bytes(frames))
def sine(freq, dur, amp=0.35):
    return [amp * math.sin(2 * math.pi * freq * i / SR) for i in range(int(SR * dur))]

tmp = Path(tempfile.mkdtemp())
step = sine(440, 2.0, amp=0.10) + sine(440, 2.0, amp=0.40)
p = tmp / "step.wav"; write_wav(p, step)
r = analyze_audio(str(p))
print("STEP old sections:", [s["label"] for s in r["sections"]])
print("STEP new sections:", segment([f["rms_db"] for f in r["timeline"]]))

p = tmp / "sil.wav"; write_wav(p, [0.0] * int(SR * 2))
r = analyze_audio(str(p))
print("SILENCE old:", [s["label"] for s in r["sections"]])
print("SILENCE new:", segment([f["rms_db"] for f in r["timeline"]]))

p = tmp / "tone.wav"; write_wav(p, sine(440, 2.0, amp=0.35))
r = analyze_audio(str(p))
print("STEADY TONE old:", [s["label"] for s in r["sections"]])
print("STEADY TONE new:", segment([f["rms_db"] for f in r["timeline"]]))

kun = json.load(open("/home/hatch/workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json"))
print("KUN old sections:", len(kun["sections"]), [s["label"] for s in kun["sections"]][:20])
new = segment([f["rms_db"] for f in kun["timeline"]])
print("KUN new sections:", len(new))
for s in new:
    print("   ", s)
