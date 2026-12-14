"""Picture ministry: 64-bin Goertzel picture per window."""

import math

from ministries.core import SAMPLE_RATE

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
# G5 (2026-12-14): one silence floor everywhere. RMS/slice
# dB clamp at -140 (1e-7); the picture used -120, so silence
# read two different floors in one report. Unified at -140.
PICTURE_DB_FLOOR = -140.0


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
    0 dB. Silence reads the -140 dB floor (the same floor RMS uses), never -inf.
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


