"""Melody ministry: lattice-candidate Viterbi line-following.

History: YIN + autocorrelation pitch, Viterbi tracking (owner
ruling D4, 2026-12-11), one pitch per 50 ms frame. Fixes job 3
(v0.28.1.0, 2026-12-14) implements the lattice-candidate
prototype that passed the evidence sweeps where the old tracker
failed: median error 15-16 cents on a single voice (bar <10),
GCD capture in polyphony (220+330 Hz read as 110), 12 line
switches under alternating dominance, and a 55 Hz sine reading
800 Hz. Prototype: 0 switches, median 0.03-5 cents, contested
marking 0% false on a single voice.

Stage A (estimator): YIN cumulative-mean normalisation from
lag 1 (not from the shortest searched lag), YIN dip refined by
parabolic interpolation on the autocorrelation r (not on the
normalised difference), autocorrelation boundary peaks rejected
(a peak at the edge lag is not a measurement; it read a 55 Hz
sine as 800 Hz), Viterbi state grid 0.1 semitone with
lambda_step 0.1, preserving the effective transition cost of
1.0 per semitone.

Stage B (lattice candidates): per melody hop, the top-2
harmonic-lattice candidates (score, hz) from a 4096-sample Hann
frame centred on the melody frame's centre (the lattice
ministry's frame/hop geometry, centre-aligned to the melody
hop). Candidate fundamentals are spectral peaks in 50-880 Hz
scored by harmonic-lattice fit; a candidate near 2x/3x of an
already-selected candidate is skipped when its score is at
least half the selected score (harmonic suppression: a strong
harmonic of one voice must not contest that voice). The
Viterbi observation cost is the min over candidates of
1.5*(1 - score/max_score) + 0.7*min((s-target)^2, 25).
YIN/autocorrelation are fallback only, when a frame has no
lattice candidate.

Semantics (honest wording change): this is line-following, not
dominant-pitch tracking. In polyphony the tracker follows one
candidate line through dominance changes instead of switching
to whichever voice is loudest; which line it follows is set by
continuity and the opening frames, not by a claim that the line
is the melody. Frames where a second candidate scores at least
half the first and sits more than 200 cents away are marked
contested: polyphony is present (or at least a rival line) and
the single reported pitch is an unknown-choice marking, not a
resolution. Octave/fifth rivals suppressed as harmonics do not
contest, so uncontested does not prove one voice.
"""

import math

from ministries.core import SAMPLE_RATE

MELODY_FRAME_SEC = 0.05  # 50 ms pitch frames, 5 per 0.25 s window
MELODY_DECIMATE = 4
MELODY_RATE = SAMPLE_RATE // MELODY_DECIMATE  # 4000 Hz
MELODY_FMIN_HZ = 50.0
MELODY_FMAX_HZ = 800.0
MELODY_YIN_THRESHOLD = 0.1  # same as the prototype
MELODY_SILENCE_DB = -60.0  # same silence threshold as the tool
MELODY_W_YIN = 1.0  # fallback weights (no lattice candidate)
MELODY_W_AC = 0.3
# Transition cost per state step. Grid step 0.1 semitone and
# lambda_step 0.1 preserve the effective 1.0 per semitone.
MELODY_TRANSITION_LAMBDA = 0.1
MELODY_OBS_CAP = 25.0  # (5 semitones)^2, robust loss
MELODY_STATE_MIN = -40.0  # semitones from A4
MELODY_STATE_MAX = 12.0
MELODY_STATE_STEP = 0.1
# Lattice candidates (stage B).
MELODY_LATTICE_FRAME = 4096  # lattice ministry frame, 16 kHz
MELODY_LATTICE_FMIN_HZ = 50.0
MELODY_LATTICE_FMAX_HZ = 880.0
MELODY_CANDIDATE_SCORE_W = 1.5
MELODY_CANDIDATE_DIST_W = 0.7
MELODY_CONTESTED_RATIO = 0.5
MELODY_CONTESTED_CENTS = 200.0
# Pitch-null honesty (bug hunt B6/B10/G6, 2026-12-14): a
# frame with no observation (no YIN, no autocorrelation, no
# lattice candidate) has no pitch; the Viterbi continuity
# path through such frames is not a measurement and must
# not be reported as one (it read silence/DC/clicks as the
# 43.65 Hz grid floor, an impulse as a sustained 694 Hz).
# Schema: pitch_hz entries are float or null; source is
# yin/ac/interp for a reported pitch (interp = bridged gap
# or candidate-only frame) and "none" exactly where
# pitch_hz is null. An observed run shorter than
# MELODY_MIN_SUPPORT_FRAMES consecutive frames is a
# transient (click/impulse candidate), not a pitched line,
# and is nulled; gaps up to MELODY_MAX_BRIDGE_FRAMES between
# supported runs keep the interpolated pitch, longer gaps
# and leading/trailing unobserved frames are null. The
# stated bound: a pitched event shorter than ~3 frames
# (150 ms of hops) is reported as no pitch, not guessed.
MELODY_MIN_SUPPORT_FRAMES = 3
MELODY_MAX_BRIDGE_FRAMES = 6


