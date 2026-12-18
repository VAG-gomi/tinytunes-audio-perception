"""Decoder ministry: TinyTunes' own 1% of FFmpeg (WAV + FLAC + MP3 + MP4/AAC).

Design: docs/own-decoder-design.md. An instruction machine in
QGRIM's logic (moved, not copied): OPEN / PROBE / DECODE /
RESAMPLE / REPORT, exact state, phase never discarded
silently, each instruction verifiable against FFmpeg.

Owned today: WAV (PCM 8/16/24/32-bit, float32/64), FLAC
(step 2, ministries/flac.py: prediction/Rice/decorrelation,
CRC-verified) and MP3 (step 3, ministries/mp3.py: MPEG
Layer III with bounds — intensity stereo / free format /
Layer I/II fall back honestly, never guessed), mono /
stereo / multi-channel. WAV/FLAC decode sample-identical
to FFmpeg at native rate/channels; MP3 is lossy and
labelled reconstructed (measured SNR 116-123 dB vs FFmpeg
in the judgement prototype). Header probe, anti-aliased
windowed-sinc resampling, clean WAV listening render
(volume 101% + limiter), and a discards report (honestly
empty for WAV/FLAC; real for MP3: bitrate, bandwidth,
joint/MS shares, reservoir, block types, encoder delay).
Other formats fall
back to FFmpeg behind the same contract; if FFmpeg is absent
and the format is unowned, the error says so honestly. The
JSON records which decoder produced the samples.
"""
from __future__ import annotations

import contextvars
import copy
import math
import shutil
import struct
import subprocess
import threading
from dataclasses import dataclass
from pathlib import Path

from ministries.flac import (
    FlacError, FlacInfo, decode_flac_channels, ints_to_floats,
    is_owned_flac, iter_flac_frames, parse_flac_header, probe_flac)
from ministries.flac import FlacStats as _FlacStats
from ministries.mp3 import (
    Mp3Error, Mp3FallbackError, Mp3Info, decode_mp3_native,
    is_owned_mp3, iter_mp3_native, scan_mp3)
from ministries.aac import (
    AacError, AacFallbackError, decode_aac_native, is_owned_aac,
    iter_aac_native)
from ministries.mp4 import Mp4Info, scan_mp4

DECODER_WAV = "tinytunes-wav"
DECODER_FLAC = "tinytunes-flac"
DECODER_MP3 = "tinytunes-mp3"
DECODER_AAC = "tinytunes-aac"
DECODER_FFMPEG = "ffmpeg"

__all__ = ["DECODER_WAV", "DECODER_FLAC", "DECODER_MP3", "DECODER_AAC",
           "DECODER_FFMPEG",
           "FlacError", "FlacInfo", "probe_flac", "is_owned_flac",
           "Mp3Error", "Mp3FallbackError", "Mp3Info", "scan_mp3",
           "is_owned_mp3", "decode_mp3_native", "mp3_probe_report",
           "AacError", "AacFallbackError", "Mp4Info", "scan_mp4",
           "is_owned_aac", "decode_aac_native", "aac_probe_report",
           "aac_fallback_report",
           "decode_flac_native", "decode_audio", "probe_report",
           "SharedDecodeCache", "shared_decode_cache",
           "active_decode_cache", "decode_plan",
           "is_owned_wav", "probe_wav", "decode_wav_native",
           "iter_mono_windows", "render_listening_wav",
           "resample_channel", "StreamingResampler", "write_wav",
           "sanitize_samples", "SanitizeStats", "SANITIZE_CLAMP",
           "AntiphaseTracker"]


class UnsupportedWavError(ValueError):
    """WAV container whose codec step 1 does not own (fallback)."""


@dataclass
class WavInfo:
    format_tag: int          # 1 = PCM integer, 3 = IEEE float
    channels: int
    sample_rate: int
    bits_per_sample: int
    data_offset: int
    data_bytes: int
    frames: int

    @property
    def duration_sec(self) -> float:
        return self.frames / self.sample_rate if self.sample_rate else 0.0

    @property
    def format_name(self) -> str:
        kind = "float" if self.format_tag == 3 else "pcm"
        return f"wav-{kind}{self.bits_per_sample}"


# ---------------------------------------------------------------- SANITIZE
# Bug hunt B2/B8 (2026-12-14): float WAV can carry NaN/Inf or
# extreme magnitudes (1e30 read as 600 dB RMS; NaN crashed
# statistics.pstdev downstream). Sanitising is a named bound,
# never silent: non-finite samples become 0.0, magnitudes above
# SANITIZE_CLAMP (full scale +12 dB headroom, so legit hot
# float masters pass untouched) clamp to the bound, and the
# counts land in the REPORT discards as kind
# "sample-sanitisation" whenever either fired.
SANITIZE_CLAMP = 4.0


class SanitizeStats:
    """Running counts for sample sanitisation (see above)."""

    def __init__(self) -> None:
        self.nonfinite = 0
        self.clamped = 0
        self.total = 0

    def discard(self) -> dict | None:
        if not (self.nonfinite or self.clamped):
            return None
        return {
            "kind": "sample-sanitisation",
            "detail": (
                f"{self.nonfinite} non-finite sample(s) replaced "
                f"with 0.0 and {self.clamped} extreme sample(s) "
                f"clamped to +/-{SANITIZE_CLAMP} of "
                f"{self.total} decoded sample(s); the stored "
                "values were not analysable audio and are not "
                "reported as heard"),
            "nonfinite_replaced": self.nonfinite,
            "extreme_clamped": self.clamped,
            "clamp_bound": SANITIZE_CLAMP,
            "total_samples": self.total,
        }


def sanitize_samples(samples: list[float],
                     stats: SanitizeStats | None = None
                     ) -> list[float]:
    """Finite, bounded copy; identity (same list) when clean."""
    bad = False
    for v in samples:
        if not math.isfinite(v) or v > SANITIZE_CLAMP \
                or v < -SANITIZE_CLAMP:
            bad = True
            break
    if stats is not None:
        stats.total += len(samples)
    if not bad:
        return samples
    out = []
    for v in samples:
        if not math.isfinite(v):
            out.append(0.0)
            if stats is not None:
                stats.nonfinite += 1
        elif v > SANITIZE_CLAMP:
            out.append(SANITIZE_CLAMP)
            if stats is not None:
                stats.clamped += 1
        elif v < -SANITIZE_CLAMP:
            out.append(-SANITIZE_CLAMP)
            if stats is not None:
                stats.clamped += 1
        else:
            out.append(v)
    return out


