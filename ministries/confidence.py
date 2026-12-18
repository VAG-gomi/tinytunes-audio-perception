"""Confidence ministry (stage-2, schema v2).

Information-gap 5 (owner, 2026-12-13): every number looked
equally true. This ministry provides per-field confidence
computed from the tool's own evidence, each with its basis
stated, so a weak tempo or melody cannot masquerade as a
solid measurement. Post-processing of the analysis result;
no new measurement, no runtime cost.

Stage-2 honesty law (2026-12-17, conf-D2..D9, D6 branch
N1): absent evidence is ``confidence: null`` with
``level: "unknown"``, ``proof_state: "unknown"`` and a
machine-checkable ``basis_token`` naming the missing
evidence -- never a numeric floor. Direct-discard fields
(loudness_bands, picture, separation_timbre_peakiness,
stereo_space) are UNKNOWN under unknown discards (FFmpeg
fallback); indirect fields (tempo, melody_pitch, sections)
stay numeric capped at 0.85 with basis token
``unknown-discards-indirect``. Silence loudness/picture are
measured silence with a silence basis (D3), unless unknown
discards win (D6 over D3). Caps, no 1.0 anywhere:
loudness/tempo/melody/picture 0.95, sections 0.90,
separation 0.86 until recalibration, stereo caps named in
basis (lossless placement-fidelity cap fitted on the fit
half of the stereo calibration plan; shared/AAC/no-joint
classes cap 0.65 and park uncalibrated -- no encoder ground
truth). Levels: high >= 0.85, medium >= 0.60,
low < 0.60, unknown = null only. Numeric proof parks
``uncalibrated`` until the expanded calibration run earns
``calibrated-on-fixtures`` per field/input class.

Input-shape contract: missing keys read as absent evidence
(UNKNOWN), never KeyError and never a default number.
Melody pitched share derives from ``pitch_hz``/``source``
(present in Python/app/android shapes); the count keys
differ in semantics across shapes and are not used.
Silence detection reads timeline ``rms_db`` only, never
``average_rms_db`` (semantics differ across shapes).
"""
from __future__ import annotations

import math

from ministries.discards import MEASURED_CEILING_HZ, discard_bounds
from ministries.proof_state import (CONFIDENCE_PROOF_DETAIL,
                                     CONFIDENCE_PROOF_STATE,
                                     UNKNOWN_PROOF_DETAIL,
                                     confidence_level)

CAPS = {
    "loudness_bands": 0.95,
    "tempo": 0.95,
    "melody_pitch": 0.95,
    "sections": 0.90,
    "separation_timbre_peakiness": 0.86,
    "picture": 0.95,
    "stereo_space": 0.65,
}
# Lossless stereo placement-fidelity cap: fitted on the fit
# half only per STEREO-CALIBRATION-PLAN.md section 4 (plan
# sha256 659d271b...; cap = clamp(measured_fit /
# mean_evidence_factor_fit, 0.65, 0.95) rounded down).
# Fit run 2026-12-17: measured_fit 7/8 under coded truth,
# mean evidence factor 0.990625 -> cap 0.88.  The one fit
# miss was a truth-arithmetic error (see calibration tool);
# cap retained at 0.88 with no upward refit benefit.
LOSSLESS_STEREO_CAP = 0.88
INDIRECT_UNKNOWN_DISCARDS_CAP = 0.85
SILENCE_GATE_DB = -60.0
WINDOW_SEC = 0.25
PICTURE_DB_FLOOR = -140.0


