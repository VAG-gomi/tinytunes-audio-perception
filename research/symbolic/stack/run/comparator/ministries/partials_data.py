"""Saved partials data ministry (.ttp file).

Information-gap 2 (owner, 2026-12-13): partials information
existed only during the run; only rebuilt audio came out.
This ministry saves the information itself so it can be
re-read, checked, and rebuilt later without the original.

Format: one JSON header line (readable: sample rate,
length, seed, gain, per-block frame choice and peak counts),
then a zlib-compressed binary body. Per 1 s block the
long/short frame choice is stored; per channel/frame the
peak bins, their complex values (peak-1..peak+1), and 48
residual band RMS levels. Decoding regenerates residual as
shaped noise from the stored levels and seed, crossfades
blocks, applies the stored gain. Version 2 (owner,
2026-12-13) quantizes values: peak loudness and phase as
one byte each, neighbours as ratio bytes, band levels as
log bytes — measured 3.4x smaller (516 -> 154 KB/s on
Weight segment) with SNR unchanged. Version 1 files still
decode. Pure Python.
"""
from __future__ import annotations

import json
import math
import random
import struct
import zlib
from array import array
from pathlib import Path

from ministries.partials import (
    ADAPTIVE_BLOCK, ADAPTIVE_CONTEXT, ADAPTIVE_XFADE, RESIDUAL_BANDS,
    SEED, SHORT_FRAME, SHORT_HOP, SHORT_TOP_K, STEREO_FMAX, STEREO_FMIN,
    STEREO_FRAME, STEREO_HOP, STEREO_SR, STEREO_TOP_K, _band_ids,
    _decode_stereo, _gauss_table, _write_stereo_float_wav,
)
from ministries.split import _fft

CONFIGS = {
    "long": (STEREO_FRAME, STEREO_HOP, STEREO_TOP_K),
    "short": (SHORT_FRAME, SHORT_HOP, SHORT_TOP_K),
}


def _window(frame: int) -> list[float]:
    return [0.5 - 0.5 * math.cos(2 * math.pi * i / (frame - 1))
            for i in range(frame)]


def encode_channel(samples, frame, hop, top_k):
    """Frames of (peak bins, complex values +-1, band RMS)."""
    bins = frame // 2 + 1
    window = _window(frame)
    band_ids = _band_ids(frame)
    lo_bin = int(STEREO_FMIN * frame / STEREO_SR)
    hi_bin = int(STEREO_FMAX * frame / STEREO_SR)
    padded = [0.0] * frame + list(samples) + [0.0] * frame
    frames = []
    for s in range(0, len(padded) - frame + 1, hop):
        spec = _fft([complex(padded[s + i] * window[i], 0.0)
                     for i in range(frame)])
        mag = [abs(spec[b]) for b in range(bins)]
        peaks = [b for b in range(max(1, lo_bin), min(bins - 1, hi_bin))
                 if mag[b] > mag[b - 1] and mag[b] >= mag[b + 1]
                 and mag[b] > 0]
        peaks.sort(key=lambda b: -mag[b])
        peaks = sorted(peaks[:top_k])
        keep = bytearray(bins)
        for b in peaks:
            keep[b] = 1
            keep[b - 1] = 1
            if b < bins - 1:
                keep[b + 1] = 1
        resid_power = [0.0] * RESIDUAL_BANDS
        resid_count = [0] * RESIDUAL_BANDS
        for b in range(bins):
            if not keep[b]:
                band = band_ids[b]
                resid_power[band] += mag[b] * mag[b]
                resid_count[band] += 1
        band_rms = [math.sqrt(resid_power[i] / resid_count[i])
                    if resid_count[i] else 0.0
                    for i in range(RESIDUAL_BANDS)]
        values = []
        for b in peaks:
            values.extend((spec[b - 1], spec[b], spec[b + 1]))
        frames.append((peaks, values, band_rms))
    return frames


