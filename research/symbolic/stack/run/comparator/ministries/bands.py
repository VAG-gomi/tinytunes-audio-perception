"""Bands ministry: bass/mid/treble energy via continuous Butterworth filters."""

import math

from ministries.core import SAMPLE_RATE, WINDOW_SECONDS

# Band balance is measured with real filters, not Goertzel leakage.
# The old method read power at 12 fixed frequencies with no window:
# for a pure tone the reading at a nearby frequency can cancel to
# exactly zero (an exact whole number of cycles of offset), so a
# 100 Hz or 200 Hz tone was reported as mid, not bass (annual exam
# 2026-12-09: Bands 9/15). A Hann window does not fix it — the
# 200 Hz tone still reads as mid.
#
# Instead, each window is passed through continuous 4th-order
# Butterworth filters (RBJ biquad cookbook, stdlib math only):
# bass is the energy below 250 Hz, treble the energy above 2000 Hz,
# mid is the energy left over. A 4th-order Butterworth is two biquad
# sections with Q = 0.5412 and 1.3066 (cascading two identical
# Q = 0.7071 sections is NOT a Butterworth and is too shallow:
# a 200 Hz tone then reads bass 0.50 instead of 0.86).
# The filters run continuously across windows — their state is kept
# between windows — so there is no per-window edge transient after
# the first few milliseconds. The RMS sum of squares is accumulated
# in the same single pass over the samples (Idea 1, kept).
BASS_CUTOFF_HZ = 250.0
TREBLE_CUTOFF_HZ = 2000.0
_BUTTERWORTH_Q = (0.541196100146, 1.306562964876)


def _biquad_coefficients(kind: str, frequency: float, q: float) -> tuple[float, float, float, float, float]:
    """RBJ biquad coefficients (b0, b1, b2, a1, a2), a0 normalised to 1."""
    w0 = 2.0 * math.pi * frequency / SAMPLE_RATE
    cos_w0 = math.cos(w0)
    alpha = math.sin(w0) / (2.0 * q)
    if kind == "lowpass":
        b0 = (1.0 - cos_w0) / 2.0
        b1 = 1.0 - cos_w0
        b2 = (1.0 - cos_w0) / 2.0
    else:  # highpass
        b0 = (1.0 + cos_w0) / 2.0
        b1 = -(1.0 + cos_w0)
        b2 = (1.0 + cos_w0) / 2.0
    a0 = 1.0 + alpha
    a1 = -2.0 * cos_w0
    a2 = 1.0 - alpha
    return (b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0)


# (lowpass section 1, lowpass section 2, highpass section 1, highpass section 2)
_BAND_COEFFICIENTS = (
    _biquad_coefficients("lowpass", BASS_CUTOFF_HZ, _BUTTERWORTH_Q[0]),
    _biquad_coefficients("lowpass", BASS_CUTOFF_HZ, _BUTTERWORTH_Q[1]),
    _biquad_coefficients("highpass", TREBLE_CUTOFF_HZ, _BUTTERWORTH_Q[0]),
    _biquad_coefficients("highpass", TREBLE_CUTOFF_HZ, _BUTTERWORTH_Q[1]),
)



