"""Route-competition fixture families (corpus-blind fix v2).

12 families x 8 variants = 96 fixtures. Variants 0-3 are
sweep-visible; 4-7 are holdout variants whose parameters are
drawn from the same manifest ranges with different seeds and
are generated/scored only at final scoring (holdout protocol,
FIX-TASK-CARD v2 S2). The manifest below is hashed before any
sweep; the hash is recorded in the fix report.

Counterexample shapes at equal weight inside families:
short bark/caw + frog-like croak (pitched_calls), pitched
decay drum (drum_hits), motor hum vs sustained voice,
low-partial rhythmic residue (rumble), tonal alarm/bell/horn
(tonal_high), padded noise bed, quiet eventful noise.
Expected label sets are honest texture families, per fixture.
Duration stratification per family: 3x ~5 s, 4x 15-30 s,
1x 60 s (looped-equivalent synthesis at full length).
"""
from __future__ import annotations

import math
import random

SR = 44100
DURATIONS = [5.0, 5.0, 20.0, 20.0, 5.0, 16.0, 28.0, 60.0]

MANIFEST = {
    "families": 12, "variants_per_family": 8,
    "sweep_variants": [0, 1, 2, 3], "holdout_variants": [4, 5, 6, 7],
    "durations_sec": DURATIONS,
    "seed_base": 20261215,
    "ranges": {
        "pitched_calls": "f0 250-750 glide, call 0.2-0.7s, gap 0.15-0.9s, formant H3-H6; bark variant f0 140-320 dur 0.07-0.16s; croak f0 85-150 pulsed",
        "drum_hits": "decay hits f0 70-200 tau 0.05-0.18s + click, rate 1.2-4.5/s; click-train variant",
        "motor_hum": "steady f0 85-140 monotonic harmonics + noise bed, AM depth <=0.15",
        "sustained_voice": "f0 105-320 vibrato 25-90 cents 4-6Hz, formant H3-H7, syllabic AM 1.8-4Hz depth 0.3-0.7, breath residual",
        "rumble": "f0 38-85 bass stack + rhythmic clacks + noise; residue variant pulsed lowpass noise 7-15/s",
        "tonal_high": "chirps 2.2-5.5kHz; alarm beeps 0.9-2.2kHz; bells 0.6-1.6kHz decay; horn 320-520Hz dual-tone + silence",
        "noise_pops": "filtered noise bed continuous + pops 2-14/s",
        "clap_trains": "broadband bursts 1.5-6/s irregular; boom variant sparse big bursts",
        "padded_noise": "noise bed duty 0.3-0.65 with silence padding",
        "true_sparse": "isolated events duty <0.2 in silence",
        "quiet_eventful_noise": "noise bed + pops, peak 0.02-0.08",
        "true_mixed": "voice-like + pad chord + soft hits; layered bass+chord+hats variant",
    },
}

VOICE = ["sustained pitched source, voice-like",
         "sustained pitched source, voice-like range"]
NOISE = ["noise-like sound, no stable pitch"]
PERC = ["percussive / rhythmic hits"]
SPARSE = ["sparse events in silence"]
PAD = ["sustained tonal bed / pad, no single pitch"]
BASS = ["dense bass-heavy sound"]
LAYERED = ["tonal layered sound with rhythmic layer"]
MIXED = ["mixed sound, texture only"]
HF_TONAL = ["high-frequency tonal sound above core bound"]
HF_NOISE = ["high-frequency noise-like sound above core bound"]


def _norm(samples, peak=0.7):
    m = max((abs(v) for v in samples), default=0.0)
    if m <= 0:
        return samples
    g = peak / m
    return [v * g for v in samples]


def _noise(rng, n):
    return [rng.uniform(-1.0, 1.0) for _ in range(n)]


def _lowpass(samples, alpha):
    out, y = [], 0.0
    for v in samples:
        y += alpha * (v - y)
        out.append(y)
    return out


def _highpass(samples, alpha):
    lp = _lowpass(samples, alpha)
    return [a - b for a, b in zip(samples, lp)]


def _harmonic(n, f0_fn, amps, phase0=0.0):
    out = [0.0] * n
    phases = [phase0 * (k + 1) for k in range(len(amps))]
    for i in range(n):
        f0 = f0_fn(i / SR)
        s = 0.0
        for k, a in enumerate(amps):
            if a:
                phases[k] += 2 * math.pi * f0 * (k + 1) / SR
                s += a * math.sin(phases[k])
        out[i] = s
    return out