def decode_channel(frames, n, frame, hop, seed):
    bins = frame // 2 + 1
    window = _window(frame)
    w2 = [w * w for w in window]
    band_ids = _band_ids(frame)
    table = _gauss_table()
    table_len = len(table)
    table_pos = random.Random(seed).randrange(table_len)
    padded_len = n + 2 * frame
    out = [0.0] * (padded_len + frame)
    norm = [0.0] * (padded_len + frame)
    starts = list(range(0, padded_len - frame + 1, hop))
    for (peaks, values, band_rms), s in zip(frames, starts):
        keep = bytearray(bins)
        for b in peaks:
            keep[b] = 1
            keep[b - 1] = 1
            if b < bins - 1:
                keep[b + 1] = 1
        resid_count = [0] * RESIDUAL_BANDS
        for b in range(bins):
            if not keep[b]:
                resid_count[band_ids[b]] += 1
        noise_spec = [0j] * bins
        noise_power = [0.0] * RESIDUAL_BANDS
        for b in range(bins):
            if not keep[b]:
                value = complex(table[table_pos],
                                table[(table_pos + 1) % table_len])
                table_pos = (table_pos + 2) % table_len
                noise_spec[b] = value
                noise_power[band_ids[b]] += abs(value) ** 2
        scale = [band_rms[i] / math.sqrt(noise_power[i] / resid_count[i])
                 if resid_count[i] and noise_power[i] > 0 else 0.0
                 for i in range(RESIDUAL_BANDS)]
        out_spec = [0j] * frame
        for b in range(bins):
            if not keep[b]:
                value = noise_spec[b] * scale[band_ids[b]]
                out_spec[b] = value
                if 0 < b < frame // 2:
                    out_spec[frame - b] = value.conjugate()
        for i, b in enumerate(peaks):
            for j, bin_index in enumerate((b - 1, b, b + 1)):
                value = values[3 * i + j]
                out_spec[bin_index] = value
                if 0 < bin_index < frame // 2:
                    out_spec[frame - bin_index] = value.conjugate()
        seg = _fft(out_spec, invert=True)
        for i in range(frame):
            out[s + i] += seg[i].real * window[i]
            norm[s + i] += w2[i]
    return [out[i] / norm[i] if norm[i] > 1e-8 else 0.0
            for i in range(frame, frame + n)]


def encode_partials(left, right, seed: int = SEED) -> dict:
    """Adaptive encode: lower-error frame choice per 1 s block."""
    n = len(left)
    blocks = []
    for index, start in enumerate(range(0, n, ADAPTIVE_BLOCK)):
        lo = max(0, start - ADAPTIVE_CONTEXT)
        hi = min(n, start + ADAPTIVE_BLOCK + ADAPTIVE_CONTEXT)
        keep = min(ADAPTIVE_BLOCK, n - start)
        body = start - lo
        best = None
        for name, (frame, hop, top_k) in CONFIGS.items():
            frames_l = encode_channel(left[lo:hi], frame, hop, top_k)
            frames_r = encode_channel(right[lo:hi], frame, hop, top_k)
            rec_l = decode_channel(frames_l, hi - lo, frame, hop,
                                   seed + index)
            rec_r = decode_channel(frames_r, hi - lo, frame, hop,
                                   seed + index + 999)
            err = sum((left[start + i] - rec_l[body + i]) ** 2
                      + (right[start + i] - rec_r[body + i]) ** 2
                      for i in range(keep))
            if best is None or err < best[0]:
                best = (err, name, lo, hi, frames_l, frames_r)
        blocks.append(best[1:])
    data = {"n": n, "seed": seed, "blocks": blocks}
    rec_l, rec_r = decode_partials(data)
    in_power = sum(v * v for v in left) + sum(v * v for v in right)
    out_power = sum(v * v for v in rec_l) + sum(v * v for v in rec_r)
    data["gain"] = math.sqrt(in_power / out_power) if out_power > 0 else 1.0
    return data


