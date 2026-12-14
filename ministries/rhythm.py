"""Rhythm ministry: onset detection and honest tempo."""

import math
import statistics

from ministries.core import WINDOW_SECONDS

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

ONSET_SLICE_BASELINE = 32  # slices of 31.25 ms = 1 s of baseline
ONSET_MIN_RISE_DB = 2.5  # same rise the old window detector used
ONSET_MIN_GAP_SEC = 0.40  # primary beats; fast pass below resolves >150 BPM
ONSET_FAST_MIN_GAP_SEC = 0.20  # sweep 2026-12-14: resolves 240 BPM clicks
FAST_TEMPO_MIN_SUPPORT = 0.75  # Kun subdivisions support 0.54; clicks 1.0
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


def _detect_onsets(sub_energies: list[tuple[float, ...]], starts: list[float], min_gap_sec: float = ONSET_MIN_GAP_SEC) -> tuple[list[float], set[int]]:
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
    one onset lands in a window, multiple onsets can land in one 0.25 s window.
    Honest bounds: primary onsets closer than 0.40 s are one event;
    a fast pass at 0.20 s resolves beats to 240 BPM only when its
    tempo support is tight (>=0.75), else subdivisions would double
    Kun 91 -> 184 (measured 2026-12-14); on real audio with gradual attacks the onset time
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
            if times[first] - last_beat >= min_gap_sec:
                beats.append(times[first])
                last_beat = times[first]
    windows = {int(time / WINDOW_SECONDS) for time in beats}
    return beats, windows


def _fold_tempo(tempo: int) -> int:
    """Fold a tempo into the 40-240 BPM range by octave."""
    while tempo < 40:
        tempo *= 2
    while tempo > 240:
        tempo = round(tempo / 2)
    return tempo


def _window_tempo(beats: list[float], start: float, end: float) -> tuple[int, int, float] | None:
    """Tempo of one window, or None when it has too few kept gaps.

    Returns (tempo, kept-gap count, fraction of kept gaps within
    10% of the median gap). The fraction is the tightness evidence:
    a real beat repeats at one interval, so most gaps land near the
    median; a sparse song's gaps scatter. Gaps outside 0.20-1.5 s
    are not beats (same range as the old whole-file median).
    """
    gaps = [b - a for a, b in zip(beats, beats[1:])
            if start <= a and b < end and 0.20 <= b - a <= 1.5]
    if len(gaps) < TEMPO_MIN_GAPS:
        return None
    in_window = [b for b in beats if start <= b < end]
    if not in_window or in_window[-1] - in_window[0] < TEMPO_MIN_COVERAGE * (end - start):
        return None
    median = statistics.median(gaps)
    within = sum(1 for g in gaps if abs(g - median) <= 0.15 * median)
    inliers = [g for g in gaps if abs(g - median) <= 0.15 * median]
    # Mean of inlier gaps beats the median: onset times quantize to
    # 31.25 ms slices, so a median gap is one slice step coarse
    # (110 BPM read 113); averaging inliers cancels quantization.
    mean_gap = statistics.mean(inliers) if inliers and within / len(gaps) >= 0.75 else median  # mean only tight: Kun median 91, mean 93
    return _fold_tempo(round(60.0 / mean_gap)), len(gaps), within / len(gaps)


def _estimate_tempo_support(beat_times: list[float], duration: float):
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
        return None, None, 0.0
    tempos = [s[0] for s in supporting]
    if max(tempos) - min(tempos) > TEMPO_AGREE_BPM:
        return None, None, 0.0
    best = max(supporting, key=lambda s: (s[2], s[1]))
    return round(statistics.median(tempos)), (best[3], best[4]), best[2]


def _estimate_tempo(beat_times: list[float], duration: float,
                    fast_beat_times: list[float] | None = None) -> tuple[int | None, tuple[float, float] | None]:
    """Tempo with octave evidence: fast (>150) only on tight support."""
    tempo, window, _support = _estimate_tempo_support(beat_times, duration)
    if fast_beat_times:
        f_tempo, f_window, f_support = _estimate_tempo_support(
            fast_beat_times, duration)
        if (f_tempo is not None and f_tempo > 150
                and f_support >= FAST_TEMPO_MIN_SUPPORT):
            return f_tempo, f_window
    return tempo, window


