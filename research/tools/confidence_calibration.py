"""Confidence calibration on known-truth fixtures.

Stage-2 algebra (plan section 5, fixed before fitting):
evidence-present cells require numeric confidence -- UNKNOWN
(null) scores stated 0 / incorrect and counts against coverage;
evidence-absent cells require UNKNOWN -- a numeric value there
is a bar failure, excluded from means, reported separately.
Disposition is earned on the SCORE half only (coverage >= 0.80,
n >= 8 evidence-present score rows per field/input class
including naming and each naming kind, stated within +-0.15
of measured); the fit half
and the pooled mean are reported but never earn disposition --
pooling fit+score was the regression defect fixed 2026-12-17
(STEREO-CALIBRATION-PLAN.md, hashed before fitting).  Rows with
correct=None are unscorable (correctness unmeasurable, e.g.
fabricated shared-stereo shapes with no encoder ground truth):
excluded from means/coverage, counted, and their group parks
uncalibrated; they are never recorded correct-by-construction.
Fixtures are synthetic (truth by construction; fabricated
shapes labelled as such), so this is never blind-tested or
real-song calibration.
"""
import hashlib, json, math, random, struct, sys, tempfile, wave
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from audio_perception import analyze_audio
from ministries.naming import naming_audio_file

SR = 44100
def write_wav(path, samples):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(struct.pack("<h", max(-32767, min(32767, int(s*32767)))) for s in samples))

def fixtures():
    rng = random.Random(7); out = []
    for hz in (110, 220, 440, 880):
        out.append((f"tone{hz}", [0.4*math.sin(2*math.pi*hz*i/SR) for i in range(SR*6)],
                    {"pitch": hz, "name_any": ("pitched", "tonal", "pad")}))
    out.append(("noise", [rng.uniform(-0.4, 0.4) for _ in range(SR*6)],
                {"name_any": ("noise",)}))
    for bpm in (90, 120, 180, 220):
        s = [0.001]*SR*12; t = 0.5
        while t < 11.5:
            i = int(t*SR)
            for j in range(800): s[i+j] += 0.7*math.exp(-j/150)*math.sin(2*math.pi*180*j/SR)
            t += 60/bpm
        out.append((f"clicks{bpm}", s, {"tempo": bpm, "name_any": ("percussive", "rhythmic", "sparse")}))
    step = [0.05*math.sin(2*math.pi*330*i/SR) for i in range(SR*4)] + \
           [0.5*math.sin(2*math.pi*330*i/SR) for i in range(SR*4)]
    out.append(("step", step, {"sections": 2, "pitch": 330}))
    out.append(("step-down", list(reversed(step)), {"sections": 2}))
    out.append(("constant", [0.3*math.sin(2*math.pi*330*i/SR) for i in range(SR*8)], {"sections": 1}))
    chord = [0.2*(math.sin(2*math.pi*261*i/SR)+math.sin(2*math.pi*329*i/SR)+math.sin(2*math.pi*392*i/SR)) for i in range(SR*6)]
    out.append(("chord", chord, {"name_any": ("tonal", "pad", "layered", "pitched")}))
    # Stage-2 expansion: meet n floors per field.
    for hz in (165, 330):
        out.append((f"tone{hz}", [0.4*math.sin(2*math.pi*hz*i/SR) for i in range(SR*4)],
                    {"pitch": hz, "name_any": ("pitched", "tonal", "pad")}))
    for bpm in (100, 140, 160, 200):
        s = [0.001]*SR*10; t = 0.5
        while t < 9.5:
            i = int(t*SR)
            for j in range(800): s[i+j] += 0.7*math.exp(-j/150)*math.sin(2*math.pi*180*j/SR)
            t += 60/bpm
        out.append((f"clicks{bpm}", s, {"tempo": bpm}))
    for hz, lo, hi in ((220,0.05,0.5),(440,0.5,0.05),(262,0.08,0.45),
                       (523,0.45,0.08),(196,0.04,0.4),(349,0.4,0.04)):
        step = [lo*math.sin(2*math.pi*hz*i/SR) for i in range(SR*3)] + \
               [hi*math.sin(2*math.pi*hz*i/SR) for i in range(SR*3)]
        out.append((f"step{hz}-{lo}-{hi}", step, {"sections": 2}))
    # tone + noise mixtures (harder)
    for snr in (0.1, 0.3):
        out.append((f"tone440+noise{snr}",
                    [0.4*math.sin(2*math.pi*440*i/SR)+rng.uniform(-snr, snr) for i in range(SR*6)],
                    {"pitch": 440}))
    return out


