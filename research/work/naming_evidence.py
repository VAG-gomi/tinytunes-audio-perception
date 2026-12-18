#!/usr/bin/env python3
"""Per-section naming evidence for the namer (step 3, Muse first).

Aggregates, for each of the tool's sections, the measurements a
namer reads: loudness, bands, onset rate (from the arc), mean
harmonic fraction (separation), median centroid/flatness/rolloff
(timbre), and the melody's median pitch, pitch range, and source
mix. Printed for Kun and Weight of Reason from their full analyses
(with melody, separation and timbre fields).
"""
import json
import math
import os
import statistics

YOUR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "your_files")


def note_name(hz):
    names = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
    midi = 69 + 12 * math.log2(hz / 440.0)
    m = round(midi)
    return f"{names[m % 12]}{m // 12 - 1}"


def report(title, path):
    data = json.load(open(path))
    timeline = data["timeline"]
    arc = data["arc"]
    sep = data["separation"]["harmonic_fraction"]
    tim = data["timbre"]
    mel = data["melody"]
    print(f"=== {title} ===")
    print(f"duration {data['source']['duration_sec']}s, tempo {data['summary']['estimated_tempo_bpm']}, "
          f"onsets {data['summary']['onset_count']}, overall harmonic {data['separation']['overall_harmonic_fraction']}, "
          f"timbre medians centroid {tim['median_centroid_hz']} flatness {tim['median_flatness']} rolloff {tim['median_rolloff_hz']}")
    for part in arc:
        start, end = part["start_sec"], part["end_sec"]
        wins = [i for i, w in enumerate(timeline) if start <= w["start_sec"] < end]
        harm = statistics.mean(sep[i] for i in wins) if wins else float("nan")
        cents = [tim["centroid_hz"][i] for i in wins if tim["centroid_hz"][i] is not None]
        flats = [tim["flatness"][i] for i in wins if tim["flatness"][i] is not None]
        rolls = [tim["rolloff_hz"][i] for i in wins if tim["rolloff_hz"][i] is not None]
        f0, f1 = int(start / 0.05), int(end / 0.05)
        pitches = mel["pitch_hz"][f0:f1]
        sources = mel["source"][f0:f1]
        med_pitch = statistics.median(pitches) if pitches else float("nan")
        p10 = sorted(pitches)[len(pitches) // 10] if pitches else float("nan")
        p90 = sorted(pitches)[9 * len(pitches) // 10] if pitches else float("nan")
        yin_frac = sources.count("yin") / len(sources) if sources else 0.0
        bands = part["bands"]
        print(
            f"{part['label']:7s} {start:6.1f}-{end:6.1f}s mean {part['mean_rms_db']:6.2f} dB peak {part['peak_rms_db']:6.2f} "
            f"bands {bands['bass']:.2f}/{bands['mid']:.2f}/{bands['treble']:.2f} "
            f"onsets/min {part['onsets_per_minute']:5.1f} harmonic {harm:.2f} "
            f"centroid {statistics.median(cents) if cents else float('nan'):6.0f} "
            f"flatness {statistics.median(flats) if flats else float('nan'):.3f} "
            f"rolloff {statistics.median(rolls) if rolls else float('nan'):6.0f} "
            f"melody med {med_pitch:6.1f} Hz ({note_name(med_pitch)}) "
            f"p10-p90 {p10:.0f}-{p90:.0f} Hz yin {yin_frac:.2f}"
        )
    print()


if __name__ == "__main__":
    report("Kun Faya Kun", os.path.join(YOUR, "kun-faya-kun-tinytunes-analysis-timbre.json"))
    report("Weight of Reason", os.path.join(YOUR, "weight-of-reason-tinytunes-analysis-timbre.json"))
