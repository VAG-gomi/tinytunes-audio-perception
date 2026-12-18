"""MP4 demux ministry: TinyTunes' own container reader.

Owner order (2026-12-13): surpass FFmpeg dependence for
MP4/AAC. This ministry owns the container half: ISO-BMFF box
parsing, finding the mp4a audio track, sample tables
(stsz/stz2, stco/co64, stsc, stts, stss ignored), edit list
initial offset, and extracting raw AAC access units with
probe/discards information. Decoding the AAC frames is
ministries/aac.py. Pure Python stdlib only.

Bounds, honest: fragmented MP4 (moof), encrypted tracks
(encv/enca/sinf), and non-mp4a audio codecs are detected and
reported as fallback reasons, never guessed.
"""
from __future__ import annotations

import struct
from dataclasses import dataclass, field
from pathlib import Path

SAMPLE_RATES = (96000, 88200, 64000, 48000, 44100, 32000, 24000,
                22050, 16000, 12000, 11025, 8000, 7350)
OBJECT_TYPES = {1: "AAC Main", 2: "AAC LC", 3: "AAC SSR",
                4: "AAC LTP", 5: "SBR (HE-AAC)", 6: "AAC Scalable",
                17: "ER AAC LC", 19: "ER AAC LTP", 20: "ER AAC Scalable",
                21: "ER AAC TwinVQ", 22: "ER BSAC", 23: "ER AAC LD",
                29: "PS (HE-AAC v2)", 39: "ER AAC ELD"}


class Mp4Error(ValueError):
    """Corrupt or unsupported MP4 container."""


class Mp4FallbackError(Mp4Error):
    """MP4 variant this step does not own: honest fallback."""


@dataclass
class Mp4Info:
    sample_rate: int
    channels: int
    object_type: int
    sampling_index: int
    channel_config: int
    frames: int                      # AAC access units
    sample_sizes: tuple = ()
    sample_offsets: tuple = ()
    duration_sec: float = 0.0
    bitrate_bps: int | None = None
    max_bitrate_bps: int | None = None
    asc_bytes: bytes = b""
    edit_offset_samples: int = 0
    fallback_reason: str | None = None
    sbr_present: bool = False
    ps_present: bool = False
    frame_length_flag: int = 0
    depends_on_core_coder: int = 0
    extension_flag: int = 0

    @property
    def format_name(self) -> str:
        name = OBJECT_TYPES.get(self.object_type,
                                f"AAC object type {self.object_type}")
        return f"mp4-{name.lower().replace(' ', '-').replace('(', '').replace(')', '')}"

    @property
    def samples_per_frame(self) -> int:
        return 960 if self.frame_length_flag else 1024


def _boxes(fh, start: int, end: int):
    """Yield (type, body_start, body_end) for boxes in range."""
    pos = start
    while pos + 8 <= end:
        fh.seek(pos)
        head = fh.read(16)
        if len(head) < 8:
            return
        size, typ = struct.unpack(">I4s", head[:8])
        header = 8
        if size == 1:
            if len(head) < 16:
                return
            size = struct.unpack(">Q", head[8:16])[0]
            header = 16
        elif size == 0:
            size = end - pos
        if size < header or pos + size > end + 8:
            return
        yield typ.decode("latin1"), pos + header, pos + size
        pos += size


def _read(fh, start: int, end: int) -> bytes:
    fh.seek(start)
    return fh.read(max(0, end - start))


def _parse_esds(data: bytes) -> dict:
    """Walk MPEG-4 descriptors in esds; return decoder config."""
    out = {}
    # version/flags 4 bytes, then descriptors: tag, length (7-bit varint)
    i = 4
    stack = [(i, len(data))]
    while stack:
        i, limit = stack.pop()
        while i + 2 <= limit:
            tag = data[i]
            i += 1
            length = 0
            for _ in range(4):
                if i >= limit:
                    break
                b = data[i]
                i += 1
                length = (length << 7) | (b & 0x7F)
                if not (b & 0x80):
                    break
            body_end = min(limit, i + length)
            if tag == 0x03:      # ES_Descriptor
                j = i + 3        # ES_ID(2) + flags(1)
                flags = data[i + 2] if i + 2 < body_end else 0
                if flags & 0x80:
                    j += 2
                if flags & 0x40:
                    j += 1 + (data[j] if j < body_end else 0)
                if flags & 0x20:
                    j += 2
                stack.append((j, body_end))
            elif tag == 0x04:    # DecoderConfigDescriptor
                if i + 13 <= body_end:
                    out["object_type_indication"] = data[i]
                    out["max_bitrate"] = struct.unpack(
                        ">I", data[i + 5:i + 9])[0]
                    out["avg_bitrate"] = struct.unpack(
                        ">I", data[i + 9:i + 13])[0]
                    stack.append((i + 13, body_end))
            elif tag == 0x05:    # DecoderSpecificInfo = ASC
                out["asc"] = data[i:body_end]
            i = body_end
    return out