def _parabolic_peak(y0: float, y1: float, y2: float) -> float:
    """Sub-sample shift of a peak from three values, clamped to +/-0.5."""
    denom = y0 - 2.0 * y1 + y2
    if denom == 0.0:
        return 0.0
    shift = 0.5 * (y0 - y2) / denom
    return max(-0.5, min(0.5, shift))


def _pitch_window(samples: list[float], rms_db: float) -> tuple[float | None, float | None]:
    """Pitch of one 50 ms frame: (YIN Hz or None, autocorrelation Hz or None).

    Decimates 4x to 4 kHz (boxcar low-pass, Hann window), then
    autocorrelation at integer lags. YIN's difference function is
    recovered from the autocorrelation by d(tau) = E(tau) +
    E'(tau) - 2R(tau). Stage A fixes (2026-12-14): the
    cumulative mean for normalisation runs from lag 1; the YIN
    dip's lag is refined by parabolic interpolation on r around
    the dip minimum; an autocorrelation maximum at a boundary
    lag (shortest/longest searched) is rejected, not reported
    as 800/50 Hz. Silent frames report (None, None).
    """
    if rms_db <= MELODY_SILENCE_DB:
        return None, None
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
    L = len(dec)
    dec = [dec[i] * (0.5 - 0.5 * math.cos(2.0 * math.pi * i / (L - 1))) for i in range(L)]
    sq = [v * v for v in dec]
    prefix = [0.0] * (len(dec) + 1)
    for i, v in enumerate(sq):
        prefix[i + 1] = prefix[i] + v
    total_e = prefix[len(dec)]
    if total_e <= 0.0:
        return None, None
    lag_lo = max(1, int(MELODY_RATE / MELODY_FMAX_HZ))
    lag_hi = int(MELODY_RATE / MELODY_FMIN_HZ)
    # Autocorrelation R(tau) for tau = 1..lag_hi. Lags below lag_lo
    # are needed for the cumulative mean from lag 1 and for
    # r-parabolic refinement at the dip.
    r_all: list[float] = [0.0] * (lag_hi + 2)
    for tau in range(1, lag_hi + 1):
        s = 0.0
        for t in range(len(dec) - tau):
            s += dec[t] * dec[t + tau]
        r_all[tau] = s
    lags = list(range(lag_lo, lag_hi + 1))
    r = [r_all[tau] for tau in lags]
    if not r or max(r) <= 0.0:
        return None, None
    # Autocorrelation pitch: highest peak, parabolic interpolation.
    # A maximum at a boundary lag is rejected: the true peak may
    # lie outside the searched range (a 55 Hz sine's r rises
    # toward lag 0 and read as the 800 Hz boundary before).
    best_i = max(range(len(r)), key=lambda i: r[i])
    ac_hz: float | None = None
    if 0 < best_i < len(r) - 1:
        shift = _parabolic_peak(r[best_i - 1], r[best_i], r[best_i + 1])
        lag = lags[best_i] + shift
        if lag > 0:
            ac_hz = MELODY_RATE / lag
    if ac_hz is not None and not (MELODY_FMIN_HZ <= ac_hz <= MELODY_FMAX_HZ * 1.25):
        ac_hz = None
    # YIN: cumulative-mean-normalised difference, cumulative mean
    # from lag 1 (de Cheveigne & Kawahara 2002). First dip below
    # threshold; pitch from the dip's local minimum, refined by
    # parabolic interpolation on r (the autocorrelation peak at
    # the period), not on the normalised difference.
    dn_all: list[float] = [1.0] * (lag_hi + 2)
    run_sum = 0.0
    for tau in range(1, lag_hi + 1):
        e = prefix[len(dec) - tau]
        ep = total_e - prefix[tau]
        d = e + ep - 2.0 * r_all[tau]
        if d < 0.0:
            d = 0.0
        run_sum += d
        mean = run_sum / tau
        dn_all[tau] = d / mean if mean > 0.0 else 1.0
    yin_hz: float | None = None
    for tau in lags:
        if dn_all[tau] < MELODY_YIN_THRESHOLD:
            j = tau
            while j + 1 <= lag_hi and dn_all[j + 1] < dn_all[j]:
                j += 1
            if lag_lo < j < lag_hi:
                lag = j + _parabolic_peak(r_all[j - 1], r_all[j], r_all[j + 1])
            else:
                lag = float(j)
            if lag > 0:
                f = MELODY_RATE / lag
                if MELODY_FMIN_HZ <= f <= MELODY_FMAX_HZ * 1.25:
                    yin_hz = f
            break
    return yin_hz, ac_hz


