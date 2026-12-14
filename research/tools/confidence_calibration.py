"""Confidence calibration on known-truth fixtures (audit M2, 2026-12-14).

Pass bar fixed before running: stated confidence within +/-0.15 of
measured correctness per field on this fixture set; naming confidence
present on every name. Fixtures are synthetic (truth by construction),
so earned proof_state is calibrated-on-fixtures, never blind-tested.
"""
import json, math, random, struct, sys, tempfile, wave
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from audio_perception import analyze_audio
from ministries.naming import naming_audio_file

SR = 44100
def write_wav(path, samples):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", max(-32767, min(32767, int(s*32767)))) for s in samples))

def fixtures():
    rng = random.Random(7); out = []
    for hz in (110, 220, 440, 880):
        out.append((f"tone{hz}", [0.4*math.sin(2*math.pi*hz*i/SR) for i in range(SR*6)],
                    {"pitch": hz, "name_any": ("pitched", "tonal", "pad")}))
    out.append(("noise", [rng.uniform(-0.4, 0.4) for _ in range(SR*6)],
                {"name_any": ("noise",)}))
    for bpm in (90, 120, 180, 220):
        s = [0.001]*SR*12; t = 0.5
        while t < 11.5:
            i = int(t*SR)
            for j in range(800): s[i+j] += 0.7*math.exp(-j/150)*math.sin(2*math.pi*180*j/SR)
            t += 60/bpm
        out.append((f"clicks{bpm}", s, {"tempo": bpm, "name_any": ("percussive", "rhythmic", "sparse")}))
    step = [0.05*math.sin(2*math.pi*330*i/SR) for i in range(SR*4)] + \
           [0.5*math.sin(2*math.pi*330*i/SR) for i in range(SR*4)]
    out.append(("step", step, {"sections": 2, "pitch": 330}))
    out.append(("step-down", list(reversed(step)), {"sections": 2}))
    out.append(("constant", [0.3*math.sin(2*math.pi*330*i/SR) for i in range(SR*8)], {"sections": 1}))
    chord = [0.2*(math.sin(2*math.pi*261*i/SR)+math.sin(2*math.pi*329*i/SR)+math.sin(2*math.pi*392*i/SR)) for i in range(SR*6)]
    out.append(("chord", chord, {"name_any": ("tonal", "pad", "ensemble", "pitched")}))
    # tone + noise mixtures (harder)
    for snr in (0.1, 0.3):
        out.append((f"tone440+noise{snr}",
                    [0.4*math.sin(2*math.pi*440*i/SR)+rng.uniform(-snr, snr) for i in range(SR*6)],
                    {"pitch": 440}))
    return out

def main():
    rows = {}
    def record(field, stated, correct):
        rows.setdefault(field, []).append((stated, bool(correct)))
    with tempfile.TemporaryDirectory() as td:
        for name, samples, truth in fixtures():
            p = Path(td)/f"{name}.wav"; write_wav(p, samples)
            r = analyze_audio(p); conf = r["confidence"]
            record("loudness_bands", conf["loudness_bands"]["confidence"],
                   r["self_check"]["passed"])
            if "tempo" in truth:
                t = r["summary"]["estimated_tempo_bpm"]
                record("tempo", conf["tempo"]["confidence"],
                       t is not None and abs(t-truth["tempo"]) <= 2)
            if "pitch" in truth:
                pitches = sorted(r["melody"]["pitch_hz"]); med = pitches[len(pitches)//2]
                record("melody_pitch", conf["melody_pitch"]["confidence"],
                       abs(med-truth["pitch"])/truth["pitch"] < 0.03)
            if "sections" in truth:
                record("sections", conf["sections"]["confidence"],
                       len(r["sections"]) == truth["sections"])
            if "pitch" in truth:
                freqs = r["picture"]["frequencies_hz"]
                prows = r["picture"]["windows_db"]
                med_row = [sorted(col)[len(col)//2] for col in zip(*prows)]
                peak_hz = freqs[med_row.index(max(med_row))]
                record("picture", conf["picture"]["confidence"],
                       0.7 < peak_hz/truth["pitch"] < 1.45)
                record("separation_timbre_peakiness",
                       conf["separation_timbre_peakiness"]["confidence"],
                       (r["separation"]["overall_harmonic_fraction"] or 0) > 0.5)
            if name == "noise":
                record("separation_timbre_peakiness",
                       conf["separation_timbre_peakiness"]["confidence"],
                       (r["separation"]["overall_harmonic_fraction"] or 1) < 0.8)
            # stereo_space: mono fixtures -> confidence 0 abstention;
            # calibration n/a (no stereo claim made), not counted.
            if "name_any" in truth:
                n = naming_audio_file(str(p))
                record("naming", n.get("confidence", {}).get("confidence", 0),
                       any(k in n["name"] for k in truth["name_any"]))
                print(name, "->", n["name"], n.get("confidence"))
            print(name, "tempo", r["summary"]["estimated_tempo_bpm"],
                  "sections", len(r["sections"]))
    print("\nfield stated_mean measured_correctness n within_0.15")
    table = {}
    for field, vals in sorted(rows.items()):
        stated = sum(v[0] for v in vals)/len(vals)
        measured = sum(v[1] for v in vals)/len(vals)
        table[field] = {"stated_mean": round(stated, 3),
                        "measured": round(measured, 3), "n": len(vals),
                        "within_0.15": abs(stated-measured) <= 0.15}
        print(field, table[field])
    print(json.dumps(table, indent=2))

if __name__ == "__main__":
    main()
