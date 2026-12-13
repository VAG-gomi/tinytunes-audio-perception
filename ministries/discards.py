"""Discards ministry: REPORT integration (design step 5).

Owner order 2026-12-13: decoder discards sat in the JSON as
facts; the honesty fields must use them. This ministry turns
the decoder REPORT (source.discards + decoder_report from the
owned WAV/FLAC/MP3 decoders, or the FFmpeg fallback record)
into bounds that unknowns, confidence, naming evidence and
the eye page consume. No measurement changes: only what the
tool claims to know about its own hearing.

Constants below are documented, chosen evidence-strength
weights — not calibrated probabilities (examination stage 5
bound stands).
"""
from __future__ import annotations

# Measured picture/bands range ceiling (Hz): encoder bandwidth
# below this cuts into what the tool actually measures.
MEASURED_CEILING_HZ = 8000
# Naming evidence is encoder-shaped below these bounds.
NAMING_LOW_BITRATE_KBPS = 96
NAMING_NARROW_BANDWIDTH_HZ = 12000
# Low-bitrate unknown fires at or below this (max histogram rate).
LOW_BITRATE_KBPS = 96


def discard_bounds(source: dict) -> dict:
    """Normalise a result ``source`` dict into discard bounds.

    Accepts the full source dict (with decoder/discards/
    decoder_report) or a bare decoder report. Missing pieces
    read as unknown, never as lossless.
    """
    report = source.get("decoder_report") or source
    decoder = source.get("decoder") or report.get("decoder")
    discards = source.get("discards", report.get("discards"))
    bounds = {
        "decoder": decoder,
        "lossless": decoder in ("tinytunes-wav", "tinytunes-flac"),
        "unknown_discards": discards is None,
        "fallback_reason": report.get("fallback_reason"),
        "channels": report.get("channels"),
        "bandwidth_p50_hz": None,
        "bandwidth_p95_hz": None,
        "nyquist_hz": None,
        "bitrate_min_kbps": None,
        "bitrate_max_kbps": None,
        "bitrate_detail": None,
        "joint_frame_share": None,
        "ms_frame_share": None,
        "intensity_frame_share": None,
    }
    for entry in discards or []:
        kind = entry.get("kind")
        if kind == "encoder-bandwidth":
            bounds["bandwidth_p50_hz"] = entry.get("bandwidth_p50_hz")
            bounds["bandwidth_p95_hz"] = entry.get("bandwidth_p95_hz")
            bounds["nyquist_hz"] = entry.get("nyquist_hz")
        elif kind == "bitrate":
            rates = [int(k) for k in
                     (entry.get("histogram_kbps") or {})]
            if rates:
                bounds["bitrate_min_kbps"] = min(rates)
                bounds["bitrate_max_kbps"] = max(rates)
            bounds["bitrate_detail"] = entry.get("detail")
        elif kind == "joint-stereo":
            bounds["joint_frame_share"] = entry.get(
                "joint_frame_share")
            bounds["ms_frame_share"] = entry.get("ms_frame_share")
            bounds["intensity_frame_share"] = entry.get(
                "intensity_frame_share")
        elif kind == "owned-decoder-fallback":
            bounds["unknown_discards"] = True
    return bounds