def _parse_asc(asc: bytes) -> dict:
    """AudioSpecificConfig bit parsing (incl. SBR/PS extension)."""
    if len(asc) < 2:
        raise Mp4Error("AudioSpecificConfig too short")
    bits = int.from_bytes(asc, "big")
    total = len(asc) * 8
    pos = 0

    def get(n):
        nonlocal pos
        pos += n
        return (bits >> (total - pos)) & ((1 << n) - 1)

    out = {}
    object_type = get(5)
    if object_type == 31:
        object_type = 32 + get(6)
    out["object_type"] = object_type
    sampling_index = get(4)
    if sampling_index == 0xF:
        out["sample_rate"] = get(24)
        out["sampling_index"] = 0xF
    else:
        out["sampling_index"] = sampling_index
        out["sample_rate"] = (SAMPLE_RATES[sampling_index]
                              if sampling_index < len(SAMPLE_RATES) else 0)
    out["channel_config"] = get(4)
    out["sbr_present"] = False
    out["ps_present"] = False
    if object_type == 5 or object_type == 29:
        out["sbr_present"] = True
        out["ps_present"] = object_type == 29
        ext_index = get(4)
        if ext_index == 0xF:
            get(24)
        object_type = get(5)
        if object_type == 31:
            object_type = 32 + get(6)
        out["core_object_type"] = object_type
    # GASpecificConfig for AAC object types
    if object_type in (1, 2, 3, 4, 6, 7, 17, 19, 20, 21, 22, 23):
        out["frame_length_flag"] = get(1)
        out["depends_on_core_coder"] = get(1)
        if out["depends_on_core_coder"]:
            get(14)
        out["extension_flag"] = get(1)
    return out


def _track_audio(fh, start: int, end: int):
    """Parse one trak; return dict if it is an mp4a audio track."""
    track = {"edit_offset": 0}
    for typ, bs, be in _boxes(fh, start, end):
        if typ == "edts":
            for t2, s2, e2 in _boxes(fh, bs, be):
                if t2 == "elst":
                    data = _read(fh, s2, e2)
                    if len(data) >= 8:
                        version = data[0]
                        count = struct.unpack(">I", data[4:8])[0]
                        if count and len(data) >= (20 if version else 16):
                            if version:
                                media_time = struct.unpack(
                                    ">q", data[16:24])[0]
                            else:
                                media_time = struct.unpack(
                                    ">i", data[12:16])[0]
                            if media_time > 0:
                                track["edit_offset"] = media_time
        elif typ == "mdia":
            for t2, s2, e2 in _boxes(fh, bs, be):
                if t2 == "mdhd":
                    data = _read(fh, s2, e2)
                    if len(data) >= 24:
                        version = data[0]
                        if version:
                            timescale, duration = struct.unpack(
                                ">IQ", data[20:32])
                        else:
                            timescale, duration = struct.unpack(
                                ">II", data[12:20])
                        track["timescale"] = timescale
                        track["md_duration"] = duration
                elif t2 == "hdlr":
                    data = _read(fh, s2, e2)
                    if len(data) >= 12:
                        track["handler"] = data[8:12].decode("latin1")
                elif t2 == "minf":
                    _parse_minf(fh, s2, e2, track)
    if track.get("handler") != "soun":
        return None
    return track