def _set_sanitize_discard(report: dict,
                          stats: SanitizeStats) -> None:
    """Insert/replace the sanitisation discard in a report
    being finalised in place (streaming windows)."""
    entry = stats.discard()
    discards = [d for d in (report.get("discards") or [])
                if d.get("kind") != "sample-sanitisation"]
    if entry is not None:
        discards.append(entry)
    report["discards"] = discards


class AntiphaseTracker:
    """G8/B4: stereo channels in antiphase cancel in the mono
    downmix; the core then hears silence that is not silence.
    Accumulates channel energies/correlation over native
    stereo chunks so the mono REPORT can name the bound
    (discard kind "stereo-cancellation") instead of the
    content being named noise/silence with no warning."""

    def __init__(self) -> None:
        self.n = 0
        self.sum_l2 = 0.0
        self.sum_r2 = 0.0
        self.sum_lr = 0.0

    def add_channels(self, left: list[float],
                     right: list[float]) -> None:
        for a, b in zip(left, right):
            self.sum_l2 += a * a
            self.sum_r2 += b * b
            self.sum_lr += a * b
        self.n += min(len(left), len(right))

    def add_interleaved(self, samples: list[float],
                        channels: int) -> None:
        if channels != 2:
            return
        self.add_channels(samples[0::2], samples[1::2])

    def discard(self) -> dict | None:
        if self.n < 1024:
            return None
        rms_l = math.sqrt(self.sum_l2 / self.n)
        rms_r = math.sqrt(self.sum_r2 / self.n)
        # Both channels must actually sound (above -60 dBFS)
        # and correlate near -1: mono cancellation, not quiet.
        if rms_l < 1e-3 or rms_r < 1e-3:
            return None
        corr = (self.sum_lr / self.n) / (rms_l * rms_r)
        if corr > -0.9:
            return None
        mono_rms = math.sqrt(max(
            0.0, (self.sum_l2 + self.sum_r2 + 2.0 * self.sum_lr)
            / self.n)) / math.sqrt(2.0)
        return {
            "kind": "stereo-cancellation",
            "detail": (
                f"stereo channels are in antiphase "
                f"(correlation {corr:.3f}); the mono downmix "
                f"cancels to {20.0 * math.log10(max(mono_rms, 1e-7)):.1f} dB "
                f"RMS while each channel sounds at "
                f"{20.0 * math.log10(rms_l):.1f}/"
                f"{20.0 * math.log10(rms_r):.1f} dB RMS: mono "
                "hearing of this file is UNKNOWN, not silence"),
            "correlation": round(corr, 4),
            "left_rms_db": round(20.0 * math.log10(rms_l), 2),
            "right_rms_db": round(20.0 * math.log10(rms_r), 2),
            "mono_rms_db": round(
                20.0 * math.log10(max(mono_rms, 1e-7)), 2),
        }


def _set_antiphase_discard(report: dict,
                           tracker: AntiphaseTracker) -> None:
    entry = tracker.discard()
    discards = [d for d in (report.get("discards") or [])
                if d.get("kind") != "stereo-cancellation"]
    if entry is not None:
        discards.append(entry)
    report["discards"] = discards


# ---------------------------------------------------------------- OPEN/PROBE

