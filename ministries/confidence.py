"""Confidence ministry.

Information-gap 5 (owner, 2026-12-13): every number looked
equally true. This ministry provides per-field confidence
computed from the tool's own evidence, each with its basis
stated, so a weak tempo or melody cannot masquerade as a
solid measurement. Post-processing of the analysis result;
no new measurement, no runtime cost.
"""
from __future__ import annotations


def _level(value: float) -> str:
    return "high" if value >= 0.75 else "medium" if value >= 0.4 else "low"


def build_confidence(result: dict) -> dict:
    duration = result["source"]["duration_sec"] or 1.0
    summary = result["summary"]
    melody = result["melody"]
    tempo_window = summary.get("tempo_window_sec")
    if tempo_window and summary.get("estimated_tempo_bpm"):
        tempo_coverage = (tempo_window[1] - tempo_window[0]) / duration
        tempo_basis = (f"supporting window covers "
                       f"{tempo_coverage:.0%} of file")
    else:
        tempo_coverage = 0.0
        tempo_basis = "no supporting tempo window; tempo unknown"
    total_frames = (melody["yin_frames"] + melody["ac_only_frames"]
                    + melody["interp_frames"])
    yin_share = melody["yin_frames"] / total_frames if total_frames else 0.0
    timeline = result["timeline"]
    jumps = []
    for section in result["sections"][1:]:
        index = min(range(len(timeline)),
                    key=lambda j: abs(timeline[j]["end_sec"]
                                      - section["start_sec"]))
        if 0 < index < len(timeline):
            jumps.append(abs(timeline[index]["rms_db"]
                             - timeline[index - 1]["rms_db"]))
    if jumps:
        sharpness = min(1.0, (sum(jumps) / len(jumps)) / 6.0)
        sections_basis = (f"loudness-only labels, boundary jump avg "
                          f"{sum(jumps) / len(jumps):.1f} dB")
    else:
        sharpness = 0.0
        sections_basis = "single section, no boundaries"
    checks = result["self_check"]["checks"]
    passed = (sum(1 for c in checks if c["passed"]) / len(checks)
              if checks else 0.0)
    fields = {
        "loudness_bands": (passed,
                           "direct measurement, self-check"),
        "tempo": (tempo_coverage, tempo_basis),
        "melody_pitch": (0.3 + 0.7 * yin_share,
                         f"YIN anchors {yin_share:.0%} of frames, "
                         f"rest autocorrelation"),
        "sections": (0.4 + 0.6 * sharpness, sections_basis),
        "separation_timbre_peakiness": (
            0.65, "measured on 64-bin picture 50-8000 Hz, mono"),
        "picture": (0.6, "64 bins, mono 16 kHz, no phase/stereo/"
                         "above-8k"),
    }
    return {
        name: {"confidence": round(value, 2), "level": _level(value),
               "basis": basis}
        for name, (value, basis) in fields.items()
    }