def decode_partials(data: dict):
    n = data["n"]
    seed = data.get("seed", SEED)
    out_left = [0.0] * n
    out_right = [0.0] * n
    weight = [0.0] * n
    for index, (name, lo, hi, frames_l, frames_r) in enumerate(data["blocks"]):
        frame, hop, _top_k = CONFIGS[name]
        start = index * ADAPTIVE_BLOCK
        keep = min(ADAPTIVE_BLOCK, n - start)
        body = start - lo
        rec_l = decode_channel(frames_l, hi - lo, frame, hop, seed + index)
        rec_r = decode_channel(frames_r, hi - lo, frame, hop,
                               seed + index + 999)
        for i in range(keep):
            w = 1.0
            if start > 0 and i < ADAPTIVE_XFADE:
                w *= 0.5 - 0.5 * math.cos(math.pi * i / ADAPTIVE_XFADE)
            if start + ADAPTIVE_BLOCK < n and i >= keep - ADAPTIVE_XFADE:
                j = i - (keep - ADAPTIVE_XFADE)
                w *= 0.5 + 0.5 * math.cos(math.pi * j / ADAPTIVE_XFADE)
            out_left[start + i] += rec_l[body + i] * w
            out_right[start + i] += rec_r[body + i] * w
            weight[start + i] += w
    gain = data.get("gain", 1.0)
    return ([out_left[i] / weight[i] * gain if weight[i] > 1e-8 else 0.0
             for i in range(n)],
            [out_right[i] / weight[i] * gain if weight[i] > 1e-8 else 0.0
             for i in range(n)])


def _quantize_byte(value_ratio: float) -> int:
    """Log-scale ratio in [1e-4, 1] to one byte."""
    if value_ratio <= 0:
        return 0
    scaled = (math.log10(value_ratio) + 4.0) / 4.0
    return max(0, min(255, round(255 * scaled)))


def _dequantize_byte(byte: int) -> float:
    return 10 ** (byte / 255 * 4.0 - 4.0)


def save_partials(data: dict, path) -> int:
    """Save as format v2 (quantized)."""
    header = {
        "format": "tinytunes-partials", "version": 2,
        "sample_rate": STEREO_SR, "n": data["n"],
        "seed": data.get("seed", SEED), "gain": data.get("gain", 1.0),
        "residual_bands": RESIDUAL_BANDS,
        "blocks": [
            {"frame": name, "lo": lo, "hi": hi,
             "peaks_l": [len(f[0]) for f in frames_l],
             "peaks_r": [len(f[0]) for f in frames_r]}
            for name, lo, hi, frames_l, frames_r in data["blocks"]],
    }
    body = bytearray()
    for _name, _lo, _hi, frames_l, frames_r in data["blocks"]:
        for frames in (frames_l, frames_r):
            for peaks, values, band_rms in frames:
                peak_values = values[1::3]
                amps = [abs(v) for v in peak_values]
                frame_max = max(amps) if amps else 1.0
                body += struct.pack("<f", frame_max)
                body += struct.pack(f"<{len(peaks)}h", *peaks)
                for amp in amps:
                    body.append(_quantize_byte(amp / frame_max
                                               if frame_max else 0.0))
                for value in peak_values:
                    phase = math.atan2(value.imag, value.real)
                    body.append(max(0, min(255, round(
                        (phase + math.pi) / (2 * math.pi) * 255))))
                for i in range(len(peaks)):
                    for j in (0, 2):
                        ratio = values[3 * i + j] / (
                            peak_values[i] if peak_values[i] else 1.0)
                        body += struct.pack(
                            "<bb",
                            max(-127, min(127, round(ratio.real * 64))),
                            max(-127, min(127, round(ratio.imag * 64))))
                band_max = max(band_rms) if band_rms else 1.0
                body += struct.pack("<f", band_max)
                for level in band_rms:
                    body.append(_quantize_byte(level / band_max
                                               if band_max else 0.0))
    blob = zlib.compress(bytes(body), 9)
    with open(path, "wb") as fh:
        fh.write((json.dumps(header) + "\n").encode("utf-8"))
        fh.write(blob)
    return Path(path).stat().st_size