def _num(value):
    """Finite float or None (bool is not a number here)."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    value = float(value)
    return value if math.isfinite(value) else None


def _clamp01(value: float) -> float:
    return min(1.0, max(0.0, value))


def _entry(value, basis, token, cap=None):
    value = round(_clamp01(value), 2)
    if cap is not None:
        value = min(value, cap)
    return {
        "confidence": value,
        "level": confidence_level(value),
        "basis": f"[{token}] {basis}",
        "basis_token": token,
        "proof_state": CONFIDENCE_PROOF_STATE,
        "proof_detail": CONFIDENCE_PROOF_DETAIL,
    }


def _unknown(token, basis):
    return {
        "confidence": None,
        "level": "unknown",
        "basis": f"[{token}] {basis}",
        "basis_token": token,
        "proof_state": "unknown",
        "proof_detail": UNKNOWN_PROOF_DETAIL,
    }


def _indirect(entry):
    """Cap an indirect field under unknown discards (N1)."""
    if entry["confidence"] is None:
        return entry
    entry = dict(entry)
    entry["confidence"] = min(entry["confidence"],
                              INDIRECT_UNKNOWN_DISCARDS_CAP)
    entry["level"] = confidence_level(entry["confidence"])
    entry["basis"] += (
        "; [unknown-discards-indirect] unknown discards could "
        "change this evidence though the formula uses no "
        "discard term: capped at 0.85, proof uncalibrated "
        "for the fallback class")
    entry["basis_token"] = "unknown-discards-indirect"
    return entry


def _discard_factor(bounds):
    """(factor, notes) for known-discard bandwidth/bitrate."""
    factor, notes = 1.0, []
    bw = bounds["bandwidth_p95_hz"]
    if bw is not None and bw < MEASURED_CEILING_HZ:
        bw_factor = 0.55 + 0.45 * (bw / MEASURED_CEILING_HZ)
        factor *= bw_factor
        notes.append(
            f"encoder bandwidth p95 {bw} Hz cuts into measured "
            f"50-{MEASURED_CEILING_HZ} Hz range (x{bw_factor:.2f})")
    rate = bounds["bitrate_max_kbps"]
    if rate is not None and rate <= 96:
        rate_factor = 0.85 if rate <= 64 else 0.92
        factor *= rate_factor
        notes.append(
            f"low bitrate {bounds['bitrate_detail']} "
            f"(x{rate_factor:.2f})")
    return factor, notes


def build_confidence(result: dict) -> dict:
    result = result if isinstance(result, dict) else {}
    source = result.get("source") or {}
    summary = result.get("summary") or {}
    timeline = result.get("timeline") or []
    sections = result.get("sections") or []
    melody = result.get("melody") or {}
    picture_rows = (result.get("picture") or {}).get("windows_db") or []
    texture = result.get("texture") or {}
    bounds = discard_bounds(source)
    discards = source.get(
        "discards", (source.get("decoder_report") or {}).get("discards"))
    decoder = bounds["decoder"]
    # FFmpeg never reports discards; an empty list from an
    # unnamed decoder proves nothing either. Absence of a
    # discard entry is not measured absence of discarding.
    unknown_discards = bool(
        bounds["unknown_discards"] or decoder == "ffmpeg"
        or (decoder is None and not discards))
    duration = _num(source.get("duration_sec"))
    if duration is None and timeline:
        duration = _num(timeline[-1].get("end_sec"))
    rms_values = [v for v in (_num(f.get("rms_db"))
                              for f in timeline
                              if isinstance(f, dict)) if v is not None]
    frames = len(timeline)
    sounding = sum(1 for v in rms_values if v > SILENCE_GATE_DB)
    silent = bool(rms_values) and sounding == 0
    too_short = duration is not None and duration < WINDOW_SEC
    checks = (result.get("self_check") or {}).get("checks") or []
    passed = sum(1 for c in checks
                 if isinstance(c, dict) and c.get("passed"))
    check_share = passed / len(checks) if checks else None
    factor, notes = _discard_factor(bounds)
    discard_note = ("; " + "; ".join(notes)) if notes else ""
    # DC evidence: naming gate if present, else sounding RMS
    # with no picture energy and no pitched frames (DC or
    # below-picture-range offset; basis says so, no content
    # claim either way).
    naming = result.get("naming") or {}
    naming_features = naming.get("features") or {}
    pitch_hz = melody.get("pitch_hz")
    pitched = (sum(1 for p in pitch_hz if _num(p) is not None)
               if isinstance(pitch_hz, list) else None)
    picture_sounding_rows = sum(
        1 for row in picture_rows
        if isinstance(row, list)
        and any(_num(v) is not None and v > PICTURE_DB_FLOOR + 1.0
                for v in row))
    dc_named = (
        str(naming.get("name", "")).startswith("DC offset")
        or ((_num(naming_features.get("dc_share")) or 0.0) >= 0.99
            and abs(_num(naming_features.get("dc_offset")) or 0.0)
            >= 1e-3))
    dc_like = bool(
        sounding and picture_rows and picture_sounding_rows == 0
        and not pitched)
    # Windowed DC leaks into the lowest picture bins, so the
    # core shape also reads DC/sub-picture-range from timbre:
    # sounding, no pitched frames, centroid/rolloff pinned
    # at the picture low edge. A real sub-50 Hz tone reads
    # the same and the basis says DC/sub-picture-range.
    timbre = result.get("timbre") or texture.get("timbre") or {}
    centroid = _num(timbre.get("median_centroid_hz"))
    rolloff = _num(timbre.get("median_rolloff_hz"))
    if (sounding and not pitched and centroid is not None
            and centroid <= 150.0
            and (rolloff is None or rolloff <= 250.0)
            and rms_values and max(rms_values) - min(rms_values) < 3.0):
        dc_like = True
    is_dc = dc_named or dc_like
    antiphase = any(
        isinstance(d, dict) and d.get("kind") == "stereo-cancellation"
        for d in (discards or []))

    def direct_unknown(field_basis):
        return _unknown(
            "unknown-discards-direct",
            f"{field_basis}: discards unknown (decoder reports "
            "no encoder bandwidth/bitrate/sharing, FFmpeg "
            "fallback shape), so "
            "the discard reduction this field claims cannot be "
            "computed; UNKNOWN, not unreduced")

    fields = {}

    # ---- loudness_bands (direct-discard) ----
    if frames == 0:
        fields["loudness_bands"] = _unknown(
            "no-timeline-frames",
            "no timeline frames: no loudness was measured")
    elif not rms_values:
        fields["loudness_bands"] = _unknown(
            "missing-timeline-rms",
            "timeline frames carry no rms_db: loudness evidence "
            "missing from this result shape")
    elif unknown_discards:
        fields["loudness_bands"] = direct_unknown("loudness_bands")
    elif check_share is None:
        fields["loudness_bands"] = _unknown(
            "missing-self-checks",
            "no self-checks present: loudness measurement is "
            "unverified in this result shape")
    elif silent:
        loudest = max(rms_values)
        fields["loudness_bands"] = _entry(
            CAPS["loudness_bands"] * check_share,
            f"silence floor measured over {frames} frames, "
            f"loudest window {loudest:.1f} dB "
            f"({SILENCE_GATE_DB - loudest:.1f} dB below the "
            f"-60 dB gate); {passed}/{len(checks)} self-checks "
            "passed; fixed silence-floor confidence, not "
            "margin-aware; confidence is in the measured "
            "silence/bands, not in musical content"
            + discard_note,
            "silence-measured", CAPS["loudness_bands"])
    elif is_dc:
        fields["loudness_bands"] = _entry(
            CAPS["loudness_bands"] * check_share * factor,
            "DC/sub-picture-range offset measured (sounding RMS, "
            "energy at/below picture low edge, no pitched "
            "frames); level/bands "
            "are offset evidence, no pitched or musical content "
            f"claimed; {passed}/{len(checks)} self-checks passed"
            + discard_note,
            "dc-measured", CAPS["loudness_bands"])
    else:
        fields["loudness_bands"] = _entry(
            CAPS["loudness_bands"] * check_share * factor,
            f"direct measurement over {frames} frames "
            f"({sounding} sounding); {passed}/{len(checks)} "
            "self-checks passed" + discard_note,
            "loudness-measured", CAPS["loudness_bands"])

    # ---- tempo (indirect) ----
    tempo_bpm = _num(summary.get("estimated_tempo_bpm"))
    tempo_window = summary.get("tempo_window_sec")
    support = _num(summary.get("tempo_support_fraction"))
    if support is None:
        support = _num((result.get("rhythm") or {}).get(
            "tempo_support_fraction"))
    if frames == 0:
        fields["tempo"] = _unknown(
            "no-timeline-frames",
            "no timeline frames: no tempo evidence")
    elif silent or is_dc:
        fields["tempo"] = _unknown(
            "no-tempo-evidence",
            "silence/DC carries no beat: tempo UNKNOWN")
    elif too_short:
        fields["tempo"] = _unknown(
            "too-short",
            "under one full window: no tempo evidence")
    elif tempo_bpm is None or not (
            isinstance(tempo_window, (list, tuple))
            and len(tempo_window) == 2
            and _num(tempo_window[0]) is not None
            and _num(tempo_window[1]) is not None):
        fields["tempo"] = _unknown(
            "no-tempo-evidence",
            "no supporting tempo window; tempo unknown")
    elif support is None:
        fields["tempo"] = _unknown(
            "missing-tempo-support-fraction",
            "tempo_support_fraction missing from this result "
            "shape: coverage alone does not earn tempo "
            "confidence")
    elif not duration:
        fields["tempo"] = _unknown(
            "missing-duration",
            "duration missing: tempo coverage cannot be computed")
    else:
        coverage = _clamp01(
            (float(tempo_window[1]) - float(tempo_window[0]))
            / duration)
        support = _clamp01(support)
        fields["tempo"] = _entry(
            min(CAPS["tempo"], coverage * support),
            f"supporting window covers {coverage:.0%} of file; "
            f"tempo support fraction {support:.2f} of kept "
            "inter-onset gaps in the best window within "
            "tolerance of the median gap; octave rival not "
            "scored",
            "tempo-coverage-support", CAPS["tempo"])
    if unknown_discards:
        fields["tempo"] = _indirect(fields["tempo"])

    # ---- melody_pitch (indirect) ----
    melody_source = melody.get("source")
    if frames == 0:
        fields["melody_pitch"] = _unknown(
            "no-timeline-frames",
            "no timeline frames: no melody evidence")
    elif silent or is_dc:
        fields["melody_pitch"] = _unknown(
            "no-pitched-frames",
            "silence/DC: no pitched frames; melody UNKNOWN")
    elif not isinstance(pitch_hz, list) or not pitch_hz:
        fields["melody_pitch"] = _unknown(
            "missing-melody-pitch",
            "melody pitch_hz missing from this result shape: "
            "pitched share cannot be derived from count keys "
            "(semantics differ across shapes)")
    elif not pitched:
        fields["melody_pitch"] = _unknown(
            "no-pitched-frames",
            "0 pitched frames: no melody line was measured")
    elif not isinstance(melody_source, list):
        fields["melody_pitch"] = _unknown(
            "missing-melody-source",
            "melody source missing from this result shape: "
            "anchor quality cannot be judged")
    else:
        yin = ac = interp = 0
        for pitch, src in zip(pitch_hz, melody_source):
            if _num(pitch) is None:
                continue
            if src == "yin":
                yin += 1
            elif src == "ac":
                ac += 1
            elif src == "interp":
                interp += 1
        anchored = yin + ac + interp
        quality = ((yin + 0.75 * ac + 0.4 * interp) / anchored
                   if anchored else 0.4)
        pitched_share = pitched / len(pitch_hz)
        fields["melody_pitch"] = _entry(
            CAPS["melody_pitch"] * (0.6 * quality
                                    + 0.4 * pitched_share),
            f"{pitched}/{len(pitch_hz)} frames pitched "
            f"({pitched_share:.0%}); anchors yin {yin}, "
            f"autocorrelation {ac}, interpolated {interp} of "
            "pitched frames",
            "melody-anchors", CAPS["melody_pitch"])
    if unknown_discards:
        fields["melody_pitch"] = _indirect(fields["melody_pitch"])

    # ---- sections (indirect) ----
    if frames == 0:
        fields["sections"] = _unknown(
            "no-timeline-frames",
            "no timeline frames: no sections to judge")
    elif silent or is_dc:
        fields["sections"] = _unknown(
            "silent-no-boundary-evidence",
            "silence/DC: no loudness boundaries to judge; "
            "section confidence UNKNOWN")
    elif too_short:
        fields["sections"] = _unknown(
            "too-short",
            "under one full window: no section boundaries")
    elif not isinstance(sections, list) or len(sections) < 2:
        count = len(sections) if isinstance(sections, list) else 0
        fields["sections"] = _unknown(
            "single-section-no-boundaries",
            f"{count} loudness section(s) over {frames} frames: "
            "no boundaries to judge; boundary confidence "
            "UNKNOWN")
    else:
        jumps = []
        aligned_rms = [_num(f.get("rms_db")) if isinstance(f, dict)
                       else None for f in timeline]
        starts = [f.get("start_sec") if isinstance(f, dict) else None
                  for f in timeline]
        for section in sections[1:]:
            start = _num(section.get("start_sec")) \
                if isinstance(section, dict) else None
            if start is None or not rms_values:
                continue
            index = min(
                range(len(timeline)),
                key=lambda j: abs(
                    (_num(starts[j]) if _num(starts[j]) is not None
                     else (_num(timeline[j].get("end_sec")) or 0.25)
                     - WINDOW_SEC) - start))
            if (0 < index < len(aligned_rms)
                    and aligned_rms[index] is not None
                    and aligned_rms[index - 1] is not None):
                jumps.append(abs(aligned_rms[index]
                                 - aligned_rms[index - 1]))
        if not jumps:
            fields["sections"] = _unknown(
                "missing-boundary-evidence",
                f"{len(sections)} sections but boundary jumps "
                "cannot be computed from this timeline shape")
        else:
            sharpness = min(1.0, (sum(jumps) / len(jumps)) / 6.0)
            fields["sections"] = _entry(
                CAPS["sections"] * (0.7 + 0.3 * sharpness),
                f"loudness-only labels, {len(sections)} sections, "
                f"boundary jump avg {sum(jumps) / len(jumps):.1f} "
                "dB; musical structure not claimed",
                "sections-boundary-sharpness", CAPS["sections"])
    if unknown_discards:
        fields["sections"] = _indirect(fields["sections"])

    # ---- separation_timbre_peakiness (direct-discard) ----
    separation = result.get("separation") or {}
    overall_harmonic = _num(separation.get("overall_harmonic_fraction"))
    if overall_harmonic is None:
        overall_harmonic = _num(texture.get("overall_harmonic_fraction"))
    if overall_harmonic is None and isinstance(
            texture.get("separation"), dict):
        overall_harmonic = _num(
            texture["separation"].get("overall_harmonic_fraction"))
    if frames == 0:
        fields["separation_timbre_peakiness"] = _unknown(
            "no-timeline-frames",
            "no timeline frames: no separation evidence")
    elif unknown_discards:
        fields["separation_timbre_peakiness"] = direct_unknown(
            "separation_timbre_peakiness")
    elif silent or is_dc or sounding == 0:
        fields["separation_timbre_peakiness"] = _unknown(
            "no-sounding-windows",
            "no sounding windows: harmonic fraction is absent "
            "on silence/DC; separation UNKNOWN")
    elif overall_harmonic is None:
        fields["separation_timbre_peakiness"] = _unknown(
            "missing-separation-evidence",
            "overall_harmonic_fraction missing from this result "
            "shape: separation evidence absent")
    else:
        share = (picture_sounding_rows / len(picture_rows)
                 if picture_rows else sounding / max(1, len(rms_values)))
        fields["separation_timbre_peakiness"] = _entry(
            CAPS["separation_timbre_peakiness"] * (0.7 + 0.3 * share),
            f"measured on 64-bin picture 50-8000 Hz, mono; "
            f"sounding picture share {share:.0%}; cap 0.86 "
            "until recalibration earns more",
            "separation-picture", CAPS["separation_timbre_peakiness"])

    # ---- picture (direct-discard) ----
    if frames == 0 or not picture_rows:
        fields["picture"] = _unknown(
            "no-picture-windows" if frames else "no-timeline-frames",
            "no picture windows: the 64-bin picture was not "
            "measured in this result shape")
    elif unknown_discards:
        fields["picture"] = direct_unknown("picture")
    elif silent:
        fields["picture"] = _entry(
            CAPS["picture"] * factor,
            f"silence picture measured over {len(picture_rows)} "
            "windows at the -140 dB floor; confidence is in the "
            "measured silence picture, not in musical content; "
            "64 bins, mono 16 kHz, no phase/stereo/above-8k"
            + discard_note,
            "silence-picture-measured", CAPS["picture"])
    elif is_dc:
        fields["picture"] = _entry(
            CAPS["picture"] * factor,
            "DC/sub-picture-range offset: picture energy "
            "concentrated at the low edge while RMS sounds; "
            "basis names DC, no spectral content claimed "
            "beyond offset; 64 bins, mono 16 kHz"
            + discard_note,
            "dc-picture-measured", CAPS["picture"])
    else:
        share = picture_sounding_rows / len(picture_rows)
        fields["picture"] = _entry(
            CAPS["picture"] * factor * (0.85 + 0.15 * share),
            f"64 bins, mono 16 kHz, no phase/stereo/above-8k; "
            f"sounding picture share {share:.0%}"
            + discard_note,
            "picture-measured", CAPS["picture"])

    # ---- stereo_space (direct-discard) ----
    channels = bounds["channels"]
    stereo_windows = (result.get("stereo") or {}).get("windows") or []
    window_stats = [
        w for w in stereo_windows if isinstance(w, dict)
        and _num(w.get("correlation")) is not None
        and _num(w.get("width_side_share")) is not None
        and _num(w.get("balance")) is not None]
    dual_mono = bool(window_stats) and all(
        w["correlation"] >= 0.999 and w["width_side_share"] <= 0.001
        and abs(w["balance"]) <= 0.01 for w in window_stats)
    one_channel = bool(window_stats) and all(
        abs(w["balance"]) >= 0.99 for w in window_stats)
    if frames == 0:
        fields["stereo_space"] = _unknown(
            "no-timeline-frames",
            "no timeline frames: no stereo evidence")
    elif unknown_discards:
        fields["stereo_space"] = direct_unknown("stereo_space")
    elif channels is None:
        fields["stereo_space"] = _unknown(
            "channels-missing",
            "channel count missing from decoder report: stereo "
            "evidence absent, not measured absence of sharing")
    elif channels < 2:
        fields["stereo_space"] = _unknown(
            "mono-no-stereo-evidence",
            "source is mono; no stereo placement exists to "
            "measure (abstention, not zero confidence)")
    elif sounding == 0 and not antiphase:
        fields["stereo_space"] = _unknown(
            "silent-no-sounding-stereo",
            "no sounding stereo evidence (silent/near-silent "
            "stereo): stereo_space UNKNOWN, no silent floor")
    elif dual_mono:
        fields["stereo_space"] = _unknown(
            "dual-mono-no-stereo-evidence",
            "every stereo window is dual-mono (correlation "
            "~1, width ~0, balance ~0): no stereo evidence")
    elif one_channel:
        fields["stereo_space"] = _unknown(
            "one-channel-silent-no-stereo-evidence",
            "every stereo window has one silent channel "
            "(|balance| ~1): no stereo evidence")
    else:
        # Claim: decoded placement (balance/correlation/width,
        # deterministic measured transforms) represents source
        # placement. Evidence factor from sounding share; class
        # cap from discard evidence. Mono core picture is a
        # separate bound, not a placement-fidelity cap.
        sounding_share = (sounding / len(rms_values)
                          if rms_values else 0.0)
        evidence_factor = 0.85 + 0.15 * sounding_share
        evidence_note = (f"sounding share {sounding_share:.0%} "
                         "of timeline frames")
        ms = bounds["ms_frame_share"]
        inten = bounds["intensity_frame_share"]
        aac_tools = next(
            (d for d in (discards or [])
             if isinstance(d, dict) and d.get("kind") == "aac-tools"),
            None)
        if ms is not None or inten is not None:
            ms = ms or 0.0
            inten = inten or 0.0
            value = CAPS["stereo_space"] * (
                1.0 - 0.5 * ms - 0.5 * inten) * evidence_factor
            fields["stereo_space"] = _entry(
                value,
                f"encoder shared stereo: {ms:.0%} mid/side, "
                f"{inten:.0%} intensity frames; {evidence_note}; "
                "formula cap 0.65, shared class uncalibrated "
                "(no encoder ground truth for placement loss)",
                "stereo-shared", CAPS["stereo_space"])
        elif bounds["lossless"]:
            fields["stereo_space"] = _entry(
                LOSSLESS_STEREO_CAP * evidence_factor,
                "lossless stereo: decoded channels "
                "sample-identical to source, placement "
                "(balance/correlation/width) is a deterministic "
                f"measured transform; {evidence_note}; formula "
                f"cap {LOSSLESS_STEREO_CAP:.2f} fitted on fit "
                "half of stereo calibration plan; core picture "
                "mono is a separate bound",
                "stereo-lossless", LOSSLESS_STEREO_CAP)
        elif aac_tools is not None:
            ms_bands = aac_tools.get("ms_bands") or 0
            inten_bands = aac_tools.get("intensity_bands") or 0
            sharing = bool(ms_bands or inten_bands)
            fields["stereo_space"] = _entry(
                CAPS["stereo_space"] * (0.75 if sharing else 1.0)
                * evidence_factor,
                f"AAC tools counted {ms_bands} M/S bands, "
                f"{inten_bands} intensity bands; {evidence_note}; "
                "formula cap 0.65, AAC class uncalibrated "
                "(no encoder ground truth for placement loss)",
                "stereo-aac-tools", CAPS["stereo_space"])
        elif decoder == "tinytunes-mp3":
            # Owned MP3 decoder counts joint frames; absence of
            # the entry in its discard list is a counted zero.
            fields["stereo_space"] = _entry(
                CAPS["stereo_space"] * evidence_factor,
                "owned MP3 decoder counted no joint-stereo "
                f"frames; {evidence_note}; formula cap 0.65, "
                "lossy no-joint class uncalibrated (quantization "
                "placement loss not measured)",
                "stereo-no-joint-counted", CAPS["stereo_space"])
        else:
            fields["stereo_space"] = _unknown(
                "stereo-sharing-unknown",
                "no joint-stereo discard entry and no decoder "
                "evidence proving coding mode: absence of an "
                "entry is not measured absence of sharing")

    if antiphase and frames:
        # Antiphase channels cancel in the mono decode: mono
        # fields measured residue, not silence/content. Only
        # stereo_space (sounding-stereo evidence) may stay
        # numeric; the rest is UNKNOWN, like naming content.
        for name in list(fields):
            if name != "stereo_space":
                fields[name] = _unknown(
                    "antiphase-mono-unknown",
                    "antiphase stereo cancels in mono decode: "
                    "mono hearing of this field is UNKNOWN, "
                    "not silence")
    return fields
