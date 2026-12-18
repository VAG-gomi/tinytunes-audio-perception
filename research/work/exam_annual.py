"""TinyTunes annual exam — ground-truth fixtures, tolerances fixed BEFORE running.
Rank scale (game ranks, Z is the top — above SSS+ — and means a perfect
score, every case passed):
  Z 100 | SSS+ 98-99 | SSS 95-97 | SS 92-94 | S 90-91 | A 85-89 |
  B 80-84 | C 70-79 | D 60-69 | F below 60.
Subjects (100 pts): Duration 10, Loudness 15, Tempo 20, Onset 20, Bands 15, Sections 10, Honesty/Errors 10.
Each case is 1 point unless noted; subject score = cases passed / cases in subject.
47 cases (was 27): more tempos (75, 140, 45 BPM), stereo files, a two-tempo
file, a 130 s steady file, and real-song checks (Kun tempo unknown, Kun
dynamic range). The exam is STRICT: a case's ground truth is fixed from
construction, never tuned to fit the tool. 46 cases from 2026-12-09: a
Bands case for the level-drop defect found by deep listening (no share
may exceed 1.0 after a level drop). 47 cases from 2026-12-09: a Bands
case for the Picture (64 bins, pure count) — a tone's loudest bin is the
bin nearest its frequency. 48 cases from 2026-12-09: a Sections case
for the Arc — the step file's arc has two parts, the second about
12 dB louder than the first. 49 cases from 2026-12-09: a Honesty case
for the Self-check — a clean analysis passes all seven of the tool's
own checks. 50 cases from 2026-12-10: a Honesty case for Unknowns
Stage 1 — a clean analysis reports its unknowns (tempo unknown and
content on a steady tone).
Known limitations (documented here, not tuned away):
  - Band shares above 1.0 were a known defect until 2026-12-09: Kun's
    470.0 s window reported bass 290.65 (filter state from a loud window
    dwarfs a near-silent window's own energy), inflating the reported
    average bass 0.529 against a true 0.373. FIXED: windows at or below
    -60 dB report 0/0/0 and every share is clamped at 1.0; the new
    Bands case (level drop, max share <= 1.0) locks it in.
  - 140 BPM onsets were a known limit until 2026-12-09: only ~15 of 24
    bursts detected, because beats 0.43 s apart land in adjacent 0.25 s
    windows and the louder-than-both-neighbours test drops the quieter
    one. FIXED by slice detection (onsets found in the 31.25 ms slice
    stream, 0.40 s refractory); the strict case (24 +-2) now passes.
    The 0.40 s refractory caps resolvable beats at 150 BPM — faster
    beats read at half rate, stated in the tool's limitations.
  - Soft tremolo onsets: known hard case, loose expectation (~8 +-3).
  - Kun tempo: the tool reports 91, matching the published tempo
    (88-90 from Tunebat, SongData, PianoDaddy, ChordU) — the case
    expects 88 +-5, established independently, not fitted to the
    tool. Before the slice-detector fix the tool honestly reported
    None; the honest-unknown rule still applies to files whose
    windows disagree (see the two-tempo case).
  - Stereo loudness: ffmpeg's stereo-to-mono downmix is (L+R)/sqrt(2), so
    identical channels read +3.01 dB against mono; the stereo RMS case
    expects that downmix value, not the mono value.
Run from the tinytunes repo dir: python3 ~/workspace/tinytunes-work/exam_annual.py
"""
import json, math, sys, tempfile, wave
from pathlib import Path
sys.path.insert(0, str(Path("/home/hatch/workspace/tinytunes-audio-perception")))
from audio_perception import analyze_audio

SR = 16000
results = []  # (subject, case, expected, got, pass_bool, note)

def record(subject, case, expected, got, ok, note=""):
    results.append((subject, case, str(expected), str(got), bool(ok), note))
    print(f"[{'PASS' if ok else 'FAIL'}] {subject}: {case} | expected {expected} | got {got} {note}")

def write_wav(path, samples, channels=1):
    frames = bytearray()
    for s in samples:
        v = max(-1.0, min(1.0, s))
        frames.extend(int(v * 32767).to_bytes(2, "little", signed=True))
    with wave.open(str(path), "wb") as w:
        w.setnchannels(channels); w.setsampwidth(2); w.setframerate(SR); w.writeframes(bytes(frames))

def stereo(samples):
    """Interleave identical left/right channels."""
    out = []
    for v in samples:
        out += [v, v]
    return out