def _parse_wav_header(fh) -> WavInfo:
    head = fh.read(12)
    if len(head) < 12 or head[0:4] not in (b"RIFF", b"RF64") or head[8:12] != b"WAVE":
        raise UnsupportedWavError("not a WAV file")
    fmt = None
    data_offset = data_bytes = None
    ds64_data_bytes = None
    while True:
        chunk_head = fh.read(8)
        if len(chunk_head) < 8:
            break
        chunk_id = chunk_head[0:4]
        chunk_size = struct.unpack("<I", chunk_head[4:8])[0]
        body_start = fh.tell()
        if chunk_id == b"ds64" and chunk_size >= 28:
            body = fh.read(min(chunk_size, 28))
            ds64_data_bytes = struct.unpack("<Q", body[8:16])[0]
        elif chunk_id == b"fmt " and chunk_size >= 16:
            body = fh.read(min(chunk_size, 40))
            tag, channels, rate, _br, _ba, bits = struct.unpack(
                "<HHIIHH", body[:16])
            if tag == 0xFFFE and len(body) >= 40:
                # WAVE_FORMAT_EXTENSIBLE: subformat GUID first word
                tag = struct.unpack("<H", body[24:26])[0]
            fmt = (tag, channels, rate, bits)
        elif chunk_id == b"data":
            data_offset = body_start
            data_bytes = chunk_size
            if data_bytes == 0xFFFFFFFF and ds64_data_bytes is not None:
                data_bytes = ds64_data_bytes
            break
        fh.seek(body_start + chunk_size + (chunk_size & 1))
    if fmt is None or data_offset is None:
        raise UnsupportedWavError("WAV file missing fmt/data chunk")
    tag, channels, rate, bits = fmt
    if tag not in (1, 3):
        raise UnsupportedWavError(
            f"WAV codec tag {tag} is not owned yet (PCM/float only)")
    if tag == 1 and bits not in (8, 16, 24, 32):
        raise UnsupportedWavError(f"PCM{bits} WAV is not owned yet")
    if tag == 3 and bits not in (32, 64):
        raise UnsupportedWavError(f"float{bits} WAV is not owned yet")
    if channels < 1 or rate < 1:
        raise UnsupportedWavError("WAV header has no channels/rate")
    frame_bytes = channels * (bits // 8)
    # Clamp to what the file actually holds (truncated data chunk).
    fh.seek(0, 2)
    available = max(0, fh.tell() - data_offset)
    data_bytes = min(data_bytes, available)
    frames = data_bytes // frame_bytes
    return WavInfo(tag, channels, rate, bits, data_offset,
                   frames * frame_bytes, frames)


def probe_wav(path: Path) -> WavInfo:
    with open(path, "rb") as fh:
        return _parse_wav_header(fh)


def is_owned_wav(path: Path) -> WavInfo | None:
    """WavInfo if step 1 owns this file, else None (use fallback)."""
    try:
        with open(path, "rb") as fh:
            magic = fh.read(4)
            if magic not in (b"RIFF", b"RF64"):
                return None
            fh.seek(0)
            return _parse_wav_header(fh)
    except (OSError, UnsupportedWavError):
        return None


def flac_probe_report(path: Path, stats=None) -> dict:
    """PROBE + REPORT for owned FLAC; discards honestly empty,
    prediction structure reported when decode stats exist."""
    info = probe_flac(path)
    report = {
        "decoder": DECODER_FLAC,
        "format": info.format_name,
        "sample_rate_hz": info.sample_rate,
        "channels": info.channels,
        "bits_per_sample": info.bits_per_sample,
        # STREAMINFO total may be 0 = unknown; say so, not 0.0.
        "duration_sec": (round(info.duration_sec, 6)
                         if info.total_samples else None),
        "discards": [],
        "exactness": "exact: FLAC is lossless; decoded samples "
                     "are the stored samples, CRC-verified",
    }
    if stats is not None:
        report["prediction"] = stats.report()
    return report


def decode_flac_native(path: Path, info: FlacInfo | None = None,
                       max_seconds: float | None = None
                       ) -> list[float]:
    """DECODE FLAC at native rate/channels, interleaved floats."""
    chan, info, _stats = decode_flac_channels(path, info, max_seconds)
    floats = ints_to_floats(chan, info.bits_per_sample)
    samples = [0.0] * (len(floats[0]) * info.channels)
    for c in range(info.channels):
        samples[c::info.channels] = floats[c]
    return samples


def mp3_discards(info: Mp3Info, stats=None) -> list:
    """REPORT: what the MP3 format/encoder threw away or
    decided — information FFmpeg decode does not report."""
    frames = max(1, info.frames)
    if info.bitrate_mode == "CBR":
        br = next(iter(info.bitrates_kbps), 0)
        bitrate_detail = f"CBR {br} kbps"
    else:
        lo, hi = min(info.bitrates_kbps), max(info.bitrates_kbps)
        bitrate_detail = f"VBR {lo}-{hi} kbps"
    discards = [{
        "kind": "bitrate",
        "detail": bitrate_detail,
        "histogram_kbps": {str(k): info.bitrates_kbps[k]
                           for k in sorted(info.bitrates_kbps)},
    }]
    if info.joint_frames:
        discards.append({
            "kind": "joint-stereo",
            "detail": "encoder shared stereo information: "
                      f"{info.joint_frames / frames:.1%} joint "
                      f"frames, {info.ms_frames / frames:.1%} "
                      "mid/side frames, "
                      f"{info.intensity_frames / frames:.1%} "
                      "intensity frames",
            "joint_frame_share": round(info.joint_frames / frames, 4),
            "ms_frame_share": round(info.ms_frames / frames, 4),
            "intensity_frame_share":
                round(info.intensity_frames / frames, 4),
        })
    if info.encoder_delay is not None:
        discards.append({
            "kind": "encoder-delay",
            "detail": "Xing/LAME tag: encoder delay "
                      f"{info.encoder_delay} + padding "
                      f"{info.encoder_padding} samples/channel; "
                      f"trimmed {info.delay_trim_samples} at "
                      "start (Xing frame + delay + 529 decoder "
                      "delay) to align with FFmpeg",
            "encoder_delay_samples": info.encoder_delay,
            "encoder_padding_samples": info.encoder_padding,
            "trimmed_start_samples": info.delay_trim_samples,
        })
    else:
        discards.append({
            "kind": "encoder-delay",
            "detail": "no Xing/LAME delay tag: encoder/decoder "
                      "delay not trimmed; output may be offset "
                      "by the encoder delay (unknown, stated "
                      "not guessed)"
                      + ("; Xing frame skipped"
                         if info.xing_present else ""),
            "encoder_delay_samples": None,
            "trimmed_start_samples": info.delay_trim_samples,
        })
    if stats is not None:
        rep = stats.report(info)
        bw = rep["bandwidth_estimate_hz"]
        discards.append({
            "kind": "encoder-bandwidth",
            "detail": "highest spectral content p95 "
                      f"{bw['p95']} Hz of {bw['nyquist']} Hz "
                      "Nyquist; content above the encoder "
                      "lowpass was discarded",
            "bandwidth_p50_hz": bw["p50"],
            "bandwidth_p95_hz": bw["p95"],
            "nyquist_hz": bw["nyquist"],
        })
        discards.append({
            "kind": "reservoir-and-blocks",
            "detail": "encoder borrowed "
                      f"{rep['reservoir']['mean_bytes_borrowed']} "
                      "bytes/frame mean from previous frames "
                      "(bit reservoir); block types "
                      + ", ".join(
                          f"{k} {v['share']:.1%}"
                          for k, v in rep["block_types"].items()),
            "reservoir": rep["reservoir"],
            "block_types": rep["block_types"],
        })
    return discards


def mp3_probe_report(path: Path, info: Mp3Info | None = None,
                     stats=None) -> dict:
    """PROBE + REPORT for owned MP3; discards real (lossy)."""
    info = info or scan_mp3(path)
    if info is None:
        raise Mp3Error("not an MP3 stream")
    report = {
        "decoder": DECODER_MP3,
        "format": info.format_name,
        "sample_rate_hz": info.sample_rate,
        "channels": info.channels,
        "bits_per_sample": None,
        "duration_sec": round(info.duration_sec, 6),
        "frames": info.frames,
        "discards": mp3_discards(info, stats),
        "exactness": "lossy: samples reconstructed from MP3 "
                     "frames, not the stored original; "
                     "judgement prototype measured SNR "
                     "116-123 dB vs FFmpeg (float-rounding "
                     "level); CRC counted, not verified",
    }
    if stats is not None:
        report["mp3"] = stats.report(info)
    return report


def mp3_fallback_report(info: Mp3Info) -> dict:
    """Honest fallback record: FFmpeg decodes, reason named."""
    return {
        "decoder": DECODER_FFMPEG,
        "format": info.format_name,
        "sample_rate_hz": info.sample_rate,
        "channels": info.channels,
        "duration_sec": round(info.duration_sec, 6),
        "discards": [{
            "kind": "owned-decoder-fallback",
            "detail": info.fallback_reason
                      + "; decoded by FFmpeg fallback, "
                        "named here, never guessed",
        }],
        "exactness": "ffmpeg decode (owned MP3 bound); "
                     "discards beyond the fallback reason "
                     "not reported by ffmpeg",
        "fallback_reason": info.fallback_reason,
    }


def aac_discards(info: Mp4Info, stats=None) -> list:
    """REPORT: what the AAC encoder threw away or decided."""
    discards = []
    if info.bitrate_bps:
        discards.append({
            "kind": "bitrate",
            "detail": f"AAC-LC {info.bitrate_bps / 1000:.0f} kbps "
                      f"{info.channels}ch {info.sample_rate} Hz "
                      "in MP4 container (owned demux)",
            "bitrate_bps": info.bitrate_bps,
            "max_bitrate_bps": info.max_bitrate_bps,
        })
    if stats is not None:
        rep = stats.report(info)
        discards.append({
            "kind": "encoder-bandwidth",
            "detail": "highest scalefactor band used reaches "
                      f"{rep['bandwidth_hz_max']} Hz of "
                      f"{info.sample_rate // 2} Hz Nyquist; "
                      "content above the encoder lowpass was "
                      "discarded",
            "bandwidth_hz_max": rep["bandwidth_hz_max"],
            "nyquist_hz": info.sample_rate // 2,
        })
        discards.append({
            "kind": "aac-tools",
            "detail": "window sequences "
                      + ", ".join(f"{k} {v}" for k, v in
                                  rep["window_sequences"].items())
                      + f"; M/S bands {rep['ms_bands']}, "
                      f"intensity bands {rep['intensity_bands']}, "
                      f"PNS noise bands {rep['noise_bands_pns']}, "
                      f"TNS frames {rep['tns_frames']}, "
                      f"pulse frames {rep['pulse_frames']}",
            **rep,
        })
    if info.edit_offset_samples:
        discards.append({
            "kind": "encoder-delay",
            "detail": "MP4 edit list priming offset "
                      f"{info.edit_offset_samples} samples/channel "
                      "trimmed at start",
            "trimmed_start_samples": info.edit_offset_samples,
        })
    return discards


def aac_probe_report(path: Path, info: Mp4Info | None = None,
                     stats=None) -> dict:
    """PROBE + REPORT for owned MP4/AAC-LC; discards real."""
    info = info or scan_mp4(path)
    if info is None:
        raise AacError("not an MP4/AAC file")
    report = {
        "decoder": DECODER_AAC,
        "format": info.format_name,
        "sample_rate_hz": info.sample_rate,
        "channels": info.channels,
        "bits_per_sample": None,
        "duration_sec": round(info.duration_sec, 6),
        "frames": info.frames,
        "discards": aac_discards(info, stats),
        "exactness": "lossy: samples reconstructed from AAC-LC "
                     "frames in an owned MP4 demux, not the "
                     "stored original",
    }
    if stats is not None:
        report["aac"] = stats.report(info)
    return report


def aac_fallback_report(info: Mp4Info) -> dict:
    """Honest fallback record: FFmpeg decodes, reason named."""
    return {
        "decoder": DECODER_FFMPEG,
        "format": info.format_name,
        "sample_rate_hz": info.sample_rate,
        "channels": info.channels,
        "duration_sec": round(info.duration_sec, 6),
        "discards": [{
            "kind": "owned-decoder-fallback",
            "detail": info.fallback_reason
                      + "; decoded by FFmpeg fallback, "
                        "named here, never guessed",
        }],
        "exactness": "ffmpeg decode (owned MP4/AAC bound); "
                     "discards beyond the fallback reason "
                     "not reported by ffmpeg",
        "fallback_reason": info.fallback_reason,
    }


def probe_report(path: Path) -> dict:
    """PROBE + REPORT for an owned WAV, FLAC, MP3 or MP4/AAC file."""
    aac_info = is_owned_aac(path)
    if aac_info is not None:
        return aac_probe_report(path, aac_info)
    mp3_info = is_owned_mp3(path)
    if mp3_info is not None:
        return mp3_probe_report(path, mp3_info)
    if is_owned_flac(path) is not None:
        return flac_probe_report(path)
    info = probe_wav(path)
    return {
        "decoder": DECODER_WAV,
        "format": info.format_name,
        "sample_rate_hz": info.sample_rate,
        "channels": info.channels,
        "bits_per_sample": info.bits_per_sample,
        "duration_sec": round(info.duration_sec, 6),
        "discards": [],
        "exactness": "exact: WAV stores the samples themselves; "
                     "nothing was discarded by the format",
    }


# ---------------------------------------------------------------- DECODE

def _decode_block(data: bytes, info: WavInfo,
                  stats: SanitizeStats | None = None) -> list[float]:
    """Interleaved float samples, scaled exactly as FFmpeg scales.
    Float samples are sanitised (B2/B8: NaN/Inf -> 0.0, extreme
    magnitudes clamped, counted in stats when given); integer
    PCM is bounded by construction and untouched."""
    bits, tag = info.bits_per_sample, info.format_tag
    if tag == 3:
        code = "f" if bits == 32 else "d"
        count = len(data) // (bits // 8)
        return sanitize_samples(
            list(struct.unpack(f"<{count}{code}",
                               data[:count * (bits // 8)])), stats)
    if bits == 8:  # unsigned
        return [(b - 128) / 128.0 for b in data]
    if bits == 16:
        count = len(data) // 2
        return [v / 32768.0 for v in
                struct.unpack(f"<{count}h", data[:count * 2])]
    if bits == 32:
        count = len(data) // 4
        return [v / 2147483648.0 for v in
                struct.unpack(f"<{count}i", data[:count * 4])]
    # 24-bit signed little-endian
    out = []
    for i in range(0, len(data) - 2, 3):
        v = data[i] | (data[i + 1] << 8) | (data[i + 2] << 16)
        if v & 0x800000:
            v -= 0x1000000
        out.append(v / 8388608.0)
    return out


def decode_wav_native(path: Path, info: WavInfo | None = None,
                      max_seconds: float | None = None,
                      stats: SanitizeStats | None = None
                      ) -> list[float]:
    """DECODE at native rate/channels, interleaved floats.
    Float WAV is sanitised (see SanitizeStats); pass stats to
    receive the counts for the REPORT discards."""
    info = info or probe_wav(path)
    frames = info.frames
    if max_seconds is not None:
        frames = min(frames, int(max_seconds * info.sample_rate))
    frame_bytes = info.channels * (info.bits_per_sample // 8)
    with open(path, "rb") as fh:
        fh.seek(info.data_offset)
        data = fh.read(frames * frame_bytes)
    return _decode_block(data, info, stats)


def _deinterleave(samples: list[float], channels: int) -> list[list[float]]:
    return [samples[c::channels] for c in range(channels)]


def _convert_channels(chan: list[list[float]],
                      target: int) -> list[list[float]]:
    """Channel conversion matching FFmpeg power-preserving
    coefficients where known: stereo->mono (L+R)/sqrt(2),
    mono->stereo each channel /sqrt(2) — so WAV numbers do
    not shift loudness vs the old FFmpeg path. Stereo from
    multi takes L/R (front pair) — stated bound: FFmpeg
    surround downmix coefficients differ, REPORT says so."""
    if len(chan) == target:
        return chan
    if target == 1:
        n = len(chan[0])
        if len(chan) == 2:
            a, b = chan
            k = 1.0 / math.sqrt(2.0)
            return [[k * (a[i] + b[i]) for i in range(n)]]
        k = 1.0 / len(chan)
        return [[k * sum(c[i] for c in chan) for i in range(n)]]
    if target == 2:
        if len(chan) == 1:
            k = 1.0 / math.sqrt(2.0)
            return [[v * k for v in chan[0]],
                    [v * k for v in chan[0]]]
        return [chan[0], chan[1]]
    # target > 2: pad with silence / truncate (not used today)
    out = list(chan[:target])
    while len(out) < target:
        out.append([0.0] * len(chan[0]))
    return out


# ---------------------------------------------------------------- RESAMPLE
# Windowed-sinc (Blackman) polyphase-style resampler. Cutoff at
# 0.92 * min(in,out)/2 for anti-aliasing; kernel half-width 32
# output-rate zero crossings. Phase-quantised coefficient
# table (1024 phases) keeps pure Python fast enough; each
# output sample is one dot product over ~64 taps.

_PHASES = 1024
_HALF_WIDTH = 32  # zero crossings each side, at the lower rate


def _kernel_table(in_rate: int, out_rate: int):
    ratio = out_rate / in_rate
    cutoff = min(1.0, ratio) * 0.92
    # taps span _HALF_WIDTH/cutoff input samples each side
    half_taps = int(math.ceil(_HALF_WIDTH / cutoff))
    table = []
    for phase in range(_PHASES):
        frac = phase / _PHASES
        coeffs = []
        total = 0.0
        for k in range(-half_taps, half_taps + 1):
            x = (k - frac) * cutoff
            if abs(x) < 1e-9:
                sinc = 1.0
            else:
                sinc = math.sin(math.pi * x) / (math.pi * x)
            # Blackman window over the kernel span
            t = (k - frac) / half_taps
            if abs(t) >= 1.0:
                window = 0.0
            else:
                window = (0.42 + 0.5 * math.cos(math.pi * t)
                          + 0.08 * math.cos(2 * math.pi * t))
            c = sinc * window * cutoff
            coeffs.append(c)
            total += c
        if total:
            coeffs = [c / total for c in coeffs]
        table.append(coeffs)
    return table, half_taps


def resample_channel(samples: list[float], in_rate: int,
                     out_rate: int) -> list[float]:
    """Anti-aliased resample of one channel (whole-buffer)."""
    if in_rate == out_rate or not samples:
        return list(samples)
    table, half_taps = _kernel_table(in_rate, out_rate)
    ratio = in_rate / out_rate  # input samples per output sample
    out_len = int(len(samples) / ratio)
    out = [0.0] * out_len
    n = len(samples)
    for i in range(out_len):
        pos = i * ratio
        base = int(pos)
        phase = int((pos - base) * _PHASES) % _PHASES
        coeffs = table[phase]
        acc = 0.0
        start = base - half_taps
        for j, c in enumerate(coeffs):
            idx = start + j
            if 0 <= idx < n:
                acc += c * samples[idx]
        out[i] = acc
    return out


class StreamingResampler:
    """Chunked resampling with exact carried state (QGRIM
    discipline): feed native mono samples, receive output-rate
    samples; finish() flushes the tail. Output equals the
    whole-buffer resample of the concatenated input."""

    def __init__(self, in_rate: int, out_rate: int):
        self.in_rate = in_rate
        self.out_rate = out_rate
        self.ratio = in_rate / out_rate
        self.buffer: list[float] = []
        self.buffer_start = 0      # absolute index of buffer[0]
        self.next_out = 0          # absolute output index
        self.total_in = 0
        if in_rate != out_rate:
            self.table, self.half_taps = _kernel_table(in_rate, out_rate)

    def _emit(self, upto_out: int) -> list[float]:
        out = []
        buf, start = self.buffer, self.buffer_start
        while self.next_out < upto_out:
            pos = self.next_out * self.ratio
            base = int(pos)
            phase = int((pos - base) * _PHASES) % _PHASES
            coeffs = self.table[phase]
            acc = 0.0
            s = base - self.half_taps - start
            for j, c in enumerate(coeffs):
                idx = s + j
                if 0 <= idx < len(buf):
                    acc += c * buf[idx]
            out.append(acc)
            self.next_out += 1
        # Drop input no future output can touch.
        keep_from = int(self.next_out * self.ratio) - self.half_taps - 1
        drop = keep_from - self.buffer_start
        if drop > 0:
            del self.buffer[:drop]
            self.buffer_start += drop
        return out

    def push(self, samples: list[float]) -> list[float]:
        if self.in_rate == self.out_rate:
            self.total_in += len(samples)
            self.next_out += len(samples)
            return list(samples)
        self.buffer.extend(samples)
        self.total_in += len(samples)
        # Emit only outputs whose full kernel is inside the buffer.
        safe_in = self.total_in - self.half_taps - 1
        upto = int(safe_in / self.ratio) if safe_in > 0 else 0
        return self._emit(max(self.next_out, upto))

    def finish(self) -> list[float]:
        if self.in_rate == self.out_rate:
            return []
        return self._emit(int(self.total_in / self.ratio))


# ------------------------------------------------- shared decode cache
# A5 (job 5, 2026-12-14): one decode per (path, rate, channels,
# limit) inside an explicit scope, so ministries hearing an
# identical view hear identical samples instead of each
# re-decoding the file (full report: 10 decode calls over 3
# distinct views -- 16 kHz mono core/split/lattice, 44.1 kHz
# mono fingerprint/naming/evidence, 44.1 kHz stereo
# partials/partials-data/stereo/ML -- now 3 decodes).
#
# Contract:
# - Scoped, never global: the coordinator (CLI dispatch, API
#   analyze_with_options) opens the scope for one report; the
#   contextvar keeps concurrent API requests isolated, and
#   decode_audio outside a scope decodes exactly as before
#   (core-only analysis keeps its streaming, never-held-whole
#   path). Nested scopes reuse the outer cache.
# - Key is (resolved path, file size, mtime_ns, rate, channels,
#   limit): a file replaced mid-scope is a different key, never
#   stale samples. Limit is exact -- a different limit is a
#   different view and decodes separately.
# - Samples are shared by identity and are READ-ONLY for
#   ministries (audited: no ministry mutates decoded samples;
#   channel slices are copies). The REPORT dict is deep-copied
#   on every return, so one ministry mutating its report can
#   never corrupt another's.
# - Memory: a scope retains each view until it exits, unless
#   the coordinator passes a plan {(path, rate, channels,
#   limit): expected_requests}; a view whose planned requests
#   are exhausted is evicted (the current caller still holds
#   its reference). Requests beyond the plan simply decode
#   again -- correctness never depends on the plan.

class SharedDecodeCache:
    """One-report decode cache; see contract above."""

    def __init__(self, plan: dict | None = None):
        self._entries: dict[tuple, tuple[list[float], dict]] = {}
        self._plan = dict(plan) if plan else {}
        self._lock = threading.Lock()
        self.decodes = 0    # cache misses = real decodes
        self.hits = 0       # requests served from the cache
        self.requests = 0   # decode_audio calls inside scope
        self._token = None
        self._nested = False

    def __enter__(self) -> "SharedDecodeCache":
        active = _ACTIVE_CACHE.get()
        if active is not None:
            self._nested = True
            return active
        self._token = _ACTIVE_CACHE.set(self)
        return self

    def __exit__(self, *exc) -> bool:
        if not self._nested and self._token is not None:
            _ACTIVE_CACHE.reset(self._token)
            self._token = None
            with self._lock:
                self._entries.clear()
        return False

    def stats(self) -> dict:
        return {"requests": self.requests, "decodes": self.decodes,
                "hits": self.hits,
                "views_retained": len(self._entries)}


_ACTIVE_CACHE: contextvars.ContextVar = contextvars.ContextVar(
    "tinytunes_shared_decode_cache", default=None)


def shared_decode_cache(plan: dict | None = None) -> SharedDecodeCache:
    """Open a shared-decode scope (context manager)."""
    return SharedDecodeCache(plan)


def active_decode_cache() -> SharedDecodeCache | None:
    return _ACTIVE_CACHE.get()


def decode_plan(path, views) -> dict:
    """Planned-use counts for shared_decode_cache(plan=...):
    views is an iterable of (rate, channels, limit) the
    coordinator is about to request for this one path, in any
    order, repeats included. A view is evicted after its last
    planned request; unplanned requests still decode honestly."""
    resolved = str(Path(path).expanduser().resolve())
    plan: dict[tuple, int] = {}
    for rate, channels, limit in views:
        limit_key = None if limit is None else float(limit)
        key = (resolved, rate, channels, limit_key)
        plan[key] = plan.get(key, 0) + 1
    return plan


# ---------------------------------------------------------------- contract

def _ffmpeg_decode(path: Path, rate: int, channels: int,
                   max_seconds: float | None,
                   fallback_reason: str | None = None,
                   stats: SanitizeStats | None = None) -> list[float]:
    if shutil.which("ffmpeg") is None:
        if fallback_reason is not None:
            raise ValueError(
                f"{fallback_reason}; FFmpeg fallback is not "
                "installed, so this file cannot be decoded "
                "honestly (WAV, FLAC, owned MP3 and owned MP4/AAC work "
                "without FFmpeg)")
        raise ValueError(
            "this format is not owned by TinyTunes yet and FFmpeg "
            "is not installed: WAV, FLAC, owned MP3 and owned MP4/AAC work "
            "without FFmpeg; other formats need FFmpeg on PATH")
    command = ["ffmpeg", "-v", "error", "-i", str(path)]
    if max_seconds is not None:
        command += ["-t", f"{max_seconds:.3f}"]
    command += ["-ac", str(channels), "-ar", str(rate),
                "-f", "f32le", "pipe:1"]
    proc = subprocess.run(command, capture_output=True, check=False)
    if proc.returncode != 0:
        raise ValueError("ffmpeg could not decode the audio: "
                         + proc.stderr.decode(
                             "utf-8", errors="replace").strip()[-400:])
    count = len(proc.stdout) // 4
    return sanitize_samples(
        list(struct.unpack(f"<{count}f", proc.stdout[:count * 4])),
        stats)


def _decode_audio_uncached(path: Path, rate: int, channels: int,
                           max_seconds: float | None = None
                           ) -> tuple[list[float], dict]:
    """One real decode; decode_audio wraps this with the
    shared-decode cache when a scope is active."""
    info = is_owned_wav(path)
    flac_info = None if info is not None else is_owned_flac(path)
    mp3_info = None
    aac_info = None
    if info is None and flac_info is None:
        mp3_info = scan_mp3(path)
    if info is None and flac_info is None and mp3_info is None:
        aac_info = scan_mp4(path)
    if info is None and flac_info is None and mp3_info is None \
            and aac_info is None:
        san = SanitizeStats()
        samples = _ffmpeg_decode(path, rate, channels, max_seconds,
                                 stats=san)
        entry = san.discard()
        return samples, {
            "decoder": DECODER_FFMPEG,
            # Sanitisation is named even on the FFmpeg path;
            # encoder discards stay unknown (stated in detail).
            "discards": ([entry, {
                "kind": "ffmpeg-discards-unknown",
                "detail": "encoder discards not reported by "
                          "ffmpeg; unknown, not absent"}]
                if entry else None),
            "exactness": "ffmpeg decode; discards not "
                         "reported by ffmpeg"}
    if mp3_info is not None \
            and mp3_info.fallback_reason is not None:
        san = SanitizeStats()
        samples = _ffmpeg_decode(path, rate, channels, max_seconds,
                                 mp3_info.fallback_reason, stats=san)
        report = mp3_fallback_report(mp3_info)
        _set_sanitize_discard(report, san)
        return samples, report
    if aac_info is not None \
            and aac_info.fallback_reason is not None:
        san = SanitizeStats()
        samples = _ffmpeg_decode(path, rate, channels, max_seconds,
                                 aac_info.fallback_reason, stats=san)
        report = aac_fallback_report(aac_info)
        _set_sanitize_discard(report, san)
        return samples, report
    stats = None
    san = SanitizeStats()
    antiphase = AntiphaseTracker()
    if aac_info is not None:
        native, info, stats = decode_aac_native(
            path, aac_info, max_seconds)
        native = sanitize_samples(native, san)
        if channels == 1:
            antiphase.add_interleaved(native, info.channels)
        chan = _convert_channels(
            _deinterleave(native, info.channels), channels)
    elif mp3_info is not None:
        native, info, stats = decode_mp3_native(
            path, mp3_info, max_seconds)
        native = sanitize_samples(native, san)
        if channels == 1:
            antiphase.add_interleaved(native, info.channels)
        chan = _convert_channels(
            _deinterleave(native, info.channels), channels)
    elif flac_info is not None:
        int_chan, flac_info, stats = decode_flac_channels(
            path, flac_info, max_seconds)
        info = flac_info
        floats = ints_to_floats(int_chan, info.bits_per_sample)
        if channels == 1 and info.channels == 2:
            antiphase.add_channels(floats[0], floats[1])
        chan = _convert_channels(floats, channels)
    else:
        native = decode_wav_native(path, info, max_seconds, stats=san)
        if channels == 1:
            antiphase.add_interleaved(native, info.channels)
        chan = _convert_channels(_deinterleave(native, info.channels),
                                  channels)
    if info.sample_rate != rate:
        chan = [resample_channel(c, info.sample_rate, rate)
                for c in chan]
    if channels == 1:
        samples = chan[0]
    else:
        samples = [0.0] * (len(chan[0]) * channels)
        for c in range(channels):
            samples[c::channels] = chan[c]
    if aac_info is not None:
        report = aac_probe_report(path, aac_info, stats)
    elif mp3_info is not None:
        report = mp3_probe_report(path, mp3_info, stats)
    elif flac_info is not None:
        report = flac_probe_report(path, stats)
    else:
        report = probe_report(path)
    if info.channels > 2 and channels <= 2:
        report["discards"] = [{
            "kind": "channel-conversion",
            "detail": f"{info.channels} channels to {channels}: "
                      "front pair / mean; surround downmix "
                      "coefficients not applied",
        }]
    # B2/B8 sanitisation + G8 antiphase bounds, named in the
    # REPORT whenever they fired (never silent).
    _set_sanitize_discard(report, san)
    if channels == 1:
        _set_antiphase_discard(report, antiphase)
    return samples, report


def decode_audio(path: Path, rate: int, channels: int,
                 max_seconds: float | None = None
                 ) -> tuple[list[float], dict]:
    """Shared decode contract: interleaved floats at rate/channels
    plus the REPORT record naming the decoder. Owned WAV/FLAC/
    MP3 first, FFmpeg fallback behind the same contract; MP3
    bounds (intensity stereo, free format, Layer I/II) fall
    back with the reason named, never guessed.

    Inside a shared_decode_cache() scope, an identical view
    (same path/file identity, rate, channels, limit) is decoded
    once and the identical samples list is returned to every
    ministry -- read-only; the report is a fresh deep copy.
    Outside a scope this decodes on every call, as before."""
    cache = _ACTIVE_CACHE.get()
    if cache is None or (max_seconds is not None
                         and not math.isfinite(max_seconds)):
        return _decode_audio_uncached(path, rate, channels,
                                      max_seconds)
    resolved = Path(path).expanduser().resolve()
    stat = resolved.stat()
    limit_key = None if max_seconds is None else float(max_seconds)
    key = (str(resolved), stat.st_size, stat.st_mtime_ns,
           rate, channels, limit_key)
    plan_key = (str(resolved), rate, channels, limit_key)
    # The lock is held across a miss decode so concurrent
    # requests for one view still decode exactly once;
    # ministries run sequentially today, so this serializes
    # nothing that was parallel.
    with cache._lock:
        cache.requests += 1
        entry = cache._entries.get(key)
        if entry is None:
            samples, report = _decode_audio_uncached(
                resolved, rate, channels, max_seconds)
            cache.decodes += 1
            entry = (samples, copy.deepcopy(report))
            cache._entries[key] = entry
        else:
            cache.hits += 1
            samples, report = entry[0], copy.deepcopy(entry[1])
        remaining = cache._plan.get(plan_key)
        if remaining is not None:
            remaining -= 1
            if remaining <= 0:
                del cache._plan[plan_key]
                cache._entries.pop(key, None)
            else:
                cache._plan[plan_key] = remaining
        return samples, report


def iter_mono_windows(path: Path, rate: int, window: int,
                      max_seconds: float | None = None):
    """Yield (samples, report) windows for the coordinator:
    streaming owned decode, never holding the samples whole.
    Caller must have checked the file is owned (WAV/FLAC/MP3/MP4-AAC).
    The report dict is finalized in place when the stream
    ends (MP3 discards need decode statistics)."""
    aac_info = is_owned_aac(path)
    if aac_info is not None:
        yield from _iter_aac_mono_windows(
            path, aac_info, rate, window, max_seconds)
        return
    mp3_info = is_owned_mp3(path)
    if mp3_info is not None:
        yield from _iter_mp3_mono_windows(
            path, mp3_info, rate, window, max_seconds)
        return
    flac_info = is_owned_flac(path)
    if flac_info is not None:
        yield from _iter_flac_mono_windows(
            path, flac_info, rate, window, max_seconds)
        return
    info = probe_wav(path)
    report = probe_report(path)
    frame_bytes = info.channels * (info.bits_per_sample // 8)
    frames_total = info.frames
    if max_seconds is not None:
        frames_total = min(frames_total,
                           int(max_seconds * info.sample_rate))
    resampler = StreamingResampler(info.sample_rate, rate)
    pending: list[float] = []
    chunk_frames = info.sample_rate  # one native second per read
    read = 0
    san = SanitizeStats()
    antiphase = AntiphaseTracker()
    with open(path, "rb") as fh:
        fh.seek(info.data_offset)
        while read < frames_total:
            take = min(chunk_frames, frames_total - read)
            data = fh.read(take * frame_bytes)
            if not data:
                break
            read += take
            native = _decode_block(data, info, san)
            antiphase.add_interleaved(native, info.channels)
            # Bounds named in the report as they accumulate,
            # before any window from this chunk is yielded.
            _set_sanitize_discard(report, san)
            _set_antiphase_discard(report, antiphase)
            mono = _convert_channels(
                _deinterleave(native, info.channels), 1)[0]
            pending.extend(resampler.push(mono))
            while len(pending) >= window:
                yield pending[:window], report
                pending = pending[window:]
    pending.extend(resampler.finish())
    while len(pending) >= window:
        yield pending[:window], report
        pending = pending[window:]
    if pending:
        yield pending, report


def _iter_flac_mono_windows(path: Path, info: FlacInfo, rate: int,
                            window: int,
                            max_seconds: float | None = None):
    """Streaming owned-FLAC windows: decode frame by frame,
    never holding the file's samples whole (the compressed
    bytes are read once; frames are yielded as decoded)."""
    report = flac_probe_report(path)
    data = Path(path).read_bytes()
    limit = (int(max_seconds * info.sample_rate)
             if max_seconds is not None else None)
    resampler = StreamingResampler(info.sample_rate, rate)
    pending: list[float] = []
    produced = 0
    scale = 1.0 / (1 << (info.bits_per_sample - 1))
    antiphase = AntiphaseTracker()
    for frame_chan, _header in iter_flac_frames(
            data, info, _FlacStats(), limit):
        floats = [[v * scale for v in c] for c in frame_chan]
        if info.channels == 2:
            antiphase.add_channels(floats[0], floats[1])
            _set_antiphase_discard(report, antiphase)
        mono = _convert_channels(floats, 1)[0]
        if limit is not None:
            mono = mono[:max(0, limit - produced)]
        produced += len(mono)
        pending.extend(resampler.push(mono))
        while len(pending) >= window:
            yield pending[:window], report
            pending = pending[window:]
        if limit is not None and produced >= limit:
            break
    pending.extend(resampler.finish())
    while len(pending) >= window:
        yield pending[:window], report
        pending = pending[window:]
    if pending:
        yield pending, report


def _iter_mp3_mono_windows(path: Path, info: Mp3Info, rate: int,
                           window: int,
                           max_seconds: float | None = None):
    """Streaming owned-MP3 windows: decode frame by frame,
    never holding the samples whole (compressed bytes read
    once, as with FLAC). Report finalized in place at end."""
    report = mp3_probe_report(path, info)
    data = Path(path).read_bytes()
    limit = (int(max_seconds * info.sample_rate)
             if max_seconds is not None else None)
    resampler = StreamingResampler(info.sample_rate, rate)
    pending: list[float] = []
    stats_out: list = []
    san = SanitizeStats()
    antiphase = AntiphaseTracker()
    for chunk in iter_mp3_native(data, info, limit, stats_out):
        chunk = sanitize_samples(chunk, san)
        antiphase.add_interleaved(chunk, info.channels)
        _set_sanitize_discard(report, san)
        _set_antiphase_discard(report, antiphase)
        mono = _convert_channels(
            _deinterleave(chunk, info.channels), 1)[0]
        pending.extend(resampler.push(mono))
        while len(pending) >= window:
            yield pending[:window], report
            pending = pending[window:]
    pending.extend(resampler.finish())
    if stats_out:
        final = mp3_probe_report(path, info, stats_out[0])
        report.clear()
        report.update(final)
        _set_sanitize_discard(report, san)
        _set_antiphase_discard(report, antiphase)
    while len(pending) >= window:
        yield pending[:window], report
        pending = pending[window:]
    if pending:
        yield pending, report


def _iter_aac_mono_windows(path: Path, info: Mp4Info, rate: int,
                           window: int,
                           max_seconds: float | None = None):
    """Streaming owned-MP4/AAC windows: demux + decode frame
    by frame. Report finalized in place at end."""
    report = aac_probe_report(path, info)
    limit = (int(max_seconds * info.sample_rate)
             if max_seconds is not None else None)
    resampler = StreamingResampler(info.sample_rate, rate)
    pending: list[float] = []
    stats_out: list = []
    san = SanitizeStats()
    antiphase = AntiphaseTracker()
    for chunk in iter_aac_native(path, info, limit, stats_out):
        chunk = sanitize_samples(chunk, san)
        antiphase.add_interleaved(chunk, info.channels)
        _set_sanitize_discard(report, san)
        _set_antiphase_discard(report, antiphase)
        mono = _convert_channels(
            _deinterleave(chunk, info.channels), 1)[0]
        pending.extend(resampler.push(mono))
        while len(pending) >= window:
            yield pending[:window], report
            pending = pending[window:]
    pending.extend(resampler.finish())
    if stats_out:
        final = aac_probe_report(path, info, stats_out[0])
        report.clear()
        report.update(final)
        _set_sanitize_discard(report, san)
        _set_antiphase_discard(report, antiphase)
    while len(pending) >= window:
        yield pending[:window], report
        pending = pending[window:]
    if pending:
        yield pending, report


# ---------------------------------------------------------------- RENDER

def write_wav(path: Path, chan: list[list[float]], rate: int) -> None:
    """Float32 WAV write (format 3), interleaved."""
    channels = len(chan)
    frames = len(chan[0]) if chan else 0
    interleaved = [0.0] * (frames * channels)
    for c in range(channels):
        interleaved[c::channels] = chan[c]
    data = struct.pack(f"<{len(interleaved)}f", *interleaved)
    header = struct.pack(
        "<4sI4s4sIHHIIHHH4sI", b"RIFF", 36 + len(data) + 2,
        b"WAVE", b"fmt ", 18, 3, channels, rate,
        rate * 4 * channels, 4 * channels, 32, 0,
        b"data", len(data))
    with open(path, "wb") as fh:
        fh.write(header)
        fh.write(data)


def render_listening_wav(input_path: str, output_wav: str,
                         volume: float = 1.01,
                         limit: float = 0.95) -> dict:
    """RENDER without FFmpeg: resample 44.1 kHz, volume, limiter.
    Matches ministries/listening.py clean chain semantics
    (aresample=44100, volume, alimiter limit=0.95; no EQ)."""
    path = Path(input_path).expanduser().resolve()
    info = is_owned_wav(path)
    flac_info = None if info is not None else is_owned_flac(path)
    mp3_info = None
    aac_info = None
    if info is None and flac_info is None:
        mp3_info = is_owned_mp3(path)
    if info is None and flac_info is None and mp3_info is None:
        aac_info = is_owned_aac(path)
    if info is None and flac_info is None and mp3_info is None \
            and aac_info is None:
        raise ValueError("owned render needs a WAV, FLAC, "
                         "owned MP3 or owned MP4/AAC input; "
                         "other formats use the FFmpeg render")
    if aac_info is not None:
        native, info, _stats = decode_aac_native(path, aac_info)
        chan = _deinterleave(native, info.channels)
    elif mp3_info is not None:
        native, info, _stats = decode_mp3_native(path, mp3_info)
        chan = _deinterleave(native, info.channels)
    elif flac_info is not None:
        int_chan, info, _stats = decode_flac_channels(path, flac_info)
        chan = ints_to_floats(int_chan, info.bits_per_sample)
    else:
        native = decode_wav_native(path, info)
        chan = _deinterleave(native, info.channels)
    if info.sample_rate != 44100:
        chan = [resample_channel(c, info.sample_rate, 44100)
                for c in chan]
    # Volume then lookahead limiter: gain never lets |x| exceed
    # limit, smoothed over a 5 ms lookahead window.
    look = max(1, int(0.005 * 44100))
    out_chan = []
    for c in chan:
        scaled = [v * volume for v in c]
        out = [0.0] * len(scaled)
        gain = 1.0
        # Sliding-window maximum (monotonic deque), O(n).
        from collections import deque
        dq: deque[int] = deque()
        for j in range(min(look, len(scaled))):
            while dq and abs(scaled[dq[-1]]) <= abs(scaled[j]):
                dq.pop()
            dq.append(j)
        for i, v in enumerate(scaled):
            while dq and dq[0] < i:
                dq.popleft()
            window_peak = abs(scaled[dq[0]]) if dq else abs(v)
            target = 1.0 if window_peak <= limit else limit / window_peak
            gain = min(gain + 0.01, target) if target > gain else target
            out[i] = v * gain
            j = i + look
            if j < len(scaled):
                while dq and abs(scaled[dq[-1]]) <= abs(scaled[j]):
                    dq.pop()
                dq.append(j)
        out_chan.append(out)
    write_wav(Path(output_wav), out_chan, 44100)
    return {
        "method": "clean listening render (owned decoder): "
                  "resample 44100, volume 101% default, limiter "
                  "0.95; no EQ, no bass boost, no hiss clean, "
                  "no lowpass",
        "listening_wav": str(Path(output_wav)),
        "volume": volume,
        "decoder": (DECODER_AAC if aac_info is not None else
                    DECODER_MP3 if mp3_info is not None else
                    DECODER_FLAC if flac_info is not None
                    else DECODER_WAV),
    }
