"""Melody ministry: YIN + autocorrelation pitch, Viterbi tracking."""

import math

from ministries.core import SAMPLE_RATE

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