def _lattice_candidates(frame_samples: list[float]) -> list[tuple[float, float]]:
    """Top-2 lattice candidates (score, hz) for one centred frame.

    frame_samples is MELODY_LATTICE_FRAME mono 16 kHz samples
    centred on the melody frame (zero-padded at file edges by
    the caller). Peaks and lattice scoring are the lattice
    ministry's own measurement (_peaks / _lattice_score), so the
    melody candidates and the lattice layers hear the same
    geometry. Candidate fundamentals: peaks in 50-880 Hz.
    Selection in score order, skipping near-duplicates (within
    0.08 log2, the lattice ministry's separation) and skipping a
    ~2x/3x harmonic of a selected candidate when its score is
    at least half the selected score.
    """
    from ministries.lattice import _lattice_score
    from ministries.partials import _peaks

    if len(frame_samples) != MELODY_LATTICE_FRAME:
        raise ValueError("lattice frame must be 4096 samples")
    window = [0.5 - 0.5 * math.cos(2 * math.pi * i / (MELODY_LATTICE_FRAME - 1))
              for i in range(MELODY_LATTICE_FRAME)]
    peaks = _peaks(frame_samples, [0], window)[0]
    cand_freqs = [f for f, _amp, _b in peaks
                  if MELODY_LATTICE_FMIN_HZ <= f <= MELODY_LATTICE_FMAX_HZ]
    scored = sorted(((_lattice_score(peaks, f0), f0) for f0 in cand_freqs),
                    reverse=True)
    selected: list[tuple[float, float]] = []
    for score, f0 in scored:
        if score <= 0.0:
            continue
        skip = False
        for sel_score, sel_f0 in selected:
            if abs(math.log2(f0 / sel_f0)) < 0.08:
                skip = True
                break
            harmonic_dist = min(abs(math.log2(f0 / (2.0 * sel_f0))),
                                abs(math.log2(f0 / (3.0 * sel_f0))))
            if harmonic_dist < 0.03 and score >= 0.5 * sel_score:
                skip = True
                break
        if not skip:
            selected.append((score, f0))
        if len(selected) == 2:
            break
    return selected


def _contested(candidates: list[tuple[float, float]]) -> bool:
    """Rival-line marking: second candidate >= half the first
    score and more than 200 cents away."""
    if len(candidates) < 2:
        return False
    (s1, f1), (s2, f2) = candidates[0], candidates[1]
    return (s1 > 0.0 and s2 >= MELODY_CONTESTED_RATIO * s1
            and abs(1200.0 * math.log2(f2 / f1)) > MELODY_CONTESTED_CENTS)


