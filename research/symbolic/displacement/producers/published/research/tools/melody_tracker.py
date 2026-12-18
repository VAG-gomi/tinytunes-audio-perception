#!/usr/bin/env python3
"""Melody tracker prototype for TinyTunes (workspace only; the tool is untouched).

Method: Viterbi dynamic programming over a pitch-state grid.
  - States: semitones from A4, -40 to +12, in 0.5-semitone steps (105 states).
  - Observation cost (robust, capped quadratic, per frame):
      * YIN raw pitch available (threshold 0.1): weight 1.0 (the anchor).
      * Else autocorrelation smoothed pitch available: weight 0.3 (the fallback).
      * Else neither: cost 0 (the tracker interpolates by continuity).
  - Transition cost: lambda * |s - s'| with lambda = 0.5 per semitone.
    Penalises jumps but allows them when the observation strongly supports
    them (especially YIN, whose weight is higher).
  - The observation cost is capped at 25 (5 semitones squared) so a single
    large error (an octave spike in the autocorrelation) cannot dominate.

The tracker decides which source to follow implicitly: where YIN is
confident, YIN wins (high weight); where YIN is unknown, the autocorrelation
wins (but the transition cost smooths it); where neither is available, the
continuity prior interpolates.

Inputs (existing tracks, not re-measured):
  - workspace/your_files/kun-pitch-track-yin.json (YIN, threshold 0.1)
  - workspace/your_files/kun-pitch-track.json (autocorrelation)
Outputs:
  - workspace/your_files/kun-melody-track.json
    (pitch_hz, source per frame: 'yin' / 'ac' / 'interp', confidence)
  - prints coverage, continuity, YIN agreement, picture agreement.
"""
import json
import math
import os

import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YOUR = os.path.join(BASE, "your_files")

# --- parameters (stated, not tuned to fit) ---
S_MIN, S_MAX, S_STEP = -40.0, 12.0, 0.5
W_YIN, W_AC = 1.0, 0.3
CAP = 25.0          # (5 semitones)^2
LAMBDA = 0.5        # transition cost per semitone of jump
MEDIAN_WIN = 5      # median filter width for the autocorrelation (frames)


def semitone(hz):
    return 12.0 * math.log2(hz / 440.0)


def hz(semi):
    return 440.0 * (2.0 ** (semi / 12.0))


def median_filter_log(values, win=5):
    """5-frame median filter in log-frequency; None stays None unless the
    window has a majority of known values (fills short gaps)."""
    n = len(values)
    half = win // 2
    out = [None] * n
    for i in range(n):
        lo = max(0, i - half)
        hi = min(n, i + half + 1)
        known = [v for v in values[lo:hi] if v is not None]
        if len(known) >= (hi - lo + 1) // 2 + 1 and len(known) >= 2:
            out[i] = float(np.median([math.log2(v) for v in known]))
            out[i] = 2.0 ** out[i]
        elif values[i] is not None:
            out[i] = values[i]
    return out


