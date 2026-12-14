"""Native MP3 DECODE program for the decoder instruction machine.

Step 3 of docs/own-decoder-design.md: MP3 as the third DECODE
program in the same machine that owns WAV and FLAC, built
with bounds after the measured judgement prototype
(SNR 116-123 dB vs FFmpeg, ~3.6x realtime stereo decode).

Algorithm and normative tables ported from minimp3
(CC0-1.0 public domain, https://github.com/lieff/minimp3),
scalar paths, float output; tables in ministries/mp3_tables.py.
What is TinyTunes' own: the instruction-machine contract,
header scan/probe, Xing/LAME delay trim, discards REPORT
(bitrate, bandwidth, joint/MS shares, reservoir, block
types), and the honesty bounds.

Bounds (owner-ruled, never guessed): intensity-stereo
frames, free format, Layer I/II, and mid-file rate/channel
changes are detected by header scan and fall back to FFmpeg
named in JSON (explicit error when FFmpeg is absent). CRC
is counted, not verified. MP3 is lossy: samples are
reconstructed, exactness is labelled as such.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from ministries.mp3_tables import (
    SCF_LONG, SCF_MIXED, SCF_SHORT, SYNTH_WIN, TAB32, TAB33,
    TABINDEX, LINBITS, TABS)


POW43 = [i ** (4.0 / 3.0) for i in range(8208)]
MASK32 = 0xFFFFFFFF


class BS:
    __slots__ = ("buf", "pos", "limit")

    def __init__(self, buf, pos=0, limit=None):
        self.buf = buf
        self.pos = pos
        self.limit = len(buf) * 8 if limit is None else limit

    def get(self, n):
        if n == 0:
            return 0
        pos = self.pos
        self.pos += n
        if self.pos > self.limit:
            return 0
        buf = self.buf
        s = pos & 7
        shl = n + s
        p = pos >> 3
        nxt = buf[p] & (255 >> s)
        p += 1
        cache = 0
        while shl > 8:
            shl -= 8
            cache |= nxt << shl
            nxt = buf[p]
            p += 1
        return cache | (nxt >> (8 - shl))


def hdr_valid(h):
    # B1 (bug hunt 2026-12-14): an empty/short file is not a
    # valid header, never an IndexError. Callers treat False
    # as "not owned MP3" and refuse/fall back honestly.
    return (len(h) >= 4
            and h[0] == 0xFF and ((h[1] & 0xF0) == 0xF0 or (h[1] & 0xFE) == 0xE2)
            and ((h[1] >> 1) & 3) != 0 and (h[2] >> 4) != 15 and ((h[2] >> 2) & 3) != 3)


def hdr_bitrate_kbps(h):
    halfrate = (
        ((0,4,8,12,16,20,24,28,32,40,48,56,64,72,80),
         (0,4,8,12,16,20,24,28,32,40,48,56,64,72,80),
         (0,16,24,28,32,40,48,56,64,72,80,88,96,112,128)),
        ((0,16,20,24,28,32,40,48,56,64,80,96,112,128,160),
         (0,16,24,28,32,40,48,56,64,80,96,112,128,160,192),
         (0,16,32,48,64,80,96,112,128,144,160,176,192,208,224)),
    )
    return 2 * halfrate[1 if h[1] & 8 else 0][((h[1] >> 1) & 3) - 1][h[2] >> 4]


def hdr_hz(h):
    return (44100, 48000, 32000)[(h[2] >> 2) & 3] >> (0 if h[1] & 8 else 1) >> (0 if h[1] & 0x10 else 1)


def hdr_frame_bytes(h):
    samples = 384 if (h[1] & 6) == 6 else (1152 >> (1 if (h[1] & 14) == 2 else 0))
    fb = samples * hdr_bitrate_kbps(h) * 125 // hdr_hz(h)
    if (h[1] & 6) == 6:
        fb &= ~3
    return fb + (4 if (h[1] & 6) == 6 and h[2] & 2 else 1 if h[2] & 2 else 0)


class Gr:
    __slots__ = ("sfbtab","part23","big_values","global_gain","scalefac_compress",
                 "block_type","mixed","n_long","n_short","table_select","region_count",
                 "subblock_gain","preflag","scalefac_scale","count1_table","scfsi")


def read_side_info(bs, hdr):
    grs = []
    mpeg1 = bool(hdr[1] & 8)
    mono = (hdr[3] & 0xC0) == 0xC0
    gr_count = 1 if mono else 2
    my_sr = ((hdr[2] >> 2) & 3) + (((hdr[1] >> 3) & 1) + ((hdr[1] >> 4) & 1)) * 3
    sr_idx = my_sr - (1 if my_sr != 0 else 0)
    if mpeg1:
        gr_count *= 2
        main_data_begin = bs.get(9)
        scfsi = bs.get(7 + gr_count)
    else:
        main_data_begin = bs.get(8 + gr_count) >> gr_count
        scfsi = 0
    part_sum = 0
    for _ in range(gr_count):
        if mono:
            scfsi <<= 4
        gr = Gr()
        gr.part23 = bs.get(12); part_sum += gr.part23
        gr.big_values = bs.get(9)
        if gr.big_values > 288:
            return None, -1
        gr.global_gain = bs.get(8)
        gr.scalefac_compress = bs.get(4 if mpeg1 else 9)
        gr.sfbtab = SCF_LONG[sr_idx]; gr.n_long = 22; gr.n_short = 0
        gr.subblock_gain = [0, 0, 0]
        if bs.get(1):
            gr.block_type = bs.get(2)
            if not gr.block_type:
                return None, -1
            gr.mixed = bs.get(1)
            gr.region_count = [7, 255, 255]
            if gr.block_type == 2:
                scfsi &= 0x0F0F
                if not gr.mixed:
                    gr.region_count[0] = 8
                    gr.sfbtab = SCF_SHORT[sr_idx]; gr.n_long = 0; gr.n_short = 39
                else:
                    gr.sfbtab = SCF_MIXED[sr_idx]
                    gr.n_long = 8 if mpeg1 else 6; gr.n_short = 30
            tables = bs.get(10) << 5
            gr.subblock_gain = [bs.get(3), bs.get(3), bs.get(3)]
        else:
            gr.block_type = 0; gr.mixed = 0
            tables = bs.get(15)
            gr.region_count = [bs.get(4), bs.get(3), 255]
        gr.table_select = [tables >> 10, (tables >> 5) & 31, tables & 31]
        gr.preflag = bs.get(1) if mpeg1 else (1 if gr.scalefac_compress >= 500 else 0)
        gr.scalefac_scale = bs.get(1)
        gr.count1_table = bs.get(1)
        gr.scfsi = (scfsi >> 12) & 15
        scfsi <<= 4
        grs.append(gr)
    if part_sum + bs.pos > bs.limit + main_data_begin * 8:
        return None, -1
    return grs, main_data_begin


SCF_PARTITIONS = (
    (6,5,5,5,6,5,5,5,6,5,7,3,11,10,0,0,7,7,7,0,6,6,6,3,8,8,5,0),
    (8,9,6,12,6,9,9,9,6,9,12,6,15,18,0,0,6,15,12,0,6,12,9,6,6,18,9,0),
    (9,9,6,12,9,9,9,9,9,9,12,6,18,18,0,0,12,12,12,0,12,9,9,6,15,12,9,0),
)


def decode_scalefactors(hdr, ist_pos, bs, gr, ch):
    part = SCF_PARTITIONS[(1 if gr.n_short else 0) + (0 if gr.n_long else 1)]
    mpeg1 = bool(hdr[1] & 8)
    scfsi = gr.scfsi
    if mpeg1:
        p = (0,1,2,3,12,5,6,7,9,10,11,13,14,15,18,19)[gr.scalefac_compress]
        scf_size = [p >> 2, p >> 2, p & 3, p & 3]
    else:
        g_mod = (5,5,4,4,5,5,4,1,4,3,1,1,5,6,6,1,4,4,4,1,4,3,1,1)
        ist = 1 if (hdr[3] & 0x10) and ch else 0
        sfc = gr.scalefac_compress >> ist
        k = ist * 12
        scf_size = [0, 0, 0, 0]
        while sfc >= 0:
            modprod = 1
            for i in (3, 2, 1, 0):
                scf_size[i] = sfc // modprod % g_mod[k + i]
                modprod *= g_mod[k + i]
            sfc -= modprod
            k += 4
        part = part[k - 4:] if False else part  # partition offset handled below
        # minimp3: scf_partition += k after loop (k already advanced past used row)
        part = SCF_PARTITIONS[(1 if gr.n_short else 0) + (0 if gr.n_long else 1)][k:]
        scfsi = -16
    iscf = [0] * 40
    off = 0
    s = scfsi
    for i in range(4):
        if i >= len(part) or not part[i]:
            break
        cnt = part[i]
        if s & 8:
            iscf[off:off+cnt] = ist_pos[off:off+cnt]
        else:
            bits = scf_size[i]
            if not bits:
                for k2 in range(cnt):
                    iscf[off+k2] = 0; ist_pos[off+k2] = 0
            else:
                max_scf = (1 << bits) - 1 if s < 0 else -1
                for k2 in range(cnt):
                    v = bs.get(bits)
                    ist_pos[off+k2] = 255 if v == max_scf else v
                    iscf[off+k2] = v
        off += cnt
        s *= 2
    scf_shift = gr.scalefac_scale + 1
    if gr.n_short:
        sh = 3 - scf_shift
        for i in range(0, gr.n_short, 3):
            for w in range(3):
                idx = gr.n_long + i + w
                iscf[idx] = (iscf[idx] + (gr.subblock_gain[w] << sh)) & 0xFF
    elif gr.preflag:
        for i, v in enumerate((1,1,1,1,2,2,3,3,3,2)):
            iscf[11+i] = (iscf[11+i] + v) & 0xFF
    ms = (hdr[3] & 0xE0) == 0x60
    gain_exp = gr.global_gain - 4 - 210 - (2 if ms else 0)
    gain = 2048.0 * 2.0 ** (-(44 - gain_exp) / 4.0)
    scf = [0.0] * 40
    for i in range(gr.n_long + gr.n_short):
        scf[i] = gain * 2.0 ** (-(iscf[i] << scf_shift) / 4.0)
    return scf


def huffman(dst, base, bs, gr, scf, limit):
    """dst flat grbuf; base channel offset. Returns highest nonzero index in granule."""
    tabs = TABS
    buf = bs.buf
    end = bs.limit // 8
    next_ptr = bs.pos // 8
    cache = 0
    for pf in range(4):
        cache = ((cache << 8) | (buf[next_ptr+pf] if next_ptr+pf < end else 0)) & MASK32
    cache = (cache << (bs.pos & 7)) & MASK32
    next_ptr += 4
    sh = (bs.pos & 7) - 8
    big = gr.big_values
    sfb = gr.sfbtab
    sfb_i = 0
    scf_i = 0
    ireg = 0
    d = base
    hi = -1

    def bspos():
        return next_ptr * 8 - 24 + sh

    while big > 0 and next_ptr * 8 - 24 + sh <= limit:
        tab_num = gr.table_select[ireg]
        sfb_cnt = gr.region_count[ireg]; ireg += 1
        codebook = TABINDEX[tab_num]
        linbits = LINBITS[tab_num]
        while True:
            npairs = sfb[sfb_i] // 2; sfb_i += 1
            pairs = big if big < npairs else npairs
            one = scf[scf_i]; scf_i += 1
            for _ in range(pairs):
                if next_ptr * 8 - 24 + sh > limit:
                    break
                w = 5
                leaf = tabs[codebook + (cache >> (32 - w))]
                while leaf < 0:
                    cache = (cache << w) & MASK32; sh += w
                    w = leaf & 7
                    leaf = tabs[codebook + (cache >> (32 - w)) - (leaf >> 3)]
                cache = (cache << (leaf >> 8)) & MASK32; sh += leaf >> 8
                for _j in range(2):
                    lsb = leaf & 0x0F
                    if lsb == 15 and linbits:
                        lsb += cache >> (32 - linbits)
                        cache = (cache << linbits) & MASK32; sh += linbits
                        while sh >= 0 and next_ptr < end:
                            cache |= buf[next_ptr] << sh; next_ptr += 1; sh -= 8
                        cache &= MASK32
                        v = one * POW43[lsb]
                        dst[d] = -v if cache >> 31 else v
                    else:
                        v = POW43[lsb] * one
                        dst[d] = -v if (lsb and cache >> 31) else v
                    if dst[d] != 0.0:
                        hi = d - base
                    d += 1
                    if lsb:
                        cache = (cache << 1) & MASK32; sh += 1
                    leaf >>= 4
                while sh >= 0 and next_ptr < end:
                    cache |= buf[next_ptr] << sh; next_ptr += 1; sh -= 8
                cache &= MASK32
            big -= npairs
            sfb_cnt -= 1
            if big <= 0 or sfb_cnt < 0:
                break
    # count1 region
    npairs = 1 - big
    codebook1 = TAB33 if gr.count1_table else TAB32
    while True:
        leaf = codebook1[cache >> 28]
        if not leaf & 8:
            leaf = codebook1[(leaf >> 3) + (((cache << 4) & MASK32) >> (32 - (leaf & 3)))]
        cache = (cache << (leaf & 7)) & MASK32; sh += leaf & 7
        if next_ptr * 8 - 24 + sh > limit:
            break
        for s in range(4):
            if s % 2 == 0:
                npairs -= 1
                if not npairs:
                    if sfb_i >= len(sfb):
                        bs.pos = limit
                        return hi
                    npairs = sfb[sfb_i] // 2; sfb_i += 1
                    if not npairs:
                        bs.pos = limit
                        return hi
                    one = scf[scf_i]; scf_i += 1
            if leaf & (128 >> s):
                dst[d+s] = -one if cache >> 31 else one
                hi = d + s - base
                cache = (cache << 1) & MASK32; sh += 1
        while sh >= 0 and next_ptr < end:
            cache |= buf[next_ptr] << sh; next_ptr += 1; sh -= 8
        cache &= MASK32
        d += 4
        if d - base >= 576:
            break
    bs.pos = limit
    return hi



def reorder(grbuf, base, sfb):
    src = base
    out = []
    i = 0
    while sfb[i]:
        length = sfb[i]
        for k in range(length):
            out.append(grbuf[src+k])
            out.append(grbuf[src+length+k])
            out.append(grbuf[src+2*length+k])
        src += 3 * length
        i += 3
    grbuf[base:base+len(out)] = out


AA0 = (0.85749293,0.88174200,0.94962865,0.98331459,0.99551782,0.99916056,0.99989920,0.99999316)
AA1 = (0.51449576,0.47173197,0.31337745,0.18191320,0.09457419,0.04096558,0.01419856,0.00369997)


def antialias(grbuf, base, nbands):
    g = base
    for _ in range(nbands):
        for i in range(8):
            u = grbuf[g+18+i]; d = grbuf[g+17-i]
            grbuf[g+18+i] = u * AA0[i] - d * AA1[i]
            grbuf[g+17-i] = u * AA1[i] + d * AA0[i]
        g += 18


def dct3_9(y):
    s0, s2, s4, s6, s8 = y[0], y[2], y[4], y[6], y[8]
    t0 = s0 + s6 * 0.5
    s0 -= s6
    t4 = (s4 + s2) * 0.93969262
    t2 = (s8 + s2) * 0.76604444
    s6 = (s4 - s8) * 0.17364818
    s4 += s8 - s2
    s2 = s0 - s4 * 0.5
    y[4] = s4 + s0
    s8 = t0 - t2 + s6
    s0 = t0 - t4 + t2
    s4 = t0 + t4 - s6
    s1, s3, s5, s7 = y[1], y[3], y[5], y[7]
    s3 *= 0.86602540
    t0 = (s5 + s1) * 0.98480775
    t4 = (s5 - s7) * 0.34202014
    t2 = (s1 + s7) * 0.64278761
    s1 = (s1 - s5 - s7) * 0.86602540
    s5 = t0 - s3 - t2
    s7 = t4 - s3 - t0
    s3 = t4 + s3 - t2
    y[0] = s4 - s7; y[1] = s2 + s1; y[2] = s0 - s3; y[3] = s8 + s5
    y[5] = s8 - s5; y[6] = s0 + s3; y[7] = s2 - s1; y[8] = s4 + s7


TWID9 = (0.73727734,0.79335334,0.84339145,0.88701083,0.92387953,0.95371695,0.97629601,0.99144486,0.99904822,
         0.67559021,0.60876143,0.53729961,0.46174861,0.38268343,0.30070580,0.21643961,0.13052619,0.04361938)
MDCT_WIN = (
    (0.99904822,0.99144486,0.97629601,0.95371695,0.92387953,0.88701083,0.84339145,0.79335334,0.73727734,
     0.04361938,0.13052619,0.21643961,0.30070580,0.38268343,0.46174861,0.53729961,0.60876143,0.67559021),
    (1,1,1,1,1,1,0.99144486,0.92387953,0.79335334,0,0,0,0,0,0,0.13052619,0.38268343,0.60876143),
)


def imdct36(grbuf, base, overlap, obase, window, nbands):
    g, o = base, obase
    for _ in range(nbands):
        co = [0.0]*9; si = [0.0]*9
        co[0] = -grbuf[g]; si[0] = grbuf[g+17]
        for i in range(4):
            si[8-2*i] = grbuf[g+4*i+1] - grbuf[g+4*i+2]
            co[1+2*i] = grbuf[g+4*i+1] + grbuf[g+4*i+2]
            si[7-2*i] = grbuf[g+4*i+4] - grbuf[g+4*i+3]
            co[2+2*i] = -(grbuf[g+4*i+3] + grbuf[g+4*i+4])
        dct3_9(co); dct3_9(si)
        si[1] = -si[1]; si[3] = -si[3]; si[5] = -si[5]; si[7] = -si[7]
        for i in range(9):
            ovl = overlap[o+i]
            sm = co[i] * TWID9[9+i] + si[i] * TWID9[i]
            overlap[o+i] = co[i] * TWID9[i] - si[i] * TWID9[9+i]
            grbuf[g+i] = ovl * window[i] - sm * window[9+i]
            grbuf[g+17-i] = ovl * window[9+i] + sm * window[i]
        g += 18; o += 9


TWID3 = (0.79335334,0.92387953,0.99144486,0.60876143,0.38268343,0.13052619)


def idct3(x0, x1, x2):
    m1 = x1 * 0.86602540
    a1 = x0 - x2 * 0.5
    return [a1 + m1, x0 + x2, a1 - m1]


def imdct12(x, dst, dbase, overlap, obase):
    co = idct3(-x[0], x[6] + x[3], x[12] + x[9])
    si = idct3(x[15], x[12] - x[9], x[6] - x[3])
    si[1] = -si[1]
    for i in range(3):
        ovl = overlap[obase+i]
        sm = co[i] * TWID3[3+i] + si[i] * TWID3[i]
        overlap[obase+i] = co[i] * TWID3[i] - si[i] * TWID3[3+i]
        dst[dbase+i] = ovl * TWID3[2-i] - sm * TWID3[5-i]
        dst[dbase+5-i] = ovl * TWID3[5-i] + sm * TWID3[2-i]


def imdct_short(grbuf, base, overlap, obase, nbands):
    g, o = base, obase
    for _ in range(nbands):
        tmp = grbuf[g:g+18]
        grbuf[g:g+6] = overlap[o:o+6]
        imdct12(tmp, grbuf, g+6, overlap, o+6)
        imdct12(tmp[1:], grbuf, g+12, overlap, o+6)
        imdct12(tmp[2:], overlap, o, overlap, o+6)
        g += 18; o += 9


def imdct_gr(grbuf, base, overlap, obase, block_type, n_long_bands):
    g, o = base, obase
    if n_long_bands:
        imdct36(grbuf, g, overlap, o, MDCT_WIN[0], n_long_bands)
        g += 18 * n_long_bands; o += 9 * n_long_bands
    if block_type == 2:
        imdct_short(grbuf, g, overlap, o, 32 - n_long_bands)
    else:
        imdct36(grbuf, g, overlap, o, MDCT_WIN[1 if block_type == 3 else 0], 32 - n_long_bands)


G_SEC = (10.19000816,0.50060302,0.50241929,3.40760851,0.50547093,0.52249861,2.05778098,0.51544732,
         0.56694406,1.48416460,0.53104258,0.64682180,1.16943991,0.55310392,0.78815460,0.97256821,
         0.58293498,1.06067765,0.83934963,0.62250412,1.72244716,0.74453628,0.67480832,5.10114861)


def dct_ii(grbuf, base, n):
    for k in range(n):
        y = base + k
        t = [0.0]*32
        for i in range(8):
            x0 = grbuf[y+i*18]; x1 = grbuf[y+(15-i)*18]
            x2 = grbuf[y+(16+i)*18]; x3 = grbuf[y+(31-i)*18]
            t0 = x0 + x3; t1 = x1 + x2
            t2 = (x1 - x2) * G_SEC[3*i]; t3 = (x0 - x3) * G_SEC[3*i+1]
            t[i] = t0 + t1
            t[8+i] = (t0 - t1) * G_SEC[3*i+2]
            t[16+i] = t3 + t2
            t[24+i] = (t3 - t2) * G_SEC[3*i+2]
        for r in range(4):
            ro = r*8
            x0,x1,x2,x3,x4,x5,x6,x7 = t[ro:ro+8]
            xt = x0 - x7; x0 += x7
            x7 = x1 - x6; x1 += x6
            x6 = x2 - x5; x2 += x5
            x5 = x3 - x4; x3 += x4
            x4 = x0 - x3; x0 += x3
            x3 = x1 - x2; x1 += x2
            t[ro] = x0 + x1
            t[ro+4] = (x0 - x1) * 0.70710677
            x5 = x5 + x6
            x6 = (x6 + x7) * 0.70710677
            x7 = x7 + xt
            x3 = (x3 + x4) * 0.70710677
            x5 -= x7 * 0.198912367
            x7 += x5 * 0.382683432
            x5 -= x7 * 0.198912367
            x0 = xt - x6; xt += x6
            t[ro+1] = (xt + x7) * 0.50979561
            t[ro+2] = (x4 + x3) * 0.54119611
            t[ro+3] = (x0 - x5) * 0.60134488
            t[ro+5] = (x0 + x5) * 0.89997619
            t[ro+6] = (x4 - x3) * 1.30656302
            t[ro+7] = (xt - x7) * 2.56291556
        yy = y
        for i in range(7):
            grbuf[yy] = t[i]
            grbuf[yy+18] = t[16+i] + t[24+i] + t[24+i+1]
            grbuf[yy+36] = t[8+i] + t[8+i+1]
            grbuf[yy+54] = t[16+i+1] + t[24+i] + t[24+i+1]
            yy += 72
        grbuf[yy] = t[7]
        grbuf[yy+18] = t[16+7] + t[24+7]
        grbuf[yy+36] = t[8+7]
        grbuf[yy+54] = t[24+7]


SCALE = 1.0 / 32768.0


def synth_pair(pcm, pbase, nch, z, zbase):
    a = (z[zbase+14*64] - z[zbase]) * 29
    a += (z[zbase+64] + z[zbase+13*64]) * 213
    a += (z[zbase+12*64] - z[zbase+2*64]) * 459
    a += (z[zbase+3*64] + z[zbase+11*64]) * 2037
    a += (z[zbase+10*64] - z[zbase+4*64]) * 5153
    a += (z[zbase+5*64] + z[zbase+9*64]) * 6574
    a += (z[zbase+8*64] - z[zbase+6*64]) * 37489
    a += z[zbase+7*64] * 75038
    pcm[pbase] = a * SCALE
    zbase += 2
    a = z[zbase+14*64] * 104
    a += z[zbase+12*64] * 1567
    a += z[zbase+10*64] * 9727
    a += z[zbase+8*64] * 64019
    a += z[zbase+6*64] * -9975
    a += z[zbase+4*64] * -45
    a += z[zbase+2*64] * 146
    a += z[zbase] * -5
    pcm[pbase+16*nch] = a * SCALE


def synth(grbuf, gbase, pcm, pbase, nch, lins, lbase):
    xl = gbase
    xr = gbase + 576 * (nch - 1)
    dstl = pbase
    dstr = pbase + (nch - 1)
    zlin = lbase + 15 * 64
    w = 0
    win = SYNTH_WIN
    zlin_i = zlin
    lins[zlin_i+60] = grbuf[xl+18*16]
    lins[zlin_i+61] = grbuf[xr+18*16]
    lins[zlin_i+62] = grbuf[xl]
    lins[zlin_i+63] = grbuf[xr]
    lins[zlin_i+124] = grbuf[xl+1+18*16]
    lins[zlin_i+125] = grbuf[xr+1+18*16]
    lins[zlin_i+126] = grbuf[xl+1]
    lins[zlin_i+127] = grbuf[xr+1]
    synth_pair(pcm, dstr, nch, lins, lbase + 61)
    synth_pair(pcm, dstr + 32*nch, nch, lins, lbase + 125)
    synth_pair(pcm, dstl, nch, lins, lbase + 60)
    synth_pair(pcm, dstl + 32*nch, nch, lins, lbase + 124)
    for i in range(14, -1, -1):
        lins[zlin+4*i] = grbuf[xl+18*(31-i)]
        lins[zlin+4*i+1] = grbuf[xr+18*(31-i)]
        lins[zlin+4*i+2] = grbuf[xl+1+18*(31-i)]
        lins[zlin+4*i+3] = grbuf[xr+1+18*(31-i)]
        lins[zlin+4*(i+16)] = grbuf[xl+1+18*(1+i)]
        lins[zlin+4*(i+16)+1] = grbuf[xr+1+18*(1+i)]
        lins[zlin+4*(i-16)+2] = grbuf[xl+18*(1+i)]
        lins[zlin+4*(i-16)+3] = grbuf[xr+18*(1+i)]
        a0 = a1 = a2 = a3 = b0 = b1 = b2 = b3 = 0.0
        base4 = zlin + 4*i
        for kk, kind in enumerate((0,2,1,2,1,2,1,2)):
            w0 = win[w]; w1 = win[w+1]; w += 2
            vz = base4 - kk*64
            vy = base4 - (15-kk)*64
            z0 = lins[vz]; z1 = lins[vz+1]; z2 = lins[vz+2]; z3 = lins[vz+3]
            y0 = lins[vy]; y1 = lins[vy+1]; y2 = lins[vy+2]; y3 = lins[vy+3]
            b0 += z0*w1 + y0*w0; b1 += z1*w1 + y1*w0
            b2 += z2*w1 + y2*w0; b3 += z3*w1 + y3*w0
            if kind == 2:
                a0 += y0*w1 - z0*w0; a1 += y1*w1 - z1*w0
                a2 += y2*w1 - z2*w0; a3 += y3*w1 - z3*w0
            else:
                a0 += z0*w0 - y0*w1; a1 += z1*w0 - y1*w1
                a2 += z2*w0 - y2*w1; a3 += z3*w0 - y3*w1
        pcm[dstr+(15-i)*nch] = a1 * SCALE
        pcm[dstr+(17+i)*nch] = b1 * SCALE
        pcm[dstl+(15-i)*nch] = a0 * SCALE
        pcm[dstl+(17+i)*nch] = b0 * SCALE
        pcm[dstr+(47-i)*nch] = a3 * SCALE
        pcm[dstr+(49+i)*nch] = b3 * SCALE
        pcm[dstl+(47-i)*nch] = a2 * SCALE
        pcm[dstl+(49+i)*nch] = b2 * SCALE




# ---------------------------------------------------------------- scan/probe

class Mp3Error(ValueError):
    """Corrupt or unsupported MP3 stream."""


class Mp3FallbackError(Mp3Error):
    """MP3 variant step 3 does not own: honest FFmpeg fallback,
    never a guessed decode (intensity stereo, free format,
    Layer I/II, mid-file rate/channel change)."""


@dataclass
class Mp3Info:
    sample_rate: int
    channels: int
    mpeg_version: str            # "1", "2", or "2.5"
    frames: int                  # scanned frames incl. Xing frame
    samples_per_frame: int       # per channel: 1152 or 576
    frame_offsets: tuple = ()
    bitrates_kbps: dict = field(default_factory=dict)
    modes: dict = field(default_factory=dict)
    joint_frames: int = 0
    ms_frames: int = 0
    intensity_frames: int = 0
    crc_frames: int = 0
    xing_present: bool = False
    encoder_delay: int | None = None    # LAME tag, samples/channel
    encoder_padding: int | None = None  # LAME tag, samples/channel
    fallback_reason: str | None = None
    truncated_bytes: int = 0
    skipped_bytes: int = 0

    @property
    def format_name(self) -> str:
        return f"mp3-mpeg{self.mpeg_version}-layer3"

    @property
    def delay_trim_samples(self) -> int:
        """Samples/channel skipped at the start so output aligns
        with FFmpeg: Xing frame + LAME encoder delay + 529-sample
        decoder delay (measured: lag 2257 MPEG-1 / 1681 LSF on
        generated files with delay tag 576). Without a LAME tag
        only the Xing frame itself is skipped and the remaining
        encoder/decoder offset is stated, not guessed."""
        if self.encoder_delay is not None:
            return (self.samples_per_frame if self.xing_present else 0) \
                + self.encoder_delay + 529
        return self.samples_per_frame if self.xing_present else 0

    @property
    def valid_samples(self) -> int:
        """Valid samples/channel after delay/padding trim."""
        total = self.frames * self.samples_per_frame
        if self.encoder_delay is not None \
                and self.encoder_padding is not None:
            end_trim = max(0, self.encoder_padding - 529)
            return max(0, total - self.delay_trim_samples - end_trim)
        return max(0, total - self.delay_trim_samples)

    @property
    def duration_sec(self) -> float:
        return self.valid_samples / self.sample_rate \
            if self.sample_rate else 0.0

    @property
    def bitrate_mode(self) -> str:
        return "CBR" if len(self.bitrates_kbps) <= 1 else "VBR"


@dataclass
class Mp3Stats:
    frames_decoded: int = 0
    skipped_frames_reservoir: int = 0
    main_data_begin_sum: int = 0
    main_data_begin_max: int = 0
    reservoir_bytes_used_sum: int = 0
    block_types: dict = field(default_factory=dict)
    hi_counts: list = field(default_factory=lambda: [0] * 576)

    def _bandwidth_hz(self, info: Mp3Info, quantile: float):
        total = sum(self.hi_counts)
        if not total:
            return None
        target = quantile * total
        seen = 0
        for hi, count in enumerate(self.hi_counts):
            seen += count
            if seen >= target:
                # Spectral line hi of 576 -> fraction of Nyquist.
                return round((hi + 1) / 576.0
                             * info.sample_rate / 2.0, 1)
        return round(info.sample_rate / 2.0, 1)

    def report(self, info: Mp3Info) -> dict:
        frames = max(1, info.frames)
        granules = max(1, sum(self.block_types.values()))
        names = {0: "long", 1: "start", 2: "short", 3: "stop"}
        return {
            "frames_decoded": self.frames_decoded,
            "skipped_frames_reservoir":
                self.skipped_frames_reservoir,
            "bitrate_mode": info.bitrate_mode,
            "bitrate_histogram_kbps": {
                str(k): info.bitrates_kbps[k]
                for k in sorted(info.bitrates_kbps)},
            "bandwidth_estimate_hz": {
                "p50": self._bandwidth_hz(info, 0.50),
                "p95": self._bandwidth_hz(info, 0.95),
                "nyquist": info.sample_rate / 2.0,
                "method": "highest nonzero spectral line per "
                          "granule; what the file contains, "
                          "not the container claim",
            },
            "joint_stereo": {
                "joint_frame_share":
                    round(info.joint_frames / frames, 4),
                "ms_frame_share":
                    round(info.ms_frames / frames, 4),
                "intensity_frame_share":
                    round(info.intensity_frames / frames, 4),
            },
            "reservoir": {
                "mean_main_data_begin_bytes": round(
                    self.main_data_begin_sum
                    / max(1, self.frames_decoded), 1),
                "max_main_data_begin_bytes":
                    self.main_data_begin_max,
                "mean_bytes_borrowed": round(
                    self.reservoir_bytes_used_sum
                    / max(1, self.frames_decoded), 1),
            },
            "block_types": {
                names.get(k, str(k)): {
                    "granules": v,
                    "share": round(v / granules, 4)}
                for k, v in sorted(self.block_types.items())},
            "crc_frames": info.crc_frames,
            "crc_verified": False,
        }


def _id3v2_len(data: bytes) -> int:
    if data[:3] == b"ID3" and len(data) > 10 \
            and all(b < 0x80 for b in data[6:10]):
        size = ((data[6] & 0x7F) << 21) | ((data[7] & 0x7F) << 14) \
            | ((data[8] & 0x7F) << 7) | (data[9] & 0x7F)
        return 10 + size + (10 if data[5] & 0x10 else 0)
    return 0


def _parse_xing_lame(frame: bytes, hdr: bytes, info: Mp3Info):
    """Xing/Info header + LAME tag (encoder delay/padding)."""
    mono = (hdr[3] & 0xC0) == 0xC0
    mpeg1 = bool(hdr[1] & 8)
    offset = (36 if not mono else 21) if mpeg1 \
        else (21 if not mono else 13)
    if frame[offset:offset + 4] not in (b"Xing", b"Info"):
        return
    info.xing_present = True
    if len(frame) < offset + 8:
        return
    flags = int.from_bytes(frame[offset + 4:offset + 8], "big")
    pos = offset + 8
    if flags & 1:
        pos += 4      # frame count (excludes Xing frame)
    if flags & 2:
        pos += 4      # byte count
    if flags & 4:
        pos += 100    # TOC
    if flags & 8:
        pos += 4      # quality
    tag = frame[pos:pos + 36]
    if len(tag) == 36:
        delay = (tag[21] << 4) | (tag[22] >> 4)
        padding = ((tag[22] & 0x0F) << 8) | tag[23]
        # Plausible LAME/Lavc tag only; otherwise state unknown.
        if delay <= 4095 and padding <= 4095 \
                and (delay or padding):
            info.encoder_delay = delay
            info.encoder_padding = padding


def scan_mp3_bytes(data: bytes) -> Mp3Info | None:
    """OPEN/PROBE by header scan. Returns None when the file
    does not start (after ID3v2) with MPEG audio sync — MP3
    has no magic, so ownership is never claimed from inside
    another container. Fallback variants return an Mp3Info
    with fallback_reason set."""
    pos = _id3v2_len(data)
    if pos + 4 > len(data) or not hdr_valid(data[pos:pos + 4]):
        return None
    info = None
    offsets = []
    n = len(data)
    while pos + 4 <= n:
        if data[pos:pos + 3] == b"TAG" and n - pos <= 128:
            break  # ID3v1 trailer
        hdr = data[pos:pos + 4]
        if not hdr_valid(hdr):
            nxt = data.find(b"\xff", pos + 1)
            if nxt < 0:
                break
            if info is not None:
                info.skipped_bytes += nxt - pos
            pos = nxt
            continue
        version_bits = (hdr[1] >> 3) & 3
        layer_bits = (hdr[1] >> 1) & 3
        bitrate_idx = hdr[2] >> 4
        rate = hdr_hz(hdr)
        channels = 1 if (hdr[3] & 0xC0) == 0xC0 else 2
        version = {3: "1", 2: "2", 0: "2.5"}.get(version_bits, "?")
        spf = 1152 if version_bits == 3 else 576
        if info is None:
            info = Mp3Info(rate, channels, version, 0, spf)
        if layer_bits != 1:
            layer = {3: "I", 2: "II"}.get(layer_bits, "?")
            info.fallback_reason = (
                f"MPEG Layer {layer} is not owned "
                f"(Layer III only)")
            # Frame length still computable; keep scanning so
            # probe facts stay honest.
        if bitrate_idx == 0:
            info.fallback_reason = (
                "free-format MP3 (bitrate index 0) is not owned")
            info.frames += 1
            offsets.append(pos)
            break  # frame length unknown; cannot scan further
        fb = hdr_frame_bytes(hdr)
        if fb < 4:
            break
        if pos + fb > n:
            info.truncated_bytes = n - pos
            break
        if info.frames and (rate != info.sample_rate
                            or channels != info.channels):
            info.fallback_reason = (
                "sample rate/channel change mid-file is not owned")
            break
        mode = (hdr[3] >> 6) & 3
        info.modes[mode] = info.modes.get(mode, 0) + 1
        br = hdr_bitrate_kbps(hdr)
        info.bitrates_kbps[br] = info.bitrates_kbps.get(br, 0) + 1
        if mode == 1:
            info.joint_frames += 1
            if hdr[3] & 0x20:
                info.ms_frames += 1
            if hdr[3] & 0x10:
                info.intensity_frames += 1
        if not hdr[1] & 1:
            info.crc_frames += 1
        if info.frames == 0 and layer_bits == 1:
            _parse_xing_lame(data[pos:pos + fb], hdr, info)
        info.frames += 1
        offsets.append(pos)
        pos += fb
    if info is None or info.frames == 0:
        return None
    info.frame_offsets = tuple(offsets)
    if info.intensity_frames and info.fallback_reason is None:
        info.fallback_reason = (
            f"intensity stereo in {info.intensity_frames} of "
            f"{info.frames} frames is not owned (untested path; "
            f"never guessed)")
    return info


def scan_mp3(path: Path) -> Mp3Info | None:
    try:
        with open(path, "rb") as fh:
            head = fh.read(16)
            if head[:3] != b"ID3" and not hdr_valid(head[:4]):
                return None
            fh.seek(0)
            return scan_mp3_bytes(fh.read())
    except OSError:
        return None


def is_owned_mp3(path: Path) -> Mp3Info | None:
    """Mp3Info if step 3 owns this file, else None."""
    info = scan_mp3(path)
    if info is None or info.fallback_reason is not None:
        return None
    return info


# ---------------------------------------------------------------- DECODE

class Mp3StreamDecoder:
    """Frame-by-frame Layer III decoder with exact carried
    state (overlap, QMF history, bit reservoir)."""

    def __init__(self, info: Mp3Info):
        if info.fallback_reason is not None:
            raise Mp3FallbackError(info.fallback_reason)
        self.info = info
        self.overlap = [[0.0] * (9 * 32), [0.0] * (9 * 32)]
        self.qmf = [0.0] * (15 * 64)
        self.reserv = b""
        self.stats = Mp3Stats()

    def decode_frame(self, hdr: bytes, frame: bytes):
        """Interleaved native floats for one frame, or None
        when the reservoir is not yet primed (first frames
        borrowing from before the file start)."""
        st = self.stats
        nch = self.info.channels
        if (hdr[3] & 0xC0) == 0xC0:
            nch = 1
        if (hdr[3] & 0xD0) == 0x50:  # joint + intensity bit
            raise Mp3FallbackError(
                "intensity stereo frame encountered; not owned")
        bs = BS(frame[4:])
        if not hdr[1] & 1:
            bs.get(16)  # CRC present; counted in scan, not verified
        grs, main_data_begin = read_side_info(bs, hdr)
        if grs is None:
            self.reserv = b""
            st.skipped_frames_reservoir += 1
            return None
        st.main_data_begin_sum += main_data_begin
        st.main_data_begin_max = max(st.main_data_begin_max,
                                     main_data_begin)
        frame_bytes = (bs.limit - bs.pos) // 8
        bytes_have = min(len(self.reserv), main_data_begin)
        maindata = self.reserv[
            max(0, len(self.reserv) - main_data_begin):][:bytes_have] \
            + frame[4 + bs.pos // 8:
                    4 + bs.pos // 8 + frame_bytes]
        success = len(self.reserv) >= main_data_begin
        st.reservoir_bytes_used_sum += bytes_have
        mbs = BS(maindata)
        ist_pos = [[0] * 40, [0] * 40]
        pcm = []
        mpeg1 = bool(hdr[1] & 8)
        ngr = 2 if mpeg1 else 1
        if success:
            for igr in range(ngr):
                grbuf = [0.0] * 1152
                for ch in range(nch):
                    gr = grs[igr * nch + ch]
                    st.block_types[gr.block_type] = \
                        st.block_types.get(gr.block_type, 0) + 1
                    limit = mbs.pos + gr.part23
                    scf = decode_scalefactors(
                        hdr, ist_pos[ch], mbs, gr, ch)
                    hi = huffman(grbuf, ch * 576, mbs, gr, scf,
                                 limit)
                    if hi >= 0:
                        st.hi_counts[min(hi, 575)] += 1
                if (hdr[3] & 0xE0) == 0x60:  # joint MS stereo
                    for k in range(576):
                        a, b = grbuf[k], grbuf[k + 576]
                        grbuf[k] = a + b
                        grbuf[k + 576] = a - b
                my_sr = ((hdr[2] >> 2) & 3) + (
                    ((hdr[1] >> 3) & 1)
                    + ((hdr[1] >> 4) & 1)) * 3
                for ch in range(nch):
                    gr = grs[igr * nch + ch]
                    n_long_bands = (2 if gr.mixed else 0) << \
                        (1 if my_sr == 2 else 0)
                    aa_bands = 31
                    if gr.n_short:
                        aa_bands = n_long_bands - 1
                        reorder(grbuf,
                                ch * 576 + n_long_bands * 18,
                                gr.sfbtab[gr.n_long:])
                    antialias(grbuf, ch * 576, aa_bands)
                    imdct_gr(grbuf, ch * 576, self.overlap[ch], 0,
                             gr.block_type, n_long_bands)
                    base = ch * 576 + 18
                    for _b in range(0, 32, 2):
                        for i in range(1, 18, 2):
                            grbuf[base + i] = -grbuf[base + i]
                        base += 36
                granule_pcm = [0.0] * (576 * nch)
                for ch in range(nch):
                    dct_ii(grbuf, ch * 576, 18)
                lins = self.qmf[:] + [0.0] * (64 * 18)
                for i in range(0, 18, 2):
                    synth(grbuf, i, granule_pcm, 32 * nch * i,
                          nch, lins, i * 64)
                if nch == 1:
                    for i in range(0, 15 * 64, 2):
                        self.qmf[i] = lins[18 * 64 + i]
                else:
                    self.qmf = lins[18 * 64:18 * 64 + 15 * 64]
                pcm.extend(granule_pcm)
            st.frames_decoded += 1
        else:
            st.skipped_frames_reservoir += 1
        posb = (mbs.pos + 7) // 8
        remains = len(maindata) - posb
        if remains > 511:
            posb += remains - 511
            remains = 511
        self.reserv = maindata[posb:posb + remains] \
            if remains > 0 else b""
        return pcm if success else None


def iter_mp3_native(data: bytes, info: Mp3Info,
                    max_samples: int | None = None,
                    stats_out: list | None = None):
    """Yield interleaved native-rate floats frame by frame,
    encoder delay/padding trimmed. stats_out, if given,
    receives the Mp3Stats object (filled as decoding runs)."""
    decoder = Mp3StreamDecoder(info)
    if stats_out is not None:
        stats_out.append(decoder.stats)
    skip = info.delay_trim_samples
    valid = info.valid_samples
    if max_samples is not None:
        valid = min(valid, max_samples)
    produced = 0  # valid samples/channel emitted
    seen = 0      # decoded samples/channel before trim
    nch = info.channels
    for offset in info.frame_offsets:
        if produced >= valid:
            break
        hdr = data[offset:offset + 4]
        fb = hdr_frame_bytes(hdr)
        out = decoder.decode_frame(hdr, data[offset:offset + fb])
        if out is None:
            # Reservoir not primed: the frame's samples are
            # still part of the timeline (silence in FFmpeg's
            # decode is not exact here; counted in stats).
            out = [0.0] * (info.samples_per_frame * nch)
        frames_here = len(out) // nch
        start = max(0, skip - seen)
        seen += frames_here
        if start >= frames_here:
            continue
        take = min(frames_here - start, valid - produced)
        if take <= 0:
            break
        produced += take
        yield out[start * nch:(start + take) * nch]


def decode_mp3_native(path: Path, info: Mp3Info | None = None,
                      max_seconds: float | None = None):
    """DECODE at native rate/channels, interleaved floats,
    delay-trimmed. Returns (samples, info, stats)."""
    data = Path(path).read_bytes()
    info = info or scan_mp3_bytes(data)
    if info is None:
        raise Mp3Error("not an MP3 stream")
    if info.fallback_reason is not None:
        raise Mp3FallbackError(info.fallback_reason)
    max_samples = (int(max_seconds * info.sample_rate)
                   if max_seconds is not None else None)
    stats_out: list = []
    samples: list[float] = []
    for chunk in iter_mp3_native(data, info, max_samples,
                                 stats_out):
        samples.extend(chunk)
    return samples, info, stats_out[0]
