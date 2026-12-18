"""ML export ministry: TinyTunes information in ML-standard form.

Root evidence (owner, 2026-12-13): Gemini could describe Kun
from result.json but not construct it; .ttp was too large to
send. Owner law: if it cannot be created without TinyTunes,
it is not a virtual ear for AI. This ministry exports
safetensors-compatible tensors (explicit shape/dtype, readable
by numpy/torch/safetensors) including compact quantized
construction partials, spec'd in docs/ml-format.md so an
independent decoder written only from the spec rebuilds audio.
Quantization discards are named; rebuild is enhancement/
construction, not waveform identity. Pure Python, no numpy.

Format v2 (fixes job 3, v0.28.1.0, 2026-12-14): size-knee
sweep found neighbours the big lever — K=16 peaks plus
neighbour-bin ratios at the same byte size as v1 K=32 raised
Kun reconstruction SNR 5.85 -> 11.64 dB (picture 0.9800).
Construction tensors: top-16 partials/frame/channel, amp/phase
U8, partial_neigh_q I8 neighbour complex ratios (scale 64,
order left_re,left_im,right_re,right_im), residual bands U8.
Residual band count: see RESIDUAL_BANDS below / docs/size-knee.md.

Format v3 (confidence/proof stage 2): confidence is a fixed
8-slot F32 tensor (seven fields + naming, always present)
paired with ``confidence_unknown_mask`` F32[8].  JSON null
(absent evidence) encodes as value 0.0 + mask 1.0; a measured
0.0 is value 0.0 + mask 0.0.  NaN/sentinels are forbidden.
Historical schema-v1 analyses export as historical ML v2 with
mask-unknown (no mask tensor invented after the fact).
"""
from __future__ import annotations

import json
import math
import struct
from pathlib import Path

from ministries.partials import _band_ids
from ministries.proof_state import proof_state_metadata
from ministries.split import _fft

SR = 44100
FRAME = 2048
HOP = 512
TOP_K = 16
# Residual bands: 24 (sweep: 48 -> 24 shrinks ~4.0 KiB/s at
# -0.02 dB; spec stays clean because band edges are a formula
# in the band count). Decision recorded in docs/size-knee.md.
RESIDUAL_BANDS = 24
AMP_DB_MIN, AMP_DB_MAX = -80.0, 0.0
NEIGHBOUR_SCALE = 64

DTYPES = {"F32": ("f", 4), "F16": ("e", 2), "I64": ("q", 8),
          "I16": ("h", 2), "I8": ("b", 1), "U8": ("B", 1)}

SCHEMA_V1 = "tinytunes.audio-perception/v1"
SCHEMA_V2 = "tinytunes.audio-perception/v2"
PROOF_STATE_SCHEMA = "tinytunes.proof-state/v2"
ML_FORMAT_V2 = "tinytunes-ml/v2 safetensors-compatible"
ML_FORMAT_V3 = "tinytunes-ml/v3 safetensors-compatible"
# Fixed order, stackable across files.  Naming is always the
# eighth slot; naming not run is mask=1 plus naming_run=false
# metadata, distinct from naming ran with UNKNOWN confidence.
CONFIDENCE_NAMES = (
    "loudness_bands", "tempo", "melody_pitch", "sections",
    "separation_timbre_peakiness", "picture", "stereo_space",
    "naming",
)

# Consumer-side proof taxonomy for the ML door.  This does not
# change any measurement; it refuses to repeat a ``measured``
# label for selection-dependent/heuristic tensors if an older
# producer metadata block still carries one.
_ESTIMATED_TENSORS = {
    "melody_pitch_hz": "estimated: continuity line-following over pitch candidates",
    "fingerprint_harmonics": "estimated: harmonic fingerprint selection",
    "partial_bin": "estimated: top-K spectral peak selection",
    "partial_amp_q": "estimated: quantized amplitude of selected partials",
    "partial_phase_q": "estimated: quantized phase of selected partials",
    "partial_neigh_q": "estimated: quantized neighbour ratios of selected partials",
    "residual_band_q": "estimated: residual after selected-partial removal, quantized",
}
_MEASURED_TENSOR_DETAILS = {
    "picture_db": "measured: deterministic picture bins from decoded samples (floor clipping is a stated bound)",
    "picture_frequencies_hz": "measured: deterministic bin centre frequencies",
    "timeline": "measured: deterministic window RMS/band transforms; gated shares, if present, are estimated",
    "confidence_unknown_mask": "measured: deterministic encoding of JSON null vs numeric confidence",
    "stereo": "measured: deterministic balance/correlation/width/centroid transforms; silent-window 0.0 is a value bound, not absence encoding",
}


