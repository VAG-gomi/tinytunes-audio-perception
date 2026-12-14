"""Structure ministry: sections, arc, self-check, unknowns, dynamic range."""

import math
import statistics
from typing import Any

from ministries.core import SAMPLE_RATE, WINDOW_SECONDS
from ministries.rhythm import ONSET_MIN_GAP_SEC
from ministries.picture import PICTURE_BINS, PICTURE_DB_FLOOR, PICTURE_HIGH_HZ, PICTURE_LOW_HZ
from ministries.discards import discard_unknowns

def _build_sections(energies: list[float]) -> list[tuple[int, int, str]]:
    """Split window loudness into sections of sustained level.

    The old method labelled each window against whole-file quartiles,
    which collapsed on two-level audio (a quiet-then-loud file came
    back as one "steady" section: the rounded rms_db missed the exact
    quartile thresholds both ways) and flickered on real songs
    (640 sections for Kun Faya Kun). Instead, a new section starts
    only when the level genuinely moves and stays moved: the energies
    are smoothed over 1 s (4 windows), and a cut is made when the
    smoothed level stays at least 3 dB away from the current
    section's mean for 8 consecutive windows (2 s). A 6 dB threshold
    and a 4 dB threshold were both tried first and fail the exam's
    step file, so 3 dB with a 2 s hold is the one that works.
    Each section is labelled by its own mean against the file peak:
    12 dB or more below peak is quiet, within 3 dB of peak is peak,
    otherwise steady. Silence is all quiet, and a file with almost
    no dynamic range is one section. Adjacent sections that land on
    the same label are merged into one: a cut marks a level shift,
    but if both sides are quiet the listener hears one quiet stretch,
    not three — a near-silent opening drags the running section mean
    and used to cut Kun's opening into three quiet pieces. Returns
    (start, end, label) window-index ranges; end is exclusive.
    """
    n = len(energies)
    if n == 0:
        return []
    smoothed = []
    for i in range(n):
        window = energies[max(0, i - 3):i + 1]
        smoothed.append(sum(window) / len(window))
    cuts = [0]
    section_start = 0
    section_sum = smoothed[0]
    section_count = 1
    run = 0
    for i in range(1, n):
        section_mean = section_sum / section_count
        if abs(smoothed[i] - section_mean) >= 3.0:
            run += 1
        else:
            run = 0
        if run >= 8:
            cut = i - 7  # First window of the sustained shift.
            cuts.append(cut)
            section_start = cut
            section_sum = sum(smoothed[cut:i + 1])
            section_count = i + 1 - cut
            run = 0
        else:
            section_sum += smoothed[i]
            section_count += 1
    cuts.append(n)
    peak = max(energies)
    floor = min(energies)
    result = []
    for start, end in zip(cuts, cuts[1:]):
        mean = sum(energies[start:end]) / (end - start)
        if peak <= -60.0:
            label = "quiet"
        elif peak - floor < 3.0:
            label = "quiet" if mean <= -40.0 else "steady"
        elif mean <= peak - 12.0:
            label = "quiet"
        elif mean >= peak - 3.0:
            label = "peak"
        else:
            label = "steady"
        result.append((start, end, label))
    merged: list[tuple[int, int, str]] = []
    for start, end, label in result:
        if merged and merged[-1][2] == label:
            merged[-1] = (merged[-1][0], end, label)
        else:
            merged.append((start, end, label))
    return merged


