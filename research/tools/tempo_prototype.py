"""Prototype for the tempo fix — scratch, no repo change.
Idea: keep onset DETECTION as it is (window energies), but refine each
detected onset's TIME inside its 0.25 s window using 8 sub-windows of
31.25 ms. The refined time is the first sub-window whose RMS jumps to
at least half the window's peak sub-window RMS. Tempo is then the median
gap of the refined times, as before.
"""
import math, sys, tempfile, wave
from pathlib import Path
sys.path.insert(0, "/home/hatch/workspace/tinytunes-audio-perception")
from audio_perception import analyze_audio
import statistics

SR = 16000

def write_wav(path, samples):
    frames = bytearray()
    for s in samples:
        frames.extend(int(max(-1.0, min(1.0, s)) * 32767).to_bytes(2, "little", signed=True))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(bytes(frames))

def beats(bpm, dur, burst_hz=1000.0, burst_dur=0.08, amp=0.8):
    out = [0.0] * int(SR * dur)
    interval = 60.0 / bpm
    t = 0.0
    while t < dur - 0.01:
        start = int(t * SR)
        for i in range(int(burst_dur * SR)):
            if start + i < len(out):
                out[start + i] = amp * math.sin(2 * math.pi * burst_hz * i / SR)
        t += interval
    return out

def sub_rms(samples, nsub=8):
    """RMS of each sub-window of a 0.25 s window (4000 samples)."""
    size = len(samples) // nsub
    out = []
    for k in range(nsub):
        chunk = samples[k * size:(k + 1) * size]
        out.append(math.sqrt(sum(x * x for x in chunk) / len(chunk)) if chunk else 0.0)
    return out

def refine(samples_by_window, onset_windows):
    refined = []
    for w in onset_windows:
        samples = samples_by_window[w]
        subs = sub_rms(samples)
        peak = max(subs)
        # first sub-window reaching half the peak sub-window RMS
        k = next((i for i, v in enumerate(subs) if v >= 0.5 * peak), 0)
        refined.append(round(w * 0.25 + k * (0.25 / 8), 3))
    return refined

def tempo_from(times):
    gaps = [b - a for a, b in zip(times, times[1:]) if 0.27 <= b - a <= 1.5]
    if not gaps:
        return None, gaps
    t = round(60.0 / statistics.median(gaps))
    while t < 40:
        t *= 2
    while t > 220:
        t = round(t / 2)
    return t, gaps

tmp = Path(tempfile.mkdtemp())
for bpm, dur in [(120, 10.0), (60, 10.0), (90, 12.0)]:
    sig = beats(bpm, dur)
    p = tmp / f"b{bpm}.wav"; write_wav(p, sig)
    r = analyze_audio(str(p))
    windows = [int(round(t / 0.25)) for t in r["beats_sec"]]
    samples_by_window = [sig[i * 4000:(i + 1) * 4000] for i in range(len(sig) // 4000)]
    refined = refine(samples_by_window, windows)
    t_old, _ = tempo_from(r["beats_sec"])
    t_new, gaps = tempo_from(refined)
    print(f"{bpm} BPM: old beats {r['beats_sec'][:5]}... tempo {t_old} | refined {refined[:5]}... tempo {t_new} (gaps median {statistics.median(gaps):.3f})")

# Kun: what happens to its tempo and beat times?
kun = json.load(open("/home/hatch/workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json")) if False else None
import json
kun = json.load(open("/home/hatch/workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json"))
print("Kun old tempo:", kun["summary"]["estimated_tempo_bpm"], "onsets:", kun["summary"]["onset_count"])
# decode Kun through the tool's own pipeline is not exposed per-sample; approximate
# refinement from the mp3 via ffmpeg is out of scope for the prototype — the fixture
# result above is the evidence; Kun tempo movement will be measured after building.