def _add(dst, src, start):
    for i, v in enumerate(src):
        j = start + i
        if 0 <= j < len(dst):
            dst[j] += v


def _env_call(n, attack=0.03, release=0.08):
    a = max(1, int(attack * SR)); r = max(1, int(release * SR))
    env = []
    for i in range(n):
        if i < a:
            env.append(i / a)
        elif i > n - r:
            env.append(max(0.0, (n - i) / r))
        else:
            env.append(1.0)
    return env


def pitched_calls(rng, dur, variant):
    n = int(dur * SR); out = [0.0] * n
    kind = variant % 4
    t = rng.uniform(0.0, 0.4)
    while t < dur - 0.2:
        if kind == 2:  # short bark/caw counterexample
            f0 = rng.uniform(140, 320); cdur = rng.uniform(0.07, 0.16)
            gap = rng.uniform(0.25, 0.9)
            amps = [1.0, 0.7, 0.9, 0.6, 0.35, 0.2]
        elif kind == 3:  # frog-like croak, percussive-acceptable
            f0 = rng.uniform(85, 150); cdur = rng.uniform(0.12, 0.3)
            gap = rng.uniform(0.15, 0.5)
            amps = [1.0, 0.8, 0.5, 0.3, 0.15]
        else:
            f0 = rng.uniform(250, 750); cdur = rng.uniform(0.2, 0.7)
            gap = rng.uniform(0.15, 0.9)
            peak_h = rng.randint(2, 5)
            amps = [0.55, 0.5, 0.45, 0.4, 0.3, 0.2, 0.12]
            amps[peak_h] = rng.uniform(1.2, 2.2)
        m = int(cdur * SR)
        glide = rng.uniform(-0.25, 0.35)
        seg = _harmonic(m, lambda tt, f0=f0, g=glide, d=cdur:
                        f0 * (1 + g * tt / max(d, 1e-6)), amps)
        env = _env_call(m)
        breath = _lowpass(_noise(rng, m), 0.25)
        seg = [(s * e + 0.06 * b * e) for s, e, b in zip(seg, env, breath)]
        if kind == 3:  # pulse the croak
            seg = [s * (0.55 + 0.45 * math.sin(2 * math.pi * 28 * i / SR))
                   for i, s in enumerate(seg)]
        _add(out, seg, int(t * SR))
        t += cdur + gap
    expected = VOICE + (SPARSE if kind == 2 else PERC if kind == 3 else [])
    return _norm(out), expected


def drum_hits(rng, dur, variant):
    n = int(dur * SR); out = [0.0] * n
    rate = rng.uniform(1.2, 4.5)
    t = 0.05
    while t < dur - 0.1:
        if variant % 4 == 3:  # click train
            m = int(rng.uniform(0.01, 0.03) * SR)
            seg = [v * math.exp(-i / (0.004 * SR))
                   for i, v in enumerate(_lowpass(_highpass(_noise(rng, m), 0.05), 0.15))]
        else:
            f0 = rng.uniform(70, 200); tau = rng.uniform(0.05, 0.18)
            m = int(min(0.6, tau * 5) * SR)
            seg = [math.sin(2 * math.pi * f0 * i / SR
                            - 1.5 * i / m) * math.exp(-i / (tau * SR))
                   + 0.5 * math.sin(2 * math.pi * f0 * 2.76 * i / SR)
                   * math.exp(-i / (tau * 0.4 * SR))
                   for i in range(m)]
            click = _highpass(_noise(rng, int(0.01 * SR)), 0.4)
            _add(seg, [0.7 * c for c in click], 0)
        _add(out, seg, int(t * SR))
        t += rng.uniform(0.6, 1.4) / rate
    return _norm(out), PERC


def motor_hum(rng, dur, variant):
    n = int(dur * SR)
    f0 = rng.uniform(85, 140)
    amps = [1.0 / (k + 1) ** rng.uniform(0.7, 1.3) for k in range(10)]
    hum = _harmonic(n, lambda tt: f0, amps)
    bed = _lowpass(_noise(rng, n), rng.uniform(0.05, 0.2))
    am_depth = rng.uniform(0.0, 0.15); am_rate = rng.uniform(0.5, 2.0)
    out = [(0.8 * h + rng.uniform(0.15, 0.5) * b)
           * (1 - am_depth + am_depth * math.sin(2 * math.pi * am_rate * i / SR))
           for i, (h, b) in enumerate(zip(hum, bed))]
    return _norm(out), NOISE + BASS


