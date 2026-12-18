#!/usr/bin/env python3
"""Timbre prototype for TinyTunes (workspace only; the tool is untouched).

Question (from the three-ways framework, section 7): should timbre come
before or after separation? A fingerprint on a mixture is not the same as a
fingerprint on a separated source. This prototype tests whether a spectral
fingerprint computed on the MIXTURE (Kun as-is) carries instrument/texture
information at all, or whether it just reflects the loudest component.

Method: spectral fingerprint per 0.25 s window, computed from the tool's own
Picture (64 log-spaced bins, 50-8000 Hz). Four features per window:
  - spectral centroid (Hz): the frequency centre of mass (brightness).
  - spectral flatness: geometric mean / arithmetic mean of the linear powers.
    Near 1 = noise-like (percussion, breath); near 0 = tonal (harmonium, voice).
  - spectral rolloff (Hz): the frequency below which 85% of the power sits.
  - spectral shape: the 64-bin dB vector, mean-subtracted (the full fingerprint).
Tests (all verifiable without ground-truth instrument labels):
  1. Does the centroid just follow the pitch? (correlation with the tracked
     melody). If it does, it is pitch again, not timbre.
  2. Is the fingerprint stable within a section and different between
     sections? (within/between-section variance). If it is, it tracks texture.
  3. Do the spectral shapes cluster into distinct groups? (k-means, k=4, on
     the normalised shapes). Do the clusters align with the sections?
  4. Does flatness separate tonal from noisy windows? (compare flatness in
     the steady main body vs the quiet intro/outro, and against onset density).
Inputs (existing, not re-measured):
  - workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json (Picture, sections)
  - workspace/your_files/kun-melody-track.json (tracked pitch per 50 ms frame)
Outputs:
  - workspace/your_files/kun-timbre-features.json
    (centroid, flatness, rolloff, shape per window)
  - prints the four tests above.
"""
import json
import math
import os

import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
YOUR = os.path.join(BASE, "your_files")
ROLLOFF_FRAC = 0.85
K_CLUSTERS = 4