def _confidence_entry(analysis: dict, name: str):
    confidence = analysis.get("confidence")
    if isinstance(confidence, dict) and isinstance(confidence.get(name), dict):
        return confidence[name]
    if name == "naming":
        naming = analysis.get("naming")
        if isinstance(naming, dict) and isinstance(naming.get("confidence"), dict):
            return naming["confidence"]
    return None


def _encode_confidence(analysis: dict):
    """Return (values, mask, naming_run, naming_content_unknown).

    Mask is 1 exactly where the JSON confidence is null/missing/
    not run.  A present numeric value must be finite and in
    [0, 1]; anything else is a producer contract error, never
    silently converted to 0.0.
    """
    values, mask = [], []
    for name in CONFIDENCE_NAMES:
        entry = _confidence_entry(analysis, name)
        raw = entry.get("confidence") if entry is not None else None
        if raw is None:
            values.append(0.0)
            mask.append(1.0)
            continue
        if isinstance(raw, bool) or not isinstance(raw, (int, float)):
            raise ValueError(
                f"confidence[{name!r}] must be a number or null, got {raw!r}")
        value = float(raw)
        if not math.isfinite(value) or not 0.0 <= value <= 1.0:
            raise ValueError(
                f"confidence[{name!r}] must be finite and in [0, 1], got {raw!r}")
        values.append(value)
        mask.append(0.0)
    naming = analysis.get("naming")
    naming_run = isinstance(naming, dict) and bool(naming)
    naming_entry = _confidence_entry(analysis, "naming")
    naming_content_unknown = bool(
        naming_entry is not None
        and "content_confidence" in naming_entry
        and naming_entry.get("content_confidence") is None)
    return values, mask, naming_run, naming_content_unknown


def _proof_metadata_for_ml(historical: bool) -> dict:
    metadata = dict(proof_state_metadata())
    try:
        states = json.loads(metadata.get("tensor_proof_states_json") or "{}")
        if not isinstance(states, dict):
            states = {}
    except (TypeError, ValueError):
        states = {}
    details = {}
    existing_details = metadata.get("tensor_proof_details_json")
    if existing_details:
        try:
            parsed = json.loads(existing_details)
            if isinstance(parsed, dict):
                details.update({str(k): str(v)[:240] for k, v in parsed.items()})
        except (TypeError, ValueError):
            pass
    for name, detail in _ESTIMATED_TENSORS.items():
        states[name] = "estimated"
        details.setdefault(name, detail)
    for name, detail in _MEASURED_TENSOR_DETAILS.items():
        states.setdefault(name, "measured")
        details.setdefault(name, detail)
    states.setdefault("naming_label_ids", "tuned-on-known")
    details.setdefault(
        "naming_label_ids",
        "tuned-on-known: texture rule labels; blind naming test owed")
    states.setdefault("confidence", "calibrated-on-fixtures")
    details.setdefault(
        "confidence",
        "per-field proof_state in analysis JSON; null slots are "
        "unknown and identified by confidence_unknown_mask")
    if historical:
        metadata["confidence_mask_state"] = "unknown-historical-v1"
        details["confidence"] = (
            "historical v1 numeric confidence; mask unknown; "
            "never reinterpret as v2 honest UNKNOWN")
    else:
        metadata["confidence_mask_state"] = "present"
    metadata["proof_state_schema"] = PROOF_STATE_SCHEMA
    metadata["tensor_proof_states_json"] = json.dumps(states, sort_keys=True)
    metadata["tensor_proof_details_json"] = json.dumps(details, sort_keys=True)
    return metadata


def confidence_mask_state(metadata: dict, tensors: dict) -> str:
    """Classify a .ttml confidence mask without inventing one.

    Old files (ML v1/v2, no mask tensor) are historical and
    mask-unknown.  Only a present fixed-8 mask is ``present``.
    """
    if "confidence_unknown_mask" in tensors:
        _dtype, shape, values = tensors["confidence_unknown_mask"]
        if shape == [8] and len(values) == 8 and all(v in (0.0, 1.0) for v in values):
            return "present"
        return "invalid"
    declared = str(metadata.get("confidence_mask_state") or "")
    if declared:
        return declared
    return "unknown-historical-v1"


