"""Evidence-channel calibration on known-truth synthetic fixtures.

Job 4 part A (2026-12-14). Bars fixed before running (also in
docs/evidence-channels.md):

- Solo instrument-family top-1 >= 80% on the solo fixtures
  (audit A1 aims at 90% solo separation; report honestly
  against both numbers).
- Voice presence >= 85% on decisive fixtures (expected
  present/absent; an "unknown" label there counts wrong).
- Silence and noise read voice "absent".

Contested fixtures (steady vowel, vibrato flute, voice+pad
mixture) are reported separately and are not in either
denominator: there the honest answer is "unknown" or a
mixture warning, and counting them as decisive would punish
the honesty the channels exist for. That exclusion is stated
here, before results, not chosen after seeing them.

Fixtures are deterministic syntheses (truth by construction):
each family at several pitches/recipes, voice-like sources
with formant peaks + vibrato + syllabic envelope + breath
noise. Earned proof_state is tuned-on-known, never
blind-tested: real recordings are the owed blind test.

Run: python3 research/tools/evidence_calibration.py
Exit code 0 only if every bar passes.
"""
import math
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from ministries.evidence import evidence_samples

SR = 44100
DUR = 1.5


def harmonic(f0, amps, dur=DUR, vibrato_cents=0.0, vibrato_hz=5.0,
             glide_to=None, env=None, breath=0.0, seed=1,
             attack=0.02):
    """Harmonic tone with true phase integration."""
    rng = random.Random(seed)
    out, phase = [], 0.0
    n = int(SR * dur)
    for i in range(n):
        t = i / SR
        f = f0
        if glide_to:
            f = f0 * (glide_to / f0) ** (t / dur)
        if vibrato_cents:
            f *= 2 ** ((vibrato_cents / 1200)
                       * math.sin(2 * math.pi * vibrato_hz * t))
        phase += 2 * math.pi * f / SR
        v = sum(a * math.sin(k * phase)
                for k, a in enumerate(amps, 1) if a)
        a_env = min(1.0, t / attack, (dur - t) / attack)
        if env:
            a_env *= env(t)
        out.append(0.3 * a_env * v
                   + (rng.uniform(-breath, breath) if breath else 0.0))
    return out


def mix(*tracks):
    n = max(len(t) for t in tracks)
    return [sum(t[i] if i < len(t) else 0.0 for t in tracks)
            for i in range(n)]


def scale(samples, peak=0.6):
    m = max(abs(v) for v in samples) or 1.0
    return [v * peak / m for v in samples]


def voice(f0, formants, seed=3, vibrato=35.0, syllable_hz=2.5,
          breath=0.012, glide_to=None):
    """Voice-like: harmonic amps shaped by two formant bumps,
    vibrato, syllabic amplitude modulation, breath noise."""
    amps = []
    for k in range(1, 21):
        f = k * f0
        a = 0.15 / k
        for centre, width, gain in formants:
            a += gain * math.exp(-((f - centre) / width) ** 2)
        amps.append(a)
    amps = [a / amps[0] for a in amps]
    return harmonic(
        f0, amps, vibrato_cents=vibrato, glide_to=glide_to,
        env=lambda t: 0.65 + 0.35 * math.sin(
            2 * math.pi * syllable_hz * t) ** 2,
        breath=breath, seed=seed)