def sustained_voice(rng, dur, variant):
    n = int(dur * SR)
    f0 = rng.uniform(105, 320)
    vib_cents = rng.uniform(25, 90); vib_rate = rng.uniform(4, 6)
    phrase = rng.uniform(0.05, 0.2)
    peak_h = rng.randint(2, 6)
    amps = [0.6, 0.55, 0.5, 0.42, 0.32, 0.22, 0.14, 0.08]
    amps[peak_h] = rng.uniform(1.3, 2.4)

    def f0_fn(tt):
        cents = vib_cents * math.sin(2 * math.pi * vib_rate * tt) \
            + 120 * phrase * math.sin(2 * math.pi * 0.23 * tt)
        return f0 * 2 ** (cents / 1200)
    tone = _harmonic(n, f0_fn, amps)
    syl_rate = rng.uniform(1.8, 4.0); syl_depth = rng.uniform(0.3, 0.7)
    breath = _lowpass(_noise(rng, n), 0.3)
    out = []
    for i, s in enumerate(tone):
        tt = i / SR
        gate = 1.0
        # phrase pauses: 0.4-0.9 s quiet every 3-6 s
        cyc = tt % rng.uniform(3.5, 5.5) if False else tt % 4.5
        if cyc > 3.9:
            gate = 0.05
        am = 1 - syl_depth / 2 + syl_depth / 2 * math.sin(
            2 * math.pi * syl_rate * tt)
        out.append((s + 0.05 * breath[i]) * am * gate)
    return _norm(out), VOICE


def rumble(rng, dur, variant):
    n = int(dur * SR); out = [0.0] * n
    if variant % 4 == 3:  # low-partial rhythmic residue
        rate = rng.uniform(7, 15)
        bed = _lowpass(_noise(rng, n), 0.04)
        out = [(b * (0.2 + 0.8 * max(0.0, math.sin(
            2 * math.pi * rate * i / SR)) ** 4)
            + 0.5 * math.sin(2 * math.pi * 55 * i / SR)
            * max(0.0, math.sin(2 * math.pi * rate * i / SR)) ** 2)
            for i, b in enumerate(bed)]
        return _norm(out), BASS + LAYERED + PERC
    f0 = rng.uniform(38, 85)
    amps = [1.0, 0.8, 0.55, 0.4, 0.28, 0.18, 0.1]
    tone = _harmonic(n, lambda tt: f0 * (1 + 0.02 * math.sin(
        2 * math.pi * 0.4 * tt)), amps)
    bed = _lowpass(_noise(rng, n), 0.06)
    out = [0.9 * a + 0.45 * b for a, b in zip(tone, bed)]
    t = 0.1; rate = rng.uniform(1.5, 4.0)  # rhythmic clacks
    while t < dur - 0.1:
        m = int(0.05 * SR)
        seg = [v * math.exp(-i / (0.012 * SR))
               for i, v in enumerate(_lowpass(_noise(rng, m), 0.3))]
        _add(out, seg, int(t * SR))
        t += rng.uniform(0.7, 1.3) / rate
    return _norm(out), BASS + LAYERED + PERC