def _melody_states() -> list[float]:
    """Viterbi state grid: semitones from A4, -40 to +12 in 0.1 steps."""
    states: list[float] = []
    v = MELODY_STATE_MIN
    while v <= MELODY_STATE_MAX + 1e-9:
        states.append(round(v, 2))
        v += MELODY_STATE_STEP
    return states


def _distance_transform_min(d: list[float], lam: float) -> tuple[list[float], list[int]]:
    """Min-plus convolution with an L1 kernel, in O(n), with argmin.

    out[j] = min_i (d[i] + lam * |j - i|), exact for an L1 cost.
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
    yin_hz: list[float | None],
    ac_hz: list[float | None],
    candidates: list[list[tuple[float, float]]] | None = None,
) -> tuple[list[float | None], list[str], list[bool]]:
    """Viterbi line-following tracker over per-frame observations.

    States are semitones from A4 (-40 to +12, 0.1 steps),
    transition lambda_step 0.1 (effective 1.0/semitone). With
    lattice candidates, observation cost is the min over the
    top-2 candidates of 1.5*(1 - score/max_score) +
    0.7*min((s-target)^2, 25): the tracker may stay on either
    line, paying only the score-ratio penalty, so dominance
    changes do not force line switches. YIN (weight 1.0) /
    autocorrelation (0.3) capped-quadratic cost is fallback only
    for frames with no lattice candidate; no observation costs 0
    (continuity interpolates). Returns (pitch_hz, source,
    contested) per frame. Pitch-null schema (B6/B10/G6):
    pitch_hz is float or None; unsupported transient runs,
    long unobserved gaps and leading/trailing unobserved
    frames are None with source "none" (see
    MELODY_MIN_SUPPORT_FRAMES); short bridged gaps keep the
    interpolated pitch with source "interp". Contested marks
    rival-line frames.
    """
    states = _melody_states()
    n_states = len(states)
    n = len(yin_hz)
    if candidates is None:
        candidates = [[] for _ in range(n)]
    if n == 0:
        return [], [], []

    def obs_cost(t: int) -> list[float]:
        cand = candidates[t] if t < len(candidates) else []
        if cand:
            max_score = max(score for score, _f in cand)
            terms = [(MELODY_CANDIDATE_SCORE_W * (1.0 - score / max_score),
                      12.0 * math.log2(f / 440.0)) for score, f in cand]
            return [min(penalty + MELODY_CANDIDATE_DIST_W
                        * min((s - target) ** 2, MELODY_OBS_CAP)
                        for penalty, target in terms) for s in states]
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
    path = [0] * n
    path[n - 1] = min(range(n_states), key=lambda j: delta[j])
    for t in range(n - 1, 0, -1):
        path[t - 1] = back[t - 1][path[t]]
    raw_pitch = [440.0 * (2.0 ** (states[p] / 12.0)) for p in path]
    # Pitch-null mask: observed = YIN/AC/candidate present.
    # Only runs of >= MELODY_MIN_SUPPORT_FRAMES observed
    # frames support a pitch; gaps of <=
    # MELODY_MAX_BRIDGE_FRAMES between supported runs are
    # bridged (interp), everything else is null/"none".
    observed = [yin_hz[t] is not None or ac_hz[t] is not None
                or bool(candidates[t] if t < len(candidates) else [])
                for t in range(n)]
    supported = [False] * n
    t = 0
    while t < n:
        if not observed[t]:
            t += 1
            continue
        end = t
        while end + 1 < n and observed[end + 1]:
            end += 1
        if end - t + 1 >= MELODY_MIN_SUPPORT_FRAMES:
            for i in range(t, end + 1):
                supported[i] = True
        t = end + 1
    keep = list(supported)
    t = 0
    while t < n:
        if supported[t]:
            t += 1
            continue
        end = t
        while end + 1 < n and not supported[end + 1]:
            end += 1
        # Bridge only interior gaps short enough to be a
        # dropout inside a line, not silence between events.
        if (t > 0 and end + 1 < n
                and end - t + 1 <= MELODY_MAX_BRIDGE_FRAMES):
            for i in range(t, end + 1):
                keep[i] = True
        t = end + 1
    pitch_hz: list[float | None] = [
        raw_pitch[t] if keep[t] else None for t in range(n)]
    source: list[str] = []
    for t in range(n):
        if not keep[t]:
            source.append("none")
        elif yin_hz[t] is not None:
            source.append("yin")
        elif ac_hz[t] is not None:
            source.append("ac")
        else:
            source.append("interp")
    contested = [_contested(candidates[t]) if t < len(candidates) else False
                 for t in range(n)]
    return pitch_hz, source, contested


class MelodyFramer:
    """Streaming melody observations, centre-aligned lattice frames.

    Windows (0.25 s) are pushed in order. Melody frames keep the
    established scheme (0.1 s analysis frame, 0.05 s hop, fifth
    frame deferred across the window boundary, final pending
    never flushed: 5N-1 frames for N windows). Each frame's
    lattice candidates come from a 4096-sample frame centred on
    the melody frame's centre, which needs 1248 samples past the
    melody segment's end, so candidate computation is queued
    until those samples arrive; finish() flushes the queue with
    zero padding past the end (and before the start). Only a
    rolling 12000-sample tail is retained. Silent frames
    (<= -60 dB) get no candidates.
    """

    _KEEP = 12000

    def __init__(self) -> None:
        self.yin: list[float | None] = []
        self.ac: list[float | None] = []
        self.candidates: list[list[tuple[float, float]]] = []
        self._pending: list[float] | None = None
        self._buffer: list[float] = []
        self._buffer_base = 0  # absolute index of _buffer[0]
        self._received = 0  # total samples pushed
        self._window_start = 0  # absolute start of current window
        self._queue: list[tuple[int, bool]] = []  # (frame start, silent)

    def _pitch_frame(self, seg: list[float], start: int) -> None:
        seg_sq = sum(x * x for x in seg)
        seg_rms = math.sqrt(seg_sq / len(seg)) if seg else 0.0
        seg_db = 20.0 * math.log10(max(seg_rms, 1e-7))
        yin_hz, ac_hz = _pitch_window(seg, seg_db)
        self.yin.append(yin_hz)
        self.ac.append(ac_hz)
        self._queue.append((start, seg_db <= MELODY_SILENCE_DB))

    def _drain(self, flush: bool) -> None:
        hop = int(SAMPLE_RATE * MELODY_FRAME_SEC)  # 800
        half = MELODY_LATTICE_FRAME // 2
        while self._queue:
            start, silent = self._queue[0]
            lattice_start = start + hop - half
            lattice_end = lattice_start + MELODY_LATTICE_FRAME
            if not flush and lattice_end > self._received:
                break
            self._queue.pop(0)
            if silent:
                self.candidates.append([])
                continue
            frame = []
            for idx in range(lattice_start, lattice_end):
                pos = idx - self._buffer_base
                if 0 <= pos < len(self._buffer):
                    frame.append(self._buffer[pos])
                else:
                    frame.append(0.0)
            self.candidates.append(_lattice_candidates(frame))

    def push_window(self, samples: list[float]) -> None:
        frame_len = int(SAMPLE_RATE * 0.1)  # 1600
        hop = int(SAMPLE_RATE * MELODY_FRAME_SEC)  # 800
        self._buffer.extend(samples)
        self._received += len(samples)
        if self._pending is not None:
            self._pitch_frame(self._pending + samples[:hop],
                              self._window_start - hop)
        for start in range(0, len(samples) - frame_len + 1, hop):
            self._pitch_frame(samples[start:start + frame_len],
                              self._window_start + start)
        self._pending = samples[len(samples) - hop:]
        self._window_start += len(samples)
        self._drain(flush=False)
        if len(self._buffer) > self._KEEP:
            drop = len(self._buffer) - self._KEEP
            self._buffer = self._buffer[drop:]
            self._buffer_base += drop

    def finish(self) -> tuple[list[float | None], list[str], list[bool]]:
        self._drain(flush=True)
        return _track_melody(self.yin, self.ac, self.candidates)