def _parse_minf(fh, start: int, end: int, track: dict) -> None:
    for typ, bs, be in _boxes(fh, start, end):
        if typ != "stbl":
            continue
        for t2, s2, e2 in _boxes(fh, bs, be):
            data = _read(fh, s2, e2)
            if t2 == "stsd":
                _parse_stsd(data, track)
            elif t2 == "stsz" and len(data) >= 12:
                sample_size, count = struct.unpack(">II", data[4:12])
                if sample_size:
                    track["sizes"] = [sample_size] * count
                else:
                    track["sizes"] = list(struct.unpack(
                        f">{count}I", data[12:12 + 4 * count]))
            elif t2 == "stz2" and len(data) >= 12:
                field_size = data[7]
                count = struct.unpack(">I", data[8:12])[0]
                sizes = []
                if field_size == 4:
                    for i in range(count):
                        byte = data[12 + i // 2]
                        sizes.append(byte >> 4 if i % 2 == 0 else byte & 0xF)
                elif field_size == 8:
                    sizes = list(data[12:12 + count])
                elif field_size == 16:
                    sizes = list(struct.unpack(
                        f">{count}H", data[12:12 + 2 * count]))
                track["sizes"] = sizes
            elif t2 in ("stco", "co64") and len(data) >= 8:
                count = struct.unpack(">I", data[4:8])[0]
                if t2 == "stco":
                    track["chunk_offsets"] = list(struct.unpack(
                        f">{count}I", data[8:8 + 4 * count]))
                else:
                    track["chunk_offsets"] = list(struct.unpack(
                        f">{count}Q", data[8:8 + 8 * count]))
            elif t2 == "stsc" and len(data) >= 8:
                count = struct.unpack(">I", data[4:8])[0]
                entries = []
                for i in range(count):
                    entries.append(struct.unpack(
                        ">III", data[8 + 12 * i:20 + 12 * i]))
                track["stsc"] = entries
            elif t2 == "stts" and len(data) >= 8:
                count = struct.unpack(">I", data[4:8])[0]
                total = 0
                for i in range(count):
                    n, delta = struct.unpack(
                        ">II", data[8 + 8 * i:16 + 8 * i])
                    total += n * delta
                track["stts_duration"] = total


def _parse_stsd(data: bytes, track: dict) -> None:
    if len(data) < 16:
        return
    count = struct.unpack(">I", data[4:8])[0]
    pos = 8
    for _ in range(count):
        if pos + 8 > len(data):
            return
        size, typ = struct.unpack(">I4s", data[pos:pos + 8])
        typ = typ.decode("latin1")
        body = data[pos + 8:pos + size]
        track["codec"] = typ
        if typ == "mp4a" and len(body) >= 28:
            version = struct.unpack(">H", body[8:10])[0]
            track["channels_entry"] = struct.unpack(">H", body[16:18])[0]
            track["sample_size_entry"] = struct.unpack(">H", body[18:20])[0]
            rate = struct.unpack(">I", body[24:28])[0] >> 16
            track["rate_entry"] = rate
            child_start = 28
            if version == 1 and len(body) >= 44:
                child_start = 44
            elif version == 2 and len(body) >= 64:
                child_start = 64
            # child boxes inside sample entry
            cpos = child_start
            while cpos + 8 <= len(body):
                csize, ctyp = struct.unpack(
                    ">I4s", body[cpos:cpos + 8])
                if csize < 8:
                    break
                cbody = body[cpos + 8:cpos + csize]
                ctyp = ctyp.decode("latin1")
                if ctyp == "esds":
                    track["esds"] = _parse_esds(cbody)
                elif ctyp in ("sinf", "enca"):
                    track["encrypted"] = True
                elif ctyp == "chan":
                    track["chan"] = cbody
                cpos += csize
        elif typ in ("enca",):
            track["encrypted"] = True
        pos += size if size >= 8 else len(data)


def _sample_offsets(track: dict) -> list[int]:
    sizes = track.get("sizes") or []
    chunks = track.get("chunk_offsets") or []
    stsc = track.get("stsc") or []
    if not sizes or not chunks or not stsc:
        raise Mp4Error("MP4 audio track missing sample tables")
    # samples per chunk from stsc runs
    per_chunk = []
    for ci in range(len(chunks)):
        spc = stsc[0][1]
        for first, n, _desc in stsc:
            if ci + 1 >= first:
                spc = n
        per_chunk.append(spc)
    offsets = []
    idx = 0
    for ci, chunk_off in enumerate(chunks):
        off = chunk_off
        for _ in range(per_chunk[ci]):
            if idx >= len(sizes):
                break
            offsets.append(off)
            off += sizes[idx]
            idx += 1
    if len(offsets) != len(sizes):
        # Some muxers: last chunk may hold remainder; trust sizes.
        if len(offsets) < len(sizes):
            raise Mp4Error(
                f"sample table mismatch: {len(offsets)} offsets "
                f"for {len(sizes)} samples")
        offsets = offsets[:len(sizes)]
    return offsets


def scan_mp4(path: Path) -> Mp4Info | None:
    """PROBE: Mp4Info if this is an MP4 with an mp4a track,
    else None. fallback_reason set for variants not owned."""
    try:
        fh = open(path, "rb")
    except OSError:
        return None
    with fh:
        fh.seek(0, 2)
        file_size = fh.tell()
        top = list(_boxes(fh, 0, file_size))
        types = [t for t, _, _ in top]
        if "ftyp" not in types and "moov" not in types:
            return None
        if "moov" not in types:
            return None
        fragmented = "moof" in types
        audio = None
        for typ, bs, be in top:
            if typ != "moov":
                continue
            for t2, s2, e2 in _boxes(fh, bs, be):
                if t2 == "trak":
                    track = _track_audio(fh, s2, e2)
                    if track is not None and audio is None:
                        audio = track
        if audio is None:
            return None
        codec = audio.get("codec")
        esds = audio.get("esds") or {}
        asc = esds.get("asc", b"")
        info = Mp4Info(
            sample_rate=audio.get("rate_entry") or 0,
            channels=audio.get("channels_entry") or 0,
            object_type=0, sampling_index=0, channel_config=0,
            frames=len(audio.get("sizes") or []),
            asc_bytes=asc,
            edit_offset_samples=audio.get("edit_offset", 0),
            bitrate_bps=esds.get("avg_bitrate") or None,
            max_bitrate_bps=esds.get("max_bitrate") or None)
        if fragmented:
            info.fallback_reason = ("fragmented MP4 (moof) is not "
                                    "owned yet")
            return info
        if codec != "mp4a":
            info.fallback_reason = (
                f"MP4 audio codec {codec!r} is not owned yet "
                "(mp4a/AAC only)")
            return info
        if audio.get("encrypted"):
            info.fallback_reason = "encrypted MP4 audio track is not owned"
            return info
        if not asc:
            info.fallback_reason = ("mp4a track without "
                                    "AudioSpecificConfig (esds) "
                                    "is not owned yet")
            return info
        try:
            cfg = _parse_asc(asc)
        except Mp4Error as exc:
            info.fallback_reason = str(exc)
            return info
        info.object_type = cfg.get("core_object_type",
                                   cfg["object_type"])
        info.sampling_index = cfg["sampling_index"]
        info.channel_config = cfg["channel_config"]
        info.sample_rate = cfg["sample_rate"] or info.sample_rate
        info.sbr_present = cfg.get("sbr_present", False)
        info.ps_present = cfg.get("ps_present", False)
        info.frame_length_flag = cfg.get("frame_length_flag", 0)
        info.depends_on_core_coder = cfg.get("depends_on_core_coder", 0)
        info.extension_flag = cfg.get("extension_flag", 0)
        if info.channel_config:
            info.channels = (7.1 if info.channel_config == 7
                             else info.channel_config)
            info.channels = int(info.channels)
            if info.channel_config == 7:
                info.channels = 8
        try:
            offsets = _sample_offsets(audio)
        except Mp4Error as exc:
            info.fallback_reason = str(exc)
            return info
        info.sample_sizes = tuple(audio["sizes"])
        info.sample_offsets = tuple(offsets)
        info.frames = len(info.sample_sizes)
        timescale = audio.get("timescale") or info.sample_rate
        dur_units = audio.get("stts_duration") or audio.get("md_duration") or 0
        if timescale:
            info.duration_sec = dur_units / timescale
        if not info.duration_sec and info.sample_rate:
            info.duration_sec = (info.frames * info.samples_per_frame
                                 / info.sample_rate)
        if info.bitrate_bps is None and info.duration_sec:
            info.bitrate_bps = int(
                sum(info.sample_sizes) * 8 / info.duration_sec)
        # Honesty bounds for the AAC step.
        if info.sbr_present or info.ps_present:
            info.fallback_reason = (
                "HE-AAC (SBR/PS) is not owned yet; AAC-LC core "
                "alone would misreport the hearing")
        elif info.object_type != 2:
            info.fallback_reason = (
                f"{OBJECT_TYPES.get(info.object_type, 'AAC object type ' + str(info.object_type))} "
                "is not owned yet (AAC LC only)")
        elif info.frame_length_flag:
            info.fallback_reason = ("960-sample AAC frame length "
                                    "is not owned yet")
        elif info.depends_on_core_coder:
            info.fallback_reason = ("AAC depends-on-core-coder "
                                    "is not owned yet")
        elif info.extension_flag:
            info.fallback_reason = ("AAC extension flag (ER tools) "
                                    "is not owned yet")
        elif info.channel_config == 0:
            info.fallback_reason = ("AAC channel configuration in "
                                    "PCE is not owned yet")
        elif info.channels > 2:
            info.fallback_reason = (
                f"AAC {info.channels}-channel layout is not "
                "owned yet (mono/stereo only)")
        elif info.sampling_index >= len(SAMPLE_RATES):
            info.fallback_reason = (
                "explicit AAC sample rate is not owned yet")
        return info


def is_owned_mp4(path: Path) -> Mp4Info | None:
    info = scan_mp4(path)
    if info is None or info.fallback_reason is not None:
        return None
    return info


def iter_aac_frames(path: Path, info: Mp4Info):
    """Yield raw AAC access-unit bytes in stream order."""
    with open(path, "rb") as fh:
        for off, size in zip(info.sample_offsets, info.sample_sizes):
            fh.seek(off)
            data = fh.read(size)
            if len(data) != size:
                raise Mp4Error("truncated AAC sample in MP4")
            yield data
