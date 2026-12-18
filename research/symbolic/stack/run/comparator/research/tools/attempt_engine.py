#!/usr/bin/env python3
"""Attempt engine v3 (2026-12-11, owner order: picture-weighted,
multi-segment). v2 lesson: the score is the teacher; equal parts
let the engine sacrifice picture, the D8 held bar. v3 weights
picture x3 with a penalty below 60%, judges three segments
(Kun quiet, Kun steady, Weight of Reason), and adds channel
genes so the winner reports which stored information it uses.

Owner proposal: TinyTunes makes many attempts itself, scores
them, keeps winners, and from winning attempts produces the
rebuild information. Algorithm and neural network as one part;
no external training.

v2 widens the gene space beyond v1's five:
  alpha        harmonic blend strength
  alpha_bass   blend multiplier below 250 Hz
  alpha_treble blend multiplier above 2000 Hz
  harm_width   soft-harmonic detune spread (relative)
  gamma        spectral sharpening exponent
  envelope     slice envelope strength
  phase_drift  per-window phase re-randomisation amount
  sep_use      exponent on the separation measurement
  fade_ms      crossfade length
  seed         phase seed

Score v2: multi-channel parts as v1, but the ruled D8 gate bars
act as constraints with penalties (bands 0.05, onsets 5%,
loudness 99%, sections identical), so a bar cannot be traded
away silently for picture points.

Run: python3 attempt_engine.py [generations] [population]
"""
import json
import math
import os
import struct
import subprocess
import sys
import tempfile

import numpy as np

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SEGMENTS = [os.path.join(BASE, "tinytunes-work", name) for name in
            ("kun-segment-analysis.json", "kun-segment2-analysis.json",
             "wor-segment-analysis.json")]
TOOL = os.path.join(BASE, "tinytunes-audio-perception", "audio_perception.py")

SAMPLE_RATE = 16000
N = 4000
SLICE = 500
N_SLICES = 8
ENBW_HZ = 4.0
SILENCE_RMS = 10.0 ** (-80.0 / 20.0)
MAX_HARMONIC = 120

GENES = {
    "alpha": (0.0, 1.0),
    "alpha_bass": (0.0, 2.0),
    "alpha_treble": (0.0, 2.0),
    "harm_width": (0.0, 0.03),
    "gamma": (0.7, 1.4),
    "envelope": (0.0, 1.0),
    "phase_drift": (0.0, 1.0),
    "sep_use": (0.0, 2.0),
    "fade_ms": (2.0, 40.0),
    "seed": (0.0, 1000.0),
    "ch_melody": (0.0, 1.0),   # channel: melody use (scales harmonic layer)
    "ch_picture": (0.0, 1.0),  # channel: picture use (density exponent)
}

V1_WINNER = {"alpha": 0.2853, "alpha_bass": 1.0, "alpha_treble": 1.0,
             "harm_width": 0.0, "gamma": 1.024, "envelope": 0.656,
             "phase_drift": 0.0, "sep_use": 1.0, "fade_ms": 10.0, "seed": 0.0,
             "ch_melody": 1.0, "ch_picture": 1.0}
HAND_HARMONIC = {"alpha": 0.3, "alpha_bass": 1.0, "alpha_treble": 1.0,
                 "harm_width": 0.0, "gamma": 1.0, "envelope": 1.0,
                 "phase_drift": 0.0, "sep_use": 1.0, "fade_ms": 10.0, "seed": 0.0,
             "ch_melody": 1.0, "ch_picture": 1.0}
COHERENT = {"alpha": 0.0, "alpha_bass": 1.0, "alpha_treble": 1.0,
            "harm_width": 0.0, "gamma": 1.0, "envelope": 1.0,
            "phase_drift": 0.0, "sep_use": 1.0, "fade_ms": 10.0, "seed": 0.0,
             "ch_melody": 1.0, "ch_picture": 1.0}


def interval_edges(freqs):
    edges = np.empty(len(freqs) + 1)
    edges[0] = freqs[0]
    edges[-1] = freqs[-1]
    edges[1:-1] = np.sqrt(freqs[:-1] * freqs[1:])
    return edges