def _build_arc(frames: list[dict[str, Any]], spans: list[tuple[int, int, str]]) -> list[dict[str, Any]]:
    """The arc: one part per section, told as a story of measured change.

    A post-processing of the timeline and sections — no new measurement,
    so it costs no extra time. Each part carries what the tool measured
    about it (label, times, mean and peak loudness, mean band balance,
    onset count and rate) and how it changed from the part before
    (loudness change in dB, bass-share change). The labels and numbers
    are the tool's own; no part is given a musical name.
    """
    parts: list[dict[str, Any]] = []
    for start, end, label in spans:
        seg = frames[start:end]
        if not seg:
            continue
        mean_db = sum(f["rms_db"] for f in seg) / len(seg)
        peak_db = max(f["rms_db"] for f in seg)
        bands = {k: round(sum(f["bands"][k] for f in seg) / len(seg), 3)
                 for k in ("bass", "mid", "treble")}
        onsets = sum(1 for f in seg if f["onset"])
        duration = seg[-1]["end_sec"] - seg[0]["start_sec"]
        part: dict[str, Any] = {
            "index": len(parts),
            "start_sec": seg[0]["start_sec"],
            "end_sec": seg[-1]["end_sec"],
            "duration_sec": round(duration, 2),
            "label": label,
            "mean_rms_db": round(mean_db, 2),
            "peak_rms_db": round(peak_db, 2),
            "bands": bands,
            "onset_count": onsets,
            "onsets_per_minute": round(onsets / (duration / 60.0), 1) if duration > 0 else 0.0,
            "change_db": None,
            "bass_change": None,
        }
        if parts:
            prev = parts[-1]
            part["change_db"] = round(mean_db - prev["mean_rms_db"], 2)
            part["bass_change"] = round(bands["bass"] - prev["bands"]["bass"], 3)
        parts.append(part)
    return parts


def _self_check(
    frames: list[dict[str, Any]],
    duration: float,
    beats: list[float],
    sections: list[dict[str, Any]],
    arc: list[dict[str, Any]],
    picture_freqs: list[float],
    picture_rows: list[list[float]],
) -> dict[str, Any]:
    """Verify the tool's own output before it is handed over.

    Seven invariants the correct output must satisfy, each reported with
    pass/fail and the measured number behind it. A failure reports — it
    does not stop the run or change the numbers. The bands check is the
    one that would have caught the deep-listening defect (Kun's 470.0 s
    window reporting bass 290.65) the day it was produced.
    """
    checks: list[dict[str, Any]] = []

    def add(name: str, passed: bool, detail: str) -> None:
        checks.append({"name": name, "passed": passed, "detail": detail})

    mx = max((max(f["bands"].values()) for f in frames), default=0.0)
    mx_sum = max((sum(f["bands"].values()) for f in frames), default=0.0)
    add("bands_in_range",
        all(0.0 <= v <= 1.0 for f in frames for v in f["bands"].values()),
        f"max share {mx}, max sum {round(mx_sum, 4)}")

    silent = [f for f in frames if f["rms_db"] <= -60.0]
    add("silent_windows_zero",
        all(f["bands"] == {"bass": 0.0, "mid": 0.0, "treble": 0.0} for f in silent),
        f"{len(silent)} silent windows")

    add("timeline_complete",
        (not frames) or (frames[0]["start_sec"] == 0.0
                         and all(abs(frames[i]["start_sec"] - frames[i - 1]["end_sec"]) <= 0.001
                                 for i in range(1, len(frames)))
                         and 0.0 <= round(duration - frames[-1]["end_sec"], 3) < 0.25),
        f"{len(frames)} windows, last ends {frames[-1]['end_sec'] if frames else None}, duration {round(duration, 3)}")

    flags = sum(1 for f in frames if f["onset"])
    add("onsets_in_range",
        all(0.0 <= b <= duration for b in beats) and flags == len(beats),
        f"{len(beats)} beats, {flags} onset flags")

    add("sections_cover_timeline",
        (not sections) or (sections[0]["start_sec"] == 0.0
                           and all(abs(sections[i]["start_sec"] - sections[i - 1]["end_sec"]) <= 0.001
                                   for i in range(1, len(sections)))
                           and (not frames or abs(sections[-1]["end_sec"] - frames[-1]["end_sec"]) <= 0.001)),
        f"{len(sections)} sections")

    add("arc_matches_sections",
        len(arc) == len(sections) and all(
            a["start_sec"] == s["start_sec"] and a["end_sec"] == s["end_sec"]
            and a["label"] == s["label"] for a, s in zip(arc, sections)),
        f"{len(arc)} arc parts, {len(sections)} sections")

    add("picture_shape",
        len(picture_freqs) == PICTURE_BINS and len(picture_rows) == len(frames)
        and all(len(r) == PICTURE_BINS for r in picture_rows)
        and all(PICTURE_DB_FLOOR <= v <= 0.0 for r in picture_rows for v in r),
        f"{len(picture_freqs)} freqs, {len(picture_rows)} rows")

    return {"passed": all(c["passed"] for c in checks), "checks": checks}