def main():
    with open(os.path.join(YOUR, "kun-pitch-track-yin.json")) as fh:
        yin = json.load(fh)
    with open(os.path.join(YOUR, "kun-pitch-track.json")) as fh:
        ac = json.load(fh)

    n = len(yin["pitch_hz"])
    assert n == len(ac["pitch_hz"]) == 9409, n

    # Observations in semitones. YIN: raw (the anchor, 909 known).
    yin_s = np.array([semitone(v) if v is not None else np.nan
                      for v in yin["pitch_hz"]])
    # Autocorrelation: smoothed by a 5-frame median filter in log-frequency.
    ac_smooth = median_filter_log(ac["pitch_hz"], MEDIAN_WIN)
    ac_s = np.array([semitone(v) if v is not None else np.nan
                     for v in ac_smooth])

    states = np.arange(S_MIN, S_MAX + 1e-9, S_STEP)
    n_states = len(states)
    # Transition cost matrix: T[i, j] = LAMBDA * |states[j] - states[i]|.
    trans = LAMBDA * np.abs(states[None, :] - states[:, None])

    # Observation cost matrix, shape (n, n_states). Built frame by frame.
    # YIN where available, else autocorrelation, else 0.
    obs = np.zeros((n, n_states))
    yin_known = ~np.isnan(yin_s)
    ac_known = ~np.isnan(ac_s)
    # YIN frames.
    diff = states[None, :] - yin_s[yin_known, None]
    obs[yin_known] = W_YIN * np.minimum(diff * diff, CAP)
    # Autocorrelation-only frames.
    ac_only = (~yin_known) & ac_known
    diff = states[None, :] - ac_s[ac_only, None]
    obs[ac_only] = W_AC * np.minimum(diff * diff, CAP)
    # Neither: cost 0 (already).

    # Viterbi forward pass.
    delta = obs[0].copy()
    back = np.zeros((n, n_states), dtype=np.int32)
    for t in range(1, n):
        # cand[i, j] = delta[i] + trans[i, j]; best over i for each j.
        cand = delta[:, None] + trans
        best_i = np.argmin(cand, axis=0)
        delta = obs[t] + cand[best_i, np.arange(n_states)]
        back[t] = best_i

    # Backtrack.
    path = np.zeros(n, dtype=np.int32)
    path[n - 1] = int(np.argmin(delta))
    for t in range(n - 1, 0, -1):
        path[t - 1] = back[t, path[t]]

    tracked_s = states[path]
    tracked_hz = np.array([hz(s) for s in tracked_s])

    # Per-frame source: yin (YIN available), ac (autocorrelation only),
    # interp (neither available; the value comes from continuity alone).
    source = []
    for t in range(n):
        if yin_known[t]:
            source.append("yin")
        elif ac_known[t]:
            source.append("ac")
        else:
            source.append("interp")

    out = {
        "method": "viterbi",
        "states": {"min_semitones": S_MIN, "max_semitones": S_MAX,
                   "step_semitones": S_STEP},
        "weights": {"yin": W_YIN, "autocorrelation": W_AC},
        "transition_lambda_per_semitone": LAMBDA,
        "observation_cap": CAP,
        "frame_sec": yin["frame_sec"],
        "hop_sec": yin["hop_sec"],
        "pitch_hz": [round(float(v), 2) for v in tracked_hz],
        "source": source,
        "yin_frames": int(yin_known.sum()),
        "ac_only_frames": int(ac_only.sum()),
        "interp_frames": int((~yin_known & ~ac_known).sum()),
    }
    with open(os.path.join(YOUR, "kun-melody-track.json"), "w") as fh:
        json.dump(out, fh)

    # --- verification numbers ---
    print(f"frames: {n}")
    print(f"source counts: yin {out['yin_frames']}, ac-only {out['ac_only_frames']}, interp {out['interp_frames']}")
    print(f"coverage: 100.0% (every frame has a tracked pitch)")
    # Continuity of the tracked melody.
    steps = np.abs(np.diff(tracked_s))
    print(f"continuity: median step {float(np.median(steps)):.2f} semitones, "
          f"<=1 semitone {100.0*(steps <= 1.0).mean():.1f}%, "
          f">6 semitones {100.0*(steps > 6.0).mean():.1f}%")
    # YIN agreement: where YIN has a pitch, is the tracked pitch within 1 semitone?
    diff_yin = np.abs(tracked_s[yin_known] - yin_s[yin_known])
    print(f"YIN agreement: within 1 semitone {100.0*(diff_yin <= 1.0).mean():.1f}% "
          f"of {int(yin_known.sum())} YIN frames, median |diff| {float(np.median(diff_yin)):.2f} semitones")
    # Autocorrelation agreement (smoothed) where YIN is unknown.
    ac_only_idx = np.where(ac_only)[0]
    diff_ac = np.abs(tracked_s[ac_only_idx] - ac_s[ac_only_idx])
    print(f"autocorrelation agreement (ac-only frames): within 1 semitone "
          f"{100.0*(diff_ac <= 1.0).mean():.1f}% of {len(ac_only_idx)} frames, "
          f"median |diff| {float(np.median(diff_ac)):.2f} semitones")
    # Pitch range of the tracked melody.
    print(f"tracked pitch range: {float(tracked_hz.min()):.1f} Hz to {float(tracked_hz.max()):.1f} Hz "
          f"({float(tracked_s.min()):.1f} to {float(tracked_s.max()):.1f} semitones from A4)")
    # Most common tracked pitches (nearest semitone).
    nearest = np.round(tracked_s).astype(int)
    vals, counts = np.unique(nearest, return_counts=True)
    top = sorted(zip(counts, vals), reverse=True)[:8]
    print("most common tracked semitones (semitone: count):",
          ", ".join(f"{v}: {c}" for c, v in top))


if __name__ == "__main__":
    main()