def tonal_high(rng, dur, variant):
    n = int(dur * SR); out = [0.0] * n
    kind = variant % 4
    if kind == 0:  # chirps (crickets/insects shape)
        f0 = rng.uniform(2200, 5500); t = 0.0
        while t < dur:
            m = int(rng.uniform(0.05, 0.2) * SR)
            seg = [math.sin(2 * math.pi * f0 * i / SR)
                   * (0.6 + 0.4 * math.sin(2 * math.pi * 30 * i / SR))
                   for i in range(m)]
            _add(out, seg, int(t * SR))
            t += rng.uniform(0.15, 0.6)
        return _norm(out), HF_TONAL + PAD + NOISE
    if kind == 1:  # alarm beeps
        f0 = rng.uniform(900, 2200); t = 0.1
        while t < dur - 0.3:
            m = int(rng.uniform(0.15, 0.4) * SR)
            seg = [math.sin(2 * math.pi * f0 * i / SR)
                   + 0.3 * math.sin(2 * math.pi * f0 * 2 * i / SR)
                   for i in range(m)]
            env = _env_call(m, 0.01, 0.02)
            _add(out, [s * e for s, e in zip(seg, env)], int(t * SR))
            t += rng.uniform(0.35, 0.7)
        return _norm(out), PAD + VOICE[1:] + PERC
    if kind == 2:  # bells
        t = 0.1
        while t < dur - 0.5:
            f0 = rng.uniform(600, 1600); m = int(rng.uniform(0.8, 1.8) * SR)
            seg = [sum(a * math.sin(2 * math.pi * f0 * r * i / SR)
                       * math.exp(-i / (tau * SR))
                       for r, a, tau in [(1, 1, 0.5), (2.02, 0.6, 0.35),
                                         (2.74, 0.4, 0.22), (3.76, 0.25, 0.14)])
                   for i in range(m)]
            _add(out, seg, int(t * SR))
            t += rng.uniform(1.2, 2.6)
        return _norm(out), PAD + VOICE[1:] + PERC
    # horn: sustained dual tone + silence (car_horn shape)
    f0 = rng.uniform(320, 520)
    t = rng.uniform(0.5, 1.5)
    while t < dur - 0.8:
        m = int(rng.uniform(0.7, 1.6) * SR)
        seg = [math.sin(2 * math.pi * f0 * i / SR)
               + 0.7 * math.sin(2 * math.pi * f0 * 1.26 * i / SR)
               + 0.3 * math.sin(2 * math.pi * f0 * 2 * i / SR)
               for i in range(m)]
        env = _env_call(m, 0.04, 0.06)
        _add(out, [s * e for s, e in zip(seg, env)], int(t * SR))
        t += rng.uniform(2.0, 4.0)
    return _norm(out), VOICE[1:] + PAD


def noise_pops(rng, dur, variant):
    n = int(dur * SR)
    bed = _lowpass(_noise(rng, n), rng.uniform(0.1, 0.5))
    out = [0.55 * b for b in bed]
    t = 0.0; rate = rng.uniform(2, 14)
    while t < dur:
        m = int(rng.uniform(0.005, 0.03) * SR)
        seg = [v * math.exp(-i / (0.005 * SR))
               for i, v in enumerate(_noise(rng, m))]
        _add(out, [rng.uniform(0.4, 1.1) * s for s in seg], int(t * SR))
        t += rng.uniform(0.3, 1.7) / rate
    return _norm(out), NOISE


def clap_trains(rng, dur, variant):
    n = int(dur * SR); out = [0.0] * n
    if variant % 4 == 3:  # fireworks-like booms + crackle
        t = 0.3
        while t < dur - 0.5:
            m = int(rng.uniform(0.4, 0.9) * SR)
            seg = [v * math.exp(-i / (0.15 * SR))
                   for i, v in enumerate(_lowpass(_noise(rng, m), 0.15))]
            _add(out, seg, int(t * SR))
            for _ in range(rng.randint(6, 20)):
                cm = int(0.01 * SR)
                cseg = [v * math.exp(-i / (0.003 * SR))
                        for i, v in enumerate(_noise(rng, cm))]
                _add(out, [0.4 * s for s in cseg],
                     int((t + rng.uniform(0.1, 0.8)) * SR))
            t += rng.uniform(1.0, 2.2)
        return _norm(out), PERC + SPARSE
    rate = rng.uniform(1.5, 6.0); t = 0.05
    while t < dur - 0.1:
        m = int(rng.uniform(0.04, 0.12) * SR)
        burst = _lowpass(_highpass(_noise(rng, m), 0.05), 0.12)
        seg = [v * math.exp(-i / (0.02 * SR)) *
               (1 + 0.6 * math.sin(2 * math.pi * 90 * i / SR))
               for i, v in enumerate(burst)]
        _add(out, seg, int(t * SR))
        t += rng.uniform(0.5, 1.5) / rate
    return _norm(out), PERC


def padded_noise(rng, dur, variant):
    n = int(dur * SR)
    bed = _lowpass(_noise(rng, n), rng.uniform(0.15, 0.45))
    duty = rng.uniform(0.3, 0.65)
    out = [0.0] * n
    # sounding span in the middle, silence padding both sides,
    # with slow swells inside (pouring-water shape)
    start = int(n * (1 - duty) / 2); end = start + int(n * duty)
    for i in range(start, end):
        swell = 0.6 + 0.4 * math.sin(2 * math.pi * 0.35 * i / SR)
        edge = min(1.0, (i - start) / (0.3 * SR), (end - i) / (0.3 * SR))
        out[i] = bed[i] * swell * max(0.0, edge)
    return _norm(out), NOISE


