#!/usr/bin/env python3
"""TinyTunes audio-perception tool.

Reads an authorized audio file through ffmpeg and writes structured JSON. The
analysis is intentionally bounded and deterministic: it describes signal
features and timing, not lyrics, identity, emotion, or human experience.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import struct
import subprocess
import sys
from pathlib import Path
from typing import Any

SAMPLE_RATE = 16_000
WINDOW_SECONDS = 0.25
# Tempo is judged per 60 s window, not as one whole-file median:
# a whole-file median blends different feels into a number that is
# no section's tempo (Kun Faya Kun: 60 BPM against a published ~88
# and 91 in its loudest minute, 2026-12-09). Windows step every
# 10 s so the best minute is not missed by a fixed grid. A window
# supports its tempo only when at least half its kept gaps fall
# within 10% of its median gap, and the file's tempo is reported
# only when the supporting windows agree within 10 BPM — otherwise
# it is unknown (None), never a blend. Blind-spot hunt 2026-12-11:
# a solo voice with 8 onsets clustered in 7 s of a 60 s window
# invented 110 BPM under a 5-gap minimum. A window now also needs
# at least 8 kept gaps and beats spanning at least half the window
# — clustered beats do not describe the window they sit in.
# (Raising the support fraction instead breaks Kun, whose
# supporting windows sit between 0.5 and 0.6; a 10-gap minimum
# breaks the exam's correct 60 BPM reading, which has 9 gaps.)
TEMPO_WINDOW_SEC = 60.0
TEMPO_WINDOW_STRIDE_SEC = 10.0
TEMPO_MIN_GAPS = 8
TEMPO_MIN_COVERAGE = 0.5
TEMPO_SUPPORT_FRAC = 0.5
TEMPO_AGREE_BPM = 10
# No duration cap: analysis proceeds in time order, in a single streaming
# decode, so a long file is analysed in full instead of being cut off
# at 300 s, and is decoded only once instead of once per chunk.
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


# The picture: the tool's accurate picture of the situation, the way a
# Stockfish engine holds a position (owner direction 2026-12-09). One row
# per 0.25 s window: Goertzel power at PICTURE_BINS log-spaced frequencies
# from 50 to 8000 Hz, in dB relative to full scale. The count is the pure
# number the 1-199 sweep found (2026-12-09): the lowest bins' duplication
# peaks at 63 and the 0.25 s window's ~4 Hz resolution binds at 66.9, so
# 64 is the finest count whose lowest rows still add distinct information.
# More bins past that add size, not sharpness — and cost ~0.34 s per bin
# on a full Kun run.
PICTURE_BINS = 64
PICTURE_LOW_HZ = 50.0
PICTURE_HIGH_HZ = 8000.0
PICTURE_DB_FLOOR = -120.0


def _picture_frequencies() -> list[float]:
    """Log-spaced picture frequencies, 50-8000 Hz (one bin per ~semitone)."""
    ratio = (PICTURE_HIGH_HZ / PICTURE_LOW_HZ) ** (1.0 / (PICTURE_BINS - 1))
    return [PICTURE_LOW_HZ * ratio ** i for i in range(PICTURE_BINS)]


def _picture_coefficients(frequencies: list[float]) -> list[float]:
    """Goertzel recurrence coefficients, precomputed once per analysis."""
    return [2.0 * math.cos(2.0 * math.pi * f / SAMPLE_RATE) for f in frequencies]


def _picture_row(samples: list[float], coeffs: list[float]) -> list[float]:
    """One picture row: dB per frequency bin for a 0.25 s window.

    Goertzel power at each bin frequency, converted to dB relative to
    full scale: a sine of amplitude 1.0 exactly at a bin frequency reads
    0 dB. Silence reads the -120 dB floor, never -inf.
    """
    half = len(samples) / 2.0
    row: list[float] = []
    for coeff in coeffs:
        s1 = 0.0
        s2 = 0.0
        for x in samples:
            s = x + coeff * s1 - s2
            s2 = s1
            s1 = s
        power = s1 * s1 + s2 * s2 - coeff * s1 * s2
        mag = math.sqrt(power) if power > 0.0 else 0.0
        db = 20.0 * math.log10(mag / half) if mag > 0.0 else PICTURE_DB_FLOOR
        row.append(round(max(db, PICTURE_DB_FLOOR), 1))
    return row


# Peakiness: how concentrated the energy inside each picture bin is
# (owner-approved channel, 2026-12-12). The picture stores a smoothed
# density per bin; reconstruction evidence (paired Monte Carlo,
# shield-accounted) showed the concentration structure inside the bin
# is load-bearing information the picture throws away: sharpening a
# decoder's spread by measured peakiness raised picture and melody
# harvest together. Peakiness is peak power / mean power across
# PEAKINESS_SUBPOINTS log-spaced sub-frequencies inside the bin
# interval, as peak power over median power (peak/mean over few
# subpoints caps at the subpoint count; peak/median does not):
# near 1 for flat noise, large for a harmonic peak.
# It stores concentration, not phase and not fine magnitudes.
PEAKINESS_SUBPOINTS = 5


def _peakiness_coefficients(frequencies: list[float]) -> list[list[float]]:
    """Goertzel coefficients for sub-frequencies inside each bin."""
    edges = [frequencies[0]]
    for a, b in zip(frequencies, frequencies[1:]):
        edges.append(math.sqrt(a * b))
    edges.append(frequencies[-1])
    groups: list[list[float]] = []
    for i in range(len(frequencies)):
        lo, hi = edges[i], edges[i + 1]
        group = []
        for j in range(PEAKINESS_SUBPOINTS):
            frac = (j + 0.5) / PEAKINESS_SUBPOINTS
            f = lo * (hi / lo) ** frac if hi > lo else lo
            group.append(2.0 * math.cos(2.0 * math.pi * f / SAMPLE_RATE))
        groups.append(group)
    return groups


def _peakiness_row(samples: list[float], groups: list[list[float]]) -> list[float]:
    """One peakiness row: peak/median power inside each picture bin."""
    row: list[float] = []
    for group in groups:
        powers: list[float] = []
        for coeff in group:
            s1 = 0.0
            s2 = 0.0
            for x in samples:
                s = x + coeff * s1 - s2
                s2 = s1
                s1 = s
            powers.append(max(s1 * s1 + s2 * s2 - coeff * s1 * s2, 0.0))
        median = statistics.median(powers)
        peak = max(powers)
        row.append(round(peak / median, 2) if median > 0.0 else 1.0)
    return row


def _ffprobe_duration(path: Path) -> float | None:
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        return max(0.0, float(result.stdout.strip()))
    except ValueError:
        return None


def _stream_command(path: Path, limit: float | None) -> list[str]:
    """One ffmpeg command that decodes the file once, in time order.

    A single streaming decode (no per-chunk seeking) is both faster and
    exact: seeking once per chunk re-decodes the file from the start up
    to that chunk, so a long file was decoded several times over.
    """
    command = ["ffmpeg", "-v", "error", "-i", str(path)]
    if limit is not None:
        command += ["-t", f"{limit:.3f}"]
    command += ["-ac", "1", "-ar", str(SAMPLE_RATE), "-f", "f32le", "pipe:1"]
    return command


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


ONSET_SLICE_BASELINE = 32  # slices of 31.25 ms = 1 s of baseline
ONSET_MIN_RISE_DB = 2.5  # same rise the old window detector used
ONSET_MIN_GAP_SEC = 0.40  # onsets closer than this are one event
# Swell guard (blind-spot hunt 2026-12-11): a beatless pad's slow
# climb fired the detector 12 times, because every point on a
# steady climb sits above the previous second's mean. An attack
# decays or levels after its peak, or rises sharply; a swell does
# neither — it is still climbing 0.25-0.5 s after its supposed
# peak. A peak is an onset only when it stands above the mean
# level 8-16 slices later, or rose at least 2.5 dB in the 4 slices
# (125 ms) before it. Measured: pad keeps 0/12 invented onsets,
# Weight of Reason 174/174, solo voice 8/8, Kun 467/477 (the 10
# dropped are soft rises followed by louder material).
ONSET_SHARP_RISE_DB = 2.5
ONSET_SHARP_SLICES = 4
ONSET_DECAY_START_SLICES = 8
ONSET_DECAY_END_SLICES = 16


# The melody: pitch tracking, built into the tool (owner ruling D4,
# re-run through Modder v4 2026-12-11; build confirmed 2026-12-11).
# One pitch value per 50 ms frame (5 per 0.25 s window), matching the
# prototype's frame scheme — not per window. Deviation from the task
# card (which said per window), reported in the handover: a per-window
# pitch estimate uses 0.25 s of audio, which smears pitch changes, so
# YIN found only 91 of 1882 windows (vs 374 windows with a YIN frame
# in the prototype) and the melody matched the prototype in only 41.6%
# of windows within 1 semitone. Per 50 ms frames, the same method,
# matches the prototype. The method is the prototype's (YIN anchors +
# autocorrelation coverage + Viterbi continuity), reimplemented in
# stdlib-only Python, because the tool is stdlib-only and the
# prototype uses numpy. Two changes make pure Python fast enough:
# (1) the audio is decimated 4x to 4 kHz before pitch estimation —
# the pitch range is 50-800 Hz, so 4 kHz keeps it with room, and
# the lag count drops from 301 to 76; (2) the Viterbi transition
# is an L1 cost, so its min-plus convolution is a distance
# transform in O(states) per frame instead of O(states^2).
# The decimation is a boxcar (moving average) of length 4, which
# has its first null at the new Nyquist (4 kHz). It is a crude
# anti-aliasing filter; the pitch accuracy against the prototype
# is the check that it is good enough (see the test).
MELODY_FRAME_SEC = 0.05  # 50 ms pitch frames, 5 per 0.25 s window
MELODY_DECIMATE = 4
MELODY_RATE = SAMPLE_RATE // MELODY_DECIMATE  # 4000 Hz
MELODY_FMIN_HZ = 50.0
MELODY_FMAX_HZ = 800.0
MELODY_YIN_THRESHOLD = 0.1  # same as the prototype
MELODY_SILENCE_DB = -60.0  # same silence threshold as the tool
MELODY_W_YIN = 1.0  # YIN is the anchor
MELODY_W_AC = 0.3  # autocorrelation is the fallback
MELODY_TRANSITION_LAMBDA = 0.5  # per semitone of jump
MELODY_OBS_CAP = 25.0  # (5 semitones)^2, robust loss
MELODY_STATE_MIN = -40.0  # semitones from A4
MELODY_STATE_MAX = 12.0
MELODY_STATE_STEP = 0.5


def _parabolic_peak(y0: float, y1: float, y2: float) -> float:
    """Sub-sample shift of a peak from three values, clamped to +/-0.5.

    The same clamp as the pitch prototype: when the three values are
    nearly equal the denominator goes near zero and the shift blows
    up, so it is clamped. Returns the shift to add to the peak index.
    """
    denom = y0 - 2.0 * y1 + y2
    if denom == 0.0:
        return 0.0
    shift = 0.5 * (y0 - y2) / denom
    return max(-0.5, min(0.5, shift))


def _pitch_window(samples: list[float], rms_db: float) -> tuple[float | None, float | None]:
    """Pitch of one 50 ms frame: (YIN Hz or None, autocorrelation Hz or None).

    Decimates 4x to 4 kHz (boxcar low-pass), then computes the
    autocorrelation at integer lags covering 50-800 Hz, with parabolic
    interpolation for sub-sample lag. YIN's difference function is
    recovered from the autocorrelation by the identity
    d(tau) = E(tau) + E'(tau) - 2R(tau), where E and E' are prefix sums
    of x^2, so YIN costs no extra autocorrelation. The YIN pitch is
    the first dip of the cumulative-mean-normalised difference below
    threshold 0.1 (de Cheveigne & Kawahara 2002); the autocorrelation
    pitch is the highest peak. Silent frames (at or below -60 dB)
    report (None, None), the tool's own silence threshold.
    """
    if rms_db <= MELODY_SILENCE_DB:
        return None, None
    # Decimate 4x: boxcar of length 4, then take every 4th sample.
    n = len(samples)
    m = n // MELODY_DECIMATE
    if m < 100:
        return None, None
    dec: list[float] = []
    acc = 0.0
    for i in range(m * MELODY_DECIMATE):
        acc += samples[i]
        if (i + 1) % MELODY_DECIMATE == 0:
            dec.append(acc / MELODY_DECIMATE)
            acc = 0.0
    # Hann window on the decimated signal, as in the prototype.
    # Without it, the autocorrelation agreed with the prototype in
    # only 73.7% of frames (median 0.13 st); with it, 85.8%
    # (median 0.06 st) on Kun (2026-12-11). The rectangular window's
    # edge discontinuity corrupts the autocorrelation.
    L = len(dec)
    dec = [dec[i] * (0.5 - 0.5 * math.cos(2.0 * math.pi * i / (L - 1))) for i in range(L)]
    # Prefix sums of x^2 for YIN's energies (E and E').
    sq = [v * v for v in dec]
    prefix = [0.0] * (len(dec) + 1)
    for i, v in enumerate(sq):
        prefix[i + 1] = prefix[i] + v
    total_e = prefix[len(dec)]
    if total_e <= 0.0:
        return None, None
    # Lags covering 50-800 Hz at 4 kHz: lag = rate / f.
    lag_lo = max(1, int(MELODY_RATE / MELODY_FMAX_HZ))
    lag_hi = int(MELODY_RATE / MELODY_FMIN_HZ)
    # Autocorrelation R(tau) for each integer lag (the SUM, used by
    # YIN's identity below). For the AC peak, the un-normalised sum
    # is used: dividing by the overlap count makes the peaks at the
    # period and all its multiples equal, which reads 220 and 440 Hz
    # an octave low, and a shortest-lag rule on top of that read a
    # 440 Hz sine as 55 Hz (2026-12-11). The un-normalised sum falls
    # with tau (fewer overlapping pairs), which favours the shortest
    # lag — the true period over its multiples — and is what the
    # prototype's FFT autocorrelation effectively does. The Hann
    # window (above) is what makes the autocorrelation agree with
    # the prototype on real music (85.8% within 1 semitone on Kun,
    # vs 73.7% without it). Known limit: a pure low sine (55 Hz,
    # no harmonics, short frame) can read as the shortest lag
    # (800 Hz); real music at low pitch carries harmonics that
    # anchor it, and YIN is the anchor where it is available.
    lags = list(range(lag_lo, lag_hi + 1))
    r: list[float] = []
    for tau in lags:
        s = 0.0
        # Sum over t=0..m-tau-1 of dec[t]*dec[t+tau].
        for t in range(len(dec) - tau):
            s += dec[t] * dec[t + tau]
        r.append(s)
    if not r or max(r) <= 0.0:
        return None, None
    r0 = total_e  # R(0) = sum of x^2.
    # Autocorrelation pitch: the highest peak, parabolic interpolation.
    best_i = max(range(len(r)), key=lambda i: r[i])
    ac_hz: float | None = None
    if 0 < best_i < len(r) - 1:
        shift = _parabolic_peak(r[best_i - 1], r[best_i], r[best_i + 1])
        lag = lags[best_i] + shift
        if lag > 0:
            ac_hz = MELODY_RATE / lag
    elif best_i == 0 or best_i == len(r) - 1:
        lag = float(lags[best_i])
        if lag > 0:
            ac_hz = MELODY_RATE / lag
    if ac_hz is not None and not (MELODY_FMIN_HZ <= ac_hz <= MELODY_FMAX_HZ * 1.25):
        ac_hz = None
    # YIN pitch: first dip of the cumulative-mean-normalised difference
    # below threshold. d(tau) = E(tau) + E'(tau) - 2R(tau). The threshold
    # crossing only names the dip; the pitch comes from the dip's local
    # MINIMUM (parabolic interpolation around it). Interpolating around
    # the crossing itself is wrong: the crossing sits on the dip's
    # shoulder, a few samples before the minimum, and reads sharp —
    # a pure 110 Hz sine read 115.9 Hz that way (2026-12-11).
    # Compute dn for every lag, then find the first crossing and the
    # minimum that follows it.
    dn_vals: list[float] = []
    run_sum = 0.0
    for i, tau in enumerate(lags):
        e = prefix[len(dec) - tau]
        ep = total_e - prefix[tau]
        d = e + ep - 2.0 * r[i]
        if d < 0.0:
            d = 0.0
        run_sum += d
        mean = run_sum / (i + 1)
        dn_vals.append(d / mean if mean > 0.0 else 1.0)
    yin_hz: float | None = None
    for i, dn in enumerate(dn_vals):
        if dn < MELODY_YIN_THRESHOLD:
            # Local minimum of this dip: scan forward while dn falls.
            j = i
            while j + 1 < len(dn_vals) and dn_vals[j + 1] < dn_vals[j]:
                j += 1
            if 0 < j < len(dn_vals) - 1:
                shift = _parabolic_peak(dn_vals[j - 1], dn_vals[j], dn_vals[j + 1])
                lag = lags[j] + shift
            else:
                lag = float(lags[j])
            if lag > 0:
                f = MELODY_RATE / lag
                if MELODY_FMIN_HZ <= f <= MELODY_FMAX_HZ * 1.25:
                    yin_hz = f
            break
    return yin_hz, ac_hz


def _melody_states() -> list[float]:
    """Viterbi state grid: semitones from A4, -40 to +12 in 0.5 steps."""
    states: list[float] = []
    v = MELODY_STATE_MIN
    while v <= MELODY_STATE_MAX + 1e-9:
        states.append(round(v, 2))
        v += MELODY_STATE_STEP
    return states


def _distance_transform_min(d: list[float], lam: float) -> tuple[list[float], list[int]]:
    """Min-plus convolution with an L1 kernel, in O(n), with argmin.

    out[j] = min_i (d[i] + lam * |j - i|), and arg[j] is the i that
    achieves it. Two passes (Felzenszwalb & Huttenlocher): forward
    propagates the best value from the left, backward from the right.
    This is exact for an L1 cost, not an approximation. It replaces
    the O(n^2) Viterbi transition, which is too slow in pure Python
    (105 states x 105 states x 1882 windows).
    """
    n = len(d)
    out = list(d)
    arg = list(range(n))
    for j in range(1, n):
        if out[j - 1] + lam < out[j]:
            out[j] = out[j - 1] + lam
            arg[j] = arg[j - 1]
    for j in range(n - 2, -1, -1):
        if out[j + 1] + lam < out[j]:
            out[j] = out[j + 1] + lam
            arg[j] = arg[j + 1]
    return out, arg


def _track_melody(
    yin_hz: list[float | None], ac_hz: list[float | None]
) -> tuple[list[float], list[str]]:
    """Viterbi melody tracker over the per-window pitch observations.

    States are semitones from A4 (-40 to +12, 0.5 steps). Observation
    cost is a capped quadratic: YIN weight 1.0 where available, else
    autocorrelation weight 0.3, else 0 (the tracker interpolates by
    continuity). Transition cost is 0.5 per semitone of jump. Returns
    (pitch_hz per window, source per window: 'yin' / 'ac' / 'interp').
    The melody covers every window (100%): a pitch is always returned,
    and the source says how much to trust it.
    """
    states = _melody_states()
    n_states = len(states)
    n = len(yin_hz)
    if n == 0:
        return [], []
    # Observation cost per window per state, built lazily per window
    # to avoid a full (n x states) matrix.
    def obs_cost(t: int) -> list[float]:
        y = yin_hz[t]
        a = ac_hz[t]
        if y is not None:
            target = 12.0 * math.log2(y / 440.0)
            w = MELODY_W_YIN
        elif a is not None:
            target = 12.0 * math.log2(a / 440.0)
            w = MELODY_W_AC
        else:
            return [0.0] * n_states
        return [w * min((s - target) ** 2, MELODY_OBS_CAP) for s in states]
    delta = obs_cost(0)
    back: list[list[int]] = []
    for t in range(1, n):
        best, arg = _distance_transform_min(delta, MELODY_TRANSITION_LAMBDA)
        obs = obs_cost(t)
        delta = [obs[j] + best[j] for j in range(n_states)]
        back.append(arg)
    # Backtrack.
    path = [0] * n
    path[n - 1] = min(range(n_states), key=lambda j: delta[j])
    for t in range(n - 1, 0, -1):
        path[t - 1] = back[t - 1][path[t]]
    pitch_hz = [440.0 * (2.0 ** (states[p] / 12.0)) for p in path]
    source: list[str] = []
    for t in range(n):
        if yin_hz[t] is not None:
            source.append("yin")
        elif ac_hz[t] is not None:
            source.append("ac")
        else:
            source.append("interp")
    return pitch_hz, source


# The separation: harmonic-percussive balance, built into the tool
# (owner ruling 2026-12-11, step 1 of settling the past). "Harmonic"
# is the holding part of the sound — a voice or instrument sustaining
# a note, steady across windows. "Percussive" is the hitting part —
# a tabla stroke, a clap, a hard consonant, bursting across many
# frequencies at once. The split is by behaviour, not by instrument:
# a harmonica holding a note is harmonic, and so is a voice or a
# violin; the word names the shape of the sound, not the instrument.
#
# The full audio separation (two files) was prototyped with numpy and
# scipy (Fitzgerald 2010) and heard by the owner as almost identical.
# In the tool's stdlib-only Python that full split would take minutes
# per song, so the tool reports the separation as a measurement: from
# the Picture it already makes (64 bins per 0.25 s window), the
# fraction of each window's energy that is holding and the fraction
# that is hitting. A bin whose power stays steady across windows is
# holding (median filter along time); a burst spread across bins is
# hitting (median filter along frequency); soft Wiener masks split
# each window's energy between the two. The median lengths were
# chosen by prototype on the Kun picture and synthetic sounds
# (2026-12-11): 5 windows (1.25 s) rejects transients while passing
# held notes, 9 bins (~1 octave) captures the broadband hitting
# level. A held tone reads 0.999 harmonic; irregular clicks read
# 0.32; Kun reads 0.69 of its energy harmonic, consistent with the
# full separation prototype. Honest limits: the Picture's 0.25 s
# windows are coarse, so transients repeating at the window rate look
# steady and read partly harmonic; and the fraction is by energy, so
# percussion under a loud sustained sound registers by its energy
# share, not its perceptual salience. It names no instruments.
SEPARATION_TIME_MEDIAN = 5   # windows (1.25 s)
SEPARATION_FREQ_MEDIAN = 9   # picture bins (~1 octave)


def _separation(picture_rows: list[list[float]]) -> tuple[list[float], float | None]:
    """Per-window harmonic energy fraction from the picture.

    Returns (harmonic_fraction per window, overall harmonic energy
    share). A silent window (no picture energy) reports 0.5 — there
    is nothing to split. The overall share is energy-weighted: the
    fraction of the file's picture energy that is holding. It is
    None when the file has no picture energy at all.
    """
    n_win = len(picture_rows)
    if n_win == 0:
        return [], None
    n_bin = len(picture_rows[0])
    # dB to linear power; floor bins carry no energy.
    power = [
        [0.0 if db <= PICTURE_DB_FLOOR + 1.0 else 10.0 ** (db / 10.0) for db in row]
        for row in picture_rows
    ]
    th = SEPARATION_TIME_MEDIAN // 2
    fh = SEPARATION_FREQ_MEDIAN // 2
    # Harmonic enhancement: median along time, per bin. A steady bin
    # keeps its level; a brief burst is rejected by the median.
    harmonic = [[0.0] * n_bin for _ in range(n_win)]
    for b in range(n_bin):
        column = [power[w][b] for w in range(n_win)]
        for w in range(n_win):
            harmonic[w][b] = statistics.median(
                column[max(0, w - th):min(n_win, w + th + 1)]
            )
    # Percussive enhancement: median along frequency, per window. A
    # broadband burst raises the median across bins; a narrowband
    # held note does not.
    percussive = [[0.0] * n_bin for _ in range(n_win)]
    for w in range(n_win):
        row = power[w]
        for b in range(n_bin):
            percussive[w][b] = statistics.median(
                row[max(0, b - fh):min(n_bin, b + fh + 1)]
            )
    # Soft Wiener masks (power 2) split each bin's energy; the
    # window's harmonic fraction is its harmonic energy over its
    # total picture energy.
    fractions: list[float] = []
    total_harmonic = 0.0
    total_energy = 0.0
    for w in range(n_win):
        window_harmonic = 0.0
        window_total = 0.0
        for b in range(n_bin):
            p = power[w][b]
            if p <= 0.0:
                continue
            h2 = harmonic[w][b] ** 2
            p2 = percussive[w][b] ** 2
            denom = h2 + p2
            mask_h = h2 / denom if denom > 0.0 else 0.5
            window_harmonic += mask_h * p
            window_total += p
        fractions.append(window_harmonic / window_total if window_total > 0.0 else 0.5)
        total_harmonic += window_harmonic
        total_energy += window_total
    overall = total_harmonic / total_energy if total_energy > 0.0 else None
    return fractions, overall


# Timbre: the spectral fingerprint of each window, measured from the
# picture. Three texture numbers per window: the centroid (the
# frequency centre of mass — brightness), the flatness (geometric over
# arithmetic mean power — near 0 tonal, near 1 noise-like), and the
# rolloff (the frequency below which 85% of the picture energy sits).
# Prototyped 2026-12-11 on the mixture and on the separated parts:
# the fingerprint distinguishes holding from hitting (harmonic
# flatness 0.018 vs percussive 0.079 on Kun) and its centroid is
# largely independent of the melody pitch, but it does not align
# with sections and does not identify instruments — inside the
# holding part, voice, harmonium and strings are still blended.
# Texture, not naming.
TIMBRE_ROLLOFF_FRACTION = 0.85


def _timbre(picture_rows: list[list[float]], picture_freqs: list[float]) -> dict:
    """Per-window spectral fingerprint from the picture.

    Returns centroid/flatness/rolloff per window plus the file's
    median of each. A silent window (no picture energy) reports
    None for all three — there is no texture to measure in silence.
    The medians are over sounding windows, None when none sound.
    """
    centroid: list[float | None] = []
    flatness: list[float | None] = []
    rolloff: list[float | None] = []
    for row in picture_rows:
        power = [0.0 if db <= PICTURE_DB_FLOOR + 1.0 else 10.0 ** (db / 10.0) for db in row]
        total = sum(power)
        if total <= 0.0:
            centroid.append(None)
            flatness.append(None)
            rolloff.append(None)
            continue
        centroid.append(
            sum(p * f for p, f in zip(power, picture_freqs)) / total
        )
        positive = [p for p in power if p > 0.0]
        geometric = math.exp(sum(math.log(p) for p in positive) / len(positive))
        arithmetic = total / len(positive)
        flatness.append(geometric / arithmetic)
        cumulative = 0.0
        edge = picture_freqs[-1]
        for p, f in zip(power, picture_freqs):
            cumulative += p
            if cumulative >= TIMBRE_ROLLOFF_FRACTION * total:
                edge = f
                break
        rolloff.append(edge)

    def _median(values: list[float | None]) -> float | None:
        sounding = [v for v in values if v is not None]
        return statistics.median(sounding) if sounding else None

    return {
        "window_sec": WINDOW_SECONDS,
        "method": "spectral fingerprint from the picture: centroid (brightness), flatness (tonal vs noise-like), rolloff (85% energy edge); texture, not instrument naming; silent windows are null",
        "centroid_hz": [round(v, 1) if v is not None else None for v in centroid],
        "flatness": [round(v, 4) if v is not None else None for v in flatness],
        "rolloff_hz": [round(v, 1) if v is not None else None for v in rolloff],
        "median_centroid_hz": (lambda m: round(m, 1) if m is not None else None)(_median(centroid)),
        "median_flatness": (lambda m: round(m, 4) if m is not None else None)(_median(flatness)),
        "median_rolloff_hz": (lambda m: round(m, 1) if m is not None else None)(_median(rolloff)),
    }


def _detect_onsets(sub_energies: list[tuple[float, ...]], starts: list[float]) -> tuple[list[float], set[int]]:
    """Detect onsets in the 31.25 ms slice-energy stream.

    The old detector worked per 0.25 s window: a window was an onset
    only when it was louder than both neighbours. At 140 BPM beats
    are 0.43 s apart, so they land in adjacent windows and the
    neighbour test drops the quieter one (15 of 24 detected, annual
    exam 2026-12-09) — and the 0.28 s refractory on window starts
    kills more, since two windows 0.25 s apart are really 0.43 s
    apart. No window-level rule fixes both (nine prototypes
    2026-12-09); the slice stream does. A burst is 2-3 slices with
    one peak slice, two bursts 0.43 s apart are 14 slices apart, and
    a swell has one peak slice at its top, so the peak test keeps one
    onset per rise AND separates adjacent beats. The onset time is
    the first slice reaching half the peak (the old refinement, now
    applied to the whole stream, so it can cross a window boundary).
    Returns (beat times, window indices holding an onset); at most
    one onset lands in a window, since 0.40 s > 0.25 s.
    Honest bounds: onsets closer than 0.40 s are one event, so beats
    faster than 150 BPM read at half rate (stated in the
    limitations); on real audio with gradual attacks the onset time
    can be off by a slice or two, but tempo is the median over many
    gaps, so a few rough ones do not move it.
    """
    times: list[float] = []
    decibels: list[float] = []
    for window_index, sub_rms in enumerate(sub_energies):
        slice_sec = WINDOW_SECONDS / len(sub_rms)
        for slice_index, rms in enumerate(sub_rms):
            times.append(starts[window_index] + slice_index * slice_sec)
            decibels.append(20.0 * math.log10(max(rms, 1e-7)))
    beats: list[float] = []
    last_beat = -10.0
    for index in range(1, len(decibels) - 1):
        previous = decibels[max(0, index - ONSET_SLICE_BASELINE) : index]
        baseline = statistics.mean(previous) if previous else decibels[index]
        is_peak = decibels[index] >= decibels[index - 1] and decibels[index] >= decibels[index + 1]
        if is_peak and decibels[index] - baseline >= ONSET_MIN_RISE_DB:
            # Swell guard: reject points on a slow climb (see the
            # ONSET_SHARP_RISE_DB comment). Near the file edges the
            # missing side counts as satisfied — no evidence of a
            # climb either way.
            after = decibels[index + ONSET_DECAY_START_SLICES : index + ONSET_DECAY_END_SLICES]
            decays = not after or decibels[index] > statistics.mean(after)
            sharp = (
                index < ONSET_SHARP_SLICES
                or decibels[index] - decibels[index - ONSET_SHARP_SLICES] >= ONSET_SHARP_RISE_DB
            )
            if not (decays or sharp):
                continue
            peak_db = decibels[index]
            first = index
            while first > 0 and decibels[first - 1] >= peak_db - 6.02:
                first -= 1
            if times[first] - last_beat >= ONSET_MIN_GAP_SEC:
                beats.append(times[first])
                last_beat = times[first]
    windows = {int(time / WINDOW_SECONDS) for time in beats}
    return beats, windows


def _fold_tempo(tempo: int) -> int:
    """Fold a tempo into the 40-220 BPM range by octave."""
    while tempo < 40:
        tempo *= 2
    while tempo > 220:
        tempo = round(tempo / 2)
    return tempo


def _window_tempo(beats: list[float], start: float, end: float) -> tuple[int, int, float] | None:
    """Tempo of one window, or None when it has too few kept gaps.

    Returns (tempo, kept-gap count, fraction of kept gaps within
    10% of the median gap). The fraction is the tightness evidence:
    a real beat repeats at one interval, so most gaps land near the
    median; a sparse song's gaps scatter. Gaps outside 0.27-1.5 s
    are not beats (same range as the old whole-file median).
    """
    gaps = [b - a for a, b in zip(beats, beats[1:])
            if start <= a and b < end and 0.27 <= b - a <= 1.5]
    if len(gaps) < TEMPO_MIN_GAPS:
        return None
    in_window = [b for b in beats if start <= b < end]
    if not in_window or in_window[-1] - in_window[0] < TEMPO_MIN_COVERAGE * (end - start):
        return None
    median = statistics.median(gaps)
    within = sum(1 for g in gaps if abs(g - median) <= 0.10 * median)
    return _fold_tempo(round(60.0 / median)), len(gaps), within / len(gaps)


def _estimate_tempo(beat_times: list[float], duration: float) -> tuple[int | None, tuple[float, float] | None]:
    """Estimate tempo from 60 s windows, or return None (unknown).

    A single whole-file median is not a fact when the beat changes
    across the file: Kun Faya Kun's whole-file median gave 60 BPM
    while the published tempo is ~88 and the loudest minute gives
    91 — and no rule (most onsets, tightest gaps, loudest window,
    most rhythmic section) picks that minute (prototypes
    2026-12-09). So the tempo is reported only when the windows
    agree: a window supports its tempo when at least half its kept
    gaps fall within 10% of its median gap, and the file's tempo is
    the median of the supporting windows' tempos when they agree
    within 10 BPM. When the supporting windows disagree — or none
    supports a tempo — the tempo is unknown (None), not a blend.
    Short files are one window, so the exam's synthetic beats are
    unaffected. Returns (tempo, best supporting window) with the
    window as (start, end) seconds, or (None, None).
    """
    if duration <= TEMPO_WINDOW_SEC:
        windows = [(0.0, duration)]
    else:
        windows = []
        start = 0.0
        while start < duration:
            end = min(start + TEMPO_WINDOW_SEC, duration)
            if end - start >= 10.0:
                windows.append((start, end))
            start += TEMPO_WINDOW_STRIDE_SEC
    supporting = []
    for start, end in windows:
        result = _window_tempo(beat_times, start, end)
        if result is not None and result[2] >= TEMPO_SUPPORT_FRAC:
            supporting.append((result[0], result[1], result[2], start, end))
    if not supporting:
        return None, None
    tempos = [s[0] for s in supporting]
    if max(tempos) - min(tempos) > TEMPO_AGREE_BPM:
        return None, None
    best = max(supporting, key=lambda s: (s[2], s[1]))
    return round(statistics.median(tempos)), (best[3], best[4])


def _build_sections(energies: list[float]) -> list[tuple[int, int, str]]:
    """Split window loudness into sections of sustained level.

    The old method labelled each window against whole-file quartiles,
    which collapsed on two-level audio (a quiet-then-loud file came
    back as one "steady" section: the rounded rms_db missed the exact
    quartile thresholds both ways) and flickered on real songs
    (640 sections for Kun Faya Kun). Instead, a new section starts
    only when the level genuinely moves and stays moved: the energies
    are smoothed over 1 s (4 windows), and a cut is made when the
    smoothed level stays at least 3 dB away from the current
    section's mean for 8 consecutive windows (2 s). A 6 dB threshold
    and a 4 dB threshold were both tried first and fail the exam's
    step file, so 3 dB with a 2 s hold is the one that works.
    Each section is labelled by its own mean against the file peak:
    12 dB or more below peak is quiet, within 3 dB of peak is peak,
    otherwise steady. Silence is all quiet, and a file with almost
    no dynamic range is one section. Adjacent sections that land on
    the same label are merged into one: a cut marks a level shift,
    but if both sides are quiet the listener hears one quiet stretch,
    not three — a near-silent opening drags the running section mean
    and used to cut Kun's opening into three quiet pieces. Returns
    (start, end, label) window-index ranges; end is exclusive.
    """
    n = len(energies)
    if n == 0:
        return []
    smoothed = []
    for i in range(n):
        window = energies[max(0, i - 3):i + 1]
        smoothed.append(sum(window) / len(window))
    cuts = [0]
    section_start = 0
    section_sum = smoothed[0]
    section_count = 1
    run = 0
    for i in range(1, n):
        section_mean = section_sum / section_count
        if abs(smoothed[i] - section_mean) >= 3.0:
            run += 1
        else:
            run = 0
        if run >= 8:
            cut = i - 7  # First window of the sustained shift.
            cuts.append(cut)
            section_start = cut
            section_sum = sum(smoothed[cut:i + 1])
            section_count = i + 1 - cut
            run = 0
        else:
            section_sum += smoothed[i]
            section_count += 1
    cuts.append(n)
    peak = max(energies)
    floor = min(energies)
    result = []
    for start, end in zip(cuts, cuts[1:]):
        mean = sum(energies[start:end]) / (end - start)
        if peak <= -60.0:
            label = "quiet"
        elif peak - floor < 3.0:
            label = "quiet" if mean <= -40.0 else "steady"
        elif mean <= peak - 12.0:
            label = "quiet"
        elif mean >= peak - 3.0:
            label = "peak"
        else:
            label = "steady"
        result.append((start, end, label))
    merged: list[tuple[int, int, str]] = []
    for start, end, label in result:
        if merged and merged[-1][2] == label:
            merged[-1] = (merged[-1][0], end, label)
        else:
            merged.append((start, end, label))
    return merged


def _build_arc(frames: list[dict[str, Any]], spans: list[tuple[int, int, str]]) -> list[dict[str, Any]]:
    """The arc: one part per section, told as a story of measured change.

    A post-processing of the timeline and sections — no new measurement,
    so it costs no extra time. Each part carries what the tool measured
    about it (label, times, mean and peak loudness, mean band balance,
    onset count and rate) and how it changed from the part before
    (loudness change in dB, bass-share change). The labels and numbers
    are the tool's own; no part is given a musical name.
    """
    parts: list[dict[str, Any]] = []
    for start, end, label in spans:
        seg = frames[start:end]
        if not seg:
            continue
        mean_db = sum(f["rms_db"] for f in seg) / len(seg)
        peak_db = max(f["rms_db"] for f in seg)
        bands = {k: round(sum(f["bands"][k] for f in seg) / len(seg), 3)
                 for k in ("bass", "mid", "treble")}
        onsets = sum(1 for f in seg if f["onset"])
        duration = seg[-1]["end_sec"] - seg[0]["start_sec"]
        part: dict[str, Any] = {
            "index": len(parts),
            "start_sec": seg[0]["start_sec"],
            "end_sec": seg[-1]["end_sec"],
            "duration_sec": round(duration, 2),
            "label": label,
            "mean_rms_db": round(mean_db, 2),
            "peak_rms_db": round(peak_db, 2),
            "bands": bands,
            "onset_count": onsets,
            "onsets_per_minute": round(onsets / (duration / 60.0), 1) if duration > 0 else 0.0,
            "change_db": None,
            "bass_change": None,
        }
        if parts:
            prev = parts[-1]
            part["change_db"] = round(mean_db - prev["mean_rms_db"], 2)
            part["bass_change"] = round(bands["bass"] - prev["bands"]["bass"], 3)
        parts.append(part)
    return parts


def _self_check(
    frames: list[dict[str, Any]],
    duration: float,
    beats: list[float],
    sections: list[dict[str, Any]],
    arc: list[dict[str, Any]],
    picture_freqs: list[float],
    picture_rows: list[list[float]],
) -> dict[str, Any]:
    """Verify the tool's own output before it is handed over.

    Seven invariants the correct output must satisfy, each reported with
    pass/fail and the measured number behind it. A failure reports — it
    does not stop the run or change the numbers. The bands check is the
    one that would have caught the deep-listening defect (Kun's 470.0 s
    window reporting bass 290.65) the day it was produced.
    """
    checks: list[dict[str, Any]] = []

    def add(name: str, passed: bool, detail: str) -> None:
        checks.append({"name": name, "passed": passed, "detail": detail})

    mx = max((max(f["bands"].values()) for f in frames), default=0.0)
    mx_sum = max((sum(f["bands"].values()) for f in frames), default=0.0)
    add("bands_in_range",
        all(0.0 <= v <= 1.0 for f in frames for v in f["bands"].values()),
        f"max share {mx}, max sum {round(mx_sum, 4)}")

    silent = [f for f in frames if f["rms_db"] <= -60.0]
    add("silent_windows_zero",
        all(f["bands"] == {"bass": 0.0, "mid": 0.0, "treble": 0.0} for f in silent),
        f"{len(silent)} silent windows")

    add("timeline_complete",
        (not frames) or (frames[0]["start_sec"] == 0.0
                         and all(abs(frames[i]["start_sec"] - frames[i - 1]["end_sec"]) <= 0.001
                                 for i in range(1, len(frames)))
                         and 0.0 <= round(duration - frames[-1]["end_sec"], 3) < 0.25),
        f"{len(frames)} windows, last ends {frames[-1]['end_sec'] if frames else None}, duration {round(duration, 3)}")

    flags = sum(1 for f in frames if f["onset"])
    add("onsets_in_range",
        all(0.0 <= b <= duration for b in beats) and flags == len(beats),
        f"{len(beats)} beats, {flags} onset flags")

    add("sections_cover_timeline",
        (not sections) or (sections[0]["start_sec"] == 0.0
                           and all(abs(sections[i]["start_sec"] - sections[i - 1]["end_sec"]) <= 0.001
                                   for i in range(1, len(sections)))
                           and (not frames or abs(sections[-1]["end_sec"] - frames[-1]["end_sec"]) <= 0.001)),
        f"{len(sections)} sections")

    add("arc_matches_sections",
        len(arc) == len(sections) and all(
            a["start_sec"] == s["start_sec"] and a["end_sec"] == s["end_sec"]
            and a["label"] == s["label"] for a, s in zip(arc, sections)),
        f"{len(arc)} arc parts, {len(sections)} sections")

    add("picture_shape",
        len(picture_freqs) == PICTURE_BINS and len(picture_rows) == len(frames)
        and all(len(r) == PICTURE_BINS for r in picture_rows)
        and all(PICTURE_DB_FLOOR <= v <= 0.0 for r in picture_rows for v in r),
        f"{len(picture_freqs)} freqs, {len(picture_rows)} rows")

    return {"passed": all(c["passed"] for c in checks), "checks": checks}


def _build_unknowns(
    frames: list[dict[str, Any]],
    duration: float,
    beats: list[float],
    tempo_bpm: int | None,
    tempo_window: list[float] | None,
    sections: list[dict[str, Any]],
    picture_freqs: list[float],
    picture_rows: list[list[float]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Stage 1 Unknowns: what this run could not determine, per file and per window.

    Post-processing only — no new measurement, like the Arc. The per-file
    list names seven kinds of unknown, each with the measured evidence
    from this file's own numbers. The per-window timeline lists only the
    windows that carry an unknown (silent, floor_gap, picture_edge); the
    tempo support stays per-file because it fires on nearly every window
    and would drown the timeline. Naming the content of an unknown needs
    a hearer and is Stage 2, not this tool.
    """
    unknowns: list[dict[str, Any]] = []

    # 1. Tempo: reported or null, it is never verified from the file alone.
    if tempo_bpm is None:
        unknowns.append({
            "topic": "tempo",
            "what": "tempo unknown",
            "evidence": "no 60-second window supported a single steady tempo, so none is reported",
        })
    else:
        coverage = round(100.0 * (tempo_window[1] - tempo_window[0]) / duration, 1) if tempo_window else 0.0
        unknowns.append({
            "topic": "tempo",
            "what": f"tempo {tempo_bpm} BPM is unverified",
            "evidence": (
                f"read from the best supporting window {tempo_window} s, "
                f"which covers {coverage}% of the file; no ground truth "
                f"for this file was checked, and windows outside it did "
                f"not set the number"
            ),
        })

    # 2. Content: words, voices, instruments, sound events — never measured.
    unknowns.append({
        "topic": "content",
        "what": "words, voices, instruments, and sound events not determined",
        "evidence": (
            f"the tool measured shape only for this file: {len(frames)} windows, "
            f"{len(beats)} onsets, {len(sections)} sections"
        ),
    })

    # 3. Fast beats: gaps at the detector floor suggest a faster pulse
    #    may be reading at half rate; the bound is measured per file.
    gaps = [round(b - a, 3) for a, b in zip(beats, beats[1:])]
    near_floor = [g for g in gaps if g <= ONSET_MIN_GAP_SEC + 0.05]
    fastest = min(gaps) if gaps else None
    if gaps:
        unknowns.append({
            "topic": "fast_beats",
            "what": "a pulse faster than 150 BPM cannot be ruled out",
            "evidence": (
                f"fastest beat gap {fastest} s; {len(near_floor)} of {len(gaps)} gaps "
                f"sit at the 0.40 s detector floor, where faster beats read at half rate"
                if near_floor else
                f"fastest beat gap {fastest} s; no gaps sit at the 0.40 s detector "
                f"floor, but a faster pulse would still read at half rate"
            ),
        })
    else:
        unknowns.append({
            "topic": "fast_beats",
            "what": "no beat grid at all, so no tempo or pulse can be ruled in or out",
            "evidence": "0 onsets detected in this file",
        })

    # 4. Silent windows: 0/0/0 bands say nothing about what is (not) there.
    #    -60 dB is the same silence threshold the sections and dynamic
    #    range already use.
    silent = [f for f in frames if f["rms_db"] <= -60.0]
    if silent:
        unknowns.append({
            "topic": "silent_windows",
            "what": "content of near-silent windows not determined",
            "evidence": (
                f"{len(silent)} of {len(frames)} windows at or below "
                f"-60.0 dB report 0/0/0 bands; very quiet sound and "
                f"true silence read the same"
            ),
        })

    # 5. Picture range: what the picture cannot show for this file.
    unknowns.append({
        "topic": "picture_range",
        "what": "sound outside the picture's range not separated",
        "evidence": (
            f"picture covers {PICTURE_LOW_HZ:.0f}-{PICTURE_HIGH_HZ:.0f} Hz in "
            f"{len(picture_freqs)} bins over {len(picture_rows)} windows; content below "
            f"{PICTURE_LOW_HZ:.0f} Hz, above {PICTURE_HIGH_HZ:.0f} Hz, and tones "
            f"closer than about 4 Hz apart are not pictured"
        ),
    })

    # 6. Sections: loudness changes, not musical structure.
    unknowns.append({
        "topic": "sections",
        "what": "musical structure not determined",
        "evidence": (
            f"{len(sections)} section{'s' if len(sections) != 1 else ''} mark sustained loudness changes only; "
            f"where verse, chorus, or any named part falls is not known"
        ),
    })

    # 7. Stereo space: the decode is mono 16 kHz.
    unknowns.append({
        "topic": "stereo_space",
        "what": "left/right placement and content above 8000 Hz not measured",
        "evidence": (
            f"decoded to mono {SAMPLE_RATE} Hz; "
            f"channel placement and anything above "
            f"{SAMPLE_RATE // 2} Hz is lost before measuring"
        ),
    })

    # Per-window timeline: only windows carrying an unknown, with the
    # kinds that vary by window. The floor threshold matches the
    # per-file one (0.40 s + 0.05 s) so the two agree.
    floor_windows: set[int] = set()
    for i, gap in enumerate(gaps, start=1):
        if gap <= ONSET_MIN_GAP_SEC + 0.05:
            floor_windows.add(min(int(beats[i] // WINDOW_SECONDS), len(frames) - 1))
    timeline: list[dict[str, Any]] = []
    for i, f in enumerate(frames):
        kinds: list[str] = []
        if f["rms_db"] <= -60.0:
            kinds.append("silent")
        if i in floor_windows:
            kinds.append("floor_gap")
        row = picture_rows[i]
        peak_bin = row.index(max(row))
        if peak_bin == 0 or peak_bin == len(row) - 1:
            kinds.append("picture_edge")
        if kinds:
            timeline.append({"start_sec": f["start_sec"], "unknowns": kinds})
    return unknowns, timeline


def _dynamic_range_db(energies: list[float]) -> float:
    """Dynamic range as peak minus the 5th percentile of sounding windows.

    The old number was peak minus the file average (Kun: 8.85 dB),
    which understates a song that builds from quiet to loud. The
    naive fix — peak minus the quietest window — is worse: digital
    silence clamps at -140 dB, so Kun's naive span is 132.26 dB,
    and the span moves with the threshold (31.6 dB above -40 dB,
    40.9 above -50, 51.7 above -60). So near-silence does not set
    the floor: only windows above -60 dB count as sounding (the
    same -60 dB the sections use for silence), and the floor is
    their 5th percentile (nearest-rank, index int(0.05 * (n - 1))
    of the sorted sounding windows). That gives Kun 21.56 dB, a
    quiet-then-loud step exactly its 12.04 dB level difference, and
    0 for a steady tone, for silence plus one loud burst, for
    silence alone, and for an empty file. Honest bound: the number
    depends on the percentile — Kun is 35.51 dB at p1 and 17.13 dB
    at p10 — so the p5 definition is part of the claim, stated in
    the limitations.
    """
    sounding = sorted(value for value in energies if value > -60.0)
    if not sounding:
        return 0.0
    peak = sounding[-1]
    floor = sounding[int(0.05 * (len(sounding) - 1))]
    return round(max(0.0, peak - floor), 2)


def analyze_audio(audio_path: str, max_seconds: float | None = None) -> dict[str, Any]:
    """Analyse an audio file in time order, in full unless limited.

    max_seconds=None (the default) means the whole file: there is no
    duration cap. Passing max_seconds still limits the analysis to that
    many seconds from the start, as before. The 0.25 s windows are
    unchanged; the decoding is a single streaming ffmpeg process, read
    one 0.25 s window at a time in time order, so a long file is decoded
    once, never cut off, and never held whole in memory.
    """
    path = Path(audio_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")
    if path.stat().st_size > 512 * 1024 * 1024:
        raise ValueError("Audio file exceeds the 512 MB safety limit")
    probed = _ffprobe_duration(path)
    limit = max(1.0, float(max_seconds)) if max_seconds is not None else None
    window_size = int(SAMPLE_RATE * WINDOW_SECONDS)
    window_bytes = window_size * 4
    frames: list[dict[str, Any]] = []
    energies: list[float] = []
    sub_energies: list[tuple[float, ...]] = []
    decoded_seconds = 0.0
    band_filters = _BandFilters()
    picture_freqs = _picture_frequencies()
    picture_coeffs = _picture_coefficients(picture_freqs)
    picture_rows: list[list[float]] = []
    peakiness_coeffs = _peakiness_coefficients(picture_freqs)
    peakiness_rows: list[list[float]] = []
    # Melody observations: one YIN pitch and one autocorrelation pitch
    # per 50 ms frame, computed during the streaming pass from that
    # frame's own 0.1 s of audio (0.05 s hop, matching the prototype).
    # The Viterbi tracker runs after the pass, on the stored
    # observations — the raw audio is never held whole. The frames
    # overlap across window boundaries: the frame starting at 0.20 s
    # of a window needs the next window's first 0.05 s, so it is
    # deferred one window via _pitch_pending (the last 800 samples).
    # The final pending tail is discarded, so the frame count matches
    # the prototype's (9409 for Kun).
    melody_yin: list[float | None] = []
    melody_ac: list[float | None] = []
    pitch_pending: list[float] | None = None

    # Time-based sequence: one streaming decode, one window after another.
    proc = subprocess.Popen(
        _stream_command(path, limit),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        start_sec = 0.0
        while True:
            data = proc.stdout.read(window_bytes)
            if not data:
                break
            count = len(data) // 4
            decoded_seconds += count / SAMPLE_RATE
            if count < window_size // 2:
                break  # Short tail at the end of the file: not a window.
            samples = list(struct.unpack(f"<{count}f", data[: count * 4]))
            bands, sum_sq, sub_rms = band_filters.process_window(samples)
            picture_rows.append(_picture_row(samples, picture_coeffs))
            peakiness_rows.append(_peakiness_row(samples, peakiness_coeffs))
            rms = math.sqrt(sum_sq / len(samples))
            rms_db = 20.0 * math.log10(max(rms, 1e-7))
            # Melody: pitch of each 50 ms frame, on a 0.1 s analysis
            # window with 0.05 s hop (the prototype's frame scheme).
            # A 0.05 s frame is too short for pitch — it made the
            # autocorrelation agree with the prototype in only 64% of
            # frames. The 0.1 s frame is the prototype's, and it is
            # what the melody is verified against. Four frames sit
            # fully inside this window; the fifth (starting at 0.20 s)
            # spans into the next window and is deferred via
            # pitch_pending. The frame RMS is from that frame's own
            # samples, for the silence check.
            frame_len = int(SAMPLE_RATE * 0.1)
            hop = int(SAMPLE_RATE * MELODY_FRAME_SEC)

            def _pitch_frame(seg: list[float]) -> None:
                seg_sq = sum(x * x for x in seg)
                seg_rms = math.sqrt(seg_sq / len(seg)) if seg else 0.0
                seg_db = 20.0 * math.log10(max(seg_rms, 1e-7))
                yin_hz, ac_hz = _pitch_window(seg, seg_db)
                melody_yin.append(yin_hz)
                melody_ac.append(ac_hz)

            if pitch_pending is not None:
                _pitch_frame(pitch_pending + samples[:hop])
            for start in range(0, len(samples) - frame_len + 1, hop):
                _pitch_frame(samples[start:start + frame_len])
            pitch_pending = samples[len(samples) - hop:]
            energies.append(rms_db)
            sub_energies.append(sub_rms)
            frames.append({
                "start_sec": round(start_sec, 3),
                "end_sec": round(start_sec + len(samples) / SAMPLE_RATE, 3),
                "rms_db": round(rms_db, 2),
                "bands": bands,
                "onset": False,
                # D2 (2026-12-10, owner ruling): store the per-slice RMS
                # — the 8 sub-window RMS values the onset detector
                # already builds — so a decoder can shape attacks.
                # Same -140 dB floor and 2-decimal rounding as rms_db.
                # 8 values, one per 31.25 ms slice, in dB.
                "slice_rms_db": [
                    round(20.0 * math.log10(max(r, 1e-7)), 2)
                    for r in sub_rms
                ],
            })
            start_sec += len(samples) / SAMPLE_RATE
    finally:
        if proc.poll() is None:
            proc.kill()
        proc.wait()
        stderr = proc.stderr.read().decode("utf-8", errors="replace")
        proc.stdout.close()
        proc.stderr.close()
    if proc.returncode != 0:
        message = stderr.strip()[-400:]
        raise ValueError(f"ffmpeg could not decode the audio: {message}")

    beat_times, onset_windows = _detect_onsets(sub_energies, [frame["start_sec"] for frame in frames])
    for index in onset_windows:
        if 0 <= index < len(frames):
            frames[index]["onset"] = True

    tempo, tempo_window = _estimate_tempo(beat_times, decoded_seconds)

    section_spans = _build_sections(energies)
    sections: list[dict[str, Any]] = []
    for start, end, label in section_spans:
        for frame in frames[start:end]:
            frame["energy"] = label
        sections.append({
            "start_sec": frames[start]["start_sec"],
            "end_sec": frames[end - 1]["end_sec"],
            "label": label,
        })
    arc = _build_arc(frames, section_spans)

    # Melody: the Viterbi tracker over the per-frame pitch observations.
    # One pitch per 50 ms frame, with a per-frame source saying how much
    # to trust it (yin = anchored, ac = filled from the autocorrelation,
    # interp = interpolated by continuity alone). The melody covers
    # every frame; a pitch is always returned.
    melody_pitch, melody_source = _track_melody(melody_yin, melody_ac)
    melody = {
        "frame_sec": MELODY_FRAME_SEC,
        "method": "viterbi: YIN anchors (weight 1.0) + autocorrelation coverage (weight 0.3), transition 0.5/semitone",
        "pitch_hz": [round(p, 2) for p in melody_pitch],
        "source": melody_source,
        "yin_frames": sum(1 for v in melody_yin if v is not None),
        "ac_only_frames": sum(1 for y, a in zip(melody_yin, melody_ac) if y is None and a is not None),
        "interp_frames": sum(1 for y, a in zip(melody_yin, melody_ac) if y is None and a is None),
    }

    # Separation: the harmonic-percussive balance, measured from the
    # picture. One harmonic energy fraction per window (the percussive
    # fraction is 1 minus it), plus the file's overall harmonic
    # energy share. Holding vs hitting, by behaviour, not instrument.
    harmonic_fractions, overall_harmonic = _separation(picture_rows)
    separation = {
        "window_sec": WINDOW_SECONDS,
        "method": "harmonic-percussive balance from the picture: median along time (5 windows) for holding, median along frequency (9 bins) for hitting, soft Wiener masks; fraction of each window's picture energy that is holding",
        "harmonic_fraction": [round(f, 3) for f in harmonic_fractions],
        "overall_harmonic_fraction": round(overall_harmonic, 3) if overall_harmonic is not None else None,
    }

    # Timbre: the spectral fingerprint of each window, measured from
    # the picture. Brightness, tonality and the energy edge, per
    # window, with the file's medians. Texture, not naming.
    timbre = _timbre(picture_rows, picture_freqs)

    # Peakiness: concentration inside each picture bin, per window.
    flat_peakiness = [v for row in peakiness_rows for v in row]
    peakiness = {
        "window_sec": WINDOW_SECONDS,
        "method": "peak power / median power across 5 sub-frequencies inside each picture bin interval; near 1 flat noise, large harmonic peak; concentration, not phase",
        "windows": peakiness_rows,
        "median": round(statistics.median(flat_peakiness), 2) if flat_peakiness else None,
    }

    duration = decoded_seconds
    average_db = statistics.mean(energies) if energies else -120.0
    peak_db = max(energies) if energies else -120.0
    self_check = _self_check(frames, duration, beat_times, sections, arc, picture_freqs, picture_rows)
    tempo_window_sec = [round(tempo_window[0], 2), round(tempo_window[1], 2)] if tempo_window else None
    unknowns, unknowns_timeline = _build_unknowns(frames, duration, beat_times, tempo, tempo_window_sec, sections, picture_freqs, picture_rows)
    return {
        "schema_version": "tinytunes.audio-perception/v1",
        "source": {
            "path": str(path),
            "file_name": path.name,
            "file_size_bytes": path.stat().st_size,
            "duration_sec": round(duration, 3),
            "probed_duration_sec": probed,
            "sample_rate_hz": SAMPLE_RATE,
            "channels": 1,
        },
        "summary": {
            "average_rms_db": round(average_db, 2),
            "peak_rms_db": round(peak_db, 2),
            "dynamic_range_db": _dynamic_range_db(energies),
            "estimated_tempo_bpm": tempo,
            "tempo_window_sec": tempo_window_sec,
            "onset_count": len(beat_times),
        },
        "timeline": frames,
        "picture": {
            "frequencies_hz": [round(f, 1) for f in picture_freqs],
            "windows_db": picture_rows,
        },
        "beats_sec": [round(value, 3) for value in beat_times],
        "sections": sections,
        "arc": arc,
        "melody": melody,
        "separation": separation,
        "timbre": timbre,
        "peakiness": peakiness,
        "self_check": self_check,
        "unknowns": unknowns,
        "unknowns_timeline": unknowns_timeline,
        "limitations": [
            "Signal-level analysis only; it does not identify lyrics, people, genres, or emotions.",
            "Sections mark sustained loudness changes (at least 3 dB for at least 2 s), not musical structure.",
            "Dynamic range is peak loudness minus the 5th percentile of sounding windows (above -60 dB); near-silence does not set the floor, so digital silence cannot inflate it.",
            "Tempo is reported only when 60-second windows agree on one tight, repeated beat; otherwise it is null (unknown), never a blend of different feels. Onsets are detected in 31.25 ms slices; onsets closer than 0.40 s are treated as one event, so beats faster than 150 BPM read at half rate. Onset values are estimates and can be wrong for sparse or highly syncopated audio.",
            "The picture measures 64 log-spaced frequency bins (50-8000 Hz) in each 0.25 s window, in dB relative to full scale; it is the tool's picture of the situation, not an image file. A 0.25 s window cannot separate tones closer than about 4 Hz, so 64 is the finest count whose lowest bins still add distinct information.",
            "The arc lists one part per section with its measured loudness, band balance, onset rate, and change from the previous part; it names no musical structure — the labels and numbers are the tool's own.",
            "The melody is one tracked pitch per 50 ms frame, from a Viterbi tracker over YIN anchors and autocorrelation coverage (stdlib-only, decimated to 4 kHz). It follows the dominant pitch and can switch sources in polyphonic music; the per-frame source says whether a pitch is anchored (yin), filled (ac), or interpolated (interp). It is a melody, not a transcription: it names no notes, instruments, or words.",
            "The separation reports, per window, the fraction of the picture energy that is holding (harmonic: a sustained note, steady across windows) and, by subtraction, the fraction that is hitting (percussive: a burst across frequencies). The split is by behaviour, not by instrument, and it is measured from the coarse 0.25 s picture, so transients repeating at the window rate read partly holding, and percussion under a loud sustained sound registers by its energy share. It names no instruments.",
            "The timbre reports, per window, a spectral fingerprint from the picture: the centroid (brightness), the flatness (near 0 tonal, near 1 noise-like), and the rolloff (the frequency below which 85% of the picture energy sits), with the file's medians; silent windows are null. It is texture, not naming: it distinguishes holding from hitting but does not identify instruments, because inside the holding part the instruments are still blended.",
            "The peakiness reports, per window and picture bin, how concentrated the energy inside the bin is (peak power over median power across 5 sub-frequencies): near 1 for flat noise, large for a harmonic peak. It is concentration structure the smoothed picture discards; it stores no phase and no fine magnitudes, and names nothing.",
            "The self-check verifies the tool's own output every run — band shares in range, silent windows zero, timeline unbroken, onsets matching, sections covering, arc matching, picture shaped — and reports pass or fail; a failure reports, it does not change the numbers.",
            "Unknowns are reported per file and per window (Stage 1): each names what the tool could not determine, with the measured evidence from that file's own numbers. Naming the content of an unknown needs a hearer and is Stage 2, not this tool.",
            "The tool does not upload audio and should only be given files the caller is authorized to analyze.",
        ],
    }


def _run_stdio() -> int:
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            request = json.loads(line)
            if request.get("tool") not in (None, "analyze_audio"):
                raise ValueError("Unknown tool; use analyze_audio")
            result = analyze_audio(request["audio_path"], request.get("max_seconds"))
            print(json.dumps({"ok": True, "result": result}), flush=True)
        except Exception as error:  # Keep connector failures machine-readable.
            print(json.dumps({"ok": False, "error": str(error)}), flush=True)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze authorized audio into structured perception data")
    parser.add_argument("audio_path", nargs="?", help="Path to an audio file")
    parser.add_argument("--max-seconds", type=float, default=None,
                        help="Limit analysis to this many seconds from the start; omit for the full file")
    parser.add_argument("--stdio", action="store_true", help="Read JSON-line tool requests from stdin")
    args = parser.parse_args()
    if args.stdio:
        return _run_stdio()
    if not args.audio_path:
        parser.error("audio_path is required unless --stdio is used")
    print(json.dumps(analyze_audio(args.audio_path, args.max_seconds), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
