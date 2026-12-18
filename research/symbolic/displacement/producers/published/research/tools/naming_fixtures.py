"""Synthetic naming fixtures for the blind-pilot fix (2026-12-14).

Truth by construction. Kinds are the pilot failure kinds plus
controls: rain-like patter, frying-like bed+pops, tonal drum
hits, scratch bursts, true sparse events, fan noise, engine
rumble. Each kind has parameter variants (rates, levels, gains)
so thresholds are swept over a family, not fitted to one clip.
Used by naming_fixture_sweep.py and tests/test_naming_fixtures.py.
Synthetic only: passing these is calibrated-on-fixtures evidence,
never blind-tested proof.
"""
import math
import random

SR = 44100
DUR = 6.0
N = int(SR * DUR)


def _lowpass_noise(rng, alpha, amp):
    out, y = [], 0.0
    for _ in range(N):
        y += alpha * (rng.gauss(0, 1) - y)
        out.append(amp * y)
    return out


def _add_burst(s, rng, start, dur, amp, decay, highpass=False):
    prev = 0.0
    for j in range(int(dur * SR)):
        i = start + j
        if i >= N:
            break
        v = rng.gauss(0, 1)
        if highpass:
            v, prev = v - prev, v
        s[i] += amp * math.exp(-j / (decay * SR)) * v


def rain(rng, bed_amp, patter_rate, tick_amp):
    s = _lowpass_noise(rng, 0.08, bed_amp)
    t = 0.0
    while t < DUR:
        _add_burst(s, rng, int(t * SR), 0.03, tick_amp, 0.008,
                   highpass=True)
        t += rng.expovariate(patter_rate)
    return s


def frying(rng, bed_amp, pop_rate, pop_amp):
    # Sizzling bed: highpassed noise; pops: loud short bursts.
    s, prev = [], 0.0
    for _ in range(N):
        v = rng.gauss(0, 1)
        s.append(bed_amp * (v - prev))
        prev = v
    t = 0.0
    while t < DUR:
        _add_burst(s, rng, int(t * SR), 0.02, pop_amp, 0.004,
                   highpass=True)
        t += rng.expovariate(pop_rate)
    return s


def drum(rng, hz, rate, amp):
    s = [0.0] * N
    t = 0.25
    while t < DUR - 0.3:
        start = int(t * SR)
        for j in range(int(0.35 * SR)):
            if start + j >= N:
                break
            env = math.exp(-j / (0.09 * SR))
            s[start + j] += amp * env * (
                math.sin(2 * math.pi * hz * j / SR)
                + 0.5 * math.sin(2 * math.pi * hz * 1.5 * j / SR)
                + 0.25 * math.sin(2 * math.pi * hz * 2.76 * j / SR))
        _add_burst(s, rng, start, 0.01, amp * 0.4, 0.002,
                   highpass=True)
        t += 1.0 / rate
    return s


def scratch(rng, burst_rate, amp):
    s = [0.0] * N
    t = 0.0
    while t < DUR:
        dur = rng.uniform(0.05, 0.25)
        start = int(t * SR)
        prev = 0.0
        for j in range(int(dur * SR)):
            if start + j >= N:
                break
            v = rng.gauss(0, 1)
            shape = math.sin(math.pi * j / (dur * SR))
            s[start + j] += amp * shape * (v - 0.7 * prev)
            prev = v
        t += dur + rng.expovariate(burst_rate)
    return s


def sparse(rng, hz, gap, amp):
    s = [0.0] * N
    t = 0.4
    while t < DUR - 0.4:
        start = int(t * SR)
        for j in range(int(0.25 * SR)):
            env = math.sin(math.pi * j / (0.25 * SR))
            s[start + j] += amp * env * math.sin(
                2 * math.pi * hz * j / SR)
        t += gap
    return s


def fan(rng, noise_amp, hum_hz, hum_amp):
    s = _lowpass_noise(rng, 0.05, noise_amp)
    for i in range(N):
        s[i] += hum_amp * (math.sin(2 * math.pi * hum_hz * i / SR)
                           + 0.4 * math.sin(
                               2 * math.pi * hum_hz * 2 * i / SR))
    return s


def rumble(rng, hz, amp, noise_amp):
    s = _lowpass_noise(rng, 0.02, noise_amp)
    for i in range(N):
        mod = 0.75 + 0.25 * math.sin(2 * math.pi * 7 * i / SR)
        s[i] += amp * mod * sum(
            math.sin(2 * math.pi * hz * k * i / SR) / k
            for k in range(1, 7))
    return s


# (kind, acceptable texture names, [(label, samples), ...])
def fixtures():
    out = []
    variants = [
        ("rain", ("noise-like",), [
            ("rain-a", lambda r: rain(r, 0.10, 25, 0.25)),
            ("rain-b", lambda r: rain(r, 0.06, 45, 0.35)),
            ("rain-c", lambda r: rain(r, 0.14, 15, 0.20)),
            ("rain-d", lambda r: rain(r, 0.04, 60, 0.45)),
        ]),
        ("frying", ("noise-like",), [
            ("frying-a", lambda r: frying(r, 0.05, 6, 0.8)),
            ("frying-b", lambda r: frying(r, 0.03, 10, 1.2)),
            ("frying-c", lambda r: frying(r, 0.08, 4, 0.6)),
            ("frying-d", lambda r: frying(r, 0.02, 14, 1.5)),
        ]),
        ("drum", ("percussive",), [
            ("drum-a", lambda r: drum(r, 110, 3, 0.7)),
            ("drum-b", lambda r: drum(r, 80, 2, 0.9)),
            ("drum-c", lambda r: drum(r, 150, 4.5, 0.6)),
            ("drum-d", lambda r: drum(r, 95, 6, 0.7)),
        ]),
        ("scratch", ("percussive", "noise-like"), [
            ("scratch-a", lambda r: scratch(r, 3, 0.35)),
            ("scratch-b", lambda r: scratch(r, 6, 0.30)),
            ("scratch-c", lambda r: scratch(r, 2, 0.45)),
            ("scratch-d", lambda r: scratch(r, 9, 0.25)),
        ]),
        ("sparse", ("sparse events",), [
            ("sparse-a", lambda r: sparse(r, 880, 1.6, 0.6)),
            ("sparse-b", lambda r: sparse(r, 520, 2.2, 0.8)),
            ("sparse-c", lambda r: sparse(r, 1320, 1.2, 0.5)),
            ("sparse-d", lambda r: sparse(r, 660, 2.8, 0.9)),
        ]),
        ("fan", ("noise-like",), [
            ("fan-a", lambda r: fan(r, 0.25, 100, 0.05)),
            ("fan-b", lambda r: fan(r, 0.18, 120, 0.08)),
            ("fan-c", lambda r: fan(r, 0.32, 100, 0.03)),
            ("fan-d", lambda r: fan(r, 0.12, 120, 0.05)),
        ]),
        ("rumble", ("dense bass-heavy",), [
            ("rumble-a", lambda r: rumble(r, 50, 0.35, 0.10)),
            ("rumble-b", lambda r: rumble(r, 65, 0.30, 0.14)),
            ("rumble-c", lambda r: rumble(r, 42, 0.42, 0.08)),
            ("rumble-d", lambda r: rumble(r, 58, 0.28, 0.18)),
        ]),
    ]
    seed = 1000
    for kind, acceptable, items in variants:
        for label, make in items:
            seed += 17
            out.append((kind, label, acceptable,
                        make(random.Random(seed))))
    return out
