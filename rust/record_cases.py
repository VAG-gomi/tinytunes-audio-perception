#!/usr/bin/env python3
"""Record Python oracle behaviour for Rust replay gate.

rust-anything method: record original, replay port, diff.
Cases: synthetic tones/silence/noise/clicks + Kun segment if present.
Step 2 records melody/rhythm; step 3 records texture
(separation/timbre), peakiness+position, structure
(sections/arc/self-check/unknowns/dynamic range, source=None:
discard unknowns need a decoder report, joins at decoder step).
Exact frame
scheme of audio_perception.py (0.1 s frame, 0.05 s hop, fifth frame
deferred across the window boundary, final pending never flushed;
onset starts rounded to 3 decimals; tempo duration = all samples).
Writes rust/cases/cases.jsonl (inputs as f32le base64 omitted;
deterministic generators named instead, no audio pushed).
"""
import json, math, random, statistics, struct, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from ministries.bands import _BandFilters
from ministries.melody import MELODY_FRAME_SEC, _pitch_window, _track_melody
from ministries.picture import _picture_coefficients, _picture_frequencies, _picture_row
from ministries.rhythm import _detect_onsets, _estimate_tempo
from ministries.texture import _separation, _timbre
from ministries.peakiness import _peakiness_coefficients, _peakiness_and_position_row
from ministries.structure import (_build_arc, _build_sections,
    _build_unknowns, _dynamic_range_db, _self_check)

SR = 16000
WIN = 4000


def gen(name):
    if name == "silence":
        return [0.0] * SR
    if name == "bass100":
        return [0.5 * math.sin(2 * math.pi * 100 * i / SR) for i in range(SR)]
    if name == "treble4000":
        return [0.5 * math.sin(2 * math.pi * 4000 * i / SR) for i in range(SR)]
    if name == "mixed":
        return [0.3 * math.sin(2 * math.pi * 220 * i / SR)
                + 0.2 * math.sin(2 * math.pi * 880 * i / SR) for i in range(SR)]
    if name == "noise":
        rng = random.Random(42)
        return [rng.uniform(-0.4, 0.4) for _ in range(SR)]
    if name == "clicks120":
        # 10 s, 10 ms bursts every 0.5 s from 0.5 s: 120 BPM.
        # Added in step 2: the 1 s cases cannot support a tempo
        # (needs >= 8 kept gaps), so tempo would go unreplayed.
        samples = [0.0] * (10 * SR)
        for beat in range(1, 20):
            start = beat * SR // 2
            for i in range(160):
                samples[start + i] = 0.8
        return samples
    raise ValueError(name)


