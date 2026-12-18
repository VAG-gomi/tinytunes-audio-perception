"""Prototype: tempo from the most rhythmic SECTION (tool's own sections).
Scratch, no repo change. Tests several definitions of 'most rhythmic'
on Kun and on the exam fixtures.
"""
import json, math, sys, statistics
sys.path.insert(0, "/home/hatch/workspace/tinytunes-audio-perception")
from audio_perception import analyze_audio, _build_sections

def section_tempo(beats, lo, hi):
    g = [b - a for a, b in zip(beats, beats[1:]) if lo <= a and b < hi and 0.27 <= b - a <= 1.5]
    if len(g) < 5:
        return None, len(g), None
    med = statistics.median(g)
    t = round(60.0 / med)
    while t < 40:
        t *= 2
    while t > 220:
        t = round(t / 2)
    # spread: median absolute deviation of gaps, relative to median
    mad = statistics.median([abs(x - med) for x in g])
    return t, len(g), round(mad / med, 3) if med else None

def report(name, result):
    beats = result["beats_sec"]
    energies = [f["rms_db"] for f in result["timeline"]]
    sections = _build_sections(energies)
    print(f"\n{name}: whole-song tempo={result['summary']['estimated_tempo_bpm']} onsets={len(beats)} sections={len(sections)}")
    rows = []
    for (a, b, label) in sections:
        lo, hi = a * 0.25, b * 0.25
        n_on = sum(1 for t in beats if lo <= t < hi)
        t, n_gaps, rel_mad = section_tempo(beats, lo, hi)
        mean_db = round(sum(energies[a:b]) / (b - a), 1) if b > a else None
        rows.append((lo, hi, label, mean_db, n_on, n_gaps, t, rel_mad))
        print(f"  {lo:7.2f}-{hi:7.2f}s {label:6s} mean {mean_db:6} dB onsets {n_on:3d} gaps {n_gaps if n_gaps is not None else 0:3d} tempo {t} rel_mad {rel_mad}")
    cands = [r for r in rows if r[6] is not None]
    if cands:
        most_onsets = max(cands, key=lambda r: r[4])
        tightest = min(cands, key=lambda r: (r[7] if r[7] is not None else 9))
        loudest = max(cands, key=lambda r: r[3])
        print(f"  most onsets -> {most_onsets[6]} BPM ({most_onsets[0]}-{most_onsets[1]}s)")
        print(f"  tightest gaps -> {tightest[6]} BPM ({tightest[0]}-{tightest[1]}s, rel_mad {tightest[7]})")
        print(f"  loudest -> {loudest[6]} BPM ({loudest[0]}-{loudest[1]}s)")

kun = json.load(open("/home/hatch/workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json"))
report("KUN (saved full-file result)", kun)

# exam fixtures, rebuilt the same way the exam builds them
import tempfile, wave
from pathlib import Path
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
    report(f"EXAM {bpm} BPM", analyze_audio(str(p)))
