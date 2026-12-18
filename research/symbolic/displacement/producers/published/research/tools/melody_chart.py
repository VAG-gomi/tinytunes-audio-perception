#!/usr/bin/env python3
"""Chart the tracked melody against YIN and autocorrelation (workspace only).

Shows the Viterbi tracked melody (dark, thick) with YIN smoothed (blue) and
autocorrelation smoothed (grey) underneath, in semitones from A4.
Two charts: the whole song (0-470.5 s) and a 60 s detail (75-135 s).
"""
import json
import math
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YOUR = os.path.join(BASE, "your_files")

with open(os.path.join(YOUR, "kun-melody-track.json")) as fh:
    mel = json.load(fh)
with open(os.path.join(YOUR, "kun-pitch-track-yin.json")) as fh:
    yin = json.load(fh)
with open(os.path.join(YOUR, "kun-pitch-track.json")) as fh:
    ac = json.load(fh)

hop = mel["hop_sec"]
n = len(mel["pitch_hz"])
t = np.arange(n) * hop

tracked = np.array([12.0 * math.log2(v / 440.0) for v in mel["pitch_hz"]])
yin_s = np.array([12.0 * math.log2(v / 440.0) if v is not None else np.nan
                  for v in yin["pitch_hz_smoothed"]])
# Autocorrelation smoothed: 5-frame median filter in semitone space.
ac_raw = np.array([12.0 * math.log2(v / 440.0) if v is not None else np.nan
                   for v in ac["pitch_hz"]])
ac_s = np.full(n, np.nan)
for i in range(n):
    lo = max(0, i - 2)
    hi = min(n, i + 3)
    known = ac_raw[lo:hi][~np.isnan(ac_raw[lo:hi])]
    if len(known) >= 3:
        ac_s[i] = float(np.median(known))
    elif not np.isnan(ac_raw[i]):
        ac_s[i] = ac_raw[i]

print(f"tracked frames: {n}, YIN smoothed known: {int((~np.isnan(yin_s)).sum())}, "
      f"AC smoothed known: {int((~np.isnan(ac_s)).sum())}")


def draw(ax, t0, t1, title):
    m = (t >= t0) & (t <= t1)
    ax.plot(t[m], ac_s[m], color="#9a9a9a", linewidth=0.6, label="autocorrelation (smoothed)")
    ax.plot(t[m], yin_s[m], color="#4a90d9", linewidth=1.0, label="YIN (smoothed, threshold 0.1)")
    ax.plot(t[m], tracked[m], color="#1a1a6e", linewidth=1.4, label="tracked melody (Viterbi)")
    ax.set_xlim(t0, t1)
    ax.set_ylim(-40, 12)
    ax.set_xlabel("time (s)")
    ax.set_ylabel("pitch (semitones from A4)")
    ax.set_title(title)
    ax.set_yticks([-36, -24, -12, 0, 12])
    ax.set_yticklabels(["A1", "A2", "A3", "A4", "A5"])
    for y in (-20, -8):
        ax.axhline(y, color="#c0392b", linestyle="--", linewidth=0.7)
    ax.legend(loc="upper right", fontsize=8)
    ax.grid(True, alpha=0.2)


fig, ax = plt.subplots(figsize=(12, 4))
draw(ax, 0, 470.5, "Kun Faya Kun — tracked melody vs YIN vs autocorrelation (whole song)")
fig.tight_layout()
fig.savefig(os.path.join(YOUR, "kun-melody-chart-full.png"), dpi=120)
plt.close(fig)

fig, ax = plt.subplots(figsize=(12, 4))
draw(ax, 75, 135, "Kun Faya Kun — tracked melody vs YIN vs autocorrelation (75-135 s)")
fig.tight_layout()
fig.savefig(os.path.join(YOUR, "kun-melody-chart-detail.png"), dpi=120)
plt.close(fig)
print("wrote kun-melody-chart-full.png and kun-melody-chart-detail.png")
