#!/usr/bin/env python3
"""Step 2 of settling the past: timbre on the separated parts.

Question: the timbre fingerprint on the MIXTURE was measurable but did
not identify instruments and did not align with sections (cluster
purity 59.9%, within-section std 0.198 vs overall 0.228). Does the
same fingerprint, measured on each SEPARATED part (harmonic = holding,
percussive = hitting), do better?

Method: the identical fingerprint as timbre_prototype.py (centroid,
flatness, rolloff, mean-subtracted 64-bin shape from the tool's
Picture), applied to three Pictures: the mixture, the harmonic part,
and the percussive part. The separated parts are the HPSS prototype's
output, analysed by the tool (kun-harmonic / kun-percussive analyses).
Section labels are the ORIGINAL Kun sections for all three, so the
alignment numbers are comparable.

Tests:
  1. Are the parts' fingerprints distinct? (centroid/flatness/rolloff
     medians: mixture vs harmonic vs percussive.)
  2. Section alignment per part: within-section vs overall centroid
     std (mixture was 0.198 within / 0.228 overall).
  3. Cluster purity per part: k-means k=4 on shapes (mixture 59.9%).
  4. Harmonic-part centroid vs tracked pitch correlation (mixture
     0.303): does the holding part's brightness follow the melody?
Inputs (existing):
  - kun-faya-kun-tinytunes-analysis-full.json (mixture Picture, sections)
  - kun-harmonic-tinytunes-analysis.json, kun-percussive-tinytunes-analysis.json
  - kun-melody-track.json
Outputs: prints the tests; writes kun-timbre-separated-features.json.
Workspace only; the tool is untouched.
"""
import json
import math
import os

import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YOUR = os.path.join(BASE, "your_files")
ROLLOFF_FRAC = 0.85
K_CLUSTERS = 4


def fingerprint(pic_db, freqs):
    """Centroid, flatness, rolloff, shape per window (timbre_prototype method)."""
    n_win = pic_db.shape[0]
    power = 10.0 ** (pic_db / 10.0)
    power[pic_db <= -119.0] = 0.0
    total = power.sum(axis=1)
    nz = total > 0
    centroid = np.full(n_win, np.nan)
    centroid[nz] = (power[nz] * freqs).sum(axis=1) / total[nz]
    flatness = np.full(n_win, np.nan)
    pos = power > 0
    n_pos = pos.sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        logp = np.where(pos, np.log(np.where(pos, power, 1.0)), 0.0)
        geo = np.exp(logp.sum(axis=1) / np.maximum(n_pos, 1))
        arith = np.where(n_pos > 0, power.sum(axis=1) / np.maximum(n_pos, 1), np.nan)
    flatness[nz] = (geo / arith)[nz]
    rolloff = np.full(n_win, np.nan)
    for i in range(n_win):
        if total[i] <= 0:
            continue
        cum = np.cumsum(power[i]) / total[i]
        j = int(np.searchsorted(cum, ROLLOFF_FRAC))
        rolloff[i] = freqs[min(j, len(freqs) - 1)]
    shape = pic_db - pic_db.mean(axis=1, keepdims=True)
    return centroid, flatness, rolloff, shape, nz


def cluster_purity(shape, nz, labels):
    """k-means k=4 on normalised shapes; purity vs section labels."""
    X = shape[nz]
    mu = X.mean(axis=0)
    sd = X.std(axis=0)
    sd[sd == 0] = 1.0
    Z = (X - mu) / sd
    rng = np.random.default_rng(0)
    idx = rng.choice(len(Z), size=K_CLUSTERS, replace=False)
    centers = Z[idx].copy()
    assign = np.zeros(len(Z), dtype=int)
    for _ in range(100):
        d = ((Z[:, None, :] - centers[None, :, :]) ** 2).sum(axis=2)
        assign = d.argmin(axis=1)
        new = np.array([Z[assign == k].mean(axis=0) if (assign == k).any()
                        else centers[k] for k in range(K_CLUSTERS)])
        if np.allclose(new, centers):
            break
        centers = new
    sec_of_win = labels[nz]
    purity = 0.0
    sizes = []
    for k in range(K_CLUSTERS):
        m = assign == k
        sizes.append(int(m.sum()))
        if m.sum() == 0:
            continue
        vals, c = np.unique(sec_of_win[m], return_counts=True)
        purity += c.max()
    return sizes, 100.0 * purity / len(Z)


