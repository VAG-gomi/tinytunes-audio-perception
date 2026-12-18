"""Prototype the Unknowns feature for TinyTunes (NOT part of the repo).

Reads a saved analysis JSON (the tool's own output) and builds the
`unknowns` list the tool would report for that file: one entry per thing
the tool could not determine, each with the measured evidence from this
file's own output. No new measurement - post-processing only, like Arc.

Run: python3 unknowns_prototype.py <analysis.json> [<analysis.json> ...]
"""

import json
import math
import sys

SILENCE_DB = -60.0
ONSET_FLOOR_SEC = 0.40
PICTURE_LOW_HZ = 50.0
PICTURE_HIGH_HZ = 8000.0


def build_unknowns(result: dict) -> list[dict]:
    summary = result["summary"]
    frames = result["timeline"]
    beats = result.get("beats_sec", [])
    sections = result.get("sections", [])
    picture = result.get("picture", {})
    duration = result["source"]["duration_sec"]
    unknowns: list[dict] = []

    # 1. Tempo: reported or null, it is never verified from the file alone.
    tempo = summary.get("estimated_tempo_bpm")
    window = summary.get("tempo_window_sec")
    if tempo is None:
        unknowns.append({
            "topic": "tempo",
            "what": "tempo unknown",
            "evidence": "no 60-second window supported a single steady tempo, so none is reported",
        })
    else:
        coverage = round(100.0 * (window[1] - window[0]) / duration, 1) if window else 0.0
        unknowns.append({
            "topic": "tempo",
            "what": f"tempo {tempo} BPM is unverified",
            "evidence": (
                f"read from the best supporting window {window} s, "
                f"which covers {coverage}% of the file; no ground truth "
                f"for this file was checked, and windows outside it did "
                f"not set the number"
            ),
        })

    # 2. Content: words, voices, instruments, sound events - never measured.
    unknowns.append({
        "topic": "content",
        "what": "words, voices, instruments, and sound events not determined",
        "evidence": (
            f"the tool measured shape only for this file: {len(frames)} windows, "
            f"{summary['onset_count']} onsets, {len(sections)} sections"
        ),
    })

    # 3. Fast beats: gaps at the detector floor suggest a faster pulse
    #    may be reading at half rate; the bound is measured per file.
    gaps = [round(b - a, 3) for a, b in zip(beats, beats[1:])]
    near_floor = [g for g in gaps if g <= ONSET_FLOOR_SEC + 0.05]
    fastest = min(gaps) if gaps else None
    if gaps:
        unknowns.append({
            "topic": "fast_beats",
            "what": "a pulse faster than 150 BPM cannot be ruled out",
            "evidence": (
                f"fastest beat gap {fastest} s; {len(near_floor)} of {len(gaps)} gaps "
                f"sit at the 0.40 s detector floor, where faster beats read at half rate"
                if near_floor else
                f"fastest beat gap {fastest} s; no gaps sit at the 0.40 s detector "
                f"floor, but a faster pulse would still read at half rate"
            ),
        })
    else:
        unknowns.append({
            "topic": "fast_beats",
            "what": "no beat grid at all, so no tempo or pulse can be ruled in or out",
            "evidence": "0 onsets detected in this file",
        })

    # 4. Silent windows: 0/0/0 bands say nothing about what is (not) there.
    silent = [f for f in frames if f["rms_db"] <= SILENCE_DB]
    if silent:
        unknowns.append({
            "topic": "silent_windows",
            "what": "content of near-silent windows not determined",
            "evidence": (
                f"{len(silent)} of {len(frames)} windows at or below "
                f"{SILENCE_DB} dB report 0/0/0 bands; very quiet sound and "
                f"true silence read the same"
            ),
        })

    # 5. Picture range: what the picture cannot show for this file.
    freqs = picture.get("frequencies_hz", [])
    rows = picture.get("windows_db", [])
    unknowns.append({
        "topic": "picture_range",
        "what": "sound outside the picture's range not separated",
        "evidence": (
            f"picture covers {PICTURE_LOW_HZ:.0f}-{PICTURE_HIGH_HZ:.0f} Hz in "
            f"{len(freqs)} bins over {len(rows)} windows; content below "
            f"{PICTURE_LOW_HZ:.0f} Hz, above {PICTURE_HIGH_HZ:.0f} Hz, and tones "
            f"closer than about 4 Hz apart are not pictured"
        ),
    })

    # 6. Sections: loudness changes, not musical structure.
    unknowns.append({
        "topic": "sections",
        "what": "musical structure not determined",
        "evidence": (
            f"{len(sections)} section{'s' if len(sections) != 1 else ''} mark sustained loudness changes only; "
            f"where verse, chorus, or any named part falls is not known"
        ),
    })

    # 7. Stereo space: the decode is mono 16 kHz.
    unknowns.append({
        "topic": "stereo_space",
        "what": "left/right placement and content above 8000 Hz not measured",
        "evidence": (
            f"decoded to mono {result['source']['sample_rate_hz']} Hz; "
            f"channel placement and anything above "
            f"{result['source']['sample_rate_hz'] // 2} Hz is lost before measuring"
        ),
    })

    return unknowns


def main(paths: list[str]) -> None:
    for path in paths:
        with open(path) as fh:
            result = json.load(fh)
        print(f"== {path} ==")
        print(f"   duration {result['source']['duration_sec']} s, "
              f"tempo {result['summary']['estimated_tempo_bpm']}, "
              f"onsets {result['summary']['onset_count']}")
        for item in build_unknowns(result):
            print(f"   [{item['topic']}] {item['what']}")
            print(f"       {item['evidence']}")
        print()


if __name__ == "__main__":
    main(sys.argv[1:])
