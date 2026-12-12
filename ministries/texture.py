"""Texture ministries: separation balance and timbre fingerprint,
both measured from the picture. Holding vs hitting, texture not naming."""

import math
import statistics

from ministries.core import WINDOW_SECONDS
from ministries.picture import PICTURE_DB_FLOOR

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