class _BandFilters:
    """Continuous band filters for one file, kept across windows.

    State is the per-section (x1, x2, y1, y2) history, 16 floats.
    process_window returns (bands, sum_sq, sub_rms): the band shares
    for this window, the sum of sample*sample over it, and the RMS of
    each of 8 sub-windows (31.25 ms each), all accumulated in the same
    pass. The sub-window RMS values ARE the onset detection stream:
    onsets are found as peaks in the 31.25 ms slice energies (see
    _detect_onsets), not per 0.25 s window. Honest bound
    on sum_sq: this loop adds naively, while CPython's sum() uses
    compensated summation — the measured difference is ~5e-13 on a
    sum of ~245 (relative ~2e-15), far below the 0.01 dB rms_db is
    rounded to. See the test for the bound.
    """

    def __init__(self) -> None:
        self._state = [0.0] * 16

    def process_window(self, samples: list[float]) -> tuple[dict[str, float], float, tuple[float, ...]]:
        (lb0_1, lb1_1, lb2_1, la1_1, la2_1) = _BAND_COEFFICIENTS[0]
        (lb0_2, lb1_2, lb2_2, la1_2, la2_2) = _BAND_COEFFICIENTS[1]
        (hb0_1, hb1_1, hb2_1, ha1_1, ha2_1) = _BAND_COEFFICIENTS[2]
        (hb0_2, hb1_2, hb2_2, ha1_2, ha2_2) = _BAND_COEFFICIENTS[3]
        s = self._state
        lx1_1, lx2_1, ly1_1, ly2_1 = s[0], s[1], s[2], s[3]
        lx1_2, lx2_2, ly1_2, ly2_2 = s[4], s[5], s[6], s[7]
        hx1_1, hx2_1, hy1_1, hy2_1 = s[8], s[9], s[10], s[11]
        hx1_2, hx2_2, hy1_2, hy2_2 = s[12], s[13], s[14], s[15]
        bass_energy = 0.0
        treble_energy = 0.0
        sum_sq = 0.0
        # Sub-window energies for onset refinement, recorded cheaply:
        # instead of adding to a per-slice accumulator on every sample,
        # note the running sum_sq at each 31.25 ms boundary (7 notes
        # per window) and difference them afterwards. Adding per
        # sample cost ~3 s on Kun Faya Kun; this way costs ~nothing.
        sub_size = max(1, len(samples) // 8)
        sub_bounds: list[float] = []
        sub_count = 0
        for x in samples:
            sum_sq += x * x
            sub_count += 1
            if sub_count >= sub_size:
                # The len() check runs once per 500 samples, not once
                # per sample: checking it every sample cost ~1 s on Kun.
                if len(sub_bounds) < 7:
                    sub_bounds.append(sum_sq)
                sub_count = 0
            # Lowpass, section 1 then section 2 (4th-order Butterworth).
            y1 = lb0_1 * x + lb1_1 * lx1_1 + lb2_1 * lx2_1 - la1_1 * ly1_1 - la2_1 * ly2_1
            lx2_1, lx1_1, ly2_1, ly1_1 = lx1_1, x, ly1_1, y1
            y2 = lb0_2 * y1 + lb1_2 * lx1_2 + lb2_2 * lx2_2 - la1_2 * ly1_2 - la2_2 * ly2_2
            lx2_2, lx1_2, ly2_2, ly1_2 = lx1_2, y1, ly1_2, y2
            bass_energy += y2 * y2
            # Highpass, section 1 then section 2.
            y1 = hb0_1 * x + hb1_1 * hx1_1 + hb2_1 * hx2_1 - ha1_1 * hy1_1 - ha2_1 * hy2_1
            hx2_1, hx1_1, hy2_1, hy1_1 = hx1_1, x, hy1_1, y1
            y2 = hb0_2 * y1 + hb1_2 * hx1_2 + hb2_2 * hx2_2 - ha1_2 * hy1_2 - ha2_2 * hy2_2
            hx2_2, hx1_2, hy2_2, hy1_2 = hx1_2, y1, hy1_2, y2
            treble_energy += y2 * y2
        self._state = [
            lx1_1, lx2_1, ly1_1, ly2_1,
            lx1_2, lx2_2, ly1_2, ly2_2,
            hx1_1, hx2_1, hy1_1, hy2_1,
            hx1_2, hx2_2, hy1_2, hy2_2,
        ]
        sub_sq = []
        previous = 0.0
        for bound in sub_bounds:
            sub_sq.append(bound - previous)
            previous = bound
        sub_sq.append(sum_sq - previous)
        sub_counts = [sub_size] * len(sub_bounds) + [len(samples) - len(sub_bounds) * sub_size]
        while len(sub_sq) < 8:
            sub_sq.append(0.0)
            sub_counts.append(0)
        sub_rms = tuple(
            math.sqrt(sq / count) if count > 0 else 0.0
            for sq, count in zip(sub_sq, sub_counts)
        )
        if sum_sq == 0.0:
            return {"bass": 0.0, "mid": 0.0, "treble": 0.0}, sum_sq, sub_rms
        # Silence and carryover (deep listening 2026-12-09): the band
        # filters hold state from the previous window, so in a
        # near-silent window the flushed state can dwarf the window's
        # own energy — Kun's 470.0 s window (RMS -116.69 dB) reported
        # bass 290.65, and a synthetic burst-then-faint fixture reported
        # bass 29,017,250. Below -60 dB — the same silence threshold
        # the sections and the dynamic range use — there is nothing to
        # share out, so the bands are 0. And a share can never exceed
        # all of the energy: the first window after a level drop read
        # bass 2.47 (filter state from the loud window), so every
        # share is clamped at 1.0.
        rms_db = 20.0 * math.log10(math.sqrt(sum_sq / len(samples)))
        if rms_db <= -60.0:
            return {"bass": 0.0, "mid": 0.0, "treble": 0.0}, sum_sq, sub_rms
        mid_energy = max(0.0, sum_sq - bass_energy - treble_energy)
        return {
            "bass": min(1.0, round(bass_energy / sum_sq, 4)),
            "mid": min(1.0, round(mid_energy / sum_sq, 4)),
            "treble": min(1.0, round(treble_energy / sum_sq, 4)),
        }, sum_sq, sub_rms