def read_confidence(metadata: dict, tensors: dict) -> list[dict]:
    """Decode confidence slots; masked/historical values stay honest.

    Masked slots return ``confidence: None``.  Historical files
    return their stored numeric values with ``historical: True``
    and ``mask_unknown: True``; they are not upgraded to v2.
    """
    state = confidence_mask_state(metadata, tensors)
    try:
        names = json.loads(metadata.get("confidence_names_json") or "[]")
    except (TypeError, ValueError):
        names = []
    if not isinstance(names, list) or not names:
        names = list(CONFIDENCE_NAMES) if state == "present" else []
    values = []
    if "confidence" in tensors:
        values = list(tensors["confidence"][2])
    mask = []
    if state == "present":
        mask = list(tensors["confidence_unknown_mask"][2])
    rows = []
    for i, name in enumerate(names):
        masked = bool(mask and i < len(mask) and mask[i] == 1.0)
        rows.append({
            "name": str(name),
            "confidence": None if masked else (
                float(values[i]) if i < len(values) else None),
            "unknown": masked,
            "mask_unknown": state != "present",
            "historical": state == "unknown-historical-v1",
            "mask_state": state,
        })
    return rows



def write_safetensors(path, tensors: dict, metadata: dict) -> int:
    """tensors: name -> (dtype, shape, flat values)."""
    header = {"__metadata__": {k: str(v) for k, v in metadata.items()}}
    payload = bytearray()
    for name, (dtype, shape, values) in tensors.items():
        fmt, _ = DTYPES[dtype]
        start = len(payload)
        payload += struct.pack(f"<{len(values)}{fmt}", *values)
        header[name] = {"dtype": dtype, "shape": shape,
                        "data_offsets": [start, len(payload)]}
    header_bytes = json.dumps(header).encode()
    Path(path).write_bytes(struct.pack("<Q", len(header_bytes))
                           + header_bytes + bytes(payload))
    return 8 + len(header_bytes) + len(payload)


def read_safetensors(path):
    data = Path(path).read_bytes()
    (hlen,) = struct.unpack("<Q", data[:8])
    header = json.loads(data[8:8 + hlen])
    base = 8 + hlen
    tensors = {}
    for name, info in header.items():
        if name == "__metadata__":
            continue
        fmt, size = DTYPES[info["dtype"]]
        start, end = info["data_offsets"]
        count = (end - start) // size
        tensors[name] = (info["dtype"], info["shape"],
                         list(struct.unpack(
                             f"<{count}{fmt}", data[base + start:base + end])))
    return header.get("__metadata__", {}), tensors


def _quantize_neighbour(ratio: complex) -> tuple[int, int]:
    """Complex neighbour/peak ratio to I8 pair, scale 64."""
    return (max(-127, min(127, round(ratio.real * NEIGHBOUR_SCALE))),
            max(-127, min(127, round(ratio.imag * NEIGHBOUR_SCALE))))