def absent_fixtures():
    """Evidence-absent / boundary fixtures (matrix rows).

    truth["absent"] lists fields that must read UNKNOWN;
    truth["present"] lists fields that must stay numeric.
    """
    return [
        ("silence", [0.0] * (SR * 4),
         {"absent": ["tempo", "melody_pitch", "sections",
                     "separation_timbre_peakiness", "stereo_space"],
          "present": ["loudness_bands", "picture"]}),
        ("dc", [0.25] * (SR * 4),
         {"absent": ["tempo", "melody_pitch", "sections",
                     "separation_timbre_peakiness", "stereo_space"],
          "present": ["loudness_bands", "picture"]}),
        ("too-short", [0.4 * math.sin(2 * math.pi * 440 * i / SR)
                       for i in range(SR // 20)],
         {"absent": ["tempo", "sections", "stereo_space"],
          "present": []}),
        ("near-silent", [0.00005 * math.sin(2 * math.pi * 440 * i / SR)
                         for i in range(SR * 4)],
         {"absent": ["tempo", "melody_pitch", "sections",
                     "separation_timbre_peakiness", "stereo_space"],
          "present": ["loudness_bands", "picture"]}),
    ]

def expanded_fixtures():
    """Fixture-expansion families (plan hashed before fitting,
    FIXTURE-EXPANSION-PLAN.md section 2).  Explicit split in
    truth; matched families, disjoint parameters.  Existing
    fixtures() order/parity assignment is unchanged."""
    out = []
    for split, freqs in (("fit", (147, 247, 370, 494)),
                         ("score", (175, 294, 415, 587))):
        for hz in freqs:
            out.append((f"x{split}-tone{hz}",
                        [0.4 * math.sin(2 * math.pi * hz * i / SR)
                         for i in range(SR * 4)],
                        {"pitch": hz, "split": split,
                         "name_any": ("pitched", "tonal", "pad")}))
    for split, bpms in (("fit", (85, 115, 150, 190)),
                        ("score", (95, 130, 170, 210))):
        for bpm in bpms:
            s = [0.001] * SR * 10
            t = 0.5
            while t < 9.5:
                i = int(t * SR)
                for j in range(800):
                    s[i + j] += 0.7 * math.exp(-j / 150) * \
                        math.sin(2 * math.pi * 180 * j / SR)
                t += 60 / bpm
            out.append((f"x{split}-clicks{bpm}", s,
                        {"tempo": bpm, "split": split,
                         "name_any": ("percussive", "rhythmic",
                                      "sparse")}))
    for split, steps in (
            ("fit", ((180, 0.06, 0.42), (392, 0.42, 0.06),
                     (294, 0.05, 0.38), (466, 0.38, 0.05))),
            ("score", ((208, 0.07, 0.44), (349, 0.44, 0.07),
                       (233, 0.04, 0.36), (311, 0.36, 0.04)))):
        for hz, lo, hi in steps:
            step = [lo * math.sin(2 * math.pi * hz * i / SR)
                    for i in range(SR * 3)] + \
                   [hi * math.sin(2 * math.pi * hz * i / SR)
                    for i in range(SR * 3)]
            out.append((f"x{split}-step{hz}-{lo}-{hi}", step,
                        {"sections": 2, "split": split}))
    for split, seeds in (("fit", (41, 42)), ("score", (43, 44))):
        for seed in seeds:
            rng = random.Random(seed)
            out.append((f"x{split}-noise{seed}",
                        [rng.uniform(-0.35, 0.35)
                         for _ in range(SR * 6)],
                        {"split": split, "separation_noise": True,
                         "name_any": ("noise",)}))
    return out


# Naming-kind families: (kind, acceptable substrings, generator
# name in naming_fixtures, parameter function of t=i/11).
_NAMING_KINDS = (
    ("rain", ("noise-like",), "rain",
     lambda t: (0.03 + 0.13 * t, 10 + 60 * t, 0.18 + 0.32 * t)),
    ("frying", ("noise-like",), "frying",
     lambda t: (0.02 + 0.07 * t, 3 + 13 * t, 0.5 + 1.1 * t)),
    ("drum", ("percussive",), "drum",
     lambda t: (75 + 90 * t, 1.8 + 4.7 * t, 0.55 + 0.4 * t)),
    ("scratch", ("percussive", "noise-like"), "scratch",
     lambda t: (1.5 + 8.5 * t, 0.22 + 0.2 * t)),
    ("sparse", ("sparse events",), "sparse",
     lambda t: (440 + 1100 * t, 1.0 + 2.0 * t, 0.45 + 0.5 * t)),
    ("fan", ("noise-like",), "fan",
     lambda t: (0.10 + 0.25 * t, None, 0.02 + 0.06 * t)),
    ("rumble", ("dense bass-heavy",), "rumble",
     lambda t: (38 + 34 * t, 0.24 + 0.2 * t, 0.06 + 0.14 * t)),
)
_NAMING_FIT_INDICES = (0, 3, 6, 9)


def naming_kind_fixtures(split=None):
    """Per-kind naming fixtures (plan section 2): 12 variants
    per kind, fit indices [0,3,6,9], score the other 8.
    Returns dicts {name, kind, split, acceptable, samples}.
    With split given, only that half is generated -- the fit
    script uses split='fit' so score samples are never even
    constructed before the fitted constant is recorded."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import naming_fixtures as nf
    out = []
    for kind_index, (kind, acceptable, gen_name, params) in \
            enumerate(_NAMING_KINDS):
        gen = getattr(nf, gen_name)
        for i in range(12):
            fx_split = "fit" if i in _NAMING_FIT_INDICES else "score"
            if split is not None and fx_split != split:
                continue
            seed = (5000 if fx_split == "fit" else 9000) \
                + 131 * kind_index + 17 * i
            args = list(params(i / 11))
            if kind == "fan":
                args[1] = 100 if i % 2 == 0 else 120
            samples = gen(random.Random(seed), *args)
            out.append({"name": f"x{fx_split}-kind-{kind}-{i}",
                        "kind": kind, "split": fx_split,
                        "acceptable": acceptable,
                        "samples": samples})
    return out


def _tone(hz, amp, dur=3.0):
    return [amp * math.sin(2 * math.pi * hz * i / SR)
            for i in range(int(SR * dur))]


def _pan_truth(gl, gr):
    return {"balance": (gr - gl) / (gr + gl), "correlation": 1.0,
            "width_side_share": ((gr - gl) / 2) ** 2 / (
                ((gr + gl) / 2) ** 2 + ((gr - gl) / 2) ** 2)}


def _indep_truth(gl, gr):
    return {"balance": (gr - gl) / (gr + gl), "correlation": 0.0,
            "width_side_share": 0.5}


def stereo_fixtures():
    """Lossless stereo fixtures per STEREO-CALIBRATION-PLAN.md
    section 3 (hashed before fitting).  Returns list of dicts
    {name, split, left, right, truth} where truth is analytic
    {balance, correlation, width_side_share} or {"absent": True}
    for rows that must read UNKNOWN.  3 s, 44.1 kHz.
    """
    out = []

    def add(name, left, right, truth):
        out.append({"name": name,
                    "split": name.split("-", 1)[0],
                    "left": left, "right": right, "truth": truth})

    def noise(seed, amp):
        rng = random.Random(seed)
        return [rng.uniform(-amp, amp) for _ in range(SR * 3)]

    def half_silent(samples):
        return [0.0] * (len(samples) // 2) + samples[len(samples) // 2:]

    # --- fit half ---
    add("fit-pan", _tone(330, 0.12), _tone(330, 0.36),
        _pan_truth(0.12, 0.36))
    add("fit-indep-tones", _tone(262, 0.30), _tone(392, 0.30),
        _indep_truth(0.30, 0.30))
    c, d = _tone(330, 0.30), _tone(440, 0.15)
    add("fit-midside", [a + b for a, b in zip(c, d)],
        [a - b for a, b in zip(c, d)],
        {"balance": 0.0, "correlation": (0.09 - 0.0225) / 0.1125,
         "width_side_share": 0.0225 / 0.1125})
    add("fit-indep-noise", noise(101, 0.35), noise(102, 0.20),
        _indep_truth(0.35, 0.20))
    add("fit-half-silent-pan", half_silent(_tone(440, 0.10)),
        half_silent(_tone(440, 0.40)), _pan_truth(0.10, 0.40))
    add("fit-quiet-pan", _tone(440, 0.002), _tone(440, 0.008),
        _pan_truth(0.002, 0.008))
    chord = [a + b + e for a, b, e in zip(
        _tone(261, 1.0), _tone(329, 1.0), _tone(392, 1.0))]
    add("fit-pan-chord", [0.05 * v for v in chord],
        [0.15 * v for v in chord], _pan_truth(0.15, 0.45))
    base = _tone(440, 1.0)
    half = len(base) // 2
    add("fit-balance-flip",
        [0.4 * v for v in base[:half]] + [0.1 * v for v in base[half:]],
        [0.1 * v for v in base[:half]] + [0.4 * v for v in base[half:]],
        # corr = avg(gL*gR)/avg(g^2) = 0.04/0.085 (sin^2 mean
        # cancels).  Originally coded 0.04/0.0425 in the fit
        # run; corrected after fit with cap retained at the
        # fitted 0.88, no upward refit (see plan/STATUS).
        {"balance": 0.0, "correlation": 0.04 / 0.085,
         "width_side_share": 0.0225 / 0.085})
    # --- score half (matched families, different parameters) ---
    add("score-pan", _tone(523, 0.45), _tone(523, 0.15),
        _pan_truth(0.45, 0.15))
    add("score-indep-tones", _tone(196, 0.42), _tone(587, 0.18),
        _indep_truth(0.42, 0.18))
    c, d = _tone(262, 0.18), _tone(349, 0.36)
    add("score-midside", [a + b for a, b in zip(c, d)],
        [a - b for a, b in zip(c, d)],
        {"balance": 0.0,
         "correlation": (0.0324 - 0.1296) / 0.162,
         "width_side_share": 0.1296 / 0.162})
    add("score-indep-noise", noise(202, 0.18), noise(203, 0.40),
        _indep_truth(0.18, 0.40))
    add("score-half-silent-indep", half_silent(_tone(262, 0.30)),
        half_silent(_tone(392, 0.30)), _indep_truth(0.30, 0.30))
    add("score-quiet-noise", noise(303, 0.004), noise(304, 0.002),
        _indep_truth(0.004, 0.002))
    left = [a + b for a, b in zip(_tone(261, 0.2), _tone(329, 0.2))]
    right = [a + b for a, b in zip(_tone(392, 0.2), _tone(523, 0.2))]
    add("score-indep-chords", left, right, _indep_truth(0.2, 0.2))
    add("score-phase-flip", _tone(440, 0.3),
        _tone(440, 0.3)[:half] + [-v for v in _tone(440, 0.3)[half:]],
        {"balance": 0.0, "correlation": 0.0,
         "width_side_share": 0.5})
    # --- absent rows: UNKNOWN required ---
    add("fit-dual-mono", _tone(440, 0.3), _tone(440, 0.3),
        {"absent": True})
    add("fit-silent-stereo", [0.0] * (SR * 3), [0.0] * (SR * 3),
        {"absent": True})
    add("score-one-channel", _tone(440, 0.4), [0.0] * (SR * 3),
        {"absent": True})
    add("score-near-gate", _tone(440, 0.00003), _tone(440, 0.00006),
        {"absent": True})
    return out


def stereo_correct(median_stats, truth):
    """Plan tolerances: balance +-0.10, correlation +-0.15,
    width +-0.10 against analytic truth."""
    return bool(
        abs(median_stats["balance"] - truth["balance"]) <= 0.10
        and abs(median_stats["correlation"]
                - truth["correlation"]) <= 0.15
        and abs(median_stats["width_side_share"]
                - truth["width_side_share"]) <= 0.10)


def write_stereo_wav(path, left, right):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(b"".join(
            struct.pack("<hh",
                        max(-32767, min(32767, int(a * 32767))),
                        max(-32767, min(32767, int(b * 32767))))
            for a, b in zip(left, right)))


def fixture_hash(name, samples):
    h = hashlib.sha256(name.encode())
    h.update(struct.pack(f"<{len(samples)}f", *samples))
    return h.hexdigest()[:16]

def _split_stats(present):
    """Stated/measured/coverage for one split's present rows."""
    n = len(present)
    numeric = [v for v in present if v["stated"] is not None]
    # UNKNOWN on evidence-present scores stated 0.
    stated_mean = (sum(v["stated"] or 0.0 for v in present) / n
                   if n else None)
    measured = (sum(bool(v["correct"]) for v in present) / n
                if n else None)
    return {
        "stated_mean": (round(stated_mean, 3)
                        if stated_mean is not None else None),
        "measured": (round(measured, 3)
                     if measured is not None else None),
        "n_evidence_present": n,
        "coverage": round(len(numeric) / n, 3) if n else 0.0,
        "within_0.15": bool(stated_mean is not None
                            and abs(stated_mean - measured) <= 0.15),
    }


def score_rows(rows):
    """rows: field -> list of dicts {stated, correct,
    evidence_present, fixture, fixture_hash, split,
    input_class?}.  correct=None marks an unscorable row.

    Returns (table, scatter, absent_failures).  Pure function:
    unit-tested without audio.  Null stated is UNKNOWN.
    Groups are field, or field:input_class when a class is
    given.  Disposition comes from the score half only.
    """
    groups = {}
    for field, vals in rows.items():
        for v in vals:
            key = (f"{field}:{v['input_class']}"
                   if v.get("input_class") else field)
            groups.setdefault(key, []).append(v)
    table, scatter, absent_failures = {}, [], []
    for key, vals in sorted(groups.items()):
        field = key.split(":", 1)[0]
        absent = [v for v in vals if not v["evidence_present"]]
        unscorable = [v for v in vals if v["evidence_present"]
                      and v.get("correct") is None]
        present = [v for v in vals if v["evidence_present"]
                   and v.get("correct") is not None]
        for v in absent:
            if v["stated"] is not None:
                absent_failures.append(
                    {"field": key, "fixture": v["fixture"],
                     "stated": v["stated"],
                     "failure": "numeric confidence on absent evidence"})
        for v in vals:
            scatter.append({"field": key, "fixture": v["fixture"],
                            "fixture_hash": v.get("fixture_hash"),
                            "split": v.get("split"),
                            "input_class": v.get("input_class"),
                            "evidence_present": v["evidence_present"],
                            "stated": v["stated"],
                            "correct": (None if v.get("correct") is None
                                        else bool(v["correct"]))})
        fit = _split_stats([v for v in present
                            if v.get("split") == "fit"])
        score = _split_stats([v for v in present
                              if v.get("split") == "score"])
        pooled = _split_stats(present)
        split_missing = sum(1 for v in present
                            if v.get("split") not in ("fit", "score"))
        # Fixture-expansion plan: naming min score n raised
        # 4 -> 8; every scored field/kind needs n >= 8.
        min_n = 8
        # Matrix honesty is per base field: an absent-evidence
        # failure in any class of the field blocks every class.
        group_absent_failures = any(
            f["field"].split(":", 1)[0] == field
            for f in absent_failures)
        reasons = []
        if unscorable and not present:
            reasons.append("unscorable-only: correctness "
                           "unmeasurable for this class")
        elif absent and not present:
            reasons.append("absent-only group: UNKNOWN required, "
                           "no present rows to calibrate")
        if split_missing:
            reasons.append(f"{split_missing} row(s) missing "
                           "fit/score split")
        if present or not (unscorable or absent):
            if score["n_evidence_present"] < min_n:
                reasons.append(
                    f"score n={score['n_evidence_present']} < {min_n}")
            if score["coverage"] < 0.80:
                reasons.append(f"score coverage {score['coverage']} "
                               "< 0.80")
            if not score["within_0.15"]:
                reasons.append(
                    "score stated outside +-0.15 of measured")
        if group_absent_failures:
            reasons.append("absent-evidence failure")
        calibrated = not reasons
        table[key] = {
            # Top-level numbers are the SCORE half: the only
            # half that can earn disposition.
            "stated_mean": score["stated_mean"],
            "measured": score["measured"],
            "n_evidence_present": score["n_evidence_present"],
            "n_evidence_absent": len(absent),
            "n_unscorable": len(unscorable),
            "coverage": score["coverage"],
            "within_0.15": score["within_0.15"],
            "fit": fit, "score": score, "pooled": pooled,
            "disposition": ("calibrated-on-fixtures" if calibrated
                            else "uncalibrated"),
            "disposition_reason": ("score half passes all bars"
                                   if calibrated
                                   else "; ".join(reasons)),
            "bound": ("disposition from score half only; fit and "
                      "pooled reported, never pooled into the "
                      "verdict; synthetic/fabricated labelled; "
                      "not blind or real-song calibration"),
        }
    return table, scatter, absent_failures

def _stated(conf, field):
    entry = conf.get(field) if isinstance(conf, dict) else None
    if not isinstance(entry, dict):
        return None
    value = entry.get("confidence")
    return float(value) if isinstance(value, (int, float)) \
        and not isinstance(value, bool) else None


def main():
    rows = {}
    # Order preserved: existing fixtures + absent keep their
    # order-parity split; expanded fixtures carry explicit
    # split in truth (plan section 2).
    all_fixtures = fixtures() + absent_fixtures() \
        + expanded_fixtures()
    split_of = {name: ("fit" if i % 2 == 0 else "score")
                for i, (name, _s, _t) in enumerate(all_fixtures)}
    split_of.update({name: truth["split"]
                     for name, _s, truth in all_fixtures
                     if "split" in truth})
    def record(field, stated, correct, fixture, samples,
               evidence_present=True, split=None, input_class=None):
        rows.setdefault(field, []).append({
            "stated": stated,
            "correct": (None if correct is None else bool(correct)),
            "evidence_present": evidence_present,
            "fixture": fixture,
            "fixture_hash": fixture_hash(fixture, samples),
            "split": split or split_of.get(fixture),
            "input_class": input_class})
    with tempfile.TemporaryDirectory() as td:
        for name, samples, truth in all_fixtures:
            p = Path(td)/f"{name}.wav"; write_wav(p, samples)
            r = analyze_audio(p); conf = r.get("confidence") or {}
            # Absent/present matrix rows first.
            for field in truth.get("absent", []):
                record(field, _stated(conf, field), False, name, samples,
                       evidence_present=False)
            for field in truth.get("present", []):
                record(field, _stated(conf, field),
                       r["self_check"]["passed"], name, samples)
            if "absent" in truth:
                print(name, "absent-matrix",
                      {f: _stated(conf, f) for f in truth["absent"]},
                      "present",
                      {f: _stated(conf, f) for f in truth.get("present", [])})
                continue
            record("loudness_bands", _stated(conf, "loudness_bands"),
                   r["self_check"]["passed"], name, samples)
            # Mono fixtures: stereo evidence absent -> UNKNOWN.
            record("stereo_space", _stated(conf, "stereo_space"),
                   False, name, samples, evidence_present=False)
            if "tempo" in truth:
                t = r["summary"]["estimated_tempo_bpm"]
                record("tempo", _stated(conf, "tempo"),
                       t is not None and abs(t-truth["tempo"]) <= 2,
                       name, samples)
            if "pitch" in truth:
                pitches = sorted(v for v in r["melody"]["pitch_hz"]
                                 if v is not None)
                med = pitches[len(pitches)//2] if pitches else None
                record("melody_pitch", _stated(conf, "melody_pitch"),
                       med is not None
                       and abs(med-truth["pitch"])/truth["pitch"] < 0.03,
                       name, samples)
            if "sections" in truth:
                # Single-section boundary confidence is absent
                # evidence; multi-section is evidence-present.
                record("sections", _stated(conf, "sections"),
                       len(r["sections"]) == truth["sections"],
                       name, samples,
                       evidence_present=truth["sections"] >= 2)
            if "pitch" in truth:
                freqs = r["picture"]["frequencies_hz"]
                prows = r["picture"]["windows_db"]
                med_row = [sorted(col)[len(col)//2] for col in zip(*prows)]
                peak_hz = freqs[med_row.index(max(med_row))]
                record("picture", _stated(conf, "picture"),
                       0.7 < peak_hz/truth["pitch"] < 1.45, name, samples)
                record("separation_timbre_peakiness",
                       _stated(conf, "separation_timbre_peakiness"),
                       (r["separation"]["overall_harmonic_fraction"] or 0) > 0.5,
                       name, samples)
            if name == "noise" or truth.get("separation_noise"):
                record("separation_timbre_peakiness",
                       _stated(conf, "separation_timbre_peakiness"),
                       (r["separation"]["overall_harmonic_fraction"] or 1) < 0.8,
                       name, samples)
            if "name_any" in truth:
                n = naming_audio_file(str(p))
                record("naming",
                       _stated({"naming": n.get("confidence")}, "naming"),
                       any(k in n["name"] for k in truth["name_any"]),
                       name, samples)
                print(name, "->", n["name"], n.get("confidence"))
            print(name, "tempo", r["summary"]["estimated_tempo_bpm"],
                  "sections", len(r["sections"]))
        # Naming-kind rows: per-kind groups, score n=8 each.
        # Audio-samples door (naming_features on samples, no
        # WAV clipping); not double-recorded into overall
        # naming (plan section 2).
        from ministries.naming import (name_from_features,
                                       naming_features)
        for fx in naming_kind_fixtures():
            n = name_from_features(naming_features(fx["samples"]))
            record("naming_kind",
                   _stated({"naming_kind": n.get("confidence")},
                           "naming_kind"),
                   any(k in n["name"] for k in fx["acceptable"]),
                   fx["name"], fx["samples"], split=fx["split"],
                   input_class=fx["kind"])
            print(fx["name"], "->", n["name"],
                  n["confidence"]["confidence"])
        # Lossless stereo rows: real constructed stereo WAVs
        # through analyze_audio (stated, default door) +
        # stereo_audio_file median stats vs analytic truth
        # (correct).  Absent rows must read UNKNOWN; dual-mono /
        # one-channel detection needs stereo windows in the
        # shape, so those stated values come from
        # build_confidence on the analyze result joined with
        # the stereo windows (the --stereo shape).
        from ministries.confidence import build_confidence
        from ministries.stereo import stereo_audio_file
        for fx in stereo_fixtures():
            p = Path(td) / f"{fx['name']}.wav"
            write_stereo_wav(p, fx["left"], fx["right"])
            r = analyze_audio(p)
            stereo = stereo_audio_file(str(p))
            samples = fx["left"] + fx["right"]
            if fx["truth"].get("absent"):
                shape = dict(r, stereo=stereo)
                conf = build_confidence(shape)
                record("stereo_space", _stated(conf, "stereo_space"),
                       False, fx["name"], samples,
                       evidence_present=False, split=fx["split"],
                       input_class="lossless")
                print(fx["name"], "absent-stereo stated",
                      _stated(conf, "stereo_space"))
                continue
            summary = stereo["summary"]
            median_stats = {
                "balance": summary["median_balance"],
                "correlation": summary["median_correlation"],
                "width_side_share":
                    summary["median_width_side_share"]}
            correct = stereo_correct(median_stats, fx["truth"])
            conf = r.get("confidence") or {}
            record("stereo_space", _stated(conf, "stereo_space"),
                   correct, fx["name"], samples, split=fx["split"],
                   input_class="lossless")
            print(fx["name"], "stereo stated",
                  _stated(conf, "stereo_space"), "correct", correct,
                  "median", median_stats, "truth", fx["truth"])
    # Shared/AAC/no-joint stereo rows: fabricated result shapes
    # (labelled fabricated; no decoder-path claim).  Correctness
    # is unmeasurable without encoder ground truth, so rows are
    # unscorable (correct=None) and the class parks
    # uncalibrated -- never correct-by-construction.
    from ministries.confidence import build_confidence
    for idx, (decoder, discards, channels) in enumerate([
            ("tinytunes-mp3", [{"kind": "joint-stereo",
             "joint_frame_share": 0.5, "ms_frame_share": 0.4,
             "intensity_frame_share": 0.1}], 2),
            ("tinytunes-mp3", [{"kind": "joint-stereo",
             "joint_frame_share": 1.0, "ms_frame_share": 0.9,
             "intensity_frame_share": 0.0}], 2),
            ("tinytunes-mp3", [], 2),
            ("tinytunes-mp3", [{"kind": "joint-stereo",
             "joint_frame_share": 0.2, "ms_frame_share": 0.1,
             "intensity_frame_share": 0.2}], 2),
            ("tinytunes-aac", [{"kind": "aac-tools",
             "ms_bands": 12, "intensity_bands": 3}], 2),
            ("tinytunes-aac", [{"kind": "aac-tools",
             "ms_bands": 0, "intensity_bands": 0}], 2)]):
        shape = {"source": {"duration_sec": 1, "decoder": decoder,
                 "discards": discards,
                 "decoder_report": {"decoder": decoder,
                                    "channels": channels,
                                    "discards": discards}},
                 "summary": {}, "melody": {"pitch_hz": [440],
                 "source": ["yin"]},
                 "timeline": [{"start_sec": 0, "end_sec": 0.25,
                               "rms_db": -20}],
                 "sections": [{"start_sec": 0}],
                 "picture": {"windows_db": [[-20, -30]]},
                 "separation": {"overall_harmonic_fraction": 0.9},
                 "stereo": {"windows": [{"correlation": 0.5,
                            "width_side_share": 0.2,
                            "balance": 0.1}]},
                 "self_check": {"checks": [{"passed": True}]}}
        conf = build_confidence(shape)
        record("stereo_space", _stated(conf, "stereo_space"), None,
               f"fabricated-stereo-{idx}", [float(idx)],
               split="fit" if idx % 2 == 0 else "score",
               input_class="shared-fabricated")
    table, scatter, absent_failures = score_rows(rows)
    print("\nfield stated_mean measured n_present coverage within_0.15 disposition")
    for field, row in sorted(table.items()):
        print(field, row)
    print(json.dumps({"table": table, "scatter": scatter,
                      "absent_failures": absent_failures}, indent=2))
    if absent_failures:
        print(f"ABSENT-EVIDENCE FAILURES: {len(absent_failures)} "
              "(numeric confidence where UNKNOWN is required)")

if __name__ == "__main__":
    main()