class Decoder:
    def __init__(self, analysis):
        self.result = analysis
        self.freqs = np.array(analysis["picture"]["frequencies_hz"], dtype=np.float64)
        self.rows = analysis["picture"]["windows_db"]
        self.frames = analysis["timeline"]
        self.melody = analysis["melody"]["pitch_hz"]
        self.harm_frac = np.array(analysis["separation"]["harmonic_fraction"])
        edges = interval_edges(self.freqs)
        self.edges = edges
        fft_freqs = np.arange(N // 2 + 1) * (SAMPLE_RATE / N)
        bin_of_fft = np.searchsorted(edges, fft_freqs, side="right") - 1
        bin_of_fft = np.where((fft_freqs >= edges[0]) & (fft_freqs <= edges[-1]),
                              bin_of_fft, -1)
        bin_of_fft[0] = -1
        bin_of_fft[-1] = -1
        self.bin_of_fft = bin_of_fft
        self.valid = bin_of_fft >= 0
        self.fft_freqs = fft_freqs

    def decode(self, genes):
        rng = np.random.default_rng(int(genes["seed"]))
        phases = rng.uniform(0.0, 2.0 * math.pi, size=len(self.fft_freqs))
        fade = max(1, int(genes["fade_ms"] / 1000.0 * SAMPLE_RATE))
        ramp = np.arange(fade) / fade
        n_win = len(self.frames)
        spread = np.zeros(n_win * N)
        harmonic = np.zeros(n_win * N)
        t = np.arange(N) / SAMPLE_RATE
        # Soft harmonics: 3 sub-oscillators per harmonic.
        detunes = np.array([1.0 - genes["harm_width"], 1.0, 1.0 + genes["harm_width"]])
        sub_weights = np.array([0.5, 1.0, 0.5])
        sub_weights = sub_weights / math.sqrt(float((sub_weights ** 2).sum()))
        osc_phase = np.zeros((MAX_HARMONIC + 1, 3))
        prev_amps = np.zeros(MAX_HARMONIC + 1)
        last_sig = None
        for i, (frame, row) in enumerate(zip(self.frames, self.rows)):
            density = (10.0 ** (np.array(row) / 10.0)) / (2.0 * ENBW_HZ)
            density = density ** (genes["gamma"] * genes["ch_picture"])
            h = float(self.harm_frac[i] ** genes["sep_use"]) * genes["alpha"] * genes["ch_melody"]
            h = min(h, 1.0)
            amps = np.zeros(len(self.fft_freqs))
            amps[self.valid] = np.sqrt(2.0 * density[self.bin_of_fft[self.valid]] *
                                       (SAMPLE_RATE / N))
            if genes["phase_drift"] > 0.0:
                phases = phases + genes["phase_drift"] * rng.uniform(
                    -math.pi, math.pi, size=len(self.fft_freqs))
            spec = np.zeros(N, dtype=np.complex128)
            spec[1:N // 2] = (amps[1:N // 2] * (N / 2.0)) * np.exp(1j * phases[1:N // 2])
            spec[N // 2 + 1:] = np.conj(spec[1:N // 2][::-1])
            sig = np.fft.ifft(spec).real * math.sqrt(max(0.0, 1.0 - h))
            start = i * N
            if i == 0:
                spread[start:start + N] = sig
            else:
                spread[start - fade:start] = spread[start - fade:start] * (1 - ramp) + sig[:fade] * ramp
                spread[start:start + N - fade] = sig[fade:]
            last_sig = sig

            f0 = float(np.median(self.melody[i * 5:(i + 1) * 5] or [220.0]))
            f0 = min(max(f0, 40.0), 1000.0)
            k_max = min(MAX_HARMONIC, int(8000.0 / f0))
            ks = np.arange(1, k_max + 1)
            harm_freqs = ks * f0
            band_mult = np.where(harm_freqs < 250.0, genes["alpha_bass"],
                                 np.where(harm_freqs > 2000.0, genes["alpha_treble"], 1.0))
            bins = np.clip(np.searchsorted(self.edges, harm_freqs, side="right") - 1,
                           0, len(self.freqs) - 1)
            harm_amps = np.zeros(MAX_HARMONIC + 1)
            harm_amps[1:k_max + 1] = (np.sqrt(2.0 * density[bins] * f0) *
                                      math.sqrt(max(0.0, h)) * band_mult)
            amp_ramp = prev_amps[1:k_max + 1][:, None] + \
                (harm_amps[1:k_max + 1] - prev_amps[1:k_max + 1])[:, None] * (t / t[-1])[None, :]
            sub_freqs = harm_freqs[:, None] * detunes[None, :]          # (k, 3)
            phase = (osc_phase[1:k_max + 1][:, :, None] +
                     2.0 * math.pi * sub_freqs[:, :, None] * t[None, None, :])
            harmonic[start:start + N] = (
                amp_ramp[:, None, :] * sub_weights[None, :, None] * np.cos(phase)
            ).sum(axis=(0, 1))
            osc_phase[1:k_max + 1] = (osc_phase[1:k_max + 1] +
                                      2.0 * math.pi * sub_freqs * (N / SAMPLE_RATE)) % (2.0 * math.pi)
            prev_amps = harm_amps
        if last_sig is not None:
            spread[-fade:] = last_sig[-fade:]
        out = spread + harmonic
        for i, frame in enumerate(self.frames):
            start = i * N
            target_rms = 10.0 ** (frame["rms_db"] / 20.0)
            seg = out[start:start + N]
            cur = math.sqrt(float((seg ** 2).mean())) if seg.size else 0.0
            if cur > 0.0 and target_rms > 0.0:
                seg *= target_rms / cur
            elif target_rms == 0.0:
                seg[:] = 0.0
        target = np.array([[10.0 ** (db / 20.0) for db in f["slice_rms_db"]]
                           for f in self.frames])
        recon = out[:n_win * N].reshape(n_win, N_SLICES, SLICE)
        r_rms = np.sqrt((recon ** 2).mean(axis=2))
        gain = np.ones_like(target)
        ok = (target >= SILENCE_RMS) & (r_rms >= SILENCE_RMS)
        gain[ok] = target[ok] / r_rms[ok]
        leak = (target < SILENCE_RMS) & (r_rms > target)
        gain[leak] = np.minimum(1.0, target[leak] / np.maximum(r_rms[leak], 1e-12))
        quiet = (target >= SILENCE_RMS) & (r_rms < SILENCE_RMS) & (r_rms > 0)
        gain[quiet] = np.minimum(32.0, target[quiet] / r_rms[quiet])
        gain = 1.0 + genes["envelope"] * (gain - 1.0)
        out = (recon * gain[:, :, None]).reshape(-1)
        peak = float(np.max(np.abs(out))) if out.size else 0.0
        if peak > 1.0:
            out *= 1.0 / peak
        return out


def write_wav(path, samples):
    data = samples.astype("<f4").tobytes()
    header = struct.pack("<4sI4s4sIHHIIHH4sI", b"RIFF", 36 + len(data), b"WAVE",
                         b"fmt ", 16, 3, 1, SAMPLE_RATE, SAMPLE_RATE * 4, 4, 32,
                         b"data", len(data))
    with open(path, "wb") as fh:
        fh.write(header)
        fh.write(data)


def pearson(a, b):
    a = np.array(a); b = np.array(b)
    da, db = a - a.mean(), b - b.mean()
    denom = math.sqrt(float((da ** 2).sum() * (db ** 2).sum()))
    return float((da * db).sum() / denom) if denom > 0 else 0.0


def score(orig, recon):
    """Parts as v1; D8 bars as penalty constraints."""
    orows, rrows = orig["picture"]["windows_db"], recon["picture"]["windows_db"]
    m = min(len(orows), len(rrows))
    picture = sum(1 for i in range(m) if pearson(orows[i], rrows[i]) >= 0.9) / m
    def bands(d):
        tl = d["timeline"]
        return {k: sum(w["bands"][k] for w in tl) / len(tl) for k in ("bass", "mid", "treble")}
    ob, rb = bands(orig), bands(recon)
    band_err = max(abs(ob[k] - rb[k]) for k in ob)
    band_score = max(0.0, 1.0 - band_err / 0.10)
    flat_o, flat_r = orig["timbre"]["median_flatness"], recon["timbre"]["median_flatness"]
    flat_score = max(0.0, 1.0 - abs(math.log(max(flat_r, 1e-6) / max(flat_o, 1e-6))))
    yin_o, yin_r = orig["melody"]["yin_frames"], recon["melody"]["yin_frames"]
    yin_score = max(0.0, 1.0 - abs(math.log((yin_r + 1) / (yin_o + 1))) / 2.0)
    on_o, on_r = orig["summary"]["onset_count"], recon["summary"]["onset_count"]
    onset_ratio = abs(on_r - on_o) / max(on_o, 1)
    onset_score = max(0.0, 1.0 - onset_ratio / 0.20)
    ow = [w["rms_db"] for w in orig["timeline"]]
    rw = [w["rms_db"] for w in recon["timeline"]]
    n = min(len(ow), len(rw))
    diffs = [ow[i] - rw[i] for i in range(n)]
    med = float(np.median(diffs))
    loud = sum(1 for d in diffs if abs(d - med) <= 0.5) / n
    parts = {"picture": picture, "bands": band_score, "flatness": flat_score,
             "yin": yin_score, "onsets": onset_score, "loudness": loud}
    penalty = 0.0
    if band_err > 0.05:
        penalty += (band_err - 0.05) * 10.0
    if onset_ratio > 0.05:
        penalty += (onset_ratio - 0.05) * 5.0
    if loud < 0.99:
        penalty += (0.99 - loud) * 5.0
    if len(orig["sections"]) != len(recon["sections"]):
        penalty += 0.25
    if picture < 0.60:
        penalty += (0.60 - picture) * 3.0
    parts["penalty"] = penalty
    total = sum(v for k, v in parts.items() if k != "penalty") + 2.0 * picture
    return total - penalty, parts


def evaluate(segments, genes, tmp):
    total, agg = 0.0, {}
    for decoder, orig in segments:
        samples = decoder.decode(genes)
        path = os.path.join(tmp, "attempt.wav")
        write_wav(path, samples)
        out = subprocess.run([sys.executable, TOOL, path], capture_output=True,
                             text=True, check=True)
        recon = json.loads(out.stdout)
        s, parts = score(orig, recon)
        total += s
        for k, v in parts.items():
            agg[k] = agg.get(k, 0.0) + v / len(segments)
    return total / len(segments), agg


def main():
    generations = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    pop_size = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    segments = []
    for path in SEGMENTS:
        orig = json.load(open(path))
        segments.append((Decoder(orig), orig))
    rng = np.random.default_rng(11)

    def random_genes():
        return {k: float(rng.uniform(lo, hi)) for k, (lo, hi) in GENES.items()}

    pop = [dict(V1_WINNER), dict(HAND_HARMONIC), dict(COHERENT)]
    while len(pop) < pop_size:
        pop.append(random_genes())

    with tempfile.TemporaryDirectory() as tmp:
        best = None
        for gen in range(generations):
            scored = []
            for genes in pop:
                s, parts = evaluate(segments, genes, tmp)
                scored.append((s, parts, genes))
            scored.sort(key=lambda x: -x[0])
            top = scored[0]
            print(f"generation {gen}: best {top[0]:.3f} picture {top[1]['picture']:.1%} "
                  f"flat {top[1]['flatness']:.2f} yin {top[1]['yin']:.2f} "
                  f"bands {top[1]['bands']:.2f} onsets {top[1]['onsets']:.2f} "
                  f"penalty {top[1]['penalty']:.2f}", flush=True)
            print("  genes " + " ".join(f"{k}={v:.3f}" for k, v in top[2].items()), flush=True)
            if best is None or top[0] > best[0]:
                best = top
            parents = [g for _, _, g in scored[:4]]
            new_pop = parents[:2]
            while len(new_pop) < pop_size:
                a = parents[rng.integers(0, len(parents))]
                b = parents[rng.integers(0, len(parents))]
                child = {}
                for k, (lo, hi) in GENES.items():
                    v = a[k] if rng.random() < 0.5 else b[k]
                    if rng.random() < 0.4:
                        v += rng.normal(0, 0.15 * (hi - lo))
                    child[k] = float(min(hi, max(lo, v)))
                new_pop.append(child)
            pop = new_pop
        print("\nWINNER score", round(best[0], 3), "parts",
              {k: round(v, 3) for k, v in best[1].items()}, flush=True)
        print("WINNER genes", {k: round(v, 4) for k, v in best[2].items()}, flush=True)
        json.dump({"score": best[0], "parts": best[1], "genes": best[2]},
                  open(os.path.join(BASE, "tinytunes-work", "attempt-winner-v3.json"), "w"),
                  indent=2)


if __name__ == "__main__":
    main()
