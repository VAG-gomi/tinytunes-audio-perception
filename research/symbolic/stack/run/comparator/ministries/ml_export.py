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
    confidence = analysis.get("confidence") or {}
    conf_names = sorted(confidence)
    if conf_names:
        tensors["confidence"] = (
            "F32", [len(conf_names)],
            [float(confidence[k].get("confidence", 0)) for k in conf_names])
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
        "format": "tinytunes-ml/v2 safetensors-compatible",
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
        "quantization_discards": "partial amplitude 8-bit log dB, phase "
        "8-bit, top-16 peaks/frame/channel, neighbour ratios I8 scale 64, "
        "residual 24 log bands; rebuild is construction/enhancement, "
        "not waveform identity",
        "judgement": "owner ear is the final bar",
    }
    metadata.update(proof_state_metadata())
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
        "proof_state": proof_state_metadata(),
    }


def ml_export_audio_file(analysis, audio_path, out_prefix, max_seconds=None):
    from ministries.partials import _decode_stereo
    left, right = _decode_stereo(Path(audio_path).expanduser().resolve(),
                                 max_seconds)
    return ml_export_file(analysis, left, right, f"{out_prefix}-ml.ttml")