def main():
    with open(os.path.join(YOUR, "kun-faya-kun-tinytunes-analysis-full.json")) as fh:
        kun = json.load(fh)
    with open(os.path.join(YOUR, "kun-harmonic-tinytunes-analysis.json")) as fh:
        harm = json.load(fh)
    with open(os.path.join(YOUR, "kun-percussive-tinytunes-analysis.json")) as fh:
        perc = json.load(fh)
    with open(os.path.join(YOUR, "kun-melody-track.json")) as fh:
        mel = json.load(fh)

    freqs = np.array(kun["picture"]["frequencies_hz"], dtype=float)
    sections = kun["sections"]
    win_sec = np.array([w["start_sec"] for w in kun["timeline"]])
    n_win = len(win_sec)
    labels = np.zeros(n_win, dtype=int)
    for si, s in enumerate(sections):
        labels[(win_sec >= s["start_sec"]) & (win_sec < s["end_sec"])] = si

    parts = {}
    for name, data in (("mixture", kun), ("harmonic", harm), ("percussive", perc)):
        pic_db = np.array(data["picture"]["windows_db"], dtype=float)
        assert pic_db.shape[0] == n_win, (name, pic_db.shape)
        parts[name] = fingerprint(pic_db, freqs)

    print("TEST 1 — fingerprint medians (centroid Hz / flatness / rolloff Hz):")
    for name, (centroid, flatness, rolloff, shape, nz) in parts.items():
        print(f"  {name:11s} sounding {int(nz.sum()):4d}/{n_win}: "
              f"centroid {float(np.nanmedian(centroid)):6.0f}, "
              f"flatness {float(np.nanmedian(flatness)):.3f}, "
              f"rolloff {float(np.nanmedian(rolloff)):6.0f}")

    print("TEST 2 — section alignment (centroid log10 std, within vs overall):")
    for name, (centroid, flatness, rolloff, shape, nz) in parts.items():
        logc = np.log10(centroid)
        overall_std = float(np.nanstd(logc[nz]))
        within = []
        for si in range(len(sections)):
            m = (labels == si) & nz
            if m.sum() > 1:
                within.append(float(np.nanstd(logc[m])))
        ratio = float(np.mean(within)) / overall_std
        print(f"  {name:11s} overall {overall_std:.3f}, mean within {float(np.mean(within)):.3f}, "
              f"ratio {ratio:.3f} ({'aligns with sections' if ratio < 0.7 else 'varies within sections as much as between'})")

    print(f"TEST 3 — cluster purity (k-means k={K_CLUSTERS} on shapes, vs original sections):")
    for name, (centroid, flatness, rolloff, shape, nz) in parts.items():
        sizes, purity = cluster_purity(shape, nz, labels)
        print(f"  {name:11s} cluster sizes {sizes}, purity {purity:.1f}%")

    print("TEST 4 — centroid vs tracked pitch (log-log correlation):")
    mel_s = np.array([12.0 * math.log2(v / 440.0) for v in mel["pitch_hz"]])
    pitch_win = np.array([float(np.median(mel_s[w * 5:(w + 1) * 5]))
                          for w in range(n_win)])
    pitch_hz = 440.0 * (2.0 ** (pitch_win / 12.0))
    for name, (centroid, flatness, rolloff, shape, nz) in parts.items():
        ok = nz & ~np.isnan(pitch_hz)
        cc = np.corrcoef(np.log10(centroid[ok]), np.log10(pitch_hz[ok]))[0, 1]
        print(f"  {name:11s} correlation {cc:.3f}")

    out = {}
    for name, (centroid, flatness, rolloff, shape, nz) in parts.items():
        out[name] = {
            "centroid_hz": [None if np.isnan(v) else round(float(v), 1) for v in centroid],
            "flatness": [None if np.isnan(v) else round(float(v), 4) for v in flatness],
            "rolloff_hz": [None if np.isnan(v) else round(float(v), 1) for v in rolloff],
        }
    with open(os.path.join(YOUR, "kun-timbre-separated-features.json"), "w") as fh:
        json.dump(out, fh)
    print("wrote kun-timbre-separated-features.json")


if __name__ == "__main__":
    main()
