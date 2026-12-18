"""Lattice ministry: geometric harmonic grouping, pure Python.

Owner direction (2026-12-12): geometry (জ্যামিতি) organises
the original. Partials are points in log-frequency space;
voices are harmonic lattices. Per frame, candidate
fundamentals are scored by harmonic-lattice fit, top two
lattices taken with identity continuity through time, every
partial assigned to its nearest lattice point or residual.
Owner ear: geometry separates the voice; harmonica noise
remains (also a holding lattice). One job: lattice layers.
"""
from __future__ import annotations

import math
from pathlib import Path

from ministries.core import SAMPLE_RATE
from ministries.partials import FRAME, HOP, _decode, _peaks
from ministries.split import _write_float_wav


def _lattice_score(peaks, f0):
    score = 0.0
    for freq, amp, _b in peaks:
        k = round(freq / f0)
        if k >= 1:
            dist = abs(math.log2(freq / (k * f0)))
            if dist < 0.03:
                score += amp * (1.0 - dist / 0.03)
    return score


def lattice_layers(samples: list[float]) -> tuple[list[list[float]], dict]:
    window = [0.5 - 0.5 * math.cos(2 * math.pi * i / (FRAME - 1))
              for i in range(FRAME)]
    starts = list(range(0, max(0, len(samples) - FRAME), HOP))
    if not starts:
        return [list(samples), [0.0] * len(samples), [0.0] * len(samples)], {}
    all_peaks = _peaks(samples, starts, window)
    layers = [[0.0] * (len(samples) + FRAME) for _ in range(3)]
    norms = [[0.0] * (len(samples) + FRAME) for _ in range(3)]
    phases: dict[tuple[int, int], float] = {}
    last_lattices: list[float | None] = [None, None]
    assigned_counts = [0, 0, 0]
    for fi, s in enumerate(starts):
        peaks = all_peaks[fi]
        candidates = [f for f, _, _b in peaks if 60 <= f <= 600]
        scored = sorted(((_lattice_score(peaks, f0), f0) for f0 in candidates),
                        reverse=True)
        lattices: list[float] = []
        for _score, f0 in scored:
            if all(abs(math.log2(f0 / g)) > 0.08 for g in lattices):
                lattices.append(f0)
            if len(lattices) == 2:
                break
        # Identity continuity: reorder by nearest log-F0 to last.
        if lattices and any(last_lattices):
            ordered: list[float] = []
            remaining = list(lattices)
            for li in range(2):
                last = last_lattices[li]
                if last and remaining:
                    best = min(remaining, key=lambda f: abs(math.log2(f / last)))
                    if abs(math.log2(best / last)) < 0.25:
                        ordered.append(best)
                        remaining.remove(best)
                        continue
                if remaining:
                    ordered.append(remaining.pop(0))
            lattices = ordered
        last_lattices = (lattices + [None, None])[:2]
        specs = [[0j] * FRAME for _ in range(3)]
        wsum = sum(window)
        for freq, amp, b in peaks:
            best_layer, best_dist = 2, 1.0
            for li, f0 in enumerate(lattices):
                k = round(freq / f0)
                if k >= 1:
                    dist = abs(math.log2(freq / (k * f0)))
                    if dist < best_dist:
                        best_dist, best_layer = dist, li
            layer = best_layer if best_dist < 0.03 else 2
            assigned_counts[layer] += 1
            key = (layer, round(freq / 4.0))
            phase = phases.get(key, 0.0)
            specs[layer][b] += amp * wsum / 2 * complex(
                math.cos(phase), math.sin(phase))
            if 0 < b < FRAME // 2:
                specs[layer][FRAME - b] = specs[layer][b].conjugate()
            phases[key] = phase + 2 * math.pi * freq * HOP / SAMPLE_RATE
        from ministries.split import _fft
        for li in range(3):
            seg = _fft(specs[li], invert=True)
            for i in range(FRAME):
                layers[li][s + i] += seg[i].real * window[i]
                norms[li][s + i] += window[i]
    result = []
    for li in range(3):
        result.append([layers[li][i] / norms[li][i] if norms[li][i] > 0.2 else 0.0
                       for i in range(len(samples))])
    total = sum(assigned_counts) or 1
    return result, {
        "assigned_fraction": [round(c / total, 3) for c in assigned_counts],
    }


def lattice_audio_file(audio_path: str, out_prefix: str,
                       max_seconds: float | None = None) -> dict:
    path = Path(audio_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")
    samples = _decode(path, max_seconds)
    block = 30 * SAMPLE_RATE
    context = FRAME
    outs: list[list[float]] = [[], [], []]
    fractions = []
    for start in range(0, len(samples), block):
        lo = max(0, start - context)
        hi = min(len(samples), start + block + context)
        layers, st = lattice_layers(samples[lo:hi])
        if st:
            fractions.append(st["assigned_fraction"])
        keep_lo = start - lo
        keep = min(block, len(samples) - start)
        for li in range(3):
            outs[li].extend(layers[li][keep_lo:keep_lo + keep])
    names = ["lattice-1", "lattice-2", "lattice-residual"]
    paths = {}
    for li, name in enumerate(names):
        wav = Path(f"{out_prefix}-{name}.wav")
        _write_float_wav(wav, outs[li])
        paths[name] = str(wav)
    mean_frac = None
    if fractions:
        mean_frac = [round(sum(f[i] for f in fractions) / len(fractions), 3)
                     for i in range(3)]
    return {
        "method": "geometric lattice ministry: harmonic lattices in "
                  "log-frequency space, identity continuity, pure Python",
        "layers": paths,
        "duration_sec": round(len(samples) / SAMPLE_RATE, 3),
        "assigned_fraction": mean_frac,
    }
