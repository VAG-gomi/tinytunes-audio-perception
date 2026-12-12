"""Peakiness ministry: concentration inside each picture bin.

One job: per window and picture bin, peak/median power across
sub-frequencies inside the bin interval. Near 1 flat noise,
large harmonic peak. Stores concentration, not phase.
Owner-approved channel 2026-12-12; extracted as first ministry
under the government architecture, output byte-identical.
"""

import math
import statistics

from ministries.core import SAMPLE_RATE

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



def _peakiness_and_position_row(
    samples: list[float], groups: list[list[float]]
) -> tuple[list[float], list[float]]:
    """Peakiness row plus peak position row (-1..1 in bin interval).

    Peak position (owner ear ruling 2026-12-12: true position
    closer, 40%): where inside the bin the peak sits, from the
    strongest sub-frequency. Paired evidence: flatness +0.188,
    YIN +0.149, picture -0.326 (picture measures at bin centres).
    The owner's ear is the final bar; trade accepted openly.
    """
    peak_row: list[float] = []
    pos_row: list[float] = []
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
        peak_row.append(round(peak / median, 2) if median > 0.0 else 1.0)
        best = powers.index(peak)
        pos_row.append(round(((best + 0.5) / len(group)) * 2.0 - 1.0, 2))
    return peak_row, pos_row