def discard_unknowns(source: dict) -> list[dict]:
    """Unknowns entries naming what the format/encoder bound.

    One entry per bound that actually applies; lossless files
    get the honest statement instead of false bounds, and an
    FFmpeg-decoded file gets unknown-discards as its own
    unknown (the decoder was silent, so the ear must say so).
    """
    b = discard_bounds(source)
    entries: list[dict] = []
    if b["lossless"]:
        entries.append({
            "topic": "encoder_discards",
            "what": "nothing discarded by the format (lossless)",
            "evidence": (
                f"decoded by {b['decoder']}; stored samples are "
                "the original samples, so hearing bounds are the "
                "tool's own, not the file's"),
        })
        return entries
    if b["unknown_discards"]:
        reason = (f" ({b['fallback_reason']})"
                  if b["fallback_reason"] else "")
        entries.append({
            "topic": "encoder_discards",
            "what": "what the encoder discarded is unknown",
            "evidence": (
                f"decoded by FFmpeg fallback{reason}; FFmpeg "
                "reports no discards, so bandwidth, bitrate and "
                "stereo-sharing bounds on this hearing are "
                "unknown, not absent"),
        })
        return entries
    bw = b["bandwidth_p95_hz"]
    if bw is not None:
        entries.append({
            "topic": "encoder_bandwidth",
            "what": (f"content above ~{bw} Hz was discarded by "
                     "the encoder"),
            "evidence": (
                f"highest spectral content p95 {bw} Hz"
                + (f" of {b['nyquist_hz']} Hz Nyquist"
                   if b["nyquist_hz"] else "")
                + "; treble hearing above that bound is limited "
                  "by the file, not the tool"),
        })
    if b["joint_frame_share"]:
        entries.append({
            "topic": "joint_stereo",
            "what": "stereo placement was partly shared by the "
                    "encoder",
            "evidence": (
                f"{b['joint_frame_share']:.1%} joint-stereo "
                f"frames, {b['ms_frame_share'] or 0:.1%} "
                f"mid/side, {b['intensity_frame_share'] or 0:.1%} "
                "intensity; left/right claims are bounded by "
                "that sharing"),
        })
    if (b["bitrate_max_kbps"] is not None
            and b["bitrate_max_kbps"] <= LOW_BITRATE_KBPS):
        entries.append({
            "topic": "low_bitrate",
            "what": "fine spectral detail was discarded at low "
                    "bitrate",
            "evidence": (
                f"{b['bitrate_detail'] or 'low bitrate'}; at "
                f"<= {LOW_BITRATE_KBPS} kbps the encoder keeps "
                "only psychoacoustically dominant content, so "
                "quiet detail under loud sound is not in the "
                "file to hear"),
        })
    return entries


def encoder_shaped_note(source: dict) -> str | None:
    """Naming-evidence bound when the sound is encoder-shaped.

    Fires on low bitrate or narrow encoder bandwidth; the
    name itself is unchanged, only its evidence carries the
    bound. Lossless and wide-band high-bitrate files: None.
    """
    b = discard_bounds(source)
    if b["lossless"] or b["unknown_discards"]:
        return None
    reasons = []
    if (b["bitrate_max_kbps"] is not None
            and b["bitrate_max_kbps"] <= NAMING_LOW_BITRATE_KBPS):
        reasons.append(f"bitrate {b['bitrate_detail']}")
    bw = b["bandwidth_p95_hz"]
    if bw is not None and bw < NAMING_NARROW_BANDWIDTH_HZ:
        reasons.append(f"encoder bandwidth p95 {bw} Hz")
    if not reasons:
        return None
    return ("encoder-shaped sound (" + ", ".join(reasons)
            + "): fine detail/treble may be encoder decisions, "
              "not source evidence")


def discards_summary_line(source: dict) -> str:
    """One plain line for the eye page."""
    b = discard_bounds(source)
    if b["lossless"]:
        return (f"Decoder {b['decoder']}: lossless, nothing "
                "discarded by the format.")
    if b["unknown_discards"]:
        reason = (f" ({b['fallback_reason']})"
                  if b["fallback_reason"] else "")
        return (f"Decoder FFmpeg fallback{reason}: discards "
                "unknown — FFmpeg does not report them.")
    parts = [f"Decoder {b['decoder']}"]
    if b["bitrate_detail"]:
        parts.append(b["bitrate_detail"])
    if b["bandwidth_p95_hz"] is not None:
        parts.append(
            f"encoder bandwidth p95 {b['bandwidth_p95_hz']} Hz")
    if b["joint_frame_share"]:
        parts.append(
            f"{b['joint_frame_share']:.0%} joint-stereo frames")
    return "; ".join(parts) + "."
