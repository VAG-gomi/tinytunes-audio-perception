"""Pitch chart for Kun (2026-12-10).

Owner order: "Make the pitch chart (first new method: see the melody)."

This is the first new CS method brought in for showing results:
visualisation. The pitch tracks are numbers in JSON; this chart
shows them as a line over time, so the melody is visible instead
of read as 9,409 numbers.

Two charts:
  * kun-pitch-chart-full.png — the whole song, 0 to 470.5 s.
  * kun-pitch-chart-detail.png — 75 to 135 s, a 60 s window in the
    steady main body, where the notes are readable in detail.

Both show the same two tracks, so the methods can be compared:
  * YIN, threshold 0.1, median-filtered (blue) — the most accurate
    pitch measured so far, sparse (9.7% raw coverage, 19.9% after
    the filter fills gaps).
  * Autocorrelation, median-filtered (grey) — full coverage (99.5%)
    but noisier and prone to octave errors.
Both break where the pitch is unknown (NaN breaks the line), so a
gap is a gap, not a guess.

Y axis: semitones from A4 (440 Hz), so equal steps are equal
musical intervals. Ticks at the A notes (A1..A5). Dashed lines at
C#3 (-20) and C#4 (-8), the recurring C# pitches.

This is a workspace visualisation (matplotlib, system python).
The tool is untouched.

Run: python3 pitch_chart.py
"""

import json
import math

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

YIN_JSON = "/home/hatch/workspace/your_files/kun-pitch-track-yin.json"
AC_JSON = "/home/hatch/workspace/your_files/kun-pitch-track.json"
OUT_FULL = "/home/hatch/workspace/your_files/kun-pitch-chart-full.png"
OUT_DETAIL = "/home/hatch/workspace/your_files/kun-pitch-chart-detail.png"

NOTE_NAMES = ["A", "A#", "B", "C", "C#", "D", "D#", "E", "F", "F#", "G", "G#"]


def note_name(semitone):
    """Note name for a semitone offset from A4 (e.g. -20 -> C#3)."""
    idx = int(round(semitone)) % 12
    octave = 4 + math.floor((semitone + 9) / 12)
    return f"{NOTE_NAMES[idx]}{octave}"


def load(path, key):
    with open(path) as fh:
        data = json.load(fh)
    hop = data["hop_sec"]
    p = np.array([v if v is not None else np.nan for v in data[key]], dtype=np.float64)
    t = np.arange(len(p)) * hop + data["frame_sec"] / 2.0
    semis = 12.0 * np.log2(p / 440.0)
    return t, semis


def plot(ax, t, yin, ac, t0, t1, title):
    ax.plot(t, ac, color="#999999", linewidth=0.8, alpha=0.7,
            label="Autocorrelation (smoothed)")
    ax.plot(t, yin, color="#1f77b4", linewidth=1.2,
            label="YIN, threshold 0.1 (smoothed)")
    ax.set_xlim(t0, t1)
    ax.set_ylim(-40, 12)
    ax.set_xlabel("Time (s)", fontsize=12)
    ax.set_ylabel("Pitch (semitones from A4)", fontsize=12)
    ax.set_title(title, fontsize=14)
    # Ticks at the A notes.
    ticks = list(range(-36, 13, 12))
    ax.set_yticks(ticks)
    ax.set_yticklabels([note_name(s) for s in ticks], fontsize=11)
    ax.grid(True, axis="y", alpha=0.3)
    ax.grid(True, axis="x", alpha=0.15)
    # Dashed lines at the recurring C# pitches.
    for s in (-20, -8):
        ax.axhline(s, color="#d62728", linestyle="--", linewidth=0.8, alpha=0.6)
        ax.text(t1 - 1, s + 0.8, note_name(s), color="#d62728",
                fontsize=10, ha="right", va="bottom")
    ax.legend(loc="upper right", fontsize=11)


def main():
    t_yin, yin = load(YIN_JSON, "pitch_hz_smoothed")
    t_ac, ac = load(AC_JSON, "pitch_hz")
    # Median-filter the autocorrelation track the same way (5 frames,
    # in semitone space, which is already a log scale) so the two
    # lines are comparable.
    n = len(ac)
    ac_s = np.full(n, np.nan)
    for i in range(n):
        w = ac[max(0, i - 2):i + 3]
        w = w[~np.isnan(w)]
        if w.size:
            ac_s[i] = np.median(w)
    fig, ax = plt.subplots(figsize=(14, 6))
    plot(ax, t_yin, yin, ac_s, 0, 470.5, "Kun Faya Kun — pitch over time (whole song)")
    fig.tight_layout()
    fig.savefig(OUT_FULL, dpi=150)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(14, 6))
    plot(ax, t_yin, yin, ac_s, 75, 135, "Kun Faya Kun — pitch, 75 to 135 s (detail)")
    fig.tight_layout()
    fig.savefig(OUT_DETAIL, dpi=150)
    plt.close(fig)
    print(f"wrote {OUT_FULL}")
    print(f"wrote {OUT_DETAIL}")
    # Sanity: how many plotted points are non-NaN in each track.
    print(f"YIN smoothed: {int((~np.isnan(yin)).sum())} of {len(yin)} frames known")
    print(f"Autocorrelation smoothed: {int((~np.isnan(ac_s)).sum())} of {len(ac_s)} frames known")


if __name__ == "__main__":
    main()