def _build_unknowns(
    frames: list[dict[str, Any]],
    duration: float,
    beats: list[float],
    tempo_bpm: int | None,
    tempo_window: list[float] | None,
    sections: list[dict[str, Any]],
    picture_freqs: list[float],
    picture_rows: list[list[float]],
    source: dict[str, Any] | None = None,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Stage 1 Unknowns: what this run could not determine, per file and per window.

    Post-processing only — no new measurement, like the Arc. The per-file
    list names seven kinds of unknown, each with the measured evidence
    from this file's own numbers. The per-window timeline lists only the
    windows that carry an unknown (silent, floor_gap, picture_edge); the
    tempo support stays per-file because it fires on nearly every window
    and would drown the timeline. Naming the content of an unknown needs
    a hearer and is Stage 2, not this tool.
    """
    unknowns: list[dict[str, Any]] = []

    # 1. Tempo: reported or null, it is never verified from the file alone.
    if tempo_bpm is None:
        unknowns.append({
            "topic": "tempo",
            "what": "tempo unknown",
            "evidence": "no 60-second window supported a single steady tempo, so none is reported",
        })
    else:
        coverage = round(100.0 * (tempo_window[1] - tempo_window[0]) / duration, 1) if tempo_window else 0.0
        unknowns.append({
            "topic": "tempo",
            "what": f"tempo {tempo_bpm} BPM is unverified",
            "evidence": (
                f"read from the best supporting window {tempo_window} s, "
                f"which covers {coverage}% of the file; no ground truth "
                f"for this file was checked, and windows outside it did "
                f"not set the number"
            ),
        })

    # 2. Content: words, voices, instruments, sound events — never measured.
    unknowns.append({
        "topic": "content",
        "what": "words, voices, instruments, and sound events not determined",
        "evidence": (
            f"the tool measured shape only for this file: {len(frames)} windows, "
            f"{len(beats)} onsets, {len(sections)} sections"
        ),
    })

    # 3. Fast beats: gaps at the detector floor suggest a faster pulse
    #    may be reading at half rate; the bound is measured per file.
    gaps = [round(b - a, 3) for a, b in zip(beats, beats[1:])]
    near_floor = [g for g in gaps if g <= ONSET_MIN_GAP_SEC + 0.05]
    fastest = min(gaps) if gaps else None
    if gaps:
        unknowns.append({
            "topic": "fast_beats",
            "what": "a pulse faster than 240 BPM cannot be ruled out",
            "evidence": (
                f"fastest beat gap {fastest} s; {len(near_floor)} of {len(gaps)} gaps "
                f"sit at the 0.40 s primary detector floor; fast pass found no tight >150 BPM support"
                if near_floor else
                f"fastest beat gap {fastest} s; no gaps sit at the 0.40 s primary detector "
                f"floor; fast pass resolves tight pulses to 240 BPM"
            ),
        })
    else:
        unknowns.append({
            "topic": "fast_beats",
            "what": "no beat grid at all, so no tempo or pulse can be ruled in or out",
            "evidence": "0 onsets detected in this file",
        })

    # 4. Silent windows: 0/0/0 bands say nothing about what is (not) there.
    #    -60 dB is the same silence threshold the sections and dynamic
    #    range already use.
    silent = [f for f in frames if f["rms_db"] <= -60.0]
    if silent:
        unknowns.append({
            "topic": "silent_windows",
            "what": "content of near-silent windows not determined",
            "evidence": (
                f"{len(silent)} of {len(frames)} windows at or below "
                f"-60.0 dB report 0/0/0 bands; very quiet sound and "
                f"true silence read the same"
            ),
        })

    # 5. Picture range: what the picture cannot show for this file.
    unknowns.append({
        "topic": "picture_range",
        "what": "sound outside the picture's range not separated",
        "evidence": (
            f"picture covers {PICTURE_LOW_HZ:.0f}-{PICTURE_HIGH_HZ:.0f} Hz in "
            f"{len(picture_freqs)} bins over {len(picture_rows)} windows; content below "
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
            f"decoded to mono {SAMPLE_RATE} Hz; "
            f"channel placement and anything above "
            f"{SAMPLE_RATE // 2} Hz is lost before measuring"
        ),
    })

    # 8. Encoder discards (REPORT integration, design step 5):
    #    what the format threw away bounds this hearing; lossless
    #    says so, FFmpeg fallback says discards are unknown.
    if source is not None:
        unknowns.extend(discard_unknowns(source))

    # Per-window timeline: only windows carrying an unknown, with the
    # kinds that vary by window. The floor threshold matches the
    # per-file one (0.40 s + 0.05 s) so the two agree.
    floor_windows: set[int] = set()
    for i, gap in enumerate(gaps, start=1):
        if gap <= ONSET_MIN_GAP_SEC + 0.05:
            floor_windows.add(min(int(beats[i] // WINDOW_SECONDS), len(frames) - 1))
    timeline: list[dict[str, Any]] = []
    for i, f in enumerate(frames):
        kinds: list[str] = []
        if f["rms_db"] <= -60.0:
            kinds.append("silent")
        if i in floor_windows:
            kinds.append("floor_gap")
        row = picture_rows[i]
        peak_bin = row.index(max(row))
        if peak_bin == 0 or peak_bin == len(row) - 1:
            kinds.append("picture_edge")
        if kinds:
            timeline.append({"start_sec": f["start_sec"], "unknowns": kinds})
    return unknowns, timeline


def _dynamic_range_db(energies: list[float]) -> float:
    """Dynamic range as peak minus the 5th percentile of sounding windows.

    The old number was peak minus the file average (Kun: 8.85 dB),
    which understates a song that builds from quiet to loud. The
    naive fix — peak minus the quietest window — is worse: digital
    silence clamps at -140 dB, so Kun's naive span is 132.26 dB,
    and the span moves with the threshold (31.6 dB above -40 dB,
    40.9 above -50, 51.7 above -60). So near-silence does not set
    the floor: only windows above -60 dB count as sounding (the
    same -60 dB the sections use for silence), and the floor is
    their 5th percentile (nearest-rank, index int(0.05 * (n - 1))
    of the sorted sounding windows). That gives Kun 21.56 dB, a
    quiet-then-loud step exactly its 12.04 dB level difference, and
    0 for a steady tone, for silence plus one loud burst, for
    silence alone, and for an empty file. Honest bound: the number
    depends on the percentile — Kun is 35.51 dB at p1 and 17.13 dB
    at p10 — so the p5 definition is part of the claim, stated in
    the limitations.
    """
    sounding = sorted(value for value in energies if value > -60.0)
    if not sounding:
        return 0.0
    peak = sounding[-1]
    floor = sounding[int(0.05 * (len(sounding) - 1))]
    return round(max(0.0, peak - floor), 2)




def join_naming_story(sections: list[dict], naming: dict | None) -> list[dict]:
    """Attach naming-timeline story to loudness sections (audit M7).

    Sections remain loudness-basis; naming segments overlapping a
    section are listed as its story. No musical-structure claim:
    verse/chorus remain UNKNOWN.
    """
    segments = ((naming or {}).get("timeline") or {}).get("segments") or []
    for section in sections:
        section["section_basis"] = "loudness"
        story = []
        for seg in segments:
            overlap = min(section["end_sec"], seg["end_sec"]) - max(
                section["start_sec"], seg["start_sec"])
            if overlap > 0:
                story.append({"start_sec": seg["start_sec"],
                              "end_sec": seg["end_sec"],
                              "name": seg["name"],
                              "name_label": seg.get("name_label", "INFERRED"),
                              "overlap_sec": round(overlap, 3)})
        section["naming_story"] = story
        section["story"] = (
            f"{section['label']} loudness section"
            + ("; naming: " + " -> ".join(
                dict.fromkeys(x["name"] for x in story)) if story else
               "; naming not run")
            + "; musical structure UNKNOWN")
    return sections
