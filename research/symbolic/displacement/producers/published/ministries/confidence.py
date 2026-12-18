"""Confidence ministry.

Information-gap 5 (owner, 2026-12-13): every number looked
equally true. This ministry provides per-field confidence
computed from the tool's own evidence, each with its basis
stated, so a weak tempo or melody cannot masquerade as a
solid measurement. Post-processing of the analysis result;
no new measurement, no runtime cost.

REPORT integration (design step 5, owner 2026-12-13):
decoder discards bound the evidence. Encoder bandwidth
cutting into the measured 50-8000 Hz range and low bitrate
reduce loudness_bands/picture confidence; joint/mid-side/
intensity sharing reduces stereo_space confidence. Every
reduction states its discard evidence in the basis. The
weights calibrated on known-truth fixtures 2026-12-14
(research/tools/confidence_calibration.py, docs/confidence-calibration.md);
calibrated-on-fixtures, not blind-tested probability.
"""
from __future__ import annotations

from ministries.discards import MEASURED_CEILING_HZ, discard_bounds
from ministries.proof_state import CONFIDENCE_PROOF_STATE

# Discard weights (evidence-strength; base values calibrated-on-fixtures):
# bandwidth factor floors at 0.55 when p95 -> 0, reaching 1.0
# at the measured ceiling; low bitrate multiplies bands/
# picture by 0.85 (<=64 kbps) or 0.92 (<=96 kbps); stereo
# base 0.65 (stereo ministry fields exist but core decode is
# mono) scaled by (1 - 0.5*ms_share - 0.5*intensity_share).


def _discard_adjustments(source: dict):
    """(bands_factor, bands_note, stereo_value, stereo_basis)"""
    b = discard_bounds(source)
    factor, notes = 1.0, []
    bw = b["bandwidth_p95_hz"]
    if bw is not None and bw < MEASURED_CEILING_HZ:
        bw_factor = 0.55 + 0.45 * (bw / MEASURED_CEILING_HZ)
        factor *= bw_factor
        notes.append(
            f"encoder bandwidth p95 {bw} Hz cuts into measured "
            f"50-{MEASURED_CEILING_HZ} Hz range (x{bw_factor:.2f})")
    rate = b["bitrate_max_kbps"]
    if rate is not None and rate <= 96:
        rate_factor = 0.85 if rate <= 64 else 0.92
        factor *= rate_factor
        notes.append(
            f"low bitrate {b['bitrate_detail']} (x{rate_factor:.2f})")
    if b["unknown_discards"]:
        notes.append("discards unknown (FFmpeg fallback): "
                     "no discard reduction can be computed")
    channels = b["channels"]
    if channels is not None and channels < 2:
        stereo = (0.0, "source is mono; no stereo placement "
                       "exists to measure")
    elif b["unknown_discards"]:
        stereo = (0.4, "stereo sharing unknown (FFmpeg "
                       "fallback reports no discards)")
    else:
        ms = b["ms_frame_share"] or 0.0
        inten = b["intensity_frame_share"] or 0.0
        value = 0.65 * (1.0 - 0.5 * ms - 0.5 * inten)
        if ms or inten:
            basis = (f"encoder shared stereo: {ms:.0%} mid/side, "
                     f"{inten:.0%} intensity frames")
        elif b["lossless"]:
            basis = "lossless stereo, no encoder sharing"
        else:
            basis = "no joint-stereo sharing reported"
        stereo = (value, basis)
    return factor, notes, stereo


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
                    key=lambda j: abs(timeline[j].get("start_sec", timeline[j]["end_sec"] - 0.25)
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
    factor, notes, stereo = _discard_adjustments(
        result.get("source", {}))
    discard_note = ("; " + "; ".join(notes)) if notes else ""
    fields = {
        "loudness_bands": (passed * factor,
                           "direct measurement, self-check"
                           + discard_note),
        "tempo": (tempo_coverage, tempo_basis),
        "melody_pitch": (0.3 + 0.7 * yin_share,
                         f"YIN anchors {yin_share:.0%} of frames, "
                         f"rest autocorrelation"),
        "sections": (0.7 + 0.3 * sharpness, sections_basis),
        "separation_timbre_peakiness": (
            0.86, "measured on 64-bin picture 50-8000 Hz, mono; calibrated-on-fixtures"),
        "picture": (0.86 * factor,
                    "64 bins, mono 16 kHz, no phase/stereo/"
                    "above-8k" + discard_note),
        "stereo_space": stereo,
    }
    return {
        name: {"confidence": round(value, 2), "level": _level(value),
               "basis": basis, "proof_state": CONFIDENCE_PROOF_STATE}
        for name, (value, basis) in fields.items()
    }
