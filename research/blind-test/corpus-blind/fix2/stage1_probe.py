"""FIX2 stage 1: fresh sweep generation (seed 54) + confidence probe.

Sweep half ONLY. Holdout slots are never drawn, generated, or scored
here. No product code is edited; candidate confidence terms are
evaluated offline in this probe artifact only.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import statistics
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path.home() / "workspace/tinytunes-audio-perception"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "research/tools"))

import naming_route_fixtures as fx  # noqa: E402  (v2 recipes/helpers)
from ministries.measure import naming_features  # noqa: E402
from ministries.naming import _compete, name_from_features  # noqa: E402

SR = fx.SR
MANIFEST_BYTES = (HERE / "MANIFEST.json").read_bytes()
MANIFEST = json.loads(MANIFEST_BYTES)
OWNER_SEED = "54"
HALF = "sweep"


def slot_rng(family: str, slot: int, draw_index: int):
    digest = hashlib.sha256(
        MANIFEST_BYTES + OWNER_SEED.encode() + family.encode()
        + HALF.encode() + str(slot).encode()
        + str(draw_index).encode()).digest()
    return random.Random(int.from_bytes(digest, "big")), digest.hex()


# --- synthesis: v2 recipes, mechanism value drawn first and applied ---

def pitched_calls(rng, dur, shape, mech):
    n = int(dur * SR); out = [0.0] * n
    t = rng.uniform(0.0, 0.4)
    while t < dur - 0.2:
        cdur = mech  # mechanism: call duration (all shapes)
        if shape == "short_bark_caw":
            f0 = rng.uniform(140, 320); gap = rng.uniform(0.25, 0.9)
            amps = [1.0, 0.7, 0.9, 0.6, 0.35, 0.2]
        elif shape == "frog_croak":
            f0 = rng.uniform(85, 150); gap = rng.uniform(0.15, 0.5)
            amps = [1.0, 0.8, 0.5, 0.3, 0.15]
        else:
            f0 = rng.uniform(250, 750); gap = rng.uniform(0.15, 0.9)
            peak_h = rng.randint(2, 5)
            amps = [0.55, 0.5, 0.45, 0.4, 0.3, 0.2, 0.12]
            amps[peak_h] = rng.uniform(1.2, 2.2)
        m = int(cdur * SR)
        glide = rng.uniform(-0.25, 0.35)
        seg = fx._harmonic(m, lambda tt, f0=f0, g=glide, d=cdur:
                           f0 * (1 + g * tt / max(d, 1e-6)), amps)
        env = fx._env_call(m)
        breath = fx._lowpass(fx._noise(rng, m), 0.25)
        seg = [(s * e + 0.06 * b * e) for s, e, b in zip(seg, env, breath)]
        if shape == "frog_croak":
            seg = [s * (0.55 + 0.45 * math.sin(2 * math.pi * 28 * i / SR))
                   for i, s in enumerate(seg)]
        fx._add(out, seg, int(t * SR))
        t += cdur + gap
    return fx._norm(out)


def drum_hits(rng, dur, shape, mech):
    n = int(dur * SR); out = [0.0] * n
    rate = mech; t = 0.05
    while t < dur - 0.1:
        if shape == "click_train":
            m = int(rng.uniform(0.01, 0.03) * SR)
            seg = [v * math.exp(-i / (0.004 * SR)) for i, v in
                   enumerate(fx._lowpass(fx._highpass(fx._noise(rng, m), 0.05), 0.15))]
        else:
            f0 = rng.uniform(70, 200); tau = rng.uniform(0.05, 0.18)
            m = int(min(0.6, tau * 5) * SR)
            seg = [math.sin(2 * math.pi * f0 * i / SR - 1.5 * i / m)
                   * math.exp(-i / (tau * SR))
                   + 0.5 * math.sin(2 * math.pi * f0 * 2.76 * i / SR)
                   * math.exp(-i / (tau * 0.4 * SR)) for i in range(m)]
            click = fx._highpass(fx._noise(rng, int(0.01 * SR)), 0.4)
            fx._add(seg, [0.7 * c for c in click], 0)
        fx._add(out, seg, int(t * SR))
        t += rng.uniform(0.6, 1.4) / rate
    return fx._norm(out)


def motor_hum(rng, dur, shape, mech):
    n = int(dur * SR); f0 = mech
    amps = [1.0 / (k + 1) ** rng.uniform(0.7, 1.3) for k in range(10)]
    hum = fx._harmonic(n, lambda tt: f0, amps)
    bed = fx._lowpass(fx._noise(rng, n), rng.uniform(0.05, 0.2))
    if shape == "steady_hum":
        am_depth = rng.uniform(0.0, 0.03); bed_gain = rng.uniform(0.15, 0.35)
    elif shape == "am_hum":
        am_depth = rng.uniform(0.08, 0.15); bed_gain = rng.uniform(0.15, 0.5)
    else:  # noise_heavy_hum
        am_depth = rng.uniform(0.0, 0.15); bed_gain = rng.uniform(0.4, 0.5)
    am_rate = rng.uniform(0.5, 2.0)
    out = [(0.8 * h + bed_gain * b)
           * (1 - am_depth + am_depth * math.sin(2 * math.pi * am_rate * i / SR))
           for i, (h, b) in enumerate(zip(hum, bed))]
    return fx._norm(out)


def sustained_voice(rng, dur, shape, mech, f0_override=None):
    n = int(dur * SR); f0 = f0_override if f0_override else mech
    vib_cents = rng.uniform(25, 90); vib_rate = rng.uniform(4, 6)
    phrase = rng.uniform(0.05, 0.2)
    peak_h = rng.randint(2, 6)
    amps = [0.6, 0.55, 0.5, 0.42, 0.32, 0.22, 0.14, 0.08]
    amps[peak_h] = rng.uniform(1.3, 2.4)

    def f0_fn(tt):
        cents = vib_cents * math.sin(2 * math.pi * vib_rate * tt) \
            + 120 * phrase * math.sin(2 * math.pi * 0.23 * tt)
        return f0 * 2 ** (cents / 1200)
    tone = fx._harmonic(n, f0_fn, amps)
    if shape == "syllabic_voice":
        syl_rate = rng.uniform(1.8, 4.0); syl_depth = rng.uniform(0.5, 0.7)
        breath_gain = 0.05
    elif shape == "breathy_voice":
        syl_rate = rng.uniform(1.8, 4.0); syl_depth = rng.uniform(0.3, 0.5)
        breath_gain = 0.15
    else:
        syl_rate = rng.uniform(1.8, 4.0); syl_depth = rng.uniform(0.3, 0.7)
        breath_gain = 0.05
    breath = fx._lowpass(fx._noise(rng, n), 0.3)
    out = []
    for i, s in enumerate(tone):
        tt = i / SR
        gate = 0.05 if tt % 4.5 > 3.9 else 1.0
        am = 1 - syl_depth / 2 + syl_depth / 2 * math.sin(
            2 * math.pi * syl_rate * tt)
        out.append((s + breath_gain * breath[i]) * am * gate)
    return fx._norm(out)


def rumble(rng, dur, shape, mech):
    n = int(dur * SR); out = [0.0] * n
    if shape == "low_partial_residue":
        rate = rng.uniform(7, 15)
        bed = fx._lowpass(fx._noise(rng, n), 0.04)
        out = [(b * (0.2 + 0.8 * max(0.0, math.sin(
            2 * math.pi * rate * i / SR)) ** 4)
            + 0.5 * math.sin(2 * math.pi * mech * i / SR)
            * max(0.0, math.sin(2 * math.pi * rate * i / SR)) ** 2)
            for i, b in enumerate(bed)]
        return fx._norm(out)
    f0 = mech
    amps = [1.0, 0.8, 0.55, 0.4, 0.28, 0.18, 0.1]
    tone = fx._harmonic(n, lambda tt: f0 * (1 + 0.02 * math.sin(
        2 * math.pi * 0.4 * tt)), amps)
    bed = fx._lowpass(fx._noise(rng, n), 0.06)
    out = [0.9 * a + 0.45 * b for a, b in zip(tone, bed)]
    t = 0.1; rate = rng.uniform(1.5, 4.0)
    while t < dur - 0.1:
        m = int(0.05 * SR)
        seg = [v * math.exp(-i / (0.012 * SR))
               for i, v in enumerate(fx._lowpass(fx._noise(rng, m), 0.3))]
        fx._add(out, seg, int(t * SR))
        t += rng.uniform(0.7, 1.3) / rate
    return fx._norm(out)


def tonal_high(rng, dur, shape, mech):
    n = int(dur * SR); out = [0.0] * n; f0 = mech
    if shape == "chirp_train":
        t = 0.0
        while t < dur:
            m = int(rng.uniform(0.05, 0.2) * SR)
            seg = [math.sin(2 * math.pi * f0 * i / SR)
                   * (0.6 + 0.4 * math.sin(2 * math.pi * 30 * i / SR))
                   for i in range(m)]
            fx._add(out, seg, int(t * SR))
            t += rng.uniform(0.15, 0.6)
        return fx._norm(out)
    if shape == "alarm_beeps":
        t = 0.1
        while t < dur - 0.3:
            m = int(rng.uniform(0.15, 0.4) * SR)
            seg = [math.sin(2 * math.pi * f0 * i / SR)
                   + 0.3 * math.sin(2 * math.pi * f0 * 2 * i / SR)
                   for i in range(m)]
            env = fx._env_call(m, 0.01, 0.02)
            fx._add(out, [s * e for s, e in zip(seg, env)], int(t * SR))
            t += rng.uniform(0.35, 0.7)
        return fx._norm(out)
    if shape == "bells":
        t = 0.1
        while t < dur - 0.5:
            m = int(rng.uniform(0.8, 1.8) * SR)
            seg = [sum(a * math.sin(2 * math.pi * f0 * r * i / SR)
                       * math.exp(-i / (tau * SR))
                       for r, a, tau in [(1, 1, 0.5), (2.02, 0.6, 0.35),
                                         (2.74, 0.4, 0.22), (3.76, 0.25, 0.14)])
                   for i in range(m)]
            fx._add(out, seg, int(t * SR))
            t += rng.uniform(1.2, 2.6)
        return fx._norm(out)
    # horn_dual_tone
    t = rng.uniform(0.5, 1.5)
    while t < dur - 0.8:
        m = int(rng.uniform(0.7, 1.6) * SR)
        seg = [math.sin(2 * math.pi * f0 * i / SR)
               + 0.7 * math.sin(2 * math.pi * f0 * 1.26 * i / SR)
               + 0.3 * math.sin(2 * math.pi * f0 * 2 * i / SR)
               for i in range(m)]
        env = fx._env_call(m, 0.04, 0.06)
        fx._add(out, [s * e for s, e in zip(seg, env)], int(t * SR))
        t += rng.uniform(2.0, 4.0)
    return fx._norm(out)


def noise_pops(rng, dur, shape, mech, peak=0.7):
    n = int(dur * SR)
    bed = fx._lowpass(fx._noise(rng, n), rng.uniform(0.1, 0.5))
    out = [0.55 * b for b in bed]
    t = 0.0; rate = mech
    amp_lo, amp_hi = (0.8, 1.1) if shape == "dense_pops" else (0.4, 1.1)
    while t < dur:
        m = int(rng.uniform(0.005, 0.03) * SR)
        seg = [v * math.exp(-i / (0.005 * SR))
               for i, v in enumerate(fx._noise(rng, m))]
        fx._add(out, [rng.uniform(amp_lo, amp_hi) * s for s in seg],
                int(t * SR))
        t += rng.uniform(0.3, 1.7) / rate
    return fx._norm(out, peak=peak)


def clap_trains(rng, dur, shape, mech):
    n = int(dur * SR); out = [0.0] * n
    if shape == "boom_crackle_clap":
        # sweep boom env_cv target 1.0-1.3 (generator spec): more
        # frequent booms, longer decay than v2 boom variant.
        t = 0.3
        while t < dur - 0.5:
            m = int(rng.uniform(0.6, 1.1) * SR)
            tau = rng.uniform(0.25, 0.4)
            seg = [v * math.exp(-i / (tau * SR))
                   for i, v in enumerate(fx._lowpass(fx._noise(rng, m), 0.15))]
            fx._add(out, seg, int(t * SR))
            for _ in range(rng.randint(6, 20)):
                cm = int(0.01 * SR)
                cseg = [v * math.exp(-i / (0.003 * SR))
                        for i, v in enumerate(fx._noise(rng, cm))]
                fx._add(out, [0.4 * s for s in cseg],
                        int((t + rng.uniform(0.1, 0.8)) * SR))
            t += rng.uniform(0.7, 1.1)
        return fx._norm(out)
    # slow_regular_clap: regular interval, jitter <=10% (spec)
    rate = mech; t = 0.05
    while t < dur - 0.1:
        m = int(rng.uniform(0.04, 0.12) * SR)
        burst = fx._lowpass(fx._highpass(fx._noise(rng, m), 0.05), 0.12)
        seg = [v * math.exp(-i / (0.02 * SR)) *
               (1 + 0.6 * math.sin(2 * math.pi * 90 * i / SR))
               for i, v in enumerate(burst)]
        fx._add(out, seg, int(t * SR))
        t += rng.uniform(0.95, 1.05) / rate
    return fx._norm(out)


def padded_noise(rng, dur, shape, mech):
    n = int(dur * SR)
    bed = fx._lowpass(fx._noise(rng, n), rng.uniform(0.15, 0.45))
    duty = mech
    out = [0.0] * n
    start = int(n * (1 - duty) / 2); end = start + int(n * duty)
    for i in range(start, end):
        swell = (0.6 + 0.4 * math.sin(2 * math.pi * 0.35 * i / SR)
                 if shape == "swell_bed" else 1.0)
        edge = min(1.0, (i - start) / (0.3 * SR), (end - i) / (0.3 * SR))
        out[i] = bed[i] * swell * max(0.0, edge)
    return fx._norm(out)


def true_sparse(rng, dur, shape, mech):
    n = int(dur * SR); out = [0.0] * n
    t = rng.uniform(0.2, 0.8)
    while t < dur - 0.3:
        if shape == "isolated_click":
            m = int(0.02 * SR)
            seg = [v * math.exp(-i / (0.004 * SR))
                   for i, v in enumerate(fx._noise(rng, m))]
        elif shape == "isolated_tone_ping":
            f0 = rng.uniform(300, 900); m = int(rng.uniform(0.1, 0.3) * SR)
            seg = [math.sin(2 * math.pi * f0 * i / SR)
                   * math.exp(-i / (0.08 * SR)) for i in range(m)]
        else:
            f0 = rng.uniform(70, 140); m = int(0.25 * SR)
            seg = [math.sin(2 * math.pi * f0 * i / SR)
                   * math.exp(-i / (0.06 * SR)) for i in range(m)]
        fx._add(out, seg, int(t * SR))
        t += mech * rng.uniform(0.9, 1.1)
    return fx._norm(out)


def quiet_eventful_noise(rng, dur, shape, mech):
    # mechanism = peak amplitude; pop rate secondary in v2 range
    rate = rng.uniform(2, 14)
    inner_shape = "dense_pops" if shape == "quiet_dense_pops" else "bed_pops"
    return noise_pops(rng, dur, inner_shape, rate, peak=mech)


def true_mixed(rng, dur, shape, mech):
    n = int(dur * SR)
    # voice component f0 secondary in v2 range; pad base = mechanism
    voice = sustained_voice(rng, dur, "vibrato_voice", None,
                            f0_override=rng.uniform(105, 320))
    if shape == "layered_bass_chord_hats":
        bass_f = mech / 4.0
        bass = fx._harmonic(n, lambda tt: bass_f, [1.0, 0.6, 0.3, 0.15])
        chord = [0.0] * n
        for mult in (4.0, 5.04, 6.0):
            part = fx._harmonic(n, lambda tt, m=mult: bass_f * m,
                                [0.5, 0.25, 0.1])
            chord = [a + b for a, b in zip(chord, part)]
        out = [0.8 * a + 0.5 * b for a, b in zip(bass, chord)]
        t = 0.0
        while t < dur:
            m = int(0.03 * SR)
            seg = [v * math.exp(-i / (0.008 * SR)) for i, v in
                   enumerate(fx._highpass(fx._noise(rng, m), 0.5))]
            fx._add(out, [0.35 * s for s in seg], int(t * SR))
            t += rng.uniform(0.22, 0.3)
        return fx._norm(out)
    pad = [0.0] * n
    base = mech
    for mult in (1.0, 1.5, 2.0, 2.52):
        part = fx._harmonic(n, lambda tt, m=mult: base * m,
                            [0.45, 0.2, 0.08])
        pad = [a + b for a, b in zip(pad, part)]
    out = [0.75 * v + 0.55 * p for v, p in zip(voice, pad)]
    t = 0.2
    while t < dur:
        m = int(0.05 * SR)
        seg = [v * math.exp(-i / (0.015 * SR))
               for i, v in enumerate(fx._lowpass(fx._noise(rng, m), 0.5))]
        fx._add(out, [1.2 * s for s in seg], int(t * SR))
        t += rng.uniform(0.45, 0.6)
    return fx._norm(out)


SYNTH = {
    "pitched_calls": pitched_calls, "drum_hits": drum_hits,
    "motor_hum": motor_hum, "sustained_voice": sustained_voice,
    "rumble": rumble, "tonal_high": tonal_high,
    "noise_pops": noise_pops, "clap_trains": clap_trains,
    "padded_noise": padded_noise, "true_sparse": true_sparse,
    "quiet_eventful_noise": quiet_eventful_noise,
    "true_mixed": true_mixed,
}


def technical_failure(samples):
    if any(not math.isfinite(v) for v in samples):
        return "NaN/Inf sample"
    peak = max((abs(v) for v in samples), default=0.0)
    if peak > 0.98:
        return "peak >0.98"
    rms = math.sqrt(sum(v * v for v in samples) / max(1, len(samples)))
    if rms <= 0 or 20 * math.log10(rms) < -60:
        return "RMS <-60 dBFS"
    return None


def one_slot(job):
    fam, slot = job
    shape = fam["shapes_per_half"][slot]
    durations = fam["duration_multiset_sec_each_half"]
    dur = durations[(slot + fam["shape_duration_rotation_offset"]) % 4]
    lo, hi = fam["sweep_range"]
    exclusions = []
    for draw_index in (0, 1):
        rng, digest = slot_rng(fam["family"], slot, draw_index)
        mech = rng.uniform(lo, hi)  # mechanism drawn first (spec)
        samples = SYNTH[fam["family"]](rng, dur, shape, mech)
        fail = technical_failure(samples)
        if fail is None:
            break
        exclusions.append({"draw_index": draw_index, "criterion": fail})
    else:
        return {"family": fam["family"], "slot": slot, "shape": shape,
                "duration_sec": dur, "mechanism_value": mech,
                "seed_digest": digest, "exclusions": exclusions,
                "technical_miss": True,
                "expected": fam["expected_labels_by_shape"][shape]}
    feats = naming_features(samples)
    named = name_from_features(feats)
    win, win_score, run, run_score, margin = _compete(feats)
    return {
        "family": fam["family"], "slot": slot, "shape": shape,
        "duration_sec": dur, "mechanism_dimension":
            fam["mechanism_dimension"], "mechanism_value": round(mech, 6),
        "seed_digest": digest, "draw_index": draw_index,
        "exclusions": exclusions, "technical_miss": False,
        "expected": fam["expected_labels_by_shape"][shape],
        "name": named["name"],
        "ok": named["name"] in fam["expected_labels_by_shape"][shape],
        "confidence_current": named["confidence"]["confidence"],
        "winner_route": win, "winner_score": win_score,
        "runner_route": run, "runner_score": run_score,
        "margin": margin, "features": feats,
    }


# --- offline candidate confidence (probe only, no code edit) ---

NEW_CAPS = [
    {"id": "N1", "winner": "sparse",
     "condition": "onset_regularity>0.60 and syllabic_share>0.40",
     "cap": 0.70,
     "contradiction": "regular syllabic hit evidence under sparse winner"},
    {"id": "N2", "winner": "percussive",
     "condition": "pitch_presence>0.70 and partial_frac>0.80",
     "cap": 0.70,
     "contradiction": "pitched harmonic body in every frame under hits winner"},
]


def candidate_conf(row, a, b, c):
    if row.get("technical_miss"):
        return 0.60
    name = row["name"]
    if name == "mixed sound, texture only":
        return 0.50
    # hard-gate names keep current confidence (not route competition)
    if row["winner_score"] < 0.35:
        return row["confidence_current"]
    f = row["features"]; win = row["winner_route"]
    conf = a + b * row["winner_score"] + c * row["margin"]
    if row["margin"] < 0.02:
        conf = min(conf, 0.60)
    # existing six caps C1-C6, values as in naming.py
    if win == "percussive":
        if (f.get("vt_formant", 0) > 0.30
                and f.get("syllabic_share", 0) > 0.50
                and f.get("pitch_presence", 0) > 0.40):
            conf = min(conf, 0.70)
        if ((f.get("bands") or {}).get("bass", 0) > 0.70
                and (f.get("centroid_hz") or 9999) < 200):
            conf = min(conf, 0.65)
        if (f.get("active_quiet_fraction", 1) < 0.02
                and f.get("env_cv", 9) < 0.70
                and f.get("quiet_fraction", 1) < 0.02):
            conf = min(conf, 0.65)
    if win == "pad" and f.get("onset_rate_per_sec", 0) > 2.0:
        conf = min(conf, 0.65)
    if win in ("voice", "voice_range") \
            and f.get("onset_rate_per_sec", 0) > 8.0:
        conf = min(conf, 0.65)
    if win == "bass" and f.get("partial_frac", 1) < 0.55:
        conf = min(conf, 0.62)
    # new caps N1/N2
    if win == "sparse" and f.get("onset_regularity", 0) > 0.60 \
            and f.get("syllabic_share", 0) > 0.40:
        conf = min(conf, 0.70)
    if win == "percussive" and f.get("pitch_presence", 0) > 0.70 \
            and f.get("partial_frac", 0) > 0.80:
        conf = min(conf, 0.70)
    return round(max(0.60, min(0.95, conf)), 2)


def stats(rows, confs):
    match = [c for r, c in zip(rows, confs) if r.get("ok")]
    miss = [c for r, c in zip(rows, confs) if not r.get("ok")]
    mean = lambda xs: round(sum(xs) / len(xs), 4) if xs else None
    return {
        "n": len(rows), "matches": len(match), "misses": len(miss),
        "mean_match_conf": mean(match), "mean_miss_conf": mean(miss),
        "gap": (round(mean(match) - mean(miss), 4)
                if match and miss else None),
        "max_miss_conf": max(miss) if miss else None,
        "high_conf_misses": sum(1 for c in miss if c >= 0.75),
        "matches_ge_075": sum(1 for c in match if c >= 0.75),
        "clamp_share": (round(sum(1 for c in match if c == 0.95)
                              / len(match), 4) if match else None),
        "floor_share": (round(sum(1 for c in match if c == 0.60)
                              / len(match), 4) if match else None),
        "near_tie_share_matches": (
            round(sum(1 for r in rows if r.get("ok")
                      and r.get("margin", 9) < 0.02) / len(match), 4)
            if match else None),
    }


def gate_a(s):
    """Probe gate (a): sweep misses >=3."""
    return bool(s["misses"] >= 3 and s["max_miss_conf"] <= 0.70
                and s["gap"] is not None and s["gap"] >= 0.15
                and s["mean_match_conf"] >= 0.70
                and s["matches_ge_075"] * 2 >= s["matches"]
                and s["clamp_share"] <= 0.50
                and s["floor_share"] <= 0.25)


def tune(rows):
    """Grid a,b,c (0.05 steps); feasible-first, then max gap."""
    best = None
    for ai in range(1, 9):
        a = ai * 0.05
        for bi in range(6, 16):
            b = bi * 0.05
            for ci in range(0, 14):
                c = ci * 0.05
                confs = [candidate_conf(r, a, b, c) for r in rows]
                s = stats(rows, confs)
                feasible = gate_a(s) if s["misses"] >= 3 else bool(
                    s["mean_match_conf"] and s["mean_match_conf"] >= 0.70
                    and s["matches_ge_075"] * 2 >= s["matches"]
                    and s["clamp_share"] <= 0.50
                    and s["floor_share"] <= 0.25
                    and (s["max_miss_conf"] is None
                         or s["max_miss_conf"] <= 0.70))
                key = (feasible, s["gap"] if s["gap"] is not None else -9,
                       s["mean_match_conf"] or 0)
                if best is None or key > best[0]:
                    best = (key, {"a": round(a, 2), "b": round(b, 2),
                                  "c": round(c, 2)}, s)
    return best[1], best[2]


def main():
    jobs = [(fam, slot) for fam in MANIFEST["families"]
            for slot in range(4)]
    with Pool(4) as pool:
        rows = pool.map(one_slot, jobs)
    rows.sort(key=lambda r: (r["family"], r["slot"]))

    current = stats(rows, [r.get("confidence_current", 0.60)
                           for r in rows])
    coeff, cand_stats = tune(rows)
    cand_confs = [candidate_conf(r, coeff["a"], coeff["b"], coeff["c"])
                  for r in rows]
    for r, cc in zip(rows, cand_confs):
        r["confidence_candidate"] = cc

    misses = current["misses"]
    lofo = None
    if misses >= 3:
        verdict = "GO" if gate_a(cand_stats) else "NO-GO"
        gate_used = "a (sweep misses >=3)"
    else:
        gate_used = "b (LOFO pooled, sweep misses <3)"
        pooled_rows, pooled_confs, per_family = [], [], {}
        for fam in MANIFEST["families"]:
            name = fam["family"]
            train = [r for r in rows if r["family"] != name]
            test = [r for r in rows if r["family"] == name]
            fcoeff, _ = tune(train)
            confs = [candidate_conf(r, fcoeff["a"], fcoeff["b"],
                                    fcoeff["c"]) for r in test]
            pooled_rows.extend(test); pooled_confs.extend(confs)
            per_family[name] = {"coeff": fcoeff,
                                "stats": stats(test, confs)}
        pooled = stats(pooled_rows, pooled_confs)
        lofo = {"pooled": pooled, "per_family": per_family}
        if pooled["misses"] < 3:
            verdict = "INCONCLUSIVE"
        else:
            ok = (pooled["gap"] is not None and pooled["gap"] >= 0.10
                  and pooled["mean_match_conf"] >= 0.70
                  and pooled["matches_ge_075"] * 2 >= pooled["matches"]
                  and pooled["clamp_share"] <= 0.50
                  and pooled["floor_share"] <= 0.25)
            verdict = "GO" if ok else "NO-GO"

    per_family = {}
    for fam in MANIFEST["families"]:
        fr = [r for r in rows if r["family"] == fam["family"]]
        per_family[fam["family"]] = {
            "ok": sum(1 for r in fr if r.get("ok")), "n": len(fr),
            "current": stats(fr, [r.get("confidence_current", 0.60)
                                  for r in fr]),
            "candidate": stats(fr, [r["confidence_candidate"]
                                    for r in fr]),
        }
    clap = [r for r in rows if r["family"] == "clap_trains"]
    confusion = Counter((r["family"], r.get("name"), bool(r.get("ok")))
                        for r in rows)

    drawn = [{"family": r["family"], "slot": r["slot"],
              "shape": r["shape"], "duration_sec": r["duration_sec"],
              "mechanism_value": r["mechanism_value"],
              "seed_digest": r["seed_digest"],
              "draw_index": r.get("draw_index"),
              "exclusions": r["exclusions"]} for r in rows]
    drawn_hash = hashlib.sha256(json.dumps(
        drawn, sort_keys=True).encode()).hexdigest()

    result = {
        "stage": 1, "owner_seed": 54, "half": "sweep",
        "manifest_sha256": hashlib.sha256(MANIFEST_BYTES).hexdigest(),
        "drawn_parameters_sha256": drawn_hash,
        "drawn_parameters": drawn,
        "verdict": verdict, "gate_used": gate_used,
        "candidate_formula": {
            "form": "clamp(a + b*winner_score + c*margin, 0.60, 0.95), "
                    "near-tie cap 0.60, existing caps C1-C6 + new N1/N2",
            "coeff": coeff, "new_caps": NEW_CAPS,
            "note": "offline probe only; no product code edited"},
        "current_v2_stats": current,
        "candidate_stats": cand_stats,
        "lofo": lofo,
        "per_family": per_family,
        "clap_rows": [{k: r.get(k) for k in (
            "slot", "shape", "duration_sec", "mechanism_value", "name",
            "ok", "confidence_current", "confidence_candidate",
            "winner_route", "winner_score", "runner_route", "margin")}
            | {"env_cv": r["features"].get("env_cv"),
               "onset_regularity": r["features"].get("onset_regularity"),
               "syllabic_share": r["features"].get("syllabic_share"),
               "onset_rate": r["features"].get("onset_rate_per_sec")}
            for r in clap],
        "confusion": [{"family": k[0], "name": k[1], "ok": k[2],
                       "count": v} for k, v in sorted(
                           confusion.items(), key=lambda kv: str(kv[0]))],
        "rows": [{k: v for k, v in r.items() if k != "features"}
                 | {"features": r.get("features")} for r in rows],
    }
    out = HERE / "stage1-results.json"
    out.write_text(json.dumps(result, indent=1, sort_keys=True))
    print(json.dumps({k: result[k] for k in (
        "verdict", "gate_used", "drawn_parameters_sha256",
        "candidate_formula", "current_v2_stats", "candidate_stats")},
        indent=1))
    if lofo:
        print("LOFO pooled:", json.dumps(lofo["pooled"]))
    for fam, pf in per_family.items():
        print(f"{fam}: {pf['ok']}/{pf['n']}")
    for r in rows:
        if not r.get("ok"):
            print(f"MISS {r['family']} slot{r['slot']} {r['shape']} "
                  f"mech={r['mechanism_value']} -> {r.get('name')} "
                  f"cur={r.get('confidence_current')} "
                  f"cand={r['confidence_candidate']}")
    print("results:", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