def _construction_tensors(left, right, top_k: int = TOP_K,
                          residual_bands: int = RESIDUAL_BANDS,
                          neighbours: bool = True):
    channels = [left, right]
    n = min(len(left), len(right))
    starts = list(range(0, max(0, n - FRAME), HOP))
    window = [0.5 - 0.5 * math.cos(2 * math.pi * i / (FRAME - 1))
              for i in range(FRAME)]
    wsum = sum(window)
    band_ids = _band_ids(FRAME, residual_bands)
    bins = FRAME // 2 + 1
    p_bin, p_amp, p_phase, p_neigh, resid = [], [], [], [], []
    for s in starts:
        for ch in range(2):
            spec = _fft([complex(channels[ch][s + i] * window[i], 0.0)
                         for i in range(FRAME)])
            mag = [abs(spec[b]) * 2.0 / wsum for b in range(bins)]
            peaks = [b for b in range(2, bins - 2)
                     if mag[b] > mag[b - 1] and mag[b] >= mag[b + 1]]
            peaks.sort(key=lambda b: -mag[b])
            peaks = sorted(peaks[:top_k])
            keep = set()
            for b in peaks:
                keep.update((b - 1, b, b + 1))
            power = [0.0] * residual_bands
            count = [0] * residual_bands
            for b in range(bins):
                if b not in keep:
                    band = band_ids[b]
                    power[band] += mag[b] ** 2
                    count[band] += 1
            for band in range(residual_bands):
                rms = math.sqrt(power[band] / count[band]) if count[band] else 0.0
                db = 20 * math.log10(rms) if rms > 0 else AMP_DB_MIN
                resid.append(max(0, min(255, round(
                    (db - AMP_DB_MIN) / (AMP_DB_MAX - AMP_DB_MIN) * 255))))
            for k in range(top_k):
                if k < len(peaks):
                    b = peaks[k]
                    db = 20 * math.log10(mag[b]) if mag[b] > 0 else AMP_DB_MIN
                    p_bin.append(b)
                    p_amp.append(max(0, min(255, round(
                        (db - AMP_DB_MIN) / (AMP_DB_MAX - AMP_DB_MIN) * 255))))
                    phase = math.atan2(spec[b].imag, spec[b].real)
                    p_phase.append(round((phase + math.pi) / (2 * math.pi) * 255) % 256)
                    if neighbours:
                        peak = spec[b] if spec[b] != 0 else 1.0
                        for nb in (b - 1, b + 1):
                            p_neigh.extend(_quantize_neighbour(spec[nb] / peak))
                else:
                    p_bin.append(-1); p_amp.append(0); p_phase.append(0)
                    if neighbours:
                        p_neigh.extend((0, 0, 0, 0))
    f = len(starts)
    tensors = {
        "partial_bin": ("I16", [f, 2, top_k], p_bin),
        "partial_amp_q": ("U8", [f, 2, top_k], p_amp),
        "partial_phase_q": ("U8", [f, 2, top_k], p_phase),
        "residual_band_q": ("U8", [f, 2, residual_bands], resid),
    }
    if neighbours:
        tensors["partial_neigh_q"] = ("I8", [f, 2, top_k, 4], p_neigh)
    return tensors, f