def fixtures():
    """(name, samples, expected_family or None,
    expected_voice present/absent/unknown-contested)"""
    rng = random.Random(7)
    out = []
    # --- solo families (voice expected absent for all) ---
    out.append(("sine330", harmonic(330, [1.0]),
                "pure-tone/flute-like", "absent"))
    out.append(("flute523", harmonic(523, [1.0, 0.15, 0.03]),
                "pure-tone/flute-like", "absent"))
    out.append(("flute196", harmonic(196, [1.0, 0.3, 0.05, 0.02]),
                "pure-tone/flute-like", "absent"))
    out.append(("clarinet220",
                harmonic(220, [1, 0.02, 0.35, 0.01, 0.12, 0, 0.05]),
                "reed-like odd-harmonic", "absent"))
    out.append(("square174",
                harmonic(174, [1 / k if k % 2 else 0
                               for k in range(1, 12)]),
                "reed-like odd-harmonic", "absent"))
    out.append(("clarinet147",
                harmonic(147, [1, 0.03, 0.45, 0.02, 0.18, 0.01, 0.07]),
                "reed-like odd-harmonic", "absent"))
    out.append(("brass220",
                harmonic(220, [1, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3]),
                "brass-like bright harmonic", "absent"))
    out.append(("brass147",
                harmonic(147, [1, 0.95, 0.85, 0.75, 0.65, 0.55,
                               0.45, 0.38, 0.3, 0.25]),
                "brass-like bright harmonic", "absent"))
    out.append(("brass294-swell",
                harmonic(294, [1, 0.85, 0.72, 0.6, 0.5, 0.42, 0.34],
                         env=lambda t: 0.6 + 0.4 * t / DUR),
                "brass-like bright harmonic", "absent"))
    out.append(("saw220", harmonic(220, [1 / k for k in range(1, 13)]),
                "string-like saw harmonic", "absent"))
    out.append(("saw110-lowpass",
                harmonic(110, [1 / k ** 1.2 for k in range(1, 13)]),
                "string-like saw harmonic", "absent"))
    out.append(("saw330-bright",
                harmonic(330, [1 / k ** 0.9 for k in range(1, 13)]),
                "string-like saw harmonic", "absent"))
    clicks = [0.0] * int(SR * DUR)
    for start in range(0, len(clicks), SR // 4):
        for j in range(2000):
            if start + j < len(clicks):
                clicks[start + j] += (0.7 * math.exp(-j / 200)
                                      * math.sin(2 * math.pi * 180 * j / SR))
    out.append(("clicks180", clicks, "percussive", "absent"))
    kick = [0.0] * int(SR * DUR)
    for start in range(0, len(kick), SR // 2):
        phase = 0.0
        for j in range(6000):
            if start + j >= len(kick):
                break
            f = 60 + 90 * math.exp(-j / 800)
            phase += 2 * math.pi * f / SR
            kick[start + j] += (0.8 * math.exp(-j / 1500)
                                * math.sin(phase)
                                + 0.15 * math.exp(-j / 150)
                                * rng.uniform(-1, 1))
    out.append(("kick", kick, "percussive", "absent"))
    wood = [0.0] * int(SR * DUR)
    for start in range(0, len(wood), SR // 3):
        for j in range(3000):
            if start + j < len(wood):
                wood[start + j] += (0.7 * math.exp(-j / 350)
                                    * math.sin(2 * math.pi * 800 * j / SR))
    out.append(("woodblock800", wood, "percussive", "absent"))
    out.append(("white-noise",
                [rng.uniform(-0.3, 0.3) for _ in range(int(SR * DUR))],
                "noise", "absent"))
    pink, state = [], 0.0
    for _ in range(int(SR * DUR)):
        state = 0.98 * state + 0.02 * rng.uniform(-1, 1)
        pink.append(state * 6)
    out.append(("pink-ish-noise", scale(pink, 0.4), "noise", "absent"))
    hiss, prev = [], 0.0
    for _ in range(int(SR * DUR)):
        v = rng.uniform(-0.3, 0.3)
        hiss.append(v - prev)
        prev = v
    out.append(("hiss", scale(hiss, 0.4), "noise", "absent"))
    chord = mix(harmonic(261, [1, 0.2]), harmonic(329, [1, 0.2]),
                harmonic(392, [1, 0.2]), harmonic(523, [1, 0.2]))
    out.append(("pad-chord", scale(chord), "pad/bed", "absent"))
    detuned = mix(*[harmonic(f * 2 ** (c / 1200),
                             [1 / k for k in range(1, 9)])
                    for f in (220, 261, 329) for c in (-4, 4)])
    out.append(("pad-detuned-saws", scale(detuned), "pad/bed", "absent"))
    swell = mix(harmonic(196, [1, 0.3, 0.1]),
                harmonic(247, [1, 0.3, 0.1]),
                harmonic(294, [1, 0.3, 0.1]))
    swell = [v * (0.3 + 0.7 * math.sin(math.pi * i / len(swell)) ** 2)
             for i, v in enumerate(swell)]
    out.append(("pad-swell", scale(swell), "pad/bed", "absent"))
    out.append(("bass55", harmonic(55, [1, 0.5, 0.25, 0.1]),
                "bass-heavy", "absent"))
    out.append(("bass65-saw", harmonic(65, [1, 0.6, 0.3, 0.15, 0.07]),
                "bass-heavy", "absent"))
    out.append(("bass82-triangle",
                harmonic(82, [1 / k ** 2 if k % 2 else 0
                              for k in range(1, 8)]),
                "bass-heavy", "absent"))
    # --- voice positives (family not scored: voice is not a
    # family; its family ranking is reported for inspection) ---
    out.append(("voice150-a",
                voice(150, [(730, 180, 0.9), (1090, 220, 0.6)]),
                None, "present"))
    out.append(("voice100-o",
                voice(100, [(570, 150, 0.9), (840, 200, 0.5)], seed=4),
                None, "present"))
    out.append(("voice220-i",
                voice(220, [(270, 120, 0.5), (2290, 300, 0.8)], seed=5),
                None, "present"))
    out.append(("voice300-e",
                voice(300, [(530, 150, 0.7), (1840, 280, 0.7)], seed=6),
                None, "present"))
    out.append(("voice130-glide",
                voice(130, [(730, 180, 0.9), (1090, 220, 0.6)],
                      seed=8, glide_to=175),
                None, "present"))
    out.append(("voice180-soft",
                voice(180, [(660, 170, 0.7), (1080, 210, 0.45)],
                      seed=9, vibrato=20.0, breath=0.02),
                None, "present"))
    # --- silence (family not scored) ---
    out.append(("silence", [0.0] * int(SR * DUR), None, "absent"))
    # --- contested: reported, not in denominators ---
    steady = voice(150, [(730, 180, 0.9), (1090, 220, 0.6)],
                   seed=10, vibrato=0.0, syllable_hz=0.0, breath=0.004)
    out.append(("steady-vowel", steady, None, "unknown-contested"))
    flute_vib = harmonic(440, [1, 0.2, 0.04], vibrato_cents=30,
                         breath=0.006, seed=11)
    out.append(("flute-vibrato", flute_vib, None, "unknown-contested"))
    voice_pad = mix(scale(voice(150, [(730, 180, 0.9),
                                      (1090, 220, 0.6)], seed=12), 0.5),
                    scale(chord, 0.35))
    out.append(("voice+pad-mixture", voice_pad, None,
                "unknown-contested"))
    return out


def main():
    started = time.time()
    family_rows, voice_rows, contested_rows = [], [], []
    silence_noise_absent = {}
    for name, samples, want_family, want_voice in fixtures():
        result = evidence_samples(samples)
        inst, vox = result["instrument_evidence"], result["voice_presence"]
        top, second = inst["families"][0], inst["families"][1]
        print(f"{name:20s} top={str(inst['top_family']):32s} "
              f"{top['score']:.2f} (2nd {second['family']} "
              f"{second['score']:.2f})  voice={vox['label']:7s} "
              f"{vox['presence_score']:.2f}"
              + (f"  want_family={want_family}" if want_family else "")
              + f"  want_voice={want_voice}"
              + ("  MIXTURE" if inst["mixture_suspected"] else ""))
        if want_family:
            family_rows.append((name, inst["top_family"] == want_family))
        if want_voice in ("present", "absent"):
            voice_rows.append((name, vox["label"] == want_voice))
        else:
            contested_rows.append(
                (name, vox["label"], vox["presence_score"],
                 inst["mixture_suspected"]))
        if name in ("silence", "white-noise"):
            silence_noise_absent[name] = vox["label"] == "absent"

    fam_ok = sum(ok for _, ok in family_rows)
    vox_ok = sum(ok for _, ok in voice_rows)
    fam_rate = fam_ok / len(family_rows)
    vox_rate = vox_ok / len(voice_rows)
    print(f"\nsolo family top-1: {fam_ok}/{len(family_rows)} "
          f"= {fam_rate:.1%}  (bar >=80%, audit A1 aim 90%)")
    for name, ok in family_rows:
        if not ok:
            print(f"  family miss: {name}")
    print(f"voice presence (decisive): {vox_ok}/{len(voice_rows)} "
          f"= {vox_rate:.1%}  (bar >=85%)")
    for name, ok in voice_rows:
        if not ok:
            print(f"  voice miss: {name}")
    print(f"silence/noise voice absent: {silence_noise_absent}")
    print("contested (not in denominators):")
    for name, label, score, mixture in contested_rows:
        print(f"  {name}: voice={label} {score:.2f} "
              f"mixture_suspected={mixture}")
    print(f"runtime {time.time() - started:.1f}s")
    passed = (fam_rate >= 0.80 and vox_rate >= 0.85
              and all(silence_noise_absent.values())
              and len(silence_noise_absent) == 2)
    print("BARS:", "PASS" if passed else "FAIL")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
