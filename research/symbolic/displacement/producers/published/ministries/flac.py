"""Native FLAC DECODE program for the decoder instruction machine.

Step 2 of docs/own-decoder-design.md: FLAC as the second
DECODE program in the same machine that owns WAV. Pure
Python, stdlib only. Lossless format, so the gate is exact:
samples identical to FFmpeg's native decode. CRC-8 (frame
header) and CRC-16 (whole frame) are verified; corruption
raises, never silently yields wrong samples.

Implemented: STREAMINFO probe, metadata skipping, frame
headers (fixed/variable blocksize, UTF-8 coded numbers,
extra blocksize/sample-rate bytes), subframes constant /
verbatim / fixed predictors / LPC, Rice residual including
escape partitions, channel decorrelation (left/side,
right/side, mid/side), wasted bits, 4-32 bits per sample,
1-8 channels. Not implemented: Ogg-FLAC container.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


class FlacError(ValueError):
    """Corrupt or unsupported native FLAC stream."""


@dataclass
class FlacInfo:
    sample_rate: int
    channels: int
    bits_per_sample: int
    total_samples: int          # 0 = unknown in STREAMINFO
    min_blocksize: int
    max_blocksize: int
    frames_offset: int          # byte offset of first frame

    @property
    def duration_sec(self) -> float:
        if self.sample_rate and self.total_samples:
            return self.total_samples / self.sample_rate
        return 0.0

    @property
    def format_name(self) -> str:
        return f"flac-{self.bits_per_sample}bit"


@dataclass
class FlacStats:
    frames: int = 0
    max_lpc_order: int = 0
    decorrelation_modes: set = field(default_factory=set)
    subframe_kinds: set = field(default_factory=set)
    escape_partitions: int = 0

    def report(self) -> dict:
        return {
            "frames_decoded": self.frames,
            "max_lpc_order": self.max_lpc_order,
            "decorrelation_modes": sorted(self.decorrelation_modes),
            "subframe_kinds": sorted(self.subframe_kinds),
            "escape_partitions": self.escape_partitions,
        }


# ---------------------------------------------------------------- CRC tables

def _crc_table(poly: int, width: int) -> list[int]:
    table = []
    top = 1 << (width - 1)
    mask = (1 << width) - 1
    for byte in range(256):
        crc = byte << (width - 8)
        for _ in range(8):
            crc = ((crc << 1) ^ poly) & mask if crc & top \
                else (crc << 1) & mask
        table.append(crc)
    return table


_CRC8 = _crc_table(0x07, 8)       # x^8+x^2+x+1
_CRC16 = _crc_table(0x8005, 16)   # x^16+x^15+x^2+1


def _crc(data: bytes, table: list[int], width: int) -> int:
    crc = 0
    if width == 8:
        for b in data:
            crc = table[crc ^ b]
    else:
        for b in data:
            crc = ((crc << 8) & 0xFFFF) ^ table[((crc >> 8) ^ b) & 0xFF]
    return crc


# ---------------------------------------------------------------- bit reader

class _BitReader:
    """MSB-first bit reader over a bytes object with exact
    byte-position tracking for CRC verification."""

    __slots__ = ("data", "pos", "acc", "acc_bits")

    def __init__(self, data: bytes, pos: int = 0):
        self.data = data
        self.pos = pos          # next byte to load
        self.acc = 0
        self.acc_bits = 0

    def read(self, bits: int) -> int:
        acc, acc_bits = self.acc, self.acc_bits
        data, pos = self.data, self.pos
        while acc_bits < bits:
            if pos >= len(data):
                raise FlacError("unexpected end of FLAC stream")
            acc = (acc << 8) | data[pos]
            pos += 1
            acc_bits += 8
        acc_bits -= bits
        value = acc >> acc_bits
        self.acc = acc & ((1 << acc_bits) - 1) if acc_bits else 0
        self.acc_bits = acc_bits
        self.pos = pos
        return value

    def read_signed(self, bits: int) -> int:
        value = self.read(bits)
        if value >= (1 << (bits - 1)):
            value -= 1 << bits
        return value

    def read_unary(self) -> int:
        """Count zero bits before a one bit (Rice quotient /
        wasted-bits count)."""
        count = 0
        while True:
            if self.acc_bits == 0:
                if self.pos >= len(self.data):
                    raise FlacError("unexpected end of FLAC stream")
                self.acc = self.data[self.pos]
                self.pos += 1
                self.acc_bits = 8
            # Highest set bit position within acc_bits.
            if self.acc:
                zeros = self.acc_bits - self.acc.bit_length()
                count += zeros
                used = zeros + 1
                self.acc_bits -= used
                self.acc &= (1 << self.acc_bits) - 1 if self.acc_bits else 0
                return count
            count += self.acc_bits
            self.acc_bits = 0
            if count > 1_000_000:
                raise FlacError("unary code unreasonably long (corrupt?)")

    def align_byte(self) -> None:
        drop = self.acc_bits % 8
        if drop:
            self.read(drop)

    def byte_pos(self) -> int:
        """Absolute position; requires byte alignment."""
        return self.pos - self.acc_bits // 8


# ---------------------------------------------------------------- OPEN/PROBE

def parse_flac_header(data: bytes) -> FlacInfo:
    if len(data) < 8 or data[0:4] != b"fLaC":
        raise FlacError("not a native FLAC stream")
    pos = 4
    info = None
    while True:
        if pos + 4 > len(data):
            raise FlacError("truncated FLAC metadata")
        last = data[pos] & 0x80
        block_type = data[pos] & 0x7F
        length = int.from_bytes(data[pos + 1:pos + 4], "big")
        body = data[pos + 4:pos + 4 + length]
        if len(body) < length:
            raise FlacError("truncated FLAC metadata block")
        if block_type == 0:  # STREAMINFO, must be first, 34 bytes
            if length != 34:
                raise FlacError("STREAMINFO block is not 34 bytes")
            min_bs = int.from_bytes(body[0:2], "big")
            max_bs = int.from_bytes(body[2:4], "big")
            packed = int.from_bytes(body[10:18], "big")
            rate = packed >> 44
            channels = ((packed >> 41) & 0x7) + 1
            bps = ((packed >> 36) & 0x1F) + 1
            total = packed & ((1 << 36) - 1)
            if rate == 0:
                raise FlacError("STREAMINFO sample rate is zero")
            info = FlacInfo(rate, channels, bps, total,
                            min_bs, max_bs, 0)
        elif block_type == 127:
            raise FlacError("invalid FLAC metadata block type 127")
        pos += 4 + length
        if last:
            break
    if info is None:
        raise FlacError("FLAC stream has no STREAMINFO")
    info.frames_offset = pos
    return info


def probe_flac(path: Path) -> FlacInfo:
    data = Path(path).read_bytes()
    return parse_flac_header(data)


def is_owned_flac(path: Path) -> FlacInfo | None:
    """FlacInfo if step 2 owns this file, else None. A file
    with FLAC magic but a broken header raises FlacError:
    corruption is reported, not silently handed to fallback."""
    try:
        with open(path, "rb") as fh:
            magic = fh.read(4)
    except OSError:
        return None
    if magic != b"fLaC":
        return None
    return probe_flac(path)


# ---------------------------------------------------------------- frame header

_BLOCKSIZES = {1: 192, 2: 576, 3: 1152, 4: 2304, 5: 4608,
               8: 256, 9: 512, 10: 1024, 11: 2048, 12: 4096,
               13: 8192, 14: 16384, 15: 32768}
_RATES = {1: 88200, 2: 176400, 3: 192000, 4: 8000, 5: 16000,
          6: 22050, 7: 24000, 8: 32000, 9: 44100, 10: 48000,
          11: 96000}
_BPS_CODES = {1: 8, 2: 12, 4: 16, 5: 20, 6: 24}
_DECORRELATION = {8: "left/side", 9: "right/side", 10: "mid/side"}


def _read_utf8_number(reader: _BitReader) -> int:
    first = reader.read(8)
    if first < 0x80:
        return first
    # Count leading one bits = total byte count (FLAC variant).
    extra = 0
    mask = 0x80
    while first & mask:
        extra += 1
        mask >>= 1
    if extra < 2 or extra > 7:
        raise FlacError("invalid UTF-8 coded frame number")
    value = first & (0xFF >> (extra + 1)) if extra < 7 else 0
    for _ in range(extra - 1):
        cont = reader.read(8)
        if cont & 0xC0 != 0x80:
            raise FlacError("invalid UTF-8 coded frame number")
        value = (value << 6) | (cont & 0x3F)
    return value


@dataclass
class _FrameHeader:
    blocksize: int
    sample_rate: int
    channels: int
    decorrelation: str | None
    bits_per_sample: int
    number: int
    variable_blocksize: bool


def _read_frame_header(reader: _BitReader, data: bytes,
                       frame_start: int, info: FlacInfo
                       ) -> _FrameHeader:
    sync = reader.read(14)
    if sync != 0b11111111111110:
        raise FlacError(
            f"FLAC frame sync not found at byte {frame_start}")
    reader.read(1)  # reserved
    variable = reader.read(1) == 1
    bs_code = reader.read(4)
    rate_code = reader.read(4)
    chan_code = reader.read(4)
    bps_code = reader.read(3)
    reader.read(1)  # reserved
    number = _read_utf8_number(reader)
    if bs_code == 0:
        raise FlacError("reserved FLAC blocksize code 0")
    if bs_code == 6:
        blocksize = reader.read(8) + 1
    elif bs_code == 7:
        blocksize = reader.read(16) + 1
    else:
        blocksize = _BLOCKSIZES[bs_code]
    if rate_code == 0:
        rate = info.sample_rate
    elif rate_code == 12:
        rate = reader.read(8) * 1000
    elif rate_code == 13:
        rate = reader.read(16)
    elif rate_code == 14:
        rate = reader.read(16) * 10
    elif rate_code == 15:
        raise FlacError("invalid FLAC sample-rate code 15")
    else:
        rate = _RATES[rate_code]
    if chan_code < 8:
        channels, decorrelation = chan_code + 1, None
    elif chan_code in _DECORRELATION:
        channels, decorrelation = 2, _DECORRELATION[chan_code]
    else:
        raise FlacError(f"reserved FLAC channel assignment {chan_code}")
    if bps_code == 0:
        bps = info.bits_per_sample
    elif bps_code in _BPS_CODES:
        bps = _BPS_CODES[bps_code]
    else:
        raise FlacError(f"reserved FLAC sample-size code {bps_code}")
    header_end = reader.byte_pos()
    stored_crc8 = reader.read(8)
    if _crc(data[frame_start:header_end], _CRC8, 8) != stored_crc8:
        raise FlacError(
            f"FLAC frame header CRC-8 mismatch at byte {frame_start}")
    return _FrameHeader(blocksize, rate, channels, decorrelation,
                        bps, number, variable)


# ---------------------------------------------------------------- subframes

def _read_residual(reader: _BitReader, blocksize: int, order: int,
                   stats: FlacStats) -> list[int]:
    method = reader.read(2)
    if method == 0:
        param_bits, escape = 4, 0xF
    elif method == 1:
        param_bits, escape = 5, 0x1F
    else:
        raise FlacError(f"reserved FLAC residual coding method {method}")
    partition_order = reader.read(4)
    partitions = 1 << partition_order
    if blocksize % partitions:
        raise FlacError("FLAC blocksize not divisible by partitions")
    per_partition = blocksize // partitions
    residual: list[int] = []
    append = residual.append
    for part in range(partitions):
        count = per_partition - (order if part == 0 else 0)
        if count < 0:
            raise FlacError("FLAC residual partition underflow")
        param = reader.read(param_bits)
        if param == escape:
            stats.escape_partitions += 1
            raw_bits = reader.read(5)
            if raw_bits == 0:
                residual.extend([0] * count)
            else:
                for _ in range(count):
                    append(reader.read_signed(raw_bits))
        else:
            for _ in range(count):
                quotient = reader.read_unary()
                value = (quotient << param) | (
                    reader.read(param) if param else 0)
                append(value // 2 if value % 2 == 0
                       else -(value + 1) // 2)
    return residual


def _read_subframe(reader: _BitReader, blocksize: int, bps: int,
                   stats: FlacStats) -> list[int]:
    if reader.read(1) != 0:
        raise FlacError("FLAC subframe padding bit is not zero")
    sub_type = reader.read(6)
    wasted = 0
    if reader.read(1):
        wasted = reader.read_unary() + 1
    eff_bps = bps - wasted
    if eff_bps <= 0:
        raise FlacError("FLAC wasted bits exceed sample size")

    if sub_type == 0:  # constant
        stats.subframe_kinds.add("constant")
        sample = reader.read_signed(eff_bps) << wasted
        return [sample] * blocksize
    if sub_type == 1:  # verbatim
        stats.subframe_kinds.add("verbatim")
        return [reader.read_signed(eff_bps) << wasted
                for _ in range(blocksize)]
    if 0b001000 <= sub_type <= 0b001111:  # fixed predictor
        order = sub_type & 0x7
        if order > 4:
            raise FlacError(f"reserved FLAC fixed predictor order {order}")
        stats.subframe_kinds.add(f"fixed{order}")
        samples = [reader.read_signed(eff_bps)
                   for _ in range(order)]
        samples.extend(_read_residual(reader, blocksize, order, stats))
        for i in range(order, blocksize):
            r = samples[i]
            if order == 0:
                pred = 0
            elif order == 1:
                pred = samples[i - 1]
            elif order == 2:
                pred = 2 * samples[i - 1] - samples[i - 2]
            elif order == 3:
                pred = (3 * samples[i - 1] - 3 * samples[i - 2]
                        + samples[i - 3])
            else:
                pred = (4 * samples[i - 1] - 6 * samples[i - 2]
                        + 4 * samples[i - 3] - samples[i - 4])
            samples[i] = r + pred
    elif sub_type & 0b100000:  # LPC
        order = (sub_type & 0x1F) + 1
        stats.subframe_kinds.add("lpc")
        stats.max_lpc_order = max(stats.max_lpc_order, order)
        samples = [reader.read_signed(eff_bps)
                   for _ in range(order)]
        precision = reader.read(4) + 1
        if precision == 16:
            raise FlacError("invalid FLAC LPC coefficient precision")
        shift = reader.read_signed(5)
        coeffs = [reader.read_signed(precision)
                  for _ in range(order)]
        samples.extend(_read_residual(reader, blocksize, order, stats))
        for i in range(order, blocksize):
            acc = 0
            # coeffs[0] multiplies the most recent sample.
            for j, coeff in enumerate(coeffs):
                acc += coeff * samples[i - 1 - j]
            samples[i] += acc >> shift
    else:
        raise FlacError(f"reserved FLAC subframe type {sub_type:06b}")
    if wasted:
        samples = [s << wasted for s in samples]
    return samples


def _decorrelate(chan: list[list[int]], mode: str | None
                 ) -> list[list[int]]:
    if mode is None:
        return chan
    a, b = chan
    if mode == "left/side":
        return [a, [left - side for left, side in zip(a, b)]]
    if mode == "right/side":
        return [[side + right for side, right in zip(a, b)], b]
    # mid/side
    left, right = [], []
    for mid, side in zip(a, b):
        m = (mid << 1) | (side & 1)
        left.append((m + side) // 2)
        right.append((m - side) // 2)
    return [left, right]


# ---------------------------------------------------------------- DECODE

def iter_flac_frames(data: bytes, info: FlacInfo,
                     stats: FlacStats | None = None,
                     max_frames_samples: int | None = None):
    """Yield (channels_int, header) per frame, CRC-verified.
    Stops cleanly at end of stream; corruption raises."""
    stats = stats if stats is not None else FlacStats()
    reader = _BitReader(data, info.frames_offset)
    produced = 0
    while reader.pos < len(data):
        frame_start = reader.byte_pos()
        # Skip any trailing zero padding between frames.
        if data[frame_start] == 0:
            # A frame must start with sync; zero bytes at EOF are
            # padding some encoders append. Only tolerate all-zero.
            if all(b == 0 for b in data[frame_start:]):
                return
            raise FlacError(
                f"FLAC frame sync not found at byte {frame_start}")
        header = _read_frame_header(reader, data, frame_start, info)
        if header.sample_rate != info.sample_rate:
            raise FlacError(
                "FLAC frame sample rate differs from STREAMINFO")
        if header.channels != info.channels:
            raise FlacError(
                "FLAC frame channel count differs from STREAMINFO")
        chan = []
        for c in range(header.channels):
            bps = header.bits_per_sample
            if header.decorrelation and (
                    (header.decorrelation == "left/side" and c == 1)
                    or (header.decorrelation == "right/side" and c == 0)
                    or (header.decorrelation == "mid/side" and c == 1)):
                bps += 1  # side channel carries one extra bit
            chan.append(_read_subframe(reader, header.blocksize,
                                       bps, stats))
        if header.decorrelation:
            stats.decorrelation_modes.add(header.decorrelation)
        reader.align_byte()
        crc_pos = reader.byte_pos()
        stored_crc16 = reader.read(16)
        if _crc(data[frame_start:crc_pos], _CRC16, 16) != stored_crc16:
            raise FlacError(
                f"FLAC frame CRC-16 mismatch at byte {frame_start}: "
                "file is corrupt; refusing to emit wrong samples")
        stats.frames += 1
        produced += header.blocksize
        yield _decorrelate(chan, header.decorrelation), header
        if max_frames_samples is not None and \
                produced >= max_frames_samples:
            return


def decode_flac_channels(path: Path, info: FlacInfo | None = None,
                         max_seconds: float | None = None
                         ) -> tuple[list[list[int]], FlacInfo, FlacStats]:
    """DECODE to per-channel integer samples at native rate."""
    data = Path(path).read_bytes()
    info = info or parse_flac_header(data)
    stats = FlacStats()
    limit = None
    if max_seconds is not None:
        limit = int(max_seconds * info.sample_rate)
    chan: list[list[int]] = [[] for _ in range(info.channels)]
    for frame_chan, _header in iter_flac_frames(
            data, info, stats, limit):
        for c in range(info.channels):
            chan[c].extend(frame_chan[c])
    if limit is not None:
        chan = [c[:limit] for c in chan]
    if info.total_samples and limit is None and \
            len(chan[0]) != info.total_samples:
        raise FlacError(
            f"FLAC decoded {len(chan[0])} samples but STREAMINFO "
            f"declares {info.total_samples}: file is truncated "
            "or corrupt")
    return chan, info, stats


def ints_to_floats(chan: list[list[int]], bps: int
                   ) -> list[list[float]]:
    """Scale exactly as FFmpeg scales integer PCM to float."""
    scale = 1.0 / (1 << (bps - 1))
    return [[v * scale for v in c] for c in chan]
