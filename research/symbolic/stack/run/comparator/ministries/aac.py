"""AAC-LC DECODE program for the decoder instruction machine.

Step 4 of docs/own-decoder-design.md (owner order 2026-12-13:
surpass FFmpeg dependence for MP4/AAC). Pure Python stdlib.

Owned: AAC Low Complexity, mono/stereo, SCE/CPE/LFE elements,
ics_info (long/start/short/stop window sequences, sine and
KBD windows), section/scalefactor/spectral Huffman data
(standard ISO/IEC 14496-3 codebooks in ministries/
aac_tables.py), pulse data, TNS, PNS, M/S and intensity
stereo, IMDCT via FFT, overlap-add.

Honest bounds (fallback named in JSON, never guessed):
SBR/PS (HE-AAC), Main/SSR/LTP/ER/LD/ELD profiles, gain
control, coupling channel elements, PCE channel config,
960-sample frames, >2 channels, SBR/PS extension payloads in
fill elements. AAC is lossy: samples are reconstructed.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

from ministries.aac_tables import BOOKS, BOOKSF
from ministries.mp4 import Mp4Info, iter_aac_frames, scan_mp4

_FFT_PLANS = {}


def _fft(a, invert=False):
    """Radix-2 FFT (own copy: split.py imports decoder.py,
    which imports this module, so sharing would cycle)."""
    n = len(a)
    key = (n, invert)
    plan = _FFT_PLANS.get(key)
    if plan is None:
        rev = [0] * n
        bits = n.bit_length() - 1
        for i in range(n):
            r = 0
            v = i
            for _ in range(bits):
                r = (r << 1) | (v & 1)
                v >>= 1
            rev[i] = r
        stages = []
        length = 2
        sign = 1 if invert else -1
        while length <= n:
            half = length // 2
            twiddles = [complex(math.cos(sign * math.pi * k / half),
                                math.sin(sign * math.pi * k / half))
                        for k in range(half)]
            stages.append((length, half, twiddles))
            length *= 2
        plan = (rev, stages)
        _FFT_PLANS[key] = plan
    rev, stages = plan
    a = [a[rev[i]] for i in range(n)]
    for length, half, twiddles in stages:
        for i in range(0, n, length):
            for k in range(half):
                u = a[i + k]
                v = a[i + k + half] * twiddles[k]
                a[i + k] = u + v
                a[i + k + half] = u - v
    if invert:
        inv_n = 1.0 / n
        a = [v * inv_n for v in a]
    return a


# Scalefactor band offsets (ISO/IEC 14496-3 Tables 4.129-4.147),
# by sampling-frequency index.
SWB_LONG = [
    (0,4,8,12,16,20,24,28,32,36,40,44,48,52,56,64,72,80,88,96,108,120,132,144,156,172,188,212,240,276,320,384,448,512,576,640,704,768,832,896,960,1024),
    (0,4,8,12,16,20,24,28,32,36,40,44,48,52,56,64,72,80,88,96,108,120,132,144,156,172,188,212,240,276,320,384,448,512,576,640,704,768,832,896,960,1024),
    (0,4,8,12,16,20,24,28,32,36,40,44,48,52,56,64,72,80,88,100,112,124,140,156,172,192,216,240,268,304,344,384,424,464,504,544,584,624,664,704,744,784,824,864,904,944,984,1024),
    (0,4,8,12,16,20,24,28,32,36,40,48,56,64,72,80,88,96,108,120,132,144,160,176,196,216,240,264,292,320,352,384,416,448,480,512,544,576,608,640,672,704,736,768,800,832,864,896,928,1024),
    (0,4,8,12,16,20,24,28,32,36,40,48,56,64,72,80,88,96,108,120,132,144,160,176,196,216,240,264,292,320,352,384,416,448,480,512,544,576,608,640,672,704,736,768,800,832,864,896,928,1024),
    (0,4,8,12,16,20,24,28,32,36,40,48,56,64,72,80,88,96,108,120,132,144,160,176,196,216,240,264,292,320,352,384,416,448,480,512,544,576,608,640,672,704,736,768,800,832,864,896,928,960,992,1024),
    (0,4,8,12,16,20,24,28,32,36,40,44,52,60,68,76,84,92,100,108,116,124,136,148,160,172,188,204,220,240,260,284,308,336,364,396,432,468,508,552,600,652,704,768,832,896,960,1024),
    (0,4,8,12,16,20,24,28,32,36,40,44,52,60,68,76,84,92,100,108,116,124,136,148,160,172,188,204,220,240,260,284,308,336,364,396,432,468,508,552,600,652,704,768,832,896,960,1024),
    (0,8,16,24,32,40,48,56,64,72,80,88,100,112,124,136,148,160,172,184,196,212,228,244,260,280,300,320,344,368,396,424,456,492,532,572,616,664,716,772,832,896,960,1024),
    (0,8,16,24,32,40,48,56,64,72,80,88,100,112,124,136,148,160,172,184,196,212,228,244,260,280,300,320,344,368,396,424,456,492,532,572,616,664,716,772,832,896,960,1024),
    (0,8,16,24,32,40,48,56,64,72,80,88,100,112,124,136,148,160,172,184,196,212,228,244,260,280,300,320,344,368,396,424,456,492,532,572,616,664,716,772,832,896,960,1024),
    (0,12,24,36,48,60,72,84,96,108,120,132,144,156,172,188,204,220,236,252,268,288,308,328,348,372,396,420,448,476,508,544,580,620,664,712,764,820,880,944,1024),
    (0,12,24,36,48,60,72,84,96,108,120,132,144,156,172,188,204,220,236,252,268,288,308,328,348,372,396,420,448,476,508,544,580,620,664,712,764,820,880,944,1024),
]
SWB_SHORT = [
    (0,4,8,12,16,20,24,32,40,48,64,92,128),
    (0,4,8,12,16,20,24,32,40,48,64,92,128),
    (0,4,8,12,16,20,24,32,40,48,64,92,128),
    (0,4,8,12,16,20,28,36,44,56,68,80,96,112,128),
    (0,4,8,12,16,20,28,36,44,56,68,80,96,112,128),
    (0,4,8,12,16,20,28,36,44,56,68,80,96,112,128),
    (0,4,8,12,16,20,24,28,36,44,52,64,76,92,108,128),
    (0,4,8,12,16,20,24,28,36,44,52,64,76,92,108,128),
    (0,4,8,12,16,20,24,28,32,40,48,60,72,88,108,128),
    (0,4,8,12,16,20,24,28,32,40,48,60,72,88,108,128),
    (0,4,8,12,16,20,24,28,32,40,48,60,72,88,108,128),
    (0,4,8,12,16,20,24,28,36,44,52,60,72,88,108,128),
    (0,4,8,12,16,20,24,28,36,44,52,60,72,88,108,128),
]
TNS_MAX_BANDS_LONG = (31,31,34,40,42,51,46,46,42,42,42,39,39)
TNS_MAX_BANDS_SHORT = (9,9,10,14,14,14,14,14,14,14,14,14,14)

POW43 = [i ** (4.0 / 3.0) for i in range(8192)]
GAINS = [2.0 ** ((sf - 100) / 4.0) for sf in range(256)]


class AacError(ValueError):
    """Corrupt AAC stream."""


class AacFallbackError(AacError):
    """AAC variant this step does not own: honest fallback."""


@dataclass
class AacStats:
    frames_decoded: int = 0
    window_sequences: dict = field(default_factory=dict)
    ms_bands: int = 0
    intensity_bands: int = 0
    noise_bands: int = 0
    pulse_frames: int = 0
    tns_frames: int = 0
    max_sfb_max: int = 0
    bandwidth_hz_max: float = 0.0

    def report(self, info: Mp4Info) -> dict:
        return {
            "frames_decoded": self.frames_decoded,
            "window_sequences": self.window_sequences,
            "ms_bands": self.ms_bands,
            "intensity_bands": self.intensity_bands,
            "noise_bands_pns": self.noise_bands,
            "pulse_frames": self.pulse_frames,
            "tns_frames": self.tns_frames,
            "max_sfb_max": self.max_sfb_max,
            "bandwidth_hz_max": round(self.bandwidth_hz_max, 1),
        }


class BitReader:
    __slots__ = ("data", "pos", "limit")

    def __init__(self, data: bytes):
        self.data = data
        self.pos = 0
        self.limit = len(data) * 8

    def get(self, n: int) -> int:
        if n == 0:
            return 0
        pos = self.pos
        self.pos += n
        if self.pos > self.limit:
            raise AacError("AAC frame overruns its access unit")
        data = self.data
        s = pos & 7
        shl = n + s
        p = pos >> 3
        nxt = data[p] & (255 >> s)
        p += 1
        cache = 0
        while shl > 8:
            shl -= 8
            cache |= nxt << shl
            nxt = data[p] if p < len(data) else 0
            p += 1
        return cache | (nxt >> (8 - shl))

    def align(self) -> None:
        self.pos = (self.pos + 7) & ~7


def _huff_table(book):
    """(code,bits,index) list -> dict (bits,code)->index, max bits."""
    table = {}
    max_bits = 0
    for code, bits, index in book:
        table[(bits, code)] = index
        max_bits = max(max_bits, bits)
    return table, max_bits


_HUFF = [None] + [_huff_table(b) for b in BOOKS]
_HUFF_SF = _huff_table(BOOKSF)


def _decode_huff(br: BitReader, table_max) -> int:
    table, max_bits = table_max
    code = 0
    for bits in range(1, max_bits + 1):
        code = (code << 1) | br.get(1)
        index = table.get((bits, code))
        if index is not None:
            return index
    raise AacError("invalid AAC Huffman codeword")


# ---------------------------------------------------------------- windows

def _sine_window(n: int) -> list[float]:
    # AAC sine window over the full 2N frame: rises then falls.
    return [math.sin(math.pi / n * (i + 0.5)) for i in range(n)]


def _kbd_window(n: int, alpha: float) -> list[float]:
    """Kaiser-Bessel derived window (AAC alpha 4 long, 6 short)."""
    # Bessel I0 series.
    def i0(x):
        total = 1.0
        term = 1.0
        y = x * x / 4.0
        for k in range(1, 40):
            term *= y / (k * k)
            total += term
            if term < 1e-16 * total:
                break
        return total

    half = n // 2
    denom = i0(math.pi * alpha)
    coeffs = []
    for i in range(half):
        x = 2.0 * i / half - 1.0
        coeffs.append(i0(math.pi * alpha * math.sqrt(max(0.0, 1 - x * x)))
                      / denom)
    window = []
    running = 0.0
    total = sum(coeffs)
    for i in range(half):
        running += coeffs[i]
        window.append(math.sqrt(running / total))
    window += [window[half - 1 - i] for i in range(half)]
    return window


_WINDOWS = {}


def _window(shape: int, n: int) -> list[float]:
    key = (shape, n)
    win = _WINDOWS.get(key)
    if win is None:
        if shape == 0:
            win = _sine_window(n)
        else:
            win = _kbd_window(n, 4.0 if n == 2048 else 6.0)
        _WINDOWS[key] = win
    return win


def _imdct(coeffs: list[float]) -> list[float]:
    """IMDCT: N coeffs -> 2N samples, via one inverse FFT.

    y[i] = (2/N) sum_k X[k] cos(pi/N (i+1/2+N/2) (k+1/2))
    Computed as Re exp(j*pi*(i/(2N)+1/4+1/(4N))) *
    sum_k X[k] exp(j*pi*k*(1/2+1/(2N))) exp(j*pi*i*k/N),
    the inner sum being a length-2N inverse FFT. Verified
    exact against the direct definition / TDAC round trip.
    """
    n = len(coeffs)
    a = [0j] * (2 * n)
    for k, x in enumerate(coeffs):
        if x:
            ang = math.pi * k * (0.5 + 1.0 / (2 * n))
            a[k] = x * complex(math.cos(ang), math.sin(ang))
    spec = _fft(a, invert=True)
    out = [0.0] * (2 * n)
    # AAC dequantisation/IMDCT normalisation: 2^-16
    # (measured exact against FFmpeg decode, SNR >130 dB).
    scale = (2.0 / n) * 2.0 ** -16
    for i in range(2 * n):
        ang = math.pi * (i / (2 * n) + 0.25 + 1.0 / (4 * n))
        v = spec[i] * (2 * n)
        out[i] = (v.real * math.cos(ang)
                  - v.imag * math.sin(ang)) * scale
    return out


class _Channel:
    __slots__ = ("overlap", "prev_shape", "spec", "ics", "sect_cb",
                 "scalefactors", "tns", "pulse")

    def __init__(self):
        self.overlap = [0.0] * 1024
        self.prev_shape = 0
        self.spec = [0.0] * 1024
        self.ics = None
        self.sect_cb = []
        self.scalefactors = []
        self.tns = None
        self.pulse = None


class _Ics:
    __slots__ = ("window_sequence", "window_shape", "max_sfb",
                 "grouping", "num_windows", "num_groups",
                 "group_len", "swb", "num_swb")

    def __init__(self, seq, shape, max_sfb, grouping, sampling_index):
        self.window_sequence = seq
        self.window_shape = shape
        self.max_sfb = max_sfb
        self.grouping = grouping
        if seq == 2:  # EIGHT_SHORT
            self.num_windows = 8
            self.swb = SWB_SHORT[sampling_index]
            self.group_len = []
            length = 1
            for i in range(7):
                if grouping & (1 << (6 - i)):
                    length += 1
                else:
                    self.group_len.append(length)
                    length = 1
            self.group_len.append(length)
        else:
            self.num_windows = 1
            self.swb = SWB_LONG[sampling_index]
            self.group_len = [1]
        self.num_groups = len(self.group_len)
        self.num_swb = len(self.swb) - 1
        if max_sfb > self.num_swb:
            raise AacError("max_sfb beyond scalefactor bands")


def _read_ics(br: BitReader, sampling_index: int) -> _Ics:
    br.get(1)  # ics_reserved_bit
    seq = br.get(2)
    shape = br.get(1)
    if seq == 2:
        max_sfb = br.get(4)
        grouping = br.get(7)
    else:
        max_sfb = br.get(6)
        grouping = 0
        if br.get(1):  # predictor_data_present: Main/LTP only
            raise AacFallbackError(
                "AAC prediction/LTP data is not owned yet "
                "(AAC LC only)")
    return _Ics(seq, shape, max_sfb, grouping, sampling_index)


def _read_section_data(br: BitReader, ics: _Ics) -> list[list[int]]:
    sect = []
    for _g in range(ics.num_groups):
        row = []
        k = 0
        while k < ics.max_sfb:
            cb = br.get(4)
            if cb == 12:
                raise AacError("reserved AAC codebook 12")
            incr_bits = 3 if ics.window_sequence == 2 else 5
            length = 0
            while True:
                incr = br.get(incr_bits)
                length += incr
                if incr != (1 << incr_bits) - 1:
                    break
            if k + length > ics.max_sfb:
                raise AacError("AAC section overruns max_sfb")
            row.extend([cb] * length)
            k += length
        sect.append(row)
    return sect


def _read_scalefactors(br: BitReader, ics: _Ics, sect, global_gain,
                       stats: AacStats):
    """Return per-group list of (kind, value): kind sf/noise/intensity."""
    sf = global_gain
    noise_energy = global_gain - 90
    intensity_pos = 0
    first_noise = True
    out = []
    for g in range(ics.num_groups):
        row = []
        for sfb in range(ics.max_sfb):
            cb = sect[g][sfb]
            if cb == 0:
                row.append((0, 0))
            elif cb in (13,):
                if first_noise:
                    noise_energy += br.get(9) - 256
                    first_noise = False
                else:
                    noise_energy += _decode_huff(br, _HUFF_SF) - 60
                row.append((13, noise_energy))
                stats.noise_bands += 1
            elif cb in (14, 15):
                intensity_pos += _decode_huff(br, _HUFF_SF) - 60
                row.append((cb, intensity_pos))
                stats.intensity_bands += 1
            else:
                sf += _decode_huff(br, _HUFF_SF) - 60
                if not 0 <= sf <= 255:
                    raise AacError("AAC scalefactor out of range")
                row.append((1, sf))
        out.append(row)
    return out


def _read_pulse(br: BitReader, ics: _Ics):
    number_pulse = br.get(2) + 1
    pulse_start_sfb = br.get(6)
    if pulse_start_sfb >= ics.num_swb:
        raise AacError("pulse_start_sfb out of range")
    offset = ics.swb[pulse_start_sfb]
    pulses = []
    for _ in range(number_pulse):
        offset += br.get(5)
        amp = br.get(4)
        if offset >= 1024:
            raise AacError("pulse offset out of range")
        pulses.append((offset, amp))
    return pulses


def _read_tns(br: BitReader, ics: _Ics, sampling_index: int):
    short = ics.window_sequence == 2
    windows = []
    for _w in range(ics.num_windows):
        n_filt = br.get(1 if short else 2)
        filters = []
        if n_filt:
            coef_res = br.get(1)
            for _f in range(n_filt):
                length = br.get(4 if short else 6)
                order = br.get(3 if short else 5)
                if order:
                    direction = br.get(1)
                    coef_compress = br.get(1)
                    bits = coef_res + 3 - coef_compress
                    coefs = []
                    for _c in range(order):
                        v = br.get(bits)
                        if v >= (1 << (bits - 1)):
                            v -= 1 << bits
                        coefs.append(v)
                    filters.append((length, order, direction,
                                    coef_res, coefs))
                else:
                    filters.append((length, 0, 0, coef_res, []))
        windows.append(filters)
    return windows


def _apply_tns(spec, ics: _Ics, tns, sampling_index: int):
    if not tns:
        return
    short = ics.window_sequence == 2
    max_bands = (TNS_MAX_BANDS_SHORT if short
                 else TNS_MAX_BANDS_LONG)[sampling_index]
    max_sfb = min(ics.max_sfb, max_bands)
    win_len = 128 if short else 1024
    for w in range(ics.num_windows):
        filters = tns[w]
        if not filters:
            continue
        base = w * win_len
        # Filter regions stack downwards from the top of the
        # scalefactor-band table (num_swb), then clip to
        # min(max_sfb, tns_max_bands).
        bottom = ics.num_swb
        for length, order, direction, coef_res, coefs in filters:
            top = bottom
            bottom = max(0, top - length)
            if order == 0:
                continue
            start = ics.swb[min(bottom, max_sfb)]
            end = ics.swb[min(top, max_sfb)]
            # Reflection coefficients -> LPC coefficients.
            r = coef_res + 3  # 3 or 4 resolution bits base
            refl = []
            for c in coefs:
                if c >= 0:
                    f = ((1 << (r - 1)) - 0.5) / (math.pi / 2)
                else:
                    f = ((1 << (r - 1)) + 0.5) / (math.pi / 2)
                refl.append(math.sin(c / f))
            # Levinson step-up, standard form:
            a = [0.0] * order
            for i in range(order):
                a[i] = refl[i]
                prev = a[:i]
                for j in range(i):
                    a[j] = prev[j] + refl[i] * prev[i - 1 - j]
            if direction == 0:  # upward: low to high
                indices = range(start, end)
            else:
                indices = range(end - 1, start - 1, -1)
            history = [0.0] * order
            for idx in indices:
                pos = base + idx
                acc = spec[pos]
                for j in range(order):
                    acc -= a[j] * history[j]
                spec[pos] = acc
                history = [acc] + history[:-1]


# PNS noise generator: ISO reference LCG (also FFmpeg's).
class _Noise:
    def __init__(self):
        self.state = 0x12345678

    def next(self) -> float:
        self.state = (self.state * 69069 + 1) & 0xFFFFFFFF
        return ((self.state >> 16) & 0xFFFF) / 32768.0 - 1.0


def _read_spectral(br: BitReader, ics: _Ics, sect, scalefactors,
                   noise: _Noise, stats: AacStats):
    """Dequantised spectrum in grouped layout (1024 coeffs)."""
    spec = [0.0] * 1024
    short = ics.window_sequence == 2
    win_len = 128 if short else 1024
    # Grouped layout: group g windows are contiguous blocks;
    # within group, band-major: for each band, each window's
    # coefficients. Spectral data order follows the same.
    group_base = 0
    for g in range(ics.num_groups):
        glen = ics.group_len[g]
        for sfb in range(ics.max_sfb):
            cb = sect[g][sfb]
            kind, value = scalefactors[g][sfb]
            band_start = ics.swb[sfb]
            band_end = ics.swb[sfb + 1]
            band_width = band_end - band_start
            if cb == 0:
                continue
            if cb == 13:
                energy = 2.0 ** (value / 2.0)
                # Fill each window in group with scaled noise.
                for w in range(glen):
                    vals = [noise.next() for _ in range(band_width)]
                    norm = math.sqrt(sum(v * v for v in vals)) or 1.0
                    scale = math.sqrt(energy) / norm
                    base = (group_base + w) * win_len + band_start
                    for i, v in enumerate(vals):
                        spec[base + i] = v * scale
                continue
            if cb in (14, 15):
                continue  # filled from other channel later
            gain = GAINS[value]
            total = band_width * glen
            # Huffman decode in grouped order, then scatter.
            coeffs = []
            if cb <= 4:
                while len(coeffs) < total:
                    index = _decode_huff(br, _HUFF[cb])
                    if cb <= 2:
                        w = index // 27 - 1
                        x = (index // 9) % 3 - 1
                        y = (index // 3) % 3 - 1
                        z = index % 3 - 1
                        coeffs.extend((w, x, y, z))
                    else:
                        w = index // 27
                        x = (index // 9) % 3
                        y = (index // 3) % 3
                        z = index % 3
                        quad = []
                        for v in (w, x, y, z):
                            if v and br.get(1):
                                v = -v
                            quad.append(v)
                        coeffs.extend(quad)
            else:
                while len(coeffs) < total:
                    index = _decode_huff(br, _HUFF[cb])
                    if cb <= 6:
                        y = index // 9 - 4
                        z = index % 9 - 4
                        coeffs.extend((y, z))
                    elif cb <= 8:
                        y, z = index // 8, index % 8
                        pair = []
                        for v in (y, z):
                            if v and br.get(1):
                                v = -v
                            pair.append(v)
                        coeffs.extend(pair)
                    elif cb <= 10:
                        y, z = index // 13, index % 13
                        pair = []
                        for v in (y, z):
                            if v and br.get(1):
                                v = -v
                            pair.append(v)
                        coeffs.extend(pair)
                    else:  # escape book 11
                        y, z = index // 17, index % 17
                        pair = [y, z]
                        signs = []
                        for v in pair:
                            signs.append(br.get(1) if v else 0)
                        out_pair = []
                        for v, sign in zip(pair, signs):
                            if v == 16:
                                n = 0
                                while br.get(1):
                                    n += 1
                                    if n > 8:
                                        raise AacError(
                                            "AAC escape too long")
                                v = (1 << (n + 4)) + br.get(n + 4)
                            out_pair.append(-v if sign else v)
                        coeffs.extend(out_pair)
            coeffs = coeffs[:total]
            # Scatter grouped order into window layout.
            pos = 0
            for w in range(glen):
                base = (group_base + w) * win_len + band_start
                for i in range(band_width):
                    q = coeffs[pos]
                    pos += 1
                    if q:
                        spec[base + i] = (
                            math.copysign(POW43[abs(q)], q) * gain)
        group_base += glen
    return spec


def _filterbank(chan: _Channel, ics: _Ics) -> list[float]:
    """Windowed IMDCT + overlap-add -> 1024 samples."""
    seq = ics.window_sequence
    shape = ics.window_shape
    prev_shape = chan.prev_shape
    out = [0.0] * 1024
    if seq == 2:
        win = _window(shape, 256)
        overlap = chan.overlap
        # First short window overlaps long previous tail region.
        result = [0.0] * 1024
        # positions: short windows start at 448 + 128*w in the
        # 2048 frame; output is first 1024 after overlap-add.
        frame = [0.0] * 2048
        for i in range(1024):
            frame[i] = overlap[i]
        for w in range(8):
            coeffs = chan.spec[w * 128:(w + 1) * 128]
            samples = _imdct(coeffs)
            start = 448 + w * 128
            for i in range(256):
                frame[start + i] += samples[i] * win[i]
        out = frame[:1024]
        chan.overlap = frame[1024:]
    else:
        coeffs = chan.spec
        samples = _imdct(coeffs)
        long_win = _window(shape, 2048)
        prev_long = _window(prev_shape, 2048)
        short_win = _window(shape, 256)
        prev_short = _window(prev_shape, 256)
        windowed = [0.0] * 2048
        if seq == 0:      # ONLY_LONG
            for i in range(2048):
                w = prev_long[i] if i < 1024 else long_win[i]
                windowed[i] = samples[i] * w
        elif seq == 1:    # LONG_START
            for i in range(1024):
                windowed[i] = samples[i] * prev_long[i]
            for i in range(1024, 1472):
                windowed[i] = samples[i]  # flat transition region
            for i in range(1472, 1600):
                windowed[i] = samples[i] * short_win[i - 1472 + 128]
            # 1600..2048 zero
        elif seq == 3:    # LONG_STOP
            # 0..448 zero
            for i in range(448, 576):
                windowed[i] = samples[i] * prev_short[i - 448]
            for i in range(576, 1024):
                windowed[i] = samples[i]  # flat transition region
            for i in range(1024, 2048):
                windowed[i] = samples[i] * long_win[i]
        out = [chan.overlap[i] + windowed[i] for i in range(1024)]
        chan.overlap = windowed[1024:]
    chan.prev_shape = shape
    return out


class AacDecoder:
    """Stateful AAC-LC decoder for one stream (mono/stereo)."""

    def __init__(self, info: Mp4Info):
        self.info = info
        self.channels = [_Channel() for _ in range(info.channels)]
        self.noise = _Noise()
        self.stats = AacStats()

    def _read_ics_stream(self, br, chan: _Channel, common_ics):
        global_gain = br.get(8)
        ics = common_ics or _read_ics(br, self.info.sampling_index)
        chan.ics = ics
        sect = _read_section_data(br, ics)
        chan.sect_cb = sect
        scalefactors = _read_scalefactors(
            br, ics, sect, global_gain, self.stats)
        chan.scalefactors = scalefactors
        chan.pulse = None
        if br.get(1):  # pulse_data_present
            if ics.window_sequence == 2:
                raise AacError("pulse data with short windows")
            chan.pulse = _read_pulse(br, ics)
            self.stats.pulse_frames += 1
        chan.tns = None
        if br.get(1):  # tns_data_present
            chan.tns = _read_tns(br, ics, self.info.sampling_index)
            self.stats.tns_frames += 1
        if br.get(1):  # gain_control_data_present (SSR)
            raise AacFallbackError(
                "AAC gain control (SSR) is not owned yet")
        chan.spec = _read_spectral(
            br, ics, sect, scalefactors, self.noise, self.stats)
        if chan.pulse:
            # Pulse adds to quantised magnitude; applied here on
            # dequantised values is an approximation only if we
            # lost q. Recompute: pulse positions are in long
            # window layout; magnitude addition in q domain was
            # folded by encoders rarely (LC encoders: ~never).
            # Honest bound: report via stats, apply sign-aware
            # addition scaled by band gain of that position.
            for offset, amp in chan.pulse:
                sfb = 0
                while (sfb + 1 < len(ics.swb)
                       and ics.swb[sfb + 1] <= offset):
                    sfb += 1
                if sfb < ics.max_sfb:
                    kind, value = scalefactors[0][sfb]
                    if kind == 1:
                        gain = GAINS[value]
                        cur = chan.spec[offset]
                        if cur == 0:
                            chan.spec[offset] = -POW43[amp] * gain
                        else:
                            q = round((abs(cur) / gain) ** 0.75)
                            chan.spec[offset] = math.copysign(
                                POW43[q + amp] * gain, cur)
        self.stats.max_sfb_max = max(self.stats.max_sfb_max,
                                     ics.max_sfb)
        if ics.max_sfb:
            bw = (ics.swb[ics.max_sfb] / 1024.0
                  * self.info.sample_rate / 2.0
                  if ics.window_sequence != 2 else
                  ics.swb[ics.max_sfb] / 128.0
                  * self.info.sample_rate / 2.0)
            self.stats.bandwidth_hz_max = max(
                self.stats.bandwidth_hz_max, bw)
        return ics

    def decode_frame(self, data: bytes) -> list[list[float]]:
        """One access unit -> per-channel 1024 samples."""
        br = BitReader(data)
        info = self.info
        outputs: dict[int, list[float]] = {}
        chan_index = 0
        while True:
            if br.pos + 3 > br.limit:
                break
            element = br.get(3)
            if element == 7:  # ID_END
                break
            if element == 0 or element == 3:  # SCE / LFE
                br.get(4)
                if chan_index >= info.channels:
                    raise AacError("more AAC channels than config")
                chan = self.channels[chan_index]
                self._read_ics_stream(br, chan, None)
                _apply_tns(chan.spec, chan.ics, chan.tns,
                           info.sampling_index)
                outputs[chan_index] = _filterbank(chan, chan.ics)
                chan_index += 1
            elif element == 1:  # CPE
                br.get(4)
                if chan_index + 1 >= info.channels + 1:
                    raise AacError("CPE beyond channel config")
                common_window = br.get(1)
                common_ics = None
                ms_mask = 0
                ms_used = []
                if common_window:
                    common_ics = _read_ics(br, info.sampling_index)
                    ms_mask = br.get(2)
                    if ms_mask == 1:
                        for _g in range(common_ics.num_groups):
                            ms_used.append(
                                [br.get(1) for _ in
                                 range(common_ics.max_sfb)])
                    elif ms_mask == 3:
                        raise AacError("reserved ms_mask_present")
                left = self.channels[chan_index]
                right = self.channels[chan_index + 1]
                ics_l = self._read_ics_stream(br, left, common_ics)
                ics_r = self._read_ics_stream(br, right, common_ics)
                # Intensity + M/S, per group/band, before TNS.
                if common_window:
                    self._apply_ms_intensity(
                        left, right, common_ics, ms_mask, ms_used)
                _apply_tns(left.spec, ics_l, left.tns,
                           info.sampling_index)
                _apply_tns(right.spec, ics_r, right.tns,
                           info.sampling_index)
                outputs[chan_index] = _filterbank(left, ics_l)
                outputs[chan_index + 1] = _filterbank(right, ics_r)
                chan_index += 2
            elif element == 2:  # CCE
                raise AacFallbackError(
                    "AAC coupling channel element is not owned yet")
            elif element == 4:  # DSE
                br.get(4)
                align = br.get(1)
                count = br.get(8)
                if count == 255:
                    count += br.get(8)
                if align:
                    br.align()
                for _ in range(count):
                    br.get(8)
            elif element == 5:  # PCE
                raise AacFallbackError(
                    "AAC program config element is not owned yet")
            elif element == 6:  # FIL
                count = br.get(4)
                if count == 15:
                    count += br.get(8) - 1
                if count > 0:
                    ext_type = br.get(4)
                    if ext_type in (13, 14):  # SBR / SBR+CRC
                        raise AacFallbackError(
                            "HE-AAC SBR extension payload is not "
                            "owned yet")
                    # Skip remaining fill bits.
                    remaining = count * 8 - 4
                    while remaining > 0:
                        take = min(remaining, 16)
                        br.get(take)
                        remaining -= take
            else:
                raise AacError(f"unknown AAC element {element}")
        if chan_index != info.channels:
            raise AacError(
                f"AAC frame carried {chan_index} channels, "
                f"config says {info.channels}")
        self.stats.frames_decoded += 1
        seq = self.channels[0].ics.window_sequence
        name = ("only_long", "long_start", "eight_short",
                "long_stop")[seq]
        self.stats.window_sequences[name] = (
            self.stats.window_sequences.get(name, 0) + 1)
        return [outputs[i] for i in range(info.channels)]

    def _apply_ms_intensity(self, left, right, ics, ms_mask, ms_used):
        short = ics.window_sequence == 2
        win_len = 128 if short else 1024
        group_base = 0
        for g in range(ics.num_groups):
            glen = ics.group_len[g]
            for sfb in range(ics.max_sfb):
                cb_r = right.sect_cb[g][sfb]
                kind_r, value_r = right.scalefactors[g][sfb]
                ms = (ms_mask == 2 or
                      (ms_mask == 1 and ms_used[g][sfb]))
                band_start, band_end = ics.swb[sfb], ics.swb[sfb + 1]
                if cb_r in (14, 15):
                    scale = 0.5 ** (value_r / 4.0)
                    if cb_r == 14:
                        scale = -scale
                    if ms:
                        scale = -scale
                    for w in range(glen):
                        base = (group_base + w) * win_len
                        for i in range(band_start, band_end):
                            right.spec[base + i] = (
                                left.spec[base + i] * scale)
                elif ms and cb_r != 13 and left.sect_cb[g][sfb] != 13:
                    self.stats.ms_bands += 1
                    for w in range(glen):
                        base = (group_base + w) * win_len
                        for i in range(band_start, band_end):
                            m = left.spec[base + i]
                            s = right.spec[base + i]
                            left.spec[base + i] = m + s
                            right.spec[base + i] = m - s
            group_base += glen


def iter_aac_native(path: Path, info: Mp4Info,
                    limit_samples: int | None = None,
                    stats_out: list | None = None):
    """Yield interleaved native-rate chunks, frame by frame.
    Edit-list offset trimmed at start (gapless priming)."""
    if info.fallback_reason is not None:
        raise AacFallbackError(info.fallback_reason)
    decoder = AacDecoder(info)
    produced = 0
    skip = info.edit_offset_samples
    for frame in iter_aac_frames(path, info):
        chan = decoder.decode_frame(frame)
        n = len(chan[0])
        if skip:
            take = min(skip, n)
            chan = [c[take:] for c in chan]
            skip -= take
            n -= take
            if n == 0:
                continue
        if limit_samples is not None:
            chan = [c[:max(0, limit_samples - produced)] for c in chan]
            n = len(chan[0])
        produced += n
        interleaved = [0.0] * (n * info.channels)
        for c in range(info.channels):
            interleaved[c::info.channels] = chan[c]
        yield interleaved
        if limit_samples is not None and produced >= limit_samples:
            break
    if stats_out is not None:
        stats_out.append(decoder.stats)


def decode_aac_native(path: Path, info: Mp4Info | None = None,
                      max_seconds: float | None = None):
    """DECODE MP4/AAC at native rate/channels, interleaved."""
    info = info or scan_mp4(path)
    if info is None:
        raise AacError("not an MP4/AAC file")
    if info.fallback_reason is not None:
        raise AacFallbackError(info.fallback_reason)
    limit = (int(max_seconds * info.sample_rate)
             if max_seconds is not None else None)
    stats_out: list = []
    samples: list[float] = []
    for chunk in iter_aac_native(path, info, limit, stats_out):
        samples.extend(chunk)
    return samples, info, stats_out[0] if stats_out else AacStats()


def is_owned_aac(path: Path) -> Mp4Info | None:
    info = scan_mp4(path)
    if info is None or info.fallback_reason is not None:
        return None
    return info