def main():
    with open(os.path.join(YOUR, "kun-faya-kun-tinytunes-analysis-full.json")) as fh:
        kun = json.load(fh)
    with open(os.path.join(YOUR, "kun-melody-track.json")) as fh:
        mel = json.load(fh)

    pic_db = np.array(kun["picture"]["windows_db"], dtype=float)  # (1882, 64)
    freqs = np.array(kun["picture"]["frequencies_hz"], dtype=float)
    n_win = pic_db.shape[0]
    # Linear power per bin. The Picture floor is -120 dB; treat it as zero power.
    power = 10.0 ** (pic_db / 10.0)
    power[pic_db <= -119.0] = 0.0
    total = power.sum(axis=1)

    # --- features ---
    # Spectral centroid (Hz). Silent windows (total 0) get NaN.
    centroid = np.full(n_win, np.nan)
    nz = total > 0
    centroid[nz] = (power[nz] * freqs).sum(axis=1) / total[nz]
    # Spectral flatness (geometric / arithmetic mean). Silent windows get NaN.
    flatness = np.full(n_win, np.nan)
    # Use only bins with power > 0 for the geometric mean. Silent windows
    # (all bins at the floor) have no positive-power bins; their flatness is NaN.
    pos = power > 0
    n_pos = pos.sum(axis=1)
    with np.errstate(divide="ignore", invalid="ignore"):
        logp = np.where(pos, np.log(np.where(pos, power, 1.0)), 0.0)
        geo = np.exp(logp.sum(axis=1) / np.maximum(n_pos, 1))
        arith = np.where(n_pos > 0, power.sum(axis=1) / np.maximum(n_pos, 1), np.nan)
    flatness[nz] = (geo / arith)[nz]
    # Spectral rolloff (Hz): lowest frequency whose cumulative power >= 85%.
    rolloff = np.full(n_win, np.nan)
    for i in range(n_win):
        if total[i] <= 0:
            continue
        cum = np.cumsum(power[i]) / total[i]
        j = int(np.searchsorted(cum, ROLLOFF_FRAC))
        rolloff[i] = freqs[min(j, len(freqs) - 1)]
    # Spectral shape: the 64-bin dB vector, mean-subtracted (per window).
    shape = pic_db - pic_db.mean(axis=1, keepdims=True)

    out = {
        "method": "picture_spectral_fingerprint",
        "rolloff_fraction": ROLLOFF_FRAC,
        "centroid_hz": [None if np.isnan(v) else round(float(v), 1) for v in centroid],
        "flatness": [None if np.isnan(v) else round(float(v), 4) for v in flatness],
        "rolloff_hz": [None if np.isnan(v) else round(float(v), 1) for v in rolloff],
        "shape_db": [[round(float(v), 1) for v in row] for row in shape],
    }
    with open(os.path.join(YOUR, "kun-timbre-features.json"), "w") as fh:
        json.dump(out, fh)

    # --- Test 1: does the centroid just follow the pitch? ---
    # Median tracked pitch per 0.25 s window (5 melody frames per window).
    mel_s = np.array([12.0 * math.log2(v / 440.0) for v in mel["pitch_hz"]])
    pitch_win = np.array([float(np.median(mel_s[w * 5:(w + 1) * 5]))
                          for w in range(n_win)])
    pitch_hz = 440.0 * (2.0 ** (pitch_win / 12.0))
    ok = nz & ~np.isnan(pitch_hz)
    cc = np.corrcoef(np.log10(centroid[ok]), np.log10(pitch_hz[ok]))[0, 1]
    print(f"windows: {n_win}, sounding: {int(nz.sum())}")
    print(f"centroid: median {float(np.nanmedian(centroid)):.0f} Hz, "
          f"range {float(np.nanmin(centroid)):.0f}-{float(np.nanmax(centroid)):.0f} Hz")
    print(f"flatness: median {float(np.nanmedian(flatness)):.3f}, "
          f"range {float(np.nanmin(flatness)):.3f}-{float(np.nanmax(flatness)):.3f}")
    print(f"rolloff: median {float(np.nanmedian(rolloff)):.0f} Hz, "
          f"range {float(np.nanmin(rolloff)):.0f}-{float(np.nanmax(rolloff)):.0f} Hz")
    print(f"TEST 1 — centroid vs pitch (log-log correlation): {cc:.3f} "
          f"({'the centroid follows the pitch — it is pitch again, not timbre' if abs(cc) > 0.7 else 'the centroid is largely independent of the pitch — it carries its own information'})")

    # --- Test 2: within-section vs between-section variance ---
    sections = kun["sections"]
    # Assign each window to a section by its start time.
    win_sec = np.array([w["start_sec"] for w in kun["timeline"]])
    labels = np.zeros(n_win, dtype=int)
    for si, s in enumerate(sections):
        labels[(win_sec >= s["start_sec"]) & (win_sec < s["end_sec"])] = si
    print("TEST 2 — feature means per section (centroid Hz / flatness / rolloff Hz):")
    for si, s in enumerate(sections):
        m = (labels == si) & nz
        if m.sum() == 0:
            continue
        print(f"  {s['label']:7s} {s['start_sec']:6.1f}-{s['end_sec']:6.1f}s "
              f"n={int(m.sum()):4d}: centroid {float(np.nanmean(centroid[m])):6.0f}, "
              f"flatness {float(np.nanmean(flatness[m])):.3f}, "
              f"rolloff {float(np.nanmean(rolloff[m])):6.0f}")
    # Within-section std vs overall std (centroid, log scale).
    logc = np.log10(centroid)
    overall_std = float(np.nanstd(logc[nz]))
    within = []
    for si in range(len(sections)):
        m = (labels == si) & nz
        if m.sum() > 1:
            within.append(float(np.nanstd(logc[m])))
    print(f"  centroid (log10) overall std {overall_std:.3f}, "
          f"mean within-section std {float(np.mean(within)):.3f} "
          f"({'stable within sections' if np.mean(within) < 0.7 * overall_std else 'varies as much within sections as between them'})")

    # --- Test 3: do the spectral shapes cluster? (k-means, k=4, deterministic) ---
    # Use sounding windows only, standardise each bin across windows.
    X = shape[nz]
    mu = X.mean(axis=0)
    sd = X.std(axis=0)
    sd[sd == 0] = 1.0
    Z = (X - mu) / sd
    rng = np.random.default_rng(0)
    # k-means++ style init, then Lloyd iterations (fixed seed, deterministic).
    idx = rng.choice(len(Z), size=K_CLUSTERS, replace=False)
    centers = Z[idx].copy()
    for _ in range(100):
        d = ((Z[:, None, :] - centers[None, :, :]) ** 2).sum(axis=2)
        assign = d.argmin(axis=1)
        new = np.array([Z[assign == k].mean(axis=0) if (assign == k).any()
                        else centers[k] for k in range(K_CLUSTERS)])
        if np.allclose(new, centers):
            break
        centers = new
    counts = [(assign == k).sum() for k in range(K_CLUSTERS)]
    print(f"TEST 3 — k-means (k={K_CLUSTERS}) on normalised spectral shapes, "
          f"{int(nz.sum())} sounding windows: cluster sizes {counts}")
    # Do clusters align with sections? For each cluster, the dominant section.
    sec_of_win = labels[nz]
    for k in range(K_CLUSTERS):
        m = assign == k
        if m.sum() == 0:
            continue
        vals, c = np.unique(sec_of_win[m], return_counts=True)
        top = vals[int(np.argmax(c))]
        print(f"  cluster {k}: n={int(m.sum()):4d}, dominant section "
              f"'{sections[top]['label']}' {sections[top]['start_sec']:.0f}-{sections[top]['end_sec']:.0f}s "
              f"({100.0*c.max()/m.sum():.0f}% of the cluster), "
              f"mean centroid {float(np.nanmean(centroid[nz][m])):.0f} Hz, "
              f"mean flatness {float(np.nanmean(flatness[nz][m])):.3f}")
    # Cluster purity: fraction of windows in a cluster whose section is the
    # cluster's dominant section, averaged over clusters (weighted).
    purity = 0.0
    for k in range(K_CLUSTERS):
        m = assign == k
        if m.sum() == 0:
            continue
        vals, c = np.unique(sec_of_win[m], return_counts=True)
        purity += c.max()
    print(f"  cluster purity (fraction in the dominant section): "
          f"{100.0*purity/len(Z):.1f}%")

    # --- Test 4: flatness, tonal vs noisy ---
    # Compare flatness in the steady main body (75-338.8 s) vs the quiet intro (0-21 s).
    main = (win_sec >= 75.0) & (win_sec < 338.8) & nz
    intro = (win_sec >= 0.0) & (win_sec < 21.0) & nz
    print(f"TEST 4 — flatness: steady main body (75-338.8s) mean "
          f"{float(np.nanmean(flatness[main])):.3f} (n={int(main.sum())}), "
          f"quiet intro (0-21s) mean {float(np.nanmean(flatness[intro])):.3f} "
          f"(n={int(intro.sum())})")
    print(f"  centroid: main body {float(np.nanmean(centroid[main])):.0f} Hz, "
          f"intro {float(np.nanmean(centroid[intro])):.0f} Hz")


if __name__ == "__main__":
    main()