def sine(freq, dur, amp=0.35, phase=0.0):
    return [amp * math.sin(2 * math.pi * freq * i / SR + phase) for i in range(int(SR * dur))]

def beats(bpm, dur, burst_hz=1000.0, burst_dur=0.08, amp=0.8):
    out = [0.0] * int(SR * dur)
    interval = 60.0 / bpm
    t = 0.0
    n = 0
    while t < dur - 0.01:
        start = int(t * SR)
        for i in range(int(burst_dur * SR)):
            if start + i < len(out):
                out[start + i] = amp * math.sin(2 * math.pi * burst_hz * i / SR)
        n += 1
        t += interval
    return out, n

def main():
    tmp = Path(tempfile.mkdtemp(prefix="tinytunes-exam-"))
    print("fixtures in", tmp)

    # --- Duration (10 pts: 3 cases, weighted to 10) ---
    p = tmp / "sine2.wav"; write_wav(p, sine(440, 2.0))
    r = analyze_audio(str(p))
    record("Duration", "2.0s sine duration", "2.0s +-0.05", r["source"]["duration_sec"], abs(r["source"]["duration_sec"] - 2.0) <= 0.05)
    record("Duration", "2.0s sine windows are 0.25s", "8 windows", len(r["timeline"]), len(r["timeline"]) == 8)
    kun = analyze_audio("/home/hatch/workspace/user/files/Kun_Faya_Kun_0_28d8.mp3")
    record("Duration", "Kun Faya Kun full length (was truncated at 300s)", "470.52s +-0.1", kun["source"]["duration_sec"], abs(kun["source"]["duration_sec"] - 470.516) <= 0.1)
    # Stereo: the tool decodes to mono (ffmpeg -ac 1); duration and windows must match mono.
    p = tmp / "stereo_sine.wav"; write_wav(p, stereo(sine(440, 2.0)), channels=2)
    r = analyze_audio(str(p))
    record("Duration", "stereo sine duration", "2.0s +-0.05", r["source"]["duration_sec"], abs(r["source"]["duration_sec"] - 2.0) <= 0.05)
    record("Duration", "stereo sine windows are 0.25s", "8 windows", len(r["timeline"]), len(r["timeline"]) == 8)
    # duration subject: 5 cases -> score out of 5, scaled to 10 pts later

    # --- Loudness (15 pts) ---
    p = tmp / "silence.wav"; write_wav(p, [0.0] * int(SR * 2))
    r = analyze_audio(str(p))
    record("Loudness", "silence avg RMS", "<= -100 dB", r["summary"]["average_rms_db"], r["summary"]["average_rms_db"] <= -100)
    p = tmp / "sine035.wav"; write_wav(p, sine(440, 2.0, amp=0.35))
    r = analyze_audio(str(p))
    exp = 20 * math.log10(0.35 / math.sqrt(2))
    record("Loudness", "0.35 sine RMS", f"{exp:.2f} dB +-1", r["summary"]["average_rms_db"], abs(r["summary"]["average_rms_db"] - exp) <= 1.0)
    p = tmp / "sine010.wav"; write_wav(p, sine(440, 2.0, amp=0.10))
    r = analyze_audio(str(p))
    exp = 20 * math.log10(0.10 / math.sqrt(2))
    record("Loudness", "0.10 sine RMS", f"{exp:.2f} dB +-1", r["summary"]["average_rms_db"], abs(r["summary"]["average_rms_db"] - exp) <= 1.0)
    step = sine(440, 2.0, amp=0.10) + sine(440, 2.0, amp=0.40)
    p = tmp / "step.wav"; write_wav(p, step)
    r = analyze_audio(str(p))
    first = sum(w["rms_db"] for w in r["timeline"][:8]) / 8
    second = sum(w["rms_db"] for w in r["timeline"][8:]) / 8
    record("Loudness", "quiet->loud step (+12.04 dB)", "+12.04 dB +-2", round(second - first, 2), abs((second - first) - 12.04) <= 2.0)
    record("Loudness", "step peak > average", "peak > avg", (r["summary"]["peak_rms_db"], r["summary"]["average_rms_db"]), r["summary"]["peak_rms_db"] > r["summary"]["average_rms_db"])
    # Stereo RMS: ffmpeg's downmix is (L+R)/sqrt(2), so identical channels read
    # +3.01 dB against mono: -9.12 dB, not the mono -12.13 dB. That is the
    # downmix's ground truth, verified by measurement, not a tool error.
    p = tmp / "stereo_sine2.wav"; write_wav(p, stereo(sine(440, 2.0, amp=0.35)), channels=2)
    r = analyze_audio(str(p))
    record("Loudness", "stereo sine RMS (downmix (L+R)/sqrt(2))", "-9.12 dB +-1", r["summary"]["average_rms_db"], abs(r["summary"]["average_rms_db"] - (-9.12)) <= 1.0)
    # Real song: Kun's dynamic range under the p5 definition is 21.56 dB.
    record("Loudness", "Kun dynamic range (p5 definition)", "21.56 dB +-1", kun["summary"]["dynamic_range_db"], abs(kun["summary"]["dynamic_range_db"] - 21.56) <= 1.0)

    # --- Tempo (20 pts) ---
    for bpm, dur in [(120, 10.0), (60, 10.0), (90, 12.0), (75, 10.0), (140, 10.0), (45, 16.0)]:
        sig, n = beats(bpm, dur)
        p = tmp / f"beats{bpm}.wav"; write_wav(p, sig)
        r = analyze_audio(str(p))
        record("Tempo", f"{bpm} BPM beats", f"{bpm} +-5", r["summary"]["estimated_tempo_bpm"], r["summary"]["estimated_tempo_bpm"] is not None and abs(r["summary"]["estimated_tempo_bpm"] - bpm) <= 5)
    p = tmp / "tone.wav"; write_wav(p, sine(440, 2.0))
    r = analyze_audio(str(p))
    record("Tempo", "steady tone tempo is None", "None", r["summary"]["estimated_tempo_bpm"], r["summary"]["estimated_tempo_bpm"] is None)
    p = tmp / "silence2.wav"; write_wav(p, [0.0] * int(SR * 2))
    r = analyze_audio(str(p))
    record("Tempo", "silence tempo is None", "None", r["summary"]["estimated_tempo_bpm"], r["summary"]["estimated_tempo_bpm"] is None)
    # Two tempos in one file: the windows disagree, so the tempo is unknown by design.
    sig120, _ = beats(120, 65.0)
    sig60, _ = beats(60, 65.0)
    p = tmp / "twotempo.wav"; write_wav(p, sig120 + sig60)
    r = analyze_audio(str(p))
    record("Tempo", "two-tempo file (120 then 60) tempo is None", "None", r["summary"]["estimated_tempo_bpm"], r["summary"]["estimated_tempo_bpm"] is None)
    # Long steady file: the 60 s windows agree, so the tempo is reported.
    sig, n = beats(120, 130.0)
    p = tmp / "long120.wav"; write_wav(p, sig)
    r = analyze_audio(str(p))
    record("Tempo", "130 s steady 120 BPM tempo", "120 +-5", r["summary"]["estimated_tempo_bpm"], r["summary"]["estimated_tempo_bpm"] is not None and abs(r["summary"]["estimated_tempo_bpm"] - 120) <= 5)
    # Stereo beats: tempo through the mono downmix.
    sig, n = beats(120, 10.0)
    p = tmp / "stereo_beats.wav"; write_wav(p, stereo(sig), channels=2)
    r = analyze_audio(str(p))
    record("Tempo", "stereo 120 BPM tempo", "120 +-5", r["summary"]["estimated_tempo_bpm"], r["summary"]["estimated_tempo_bpm"] is not None and abs(r["summary"]["estimated_tempo_bpm"] - 120) <= 5)
    # Real song: Kun's published tempo is 88-90 BPM (Tunebat, SongData,
    # PianoDaddy, ChordU); the case expects 88 +-5, established
    # independently. Before the slice-detector fix the tool honestly
    # reported None; now it reports 91, inside the tolerance.
    record("Tempo", "Kun Faya Kun tempo matches published 88-90", "88 +-5", kun["summary"]["estimated_tempo_bpm"], kun["summary"]["estimated_tempo_bpm"] is not None and abs(kun["summary"]["estimated_tempo_bpm"] - 88) <= 5)

    # --- Onset (20 pts) ---
    for bpm, dur, n_exp in [(120, 10.0, 20), (60, 10.0, 10), (90, 12.0, 18), (75, 10.0, 13), (45, 16.0, 12)]:
        sig, n = beats(bpm, dur)
        p = tmp / f"on{bpm}.wav"; write_wav(p, sig)
        r = analyze_audio(str(p))
        record("Onset", f"{bpm} BPM onset count", f"{n_exp} +-2", r["summary"]["onset_count"], abs(r["summary"]["onset_count"] - n_exp) <= 2, f"(beats generated {n})")
    # 140 BPM, STRICT: beats 0.43 s apart land in adjacent 0.25 s windows;
    # the old per-window detector caught only ~15 of 24. Slice detection
    # (fixed 2026-12-09) finds them in the 31.25 ms slice stream.
    sig, n = beats(140, 10.0)
    p = tmp / "on140.wav"; write_wav(p, sig)
    r = analyze_audio(str(p))
    record("Onset", "140 BPM onset count (STRICT)", "24 +-2", r["summary"]["onset_count"], abs(r["summary"]["onset_count"] - 24) <= 2, "(was a known limit at ~15/24 before the slice-detector fix)")
    sig, n = beats(120, 10.0)
    p = tmp / "onstereo.wav"; write_wav(p, stereo(sig), channels=2)
    r = analyze_audio(str(p))
    record("Onset", "stereo 120 BPM onset count", "20 +-2", r["summary"]["onset_count"], abs(r["summary"]["onset_count"] - 20) <= 2, f"(beats generated {n})")
    p = tmp / "tone2.wav"; write_wav(p, sine(440, 2.0))
    r = analyze_audio(str(p))
    record("Onset", "steady tone onsets", "0", r["summary"]["onset_count"], r["summary"]["onset_count"] == 0)
    # soft tremolo: amplitude slowly rises/falls, 2 Hz, no sharp attack — known hard case
    trem = [0.3 * (0.5 + 0.5 * math.sin(2 * math.pi * 2 * i / SR)) * math.sin(2 * math.pi * 440 * i / SR) for i in range(int(SR * 4))]
    p = tmp / "trem.wav"; write_wav(p, trem)
    r = analyze_audio(str(p))
    record("Onset", "soft tremolo onsets (2 Hz, expect ~8)", "~8 +-3", r["summary"]["onset_count"], abs(r["summary"]["onset_count"] - 8) <= 3)

    # --- Bands (15 pts) ---
    for freq, band, label in [(100, "bass", "100 Hz"), (440, "mid", "440 Hz"), (880, "mid", "880 Hz"), (3000, "treble", "3000 Hz"), (200, "bass", "200 Hz")]:
        p = tmp / f"f{freq}.wav"; write_wav(p, sine(freq, 2.0))
        r = analyze_audio(str(p))
        vals = {k: round(sum(w["bands"][k] for w in r["timeline"]) / len(r["timeline"]), 3) for k in ("bass", "mid", "treble")}
        record("Bands", f"{label} dominant band is {band} (>0.8)", f"{band} > 0.8", vals, vals[band] > 0.8)
    # Deep listening 2026-12-09: Kun's 470.0 s window reported bass
    # 290.65 — filter state from a loud window dwarfs a near-silent
    # window's own energy. After a level drop no share may exceed 1.0.
    p = tmp / "drop.wav"; write_wav(p, sine(100, 1.0, amp=0.9) + sine(100, 1.0, amp=0.05))
    r = analyze_audio(str(p))
    mx = max(max(w["bands"].values()) for w in r["timeline"])
    record("Bands", "level drop: no band share exceeds 1.0", "max share <= 1.0", mx, mx <= 1.0)
    # Picture (64 bins, the pure count): a pure tone's loudest bin is
    # the bin nearest its frequency. Prototyped 2026-12-09: 100 Hz ->
    # 103.2, 440 Hz -> 440.1, 3000 Hz -> 3042.7, each the nearest bin.
    p = tmp / "pic440.wav"; write_wav(p, sine(440, 2.0))
    r = analyze_audio(str(p))
    pic = r["picture"]
    mid = pic["windows_db"][len(pic["windows_db"]) // 2]
    peak = pic["frequencies_hz"][mid.index(max(mid))]
    nearest = min(pic["frequencies_hz"], key=lambda f: abs(f - 440))
    record("Bands", "picture peak bin is the bin nearest 440 Hz", "peak == nearest bin", peak, peak == nearest)

    # --- Sections (10 pts) ---
    p = tmp / "step2.wav"; write_wav(p, step)
    r = analyze_audio(str(p))
    labels = [s["label"] for s in r["sections"]]
    record("Sections", "quiet->loud step has both quiet and peak/steady sections", "quiet + peak/steady present", labels, "quiet" in labels and ("peak" in labels or "steady" in labels))
    # Arc (2026-12-09): the step file's arc has two parts, the second
    # about 12 dB louder than the first. Prototyped by the repo's
    # test_cli_arc_matches_sections (same fixture, same assertion).
    arc = r["arc"]
    record("Sections", "step file arc: 2 parts, second +12 dB louder", "change_db ~ +12.04", [p["change_db"] for p in arc], len(arc) == 2 and abs(arc[1]["change_db"] - 12.04) < 0.5)
    p = tmp / "sil3.wav"; write_wav(p, [0.0] * int(SR * 2))
    r = analyze_audio(str(p))
    record("Sections", "silence is all quiet", "all quiet", [s["label"] for s in r["sections"]], all(s["label"] == "quiet" for s in r["sections"]))

    # --- Honesty / errors (10 pts) ---
    p = tmp / "bad.mp3"; p.write_bytes(b"not audio at all")
    try:
        analyze_audio(str(p)); record("Honesty", "invalid file raises error", "ValueError", "no error", False)
    except ValueError as e:
        record("Honesty", "invalid file raises error", "ValueError", "ValueError", True)
    try:
        analyze_audio(str(tmp / "missing.wav")); record("Honesty", "missing file raises error", "FileNotFoundError", "no error", False)
    except FileNotFoundError:
        record("Honesty", "missing file raises error", "FileNotFoundError", "FileNotFoundError", True)
    p = tmp / "sine3.wav"; write_wav(p, sine(440, 1.0))
    r = analyze_audio(str(p))
    record("Honesty", "schema version", "tinytunes.audio-perception/v1", r["schema_version"], r["schema_version"] == "tinytunes.audio-perception/v1")
    record("Honesty", "limitations state signal-only + tempo is estimate", "both stated", r["limitations"], any("Signal-level" in x for x in r["limitations"]) and any("estimates" in x for x in r["limitations"]))
    record("Honesty", "no lyrics/genre/emotion claimed", "none in output keys", sorted(r.keys()), not any(k in r for k in ("lyrics", "genre", "emotion", "artist")))
    # Self-check (2026-12-09): a clean analysis passes all seven of the
    # tool's own checks. Prototyped by the repo's test_cli_self_check_passes.
    sc = r["self_check"]
    record("Honesty", "self-check passes all seven checks on a clean file", "passed True, 7 checks", sc["passed"], sc["passed"] is True and len(sc["checks"]) == 7 and all(c["passed"] for c in sc["checks"]))
    # Unknowns Stage 1 (2026-12-10): a clean analysis reports its
    # unknowns — tempo unknown on a steady tone, content always.
    # Prototyped by the repo's test_cli_unknowns_present.
    topics = [u["topic"] for u in r["unknowns"]]
    record("Honesty", "unknowns reported: tempo unknown + content on a steady tone", "tempo, content present", topics, "tempo" in topics and "content" in topics and r["unknowns"][0]["what"] == "tempo unknown")

    # --- Scoring ---
    weights = {"Duration": 10, "Loudness": 15, "Tempo": 20, "Onset": 20, "Bands": 15, "Sections": 10, "Honesty": 10}
    total = 0.0
    print("\n--- SUBJECT SCORES ---")
    for subj, w in weights.items():
        cases = [x for x in results if x[0] == subj]
        passed = sum(1 for x in cases if x[4])
        score = w * passed / len(cases) if cases else 0
        total += score
        print(f"{subj}: {passed}/{len(cases)} = {score:.1f}/{w}")
    print(f"\nTOTAL: {total:.1f}/100")
    grade = (
        "Z" if total >= 100 else "SSS+" if total >= 98 else "SSS" if total >= 95
        else "SS" if total >= 92 else "S" if total >= 90 else "A" if total >= 85
        else "B" if total >= 80 else "C" if total >= 70 else "D" if total >= 60 else "F"
    )
    print(f"FINAL RANK: {grade}")
    out = {"total": round(total, 1), "grade": grade, "cases": [{"subject": s, "case": c, "expected": e, "got": g, "pass": p, "note": n} for s, c, e, g, p, n in results]}
    Path("/home/hatch/workspace/your_files/tinytunes-annual-exam-results.json").write_text(json.dumps(out, indent=2))
    print("results JSON: workspace/your_files/tinytunes-annual-exam-results.json")

if __name__ == "__main__":
    main()