def ml_tensors(analysis: dict, left, right):
    tensors = {}
    pic = analysis.get("picture") or {}
    rows = pic.get("windows_db") or []
    if rows:
        tensors["picture_db"] = ("F16", [len(rows), len(rows[0])],
                                 [float(v) for r in rows for v in r])
        tensors["picture_frequencies_hz"] = (
            "F32", [len(pic.get("frequencies_hz", []))],
            [float(v) for v in pic.get("frequencies_hz", [])])
    melody = analysis.get("melody") or {}
    pitch = melody.get("pitch_hz") or []
    if pitch:
        tensors["melody_pitch_hz"] = ("F32", [len(pitch)],
                                      [float(v or 0) for v in pitch])
    timeline = analysis.get("timeline") or []
    if timeline and isinstance(timeline[0], dict):
        keys = [k for k in ("rms_db", "bass", "mid", "treble")
                if k in timeline[0]]
        if keys:
            tensors["timeline"] = ("F32", [len(timeline), len(keys)],
                                   [float(t.get(k) or 0) for t in timeline
                                    for k in keys])
    naming = analysis.get("naming") or {}
    windows = (naming.get("timeline") or {}).get("windows") or []
    vocab = sorted({w.get("name", "") for w in windows})
    if windows:
        tensors["naming_label_ids"] = (
            "I64", [len(windows)],
            [vocab.index(w.get("name", "")) for w in windows])
    source_schema = str(analysis.get("schema_version") or SCHEMA_V2)
    historical = source_schema == SCHEMA_V1
    if historical:
        # Preserve the stored v1 slots/names exactly; do not
        # fabricate a mask or fixed-8 v2 semantics for them.
        confidence = analysis.get("confidence") or {}
        conf_names = sorted(confidence) if isinstance(confidence, dict) else []
        if conf_names:
            hist_values = []
            for key in conf_names:
                entry = confidence.get(key)
                raw = entry.get("confidence") if isinstance(entry, dict) else None
                if isinstance(raw, bool) or not isinstance(raw, (int, float)) \
                        or not math.isfinite(float(raw)):
                    raise ValueError(
                        f"historical v1 confidence[{key!r}] must be numeric, got {raw!r}")
                hist_values.append(float(raw))
            tensors["confidence"] = ("F32", [len(conf_names)], hist_values)
        conf_values = mask_values = None
        naming_run = isinstance(analysis.get("naming"), dict) and bool(analysis.get("naming"))
        naming_content_unknown = False
    else:
        conf_names = list(CONFIDENCE_NAMES)
        conf_values, mask_values, naming_run, naming_content_unknown = \
            _encode_confidence(analysis)
        tensors["confidence"] = ("F32", [8], conf_values)
        tensors["confidence_unknown_mask"] = ("F32", [8], mask_values)
    stereo = (analysis.get("stereo") or {}).get("windows") or []
    if stereo:
        keys = [k for k in ("balance", "correlation", "width_side_share",
                            "centroid_full_hz") if k in stereo[0]]
        tensors["stereo"] = ("F32", [len(stereo), len(keys)],
                             [float(w.get(k) or 0) for w in stereo for k in keys])
    fingerprint = analysis.get("fingerprint") or {}
    harmonics = fingerprint.get("harmonics_rel") or []
    if harmonics:
        tensors["fingerprint_harmonics"] = (
            "F32", [len(harmonics)], [float(v) for v in harmonics])
    construction, frames = _construction_tensors(left, right)
    tensors.update(construction)
    metadata = {
        "format": ML_FORMAT_V2 if historical else ML_FORMAT_V3,
        "spec": "docs/ml-format.md",
        "sample_rate": SR, "frame": FRAME, "hop": HOP, "top_k": TOP_K,
        "residual_bands": RESIDUAL_BANDS, "channels": 2,
        "duration_sec": round(min(len(left), len(right)) / SR, 3),
        "construction_frames": frames,
        "amp_db_min": AMP_DB_MIN, "amp_db_max": AMP_DB_MAX,
        "neighbour_scale": NEIGHBOUR_SCALE,
        "neighbour_order": "left_re,left_im,right_re,right_im",
        "naming_vocab_json": json.dumps(vocab),
        "confidence_names_json": json.dumps(conf_names),
        "source_schema_version": source_schema,
        "schema_version": source_schema,
        "proof_state_schema": PROOF_STATE_SCHEMA,
        "confidence_unknown_mask": (
            "absent-historical-v1" if historical else
            "confidence_unknown_mask F32[8]; 1=null/absent/not-run, "
            "0=numeric (including measured 0.0)"),
        "confidence_mask_state": (
            "unknown-historical-v1" if historical else "present"),
        "naming_run": "true" if naming_run else "false",
        "naming_content_unknown": (
            "true" if naming_content_unknown else "false"),
        "historical_v1": "true" if historical else "false",
        "quantization_discards": "partial amplitude 8-bit log dB, phase "
        "8-bit, top-16 peaks/frame/channel, neighbour ratios I8 scale 64, "
        "residual 24 log bands; rebuild is construction/enhancement, "
        "not waveform identity",
        "judgement": "owner ear is the final bar",
    }
    metadata.update(_proof_metadata_for_ml(historical))
    return tensors, metadata


def ml_export_file(analysis: dict, left, right, out_path: str) -> dict:
    tensors, metadata = ml_tensors(analysis, left, right)
    size = write_safetensors(out_path, tensors, metadata)
    duration = float(metadata["duration_sec"]) or 1
    return {
        "method": "ML export ministry: safetensors-compatible tensors "
                  "+ compact quantized construction partials v2 "
                  "(top-16 + neighbour ratios), spec "
                  "docs/ml-format.md, pure Python",
        "ml_file": str(out_path), "file_bytes": size,
        "kb_per_sec": round(size / duration / 1000, 1),
        "tensors": {k: {"dtype": v[0], "shape": v[1]}
                    for k, v in tensors.items()},
        "quantization_discards": metadata["quantization_discards"],
        "format": metadata["format"],
        "source_schema_version": metadata["source_schema_version"],
        "proof_state_schema": metadata["proof_state_schema"],
        "confidence_names": json.loads(metadata["confidence_names_json"]),
        "confidence_mask_state": metadata["confidence_mask_state"],
        "naming_run": metadata["naming_run"] == "true",
        "historical_v1": metadata["historical_v1"] == "true",
        "proof_state": _proof_metadata_for_ml(
            metadata["historical_v1"] == "true"),
    }


def ml_export_audio_file(analysis, audio_path, out_prefix, max_seconds=None):
    from ministries.partials import _decode_stereo
    left, right = _decode_stereo(Path(audio_path).expanduser().resolve(),
                                 max_seconds)
    return ml_export_file(analysis, left, right, f"{out_prefix}-ml.ttml")