def oracle_full(samples):
    filters = _BandFilters()
    freqs = _picture_frequencies()
    coeffs = _picture_coefficients(freqs)
    pk_coeffs = _peakiness_coefficients(freqs)
    windows = []
    frames = []
    energies = []
    picture_rows = []
    peakiness_rows = []
    peak_position_rows = []
    sub_energies = []
    starts = []
    start_sec = 0.0
    melody_yin, melody_ac = [], []
    pitch_pending = None
    frame_len = int(SR * 0.1)
    hop = int(SR * MELODY_FRAME_SEC)

    def pitch_frame(seg):
        seg_sq = sum(x * x for x in seg)
        seg_rms = math.sqrt(seg_sq / len(seg)) if seg else 0.0
        seg_db = 20.0 * math.log10(max(seg_rms, 1e-7))
        yin_hz, ac_hz = _pitch_window(seg, seg_db)
        melody_yin.append(yin_hz)
        melody_ac.append(ac_hz)

    for start in range(0, len(samples), WIN):
        chunk = samples[start:start + WIN]
        if len(chunk) < WIN // 2:
            break
        bands, sum_sq, sub_rms = filters.process_window(chunk)
        row = _picture_row(chunk, coeffs)
        picture_rows.append(row)
        pk_row, pos_row = _peakiness_and_position_row(chunk, pk_coeffs)
        peakiness_rows.append(pk_row)
        peak_position_rows.append(pos_row)
        rms = math.sqrt(sum_sq / len(chunk))
        rms_db = 20.0 * math.log10(max(rms, 1e-7))
        energies.append(rms_db)
        frames.append({
            "start_sec": round(start_sec, 3),
            "end_sec": round(start_sec + len(chunk) / SR, 3),
            "rms_db": round(rms_db, 2), "bands": bands, "onset": False})
        windows.append({"bands": bands, "picture": row,
                        "sub_rms": [round(v, 6) for v in sub_rms]})
        if pitch_pending is not None:
            pitch_frame(pitch_pending + chunk[:hop])
        for s in range(0, len(chunk) - frame_len + 1, hop):
            pitch_frame(chunk[s:s + frame_len])
        pitch_pending = chunk[len(chunk) - hop:]
        sub_energies.append(sub_rms)
        starts.append(round(start_sec, 3))
        start_sec += len(chunk) / SR
    pitch_hz, source = _track_melody(melody_yin, melody_ac)
    beats, onset_windows = _detect_onsets(sub_energies, starts)
    for index in onset_windows:
        if 0 <= index < len(frames):
            frames[index]["onset"] = True
    duration = len(samples) / SR
    tempo, tempo_window = _estimate_tempo(beats, duration)
    spans = _build_sections(energies)
    sections = [{"start_sec": frames[a]["start_sec"],
                 "end_sec": frames[b - 1]["end_sec"], "label": label}
                for a, b, label in spans]
    arc = _build_arc(frames, spans)
    fractions, overall = _separation(picture_rows)
    timbre = _timbre(picture_rows, freqs)
    flat_pk = [v for row in peakiness_rows for v in row]
    tempo_window_sec = ([round(tempo_window[0], 2), round(tempo_window[1], 2)]
                        if tempo_window else None)
    unknowns, unknowns_timeline = _build_unknowns(
        frames, duration, beats, tempo, tempo_window_sec,
        sections, freqs, picture_rows, source=None)
    return {
        "texture": {
            "separation": {
                "window_sec": 0.25,
                "harmonic_fraction": [round(f, 3) for f in fractions],
                "overall_harmonic_fraction":
                    round(overall, 3) if overall is not None else None},
            "timbre": {k: timbre[k] for k in (
                "window_sec", "centroid_hz", "flatness", "rolloff_hz",
                "median_centroid_hz", "median_flatness",
                "median_rolloff_hz")}},
        "peakiness": {
            "window_sec": 0.25, "windows": peakiness_rows,
            "peak_position_windows": peak_position_rows,
            "median": round(statistics.median(flat_pk), 2) if flat_pk else None},
        "structure": {
            "sections": sections, "arc": arc,
            "dynamic_range_db": _dynamic_range_db(energies),
            "self_check": _self_check(frames, duration, beats, sections,
                                      arc, freqs, picture_rows),
            "unknowns": unknowns,
            "unknowns_timeline": unknowns_timeline},
        "windows": windows,
        "melody": {"frame_sec": MELODY_FRAME_SEC,
                   "pitch_hz": [round(p, 2) for p in pitch_hz],
                   "source": source},
        "rhythm": {"beats_sec": [round(b, 3) for b in beats],
                   "tempo_bpm": tempo,
                   "tempo_window": ([round(tempo_window[0], 2),
                                      round(tempo_window[1], 2)]
                                     if tempo_window else None)},
    }


def oracle(samples):
    """Step-1 windows only (kept for the bands+picture speed line)."""
    filters = _BandFilters()
    coeffs = _picture_coefficients(_picture_frequencies())
    windows = []
    for start in range(0, len(samples), WIN):
        chunk = samples[start:start + WIN]
        if len(chunk) < WIN // 2:
            break
        bands, sum_sq, sub_rms = filters.process_window(chunk)
        windows.append({"bands": bands, "picture": _picture_row(chunk, coeffs),
                        "sub_rms": [round(v, 6) for v in sub_rms]})
    return windows


def main():
    cases = []
    for name in ["silence", "bass100", "treble4000", "mixed", "noise", "clicks120"]:
        samples = gen(name)
        cases.append({"case": name, "generator": name, **oracle_full(samples)})
    kun = ROOT.parent / "tinytunes-work" / "kun-segment-orig16k.wav"
    if kun.is_file():
        raw = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", str(kun), "-t", "15",
             "-ac", "1", "-ar", "16000", "-f", "f32le", "pipe:1"],
            capture_output=True, check=True).stdout
        n = len(raw) // 4
        samples = list(struct.unpack(f"<{n}f", raw))
        cases.append({"case": "kun-segment-15s", "generator": "kun-file",
                      **oracle_full(samples)})
        Path("/tmp/kun15.f32").write_bytes(raw)
    out = ROOT / "rust" / "cases" / "cases.jsonl"
    out.parent.mkdir(parents=True, exist_ok=True)
    # Kun windows/melody/rhythm recorded but audio itself not pushed.
    out.write_text("\n".join(json.dumps(c) for c in cases) + "\n")
    for c in cases:
        print(f"{c['case']}: {len(c['windows'])} windows, "
              f"{len(c['melody']['pitch_hz'])} melody frames, "
              f"{len(c['rhythm']['beats_sec'])} beats, "
              f"tempo {c['rhythm']['tempo_bpm']}")
    print(f"recorded {len(cases)} cases -> {out}")


if __name__ == "__main__":
    main()
