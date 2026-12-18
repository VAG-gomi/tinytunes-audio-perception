#!/usr/bin/env python3
"""Chart the timbre features over time (workspace only).

Three panels: spectral centroid (Hz, log scale), spectral flatness, spectral
rolloff (Hz, log scale), each against time, with the tool's section boundaries
marked as vertical lines. Shows whether the fingerprint changes with the
sections or varies within them.
"""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YOUR = os.path.join(BASE, "your_files")

with open(os.path.join(YOUR, "kun-timbre-features.json")) as fh:
    tim = json.load(fh)
with open(os.path.join(YOUR, "kun-faya-kun-tinytunes-analysis-full.json")) as fh:
    kun = json.load(fh)

n = len(tim["centroid_hz"])
t = np.arange(n) * 0.25
centroid = np.array([v if v is not None else np.nan for v in tim["centroid_hz"]])
flatness = np.array([v if v is not None else np.nan for v in tim["flatness"]])
rolloff = np.array([v if v is not None else np.nan for v in tim["rolloff_hz"]])
bounds = [s["start_sec"] for s in kun["sections"]] + [kun["sections"][-1]["end_sec"]]

fig, axes = plt.subplots(3, 1, figsize=(12, 8), sharex=True)
for ax in axes:
    for b in bounds[1:-1]:
        ax.axvline(b, color="#999999", linestyle="--", linewidth=0.7)
    ax.grid(True, alpha=0.2)

axes[0].plot(t, centroid, color="#1a1a6e", linewidth=0.7)
axes[0].set_yscale("log")
axes[0].set_ylabel("centroid (Hz, log)")
axes[0].set_title("Kun Faya Kun — spectral fingerprint over time (dashed lines: section boundaries)")

axes[1].plot(t, flatness, color="#2e7d32", linewidth=0.7)
axes[1].set_ylabel("flatness")
axes[1].set_ylim(0, 0.30)

axes[2].plot(t, rolloff, color="#c0392b", linewidth=0.7)
axes[2].set_yscale("log")
axes[2].set_ylabel("rolloff (Hz, log)")
axes[2].set_xlabel("time (s)")

fig.tight_layout()
fig.savefig(os.path.join(YOUR, "kun-timbre-chart.png"), dpi=120)
print("wrote kun-timbre-chart.png")
print(f"centroid median {float(np.nanmedian(centroid)):.0f} Hz, "
      f"flatness median {float(np.nanmedian(flatness)):.3f}, "
      f"rolloff median {float(np.nanmedian(rolloff)):.0f} Hz")
