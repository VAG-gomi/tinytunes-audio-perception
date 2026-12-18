"""YIN threshold sweep on Kun (2026-12-10).

The YIN default threshold 0.1 is very selective on polyphonic
music: only 9.7% of frames report a pitch (though with mean
confidence 0.93). The threshold is YIN's main tuning knob — a
higher threshold admits more frames but risks more errors. This
sweep runs thresholds 0.1, 0.15, 0.2, 0.25, 0.3 and, for each,
measures coverage, mean confidence, continuity (raw and
median-filtered), and agreement with the tool's picture peak
(the same validator as the autocorrelation prototype, with the
same polyphony caveat: the picture peak is the single loudest
frequency, often a harmonic or another instrument, so it is a
weak validator and the numbers are for comparing thresholds
against each other, not for absolute truth).

Run: python3 yin_threshold_sweep.py
"""

import json
import math
import subprocess
import sys

import numpy as np

KUN_JSON = "/home/hatch/workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json"


def picture_agreement(pitches, result):
    """Fraction of windows where the picture peak is within 1 semitone
    of the pitch, or of 2x/3x/4x the pitch. pitches: per-frame Hz array
    (NaN = unknown), 0.05 s hop; result: the tool's Kun analysis."""
    freqs = np.array(result["picture"]["frequencies_hz"])
    rows = result["picture"]["windows_db"]
    per_win = 5  # 0.25 s window / 0.05 s hop
    exact = harm = total = 0
    for i in range(len(rows)):
        seg = pitches[i * per_win:(i + 1) * per_win]
        seg = seg[~np.isnan(seg)]
        if seg.size == 0:
            continue
        med = float(np.median(seg))
        peak_freq = float(freqs[int(np.argmax(rows[i]))])
        total += 1

        def within(ref):
            return abs(12.0 * math.log2(peak_freq / ref)) <= 1.0

        if within(med):
            exact += 1
            harm += 1
        elif within(2 * med) or within(3 * med) or within(4 * med):
            harm += 1
    if total == 0:
        return 0.0, 0.0
    return 100.0 * exact / total, 100.0 * harm / total


def continuity(pitches):
    p = pitches[~np.isnan(pitches)]
    if p.size < 2:
        return float("nan"), 0.0, 0.0
    steps = np.abs(np.diff(12.0 * np.log2(p / 440.0)))
    return (float(np.median(steps)),
            100.0 * (steps <= 1.0).mean(),
            100.0 * (steps > 6.0).mean())


def main():
    with open(KUN_JSON) as fh:
        result = json.load(fh)
    print("threshold | coverage | mean conf | raw continuity (med step, <=1st, >6st) | "
          "smoothed continuity | picture exact | picture pitch-or-harmonic")
    for th in (0.1, 0.15, 0.2, 0.25, 0.3):
        subprocess.run([sys.executable, "yin_pitch_prototype.py", str(th)],
                       check=True, capture_output=True, text=True)
        with open("/home/hatch/workspace/your_files/kun-pitch-track-yin.json") as fh:
            track = json.load(fh)
        p = np.array([v if v is not None else np.nan for v in track["pitch_hz"]])
        ps = np.array([v if v is not None else np.nan for v in track["pitch_hz_smoothed"]])
        conf = np.array(track["confidence"])
        known = ~np.isnan(p)
        med, w1, o6 = continuity(p)
        med_s, w1_s, o6_s = continuity(ps)
        ex, ha = picture_agreement(p, result)
        ex_s, ha_s = picture_agreement(ps, result)
        print(f"{th:<9} | {100.0 * known.mean():5.1f}% | {conf[known].mean():.3f} | "
              f"{med:.2f} st, {w1:.1f}%, {o6:.1f}% | {med_s:.2f} st, {w1_s:.1f}%, {o6_s:.1f}% | "
              f"{ex:.1f}% ({ex_s:.1f}% smoothed) | {ha:.1f}% ({ha_s:.1f}% smoothed)")


if __name__ == "__main__":
    main()