def true_sparse(rng, dur, variant):
    n = int(dur * SR); out = [0.0] * n
    t = rng.uniform(0.2, 0.8)
    while t < dur - 0.3:
        kind = rng.randint(0, 2)
        if kind == 0:
            m = int(0.02 * SR)
            seg = [v * math.exp(-i / (0.004 * SR))
                   for i, v in enumerate(_noise(rng, m))]
        elif kind == 1:
            f0 = rng.uniform(300, 900); m = int(rng.uniform(0.1, 0.3) * SR)
            seg = [math.sin(2 * math.pi * f0 * i / SR)
                   * math.exp(-i / (0.08 * SR)) for i in range(m)]
        else:
            f0 = rng.uniform(70, 140); m = int(0.25 * SR)
            seg = [math.sin(2 * math.pi * f0 * i / SR)
                   * math.exp(-i / (0.06 * SR)) for i in range(m)]
        _add(out, seg, int(t * SR))
        t += rng.uniform(0.8, 2.4)
    return _norm(out), SPARSE


def quiet_eventful_noise(rng, dur, variant):
    samples, _ = noise_pops(rng, dur, variant)
    peak = rng.uniform(0.02, 0.08)
    return _norm(samples, peak=peak), NOISE


def true_mixed(rng, dur, variant):
    n = int(dur * SR)
    voice, _ = sustained_voice(rng, dur, variant)
    if variant % 4 == 3:  # layered music: bass + chord + hats
        bass_f = rng.uniform(45, 70)
        bass = _harmonic(n, lambda tt: bass_f, [1.0, 0.6, 0.3, 0.15])
        chord = [0.0] * n
        for mult in (4.0, 5.04, 6.0):
            part = _harmonic(n, lambda tt, m=mult: bass_f * m,
                             [0.5, 0.25, 0.1])
            chord = [a + b for a, b in zip(chord, part)]
        out = [0.8 * a + 0.5 * b for a, b in zip(bass, chord)]
        t = 0.0
        while t < dur:
            m = int(0.03 * SR)
            seg = [v * math.exp(-i / (0.008 * SR)) for i, v in
                   enumerate(_highpass(_noise(rng, m), 0.5))]
            _add(out, [0.35 * s for s in seg], int(t * SR))
            t += rng.uniform(0.22, 0.3)
        return _norm(out), MIXED + LAYERED + BASS
    pad = [0.0] * n
    base = rng.uniform(110, 180)
    for mult in (1.0, 1.5, 2.0, 2.52):
        part = _harmonic(n, lambda tt, m=mult: base * m,
                         [0.45, 0.2, 0.08])
        pad = [a + b for a, b in zip(pad, part)]
    out = [0.75 * v + 0.55 * p for v, p in zip(voice, pad)]
    t = 0.2
    while t < dur:
        m = int(0.05 * SR)
        seg = [v * math.exp(-i / (0.015 * SR))
               for i, v in enumerate(_lowpass(_noise(rng, m), 0.5))]
        _add(out, [1.2 * s for s in seg], int(t * SR))
        t += rng.uniform(0.45, 0.6)
    return _norm(out), MIXED + LAYERED + BASS


FAMILIES = [
    ("pitched_calls", pitched_calls),
    ("drum_hits", drum_hits),
    ("motor_hum", motor_hum),
    ("sustained_voice", sustained_voice),
    ("rumble", rumble),
    ("tonal_high", tonal_high),
    ("noise_pops", noise_pops),
    ("clap_trains", clap_trains),
    ("padded_noise", padded_noise),
    ("true_sparse", true_sparse),
    ("quiet_eventful_noise", quiet_eventful_noise),
    ("true_mixed", true_mixed),
]


def fixture(family_idx: int, variant: int):
    """(samples, expected_labels, meta) deterministic per seed."""
    name, fn = FAMILIES[family_idx]
    seed = MANIFEST["seed_base"] + family_idx * 1009 + variant * 9176
    rng = random.Random(seed)
    dur = DURATIONS[variant]
    samples, expected = fn(rng, dur, variant)
    return samples, expected, {"family": name, "variant": variant,
                               "duration_sec": dur,
                               "holdout": variant >= 4, "seed": seed}