def _load_v1(header, body):
    offset = 0
    blocks = []
    for block in header["blocks"]:
        channels = []
        for side in ("l", "r"):
            frames = []
            for count in block[f"peaks_{side}"]:
                peaks = list(struct.unpack_from(f"<{count}h", body, offset))
                offset += 2 * count
                flat = array("f")
                flat.frombytes(body[offset:offset + 4 * count * 3 * 2])
                offset += 4 * count * 3 * 2
                values = [complex(flat[i], flat[i + 1])
                          for i in range(0, len(flat), 2)]
                band = array("f")
                band.frombytes(body[offset:offset + 4 * RESIDUAL_BANDS])
                offset += 4 * RESIDUAL_BANDS
                frames.append((peaks, values, list(band)))
            channels.append(frames)
        blocks.append((block["frame"], block["lo"], block["hi"],
                       channels[0], channels[1]))
    return blocks


def _load_v2(header, body):
    offset = 0
    blocks = []
    for block in header["blocks"]:
        channels = []
        for side in ("l", "r"):
            frames = []
            for count in block[f"peaks_{side}"]:
                frame_max = struct.unpack_from("<f", body, offset)[0]
                offset += 4
                peaks = list(struct.unpack_from(f"<{count}h", body, offset))
                offset += 2 * count
                amps = [frame_max * _dequantize_byte(body[offset + i])
                        for i in range(count)]
                offset += count
                peak_values = []
                for i in range(count):
                    phase = body[offset + i] / 255 * 2 * math.pi - math.pi
                    peak_values.append(amps[i] * complex(
                        math.cos(phase), math.sin(phase)))
                offset += count
                values = [0j] * (3 * count)
                for i in range(count):
                    values[3 * i + 1] = peak_values[i]
                    for j in (0, 2):
                        real, imag = struct.unpack_from("<bb", body, offset)
                        offset += 2
                        values[3 * i + j] = peak_values[i] * complex(
                            real / 64, imag / 64)
                band_max = struct.unpack_from("<f", body, offset)[0]
                offset += 4
                band = [band_max * _dequantize_byte(body[offset + i])
                        for i in range(RESIDUAL_BANDS)]
                offset += RESIDUAL_BANDS
                frames.append((peaks, values, band))
            channels.append(frames)
        blocks.append((block["frame"], block["lo"], block["hi"],
                       channels[0], channels[1]))
    return blocks


def load_partials(path) -> dict:
    with open(path, "rb") as fh:
        header = json.loads(fh.readline().decode("utf-8"))
        body = zlib.decompress(fh.read())
    if header.get("format") != "tinytunes-partials":
        raise ValueError("not a tinytunes-partials (.ttp) file")
    version = header.get("version", 1)
    blocks = _load_v2(header, body) if version >= 2 else _load_v1(header, body)
    return {"n": header["n"], "seed": header["seed"],
            "gain": header["gain"], "blocks": blocks}


def partials_data_audio_file(audio_path: str, out_prefix: str,
                             max_seconds: float | None = None) -> dict:
    """Encode a file to PREFIX-partials.ttp (saved information)."""
    path = Path(audio_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")
    left, right = _decode_stereo(path, max_seconds)
    data = encode_partials(left, right)
    ttp = Path(f"{out_prefix}-partials.ttp")
    size = save_partials(data, ttp)
    duration = len(left) / STEREO_SR
    return {
        "method": "saved partials data ministry: adaptive stereo "
                  "partials + residual band levels saved to .ttp "
                  "(JSON header + compressed binary), rebuildable "
                  "without the original, pure Python",
        "partials_data_file": str(ttp),
        "file_bytes": size,
        "kb_per_sec": round(size / duration / 1024, 1) if duration else None,
        "duration_sec": round(duration, 3),
        "blocks": len(data["blocks"]),
        "short_blocks": sum(1 for b in data["blocks"] if b[0] == "short"),
        "long_blocks": sum(1 for b in data["blocks"] if b[0] == "long"),
    }


def decode_partials_file(ttp_path: str, out_wav: str) -> dict:
    """Rebuild audio from a .ttp file only."""
    data = load_partials(ttp_path)
    left, right = decode_partials(data)
    _write_stereo_float_wav(Path(out_wav), left, right)
    return {
        "method": "decoded from saved partials data (.ttp) only; "
                  "residual regenerated from stored band levels",
        "partials_data_file": str(ttp_path),
        "wav": str(out_wav),
        "duration_sec": round(data["n"] / STEREO_SR, 3),
        "blocks": len(data["blocks"]),
    }
