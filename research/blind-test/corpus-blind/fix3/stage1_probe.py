"""FIX3 stage 1 boundary probe (seed 99, owner-approved manifest).

Sweep half ONLY (48 slots: 24 interpolation + 24 extrapolation).
Holdout slots are never drawn, generated, or scored here.
No product code is edited; candidate bounded changes are evaluated
offline in this probe artifact only, with a swing ledger per card.
"""
from __future__ import annotations

import hashlib
import json
import math
import random
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

HERE = Path(__file__).resolve().parent
CB = HERE.parent
ROOT = Path.home() / "workspace/tinytunes-audio-perception"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "research/tools"))
sys.path.insert(0, str(CB / "fix2"))
sys.path.insert(0, str(CB))

import naming_route_fixtures as fx  # noqa: E402
import stage1_probe as fix2probe  # noqa: E402  (FIX2 synthesis recipes)
from ministries.measure import naming_features  # noqa: E402
from ministries.naming import (  # noqa: E402
    ROUTE_LABELS, ROUTE_PRIORITY, name_from_features, route_scores)
from sampler import ELIGIBLE  # noqa: E402

SR = fx.SR
MANIFEST_BYTES = (HERE / "MANIFEST.json").read_bytes()
MANIFEST = json.loads(MANIFEST_BYTES)
OWNER_SEED = "99"
HALF = "sweep"


def slot_rng(family, slot, draw_index):
    digest = hashlib.sha256(
        MANIFEST_BYTES + OWNER_SEED.encode() + family.encode()
        + HALF.encode() + str(slot).encode()
        + str(draw_index).encode()).digest()
    return random.Random(int.from_bytes(digest, "big")), digest.hex()


def boom_v2(rng, dur):
    """v2 boom recipe exactly (naming_route_fixtures clap variant 3)."""
    n = int(dur * SR); out = [0.0] * n
    t = 0.3
    while t < dur - 0.5:
        m = int(rng.uniform(0.4, 0.9) * SR)
        seg = [v * math.exp(-i / (0.15 * SR))
               for i, v in enumerate(fx._lowpass(fx._noise(rng, m), 0.15))]
        fx._add(out, seg, int(t * SR))
        for _ in range(rng.randint(6, 20)):
            cm = int(0.01 * SR)
            cseg = [v * math.exp(-i / (0.003 * SR))
                    for i, v in enumerate(fx._noise(rng, cm))]
            fx._add(out, [0.4 * s for s in cseg],
                    int((t + rng.uniform(0.1, 0.8)) * SR))
        t += rng.uniform(1.0, 2.2)
    return fx._norm(out)


def synth(family, rng, dur, shape, mech, stratum):
    if family == "clap_trains" and shape == "boom_crackle_clap":
        if stratum == "extrapolation":
            return boom_v2(rng, dur)
        return fix2probe.clap_trains(rng, dur, shape, mech)
    return fix2probe.SYNTH[family](rng, dur, shape, mech)


def draw_mech(rng, slot):
    mr = slot["mechanism_range"]
    if slot["stratum"] == "interpolation":
        intervals = mr if isinstance(mr[0], list) else [mr]
        widths = [hi - lo for lo, hi in intervals]
        pick = rng.uniform(0, sum(widths))
        for (lo, hi), w in zip(intervals, widths):
            if pick <= w:
                return rng.uniform(lo, hi)
            pick -= w
        lo, hi = intervals[-1]
        return rng.uniform(lo, hi)
    return rng.uniform(mr[0], mr[1])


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
    shape, dur, stratum = slot["shape"], slot["duration_sec"], slot["stratum"]
    exclusions = []
    for draw_index in (0, 1):
        rng, digest = slot_rng(fam["family"], slot["slot"], draw_index)
        mech = draw_mech(rng, slot)
        samples = synth(fam["family"], rng, dur, shape, mech, stratum)
        fail = technical_failure(samples)
        if fail is None:
            break
        exclusions.append({"draw_index": draw_index, "criterion": fail})
    else:
        return {"family": fam["family"], "slot": slot["slot"],
                "shape": shape, "stratum": stratum, "duration_sec": dur,
                "mechanism_value": mech, "seed_digest": digest,
                "exclusions": exclusions, "technical_miss": True,
                "expected": fam["expected_labels_by_shape"][shape],
                "ok": False, "name": None, "confidence_current": 0.60}
    feats = naming_features(samples)
    named = name_from_features(feats)
    scores = route_scores(feats)
    ranked = sorted(scores.items(),
                    key=lambda kv: (-kv[1], ROUTE_PRIORITY.index(kv[0])))
    return {
        "family": fam["family"], "slot": slot["slot"], "shape": shape,
        "stratum": stratum, "duration_sec": dur,
        "mechanism_dimension": fam["mechanism_dimension"],
        "mechanism_value": round(mech, 6), "seed_digest": digest,
        "draw_index": draw_index, "exclusions": exclusions,
        "technical_miss": False,
        "expected": fam["expected_labels_by_shape"][shape],
        "name": named["name"],
        "ok": named["name"] in fam["expected_labels_by_shape"][shape],
        "confidence_current": named["confidence"]["confidence"],
        "winner_route": ranked[0][0], "winner_score": ranked[0][1],
        "runner_route": ranked[1][0], "runner_score": ranked[1][1],
        "margin": round(ranked[0][1] - ranked[1][1], 6),
        "scores": scores, "features": feats,
    }


# ---------------- offline candidate (probe only) ----------------

def ramp(x, lo, hi):
    return max(0.0, min(1.0, (x - lo) / (hi - lo)))


def inv(x, lo, hi):
    return 1.0 - ramp(x, lo, hi)


# Candidate parameters; each maps to a named bounded change with swing.
# p_lay_voice : layered absence-of-voice side term strengthened
#               (weight 0.20->0.20+p, anchor unchanged) -> swing p
# p_voice_form: voice_common formant weight 0.20->0.20+p -> swing p
#               (voice + voice_range routes)
# p_mix_layered: new layered term pricing mid-band rhythmic mixture
#               without bass requirement, weight p -> swing p (new term)
# p_voice_mixdisc: voice_factor mixture coefficient 0.80->0.80+p
#               -> swing p (factor delta x1.0, voice routes)
# p_pad_pitch : pad pitch-source discount coefficient 0.65->0.65-p
#               -> swing p (factor delta, pad route)
# p_perc_chirp: new percussive counter term (pitched body, no bass),
#               weight p -> swing p (percussive, mechanism-demanded)
# p_bass_voice: new bass counter term (formant+presence single source),
#               weight p -> swing p (bass route)
# p_sparse_reg: sparse regularity discount coefficient 0.35->0.35+p
#               -> swing p (sparse; clap regression-lock mechanism)
# p_pad_train : new pad term, sustained pitched train without bass,
#               weight p -> swing p (pad route)
# p_voice_move: voice_common movement weight 0.05->0.05+p -> swing p
# p_perc_onsetpitch: new percussive counter term (core-band pitched
#               train, centroid-gated, not hits), weight p
PARAMS = ["p_lay_voice", "p_voice_form", "p_mix_layered",
          "p_voice_mixdisc", "p_pad_pitch", "p_perc_chirp", "p_bass_voice",
          "p_sparse_reg", "p_pad_train", "p_voice_move",
          "p_perc_onsetpitch"]


_BASE_CACHE = {}


def _base(f):
    key = id(f)
    if key not in _BASE_CACHE:
        _BASE_CACHE[key] = (route_scores(f), name_from_features(f)["name"])
    return _BASE_CACHE[key]


def cand_scores(f, p):
    s = dict(_base(f)[0])
    g = lambda k, d=0.0: float(f.get(k, d) or 0.0)
    bands = f.get("bands") or {}
    bass, mid = float(bands.get("bass", 0) or 0), float(bands.get("mid", 0) or 0)
    formant, movement = g("vt_formant"), g("vt_movement")
    presence, partial = g("pitch_presence"), g("partial_frac")
    onset, env = g("onset_rate_per_sec"), g("env_cv")
    pitch_conf = g("pitch_confidence")
    mixture = min(ramp(mid, 0.30, 0.65), ramp(bass, 0.03, 0.09))
    # layered side-term strengthening: extra absence-of-voice pricing
    s["layered"] -= p["p_lay_voice"] * (
        ramp(max(formant, movement), 0.20, 0.60)
        * mixture * ramp(partial, 0.80, 0.90)
        * (1.0 - 0.70 * ramp(bass, 0.32, 0.45)))
    s["layered"] += p["p_mix_layered"] * (
        ramp(mid, 0.35, 0.65) * ramp(onset, 1.0, 2.0)
        * ramp(partial, 0.80, 0.90) * inv(bass, 0.25, 0.45))
    voice_add = p["p_voice_form"] * formant + p["p_voice_move"] * movement
    mixdisc = 1.0 - p["p_voice_mixdisc"] * ramp(onset, 0.8, 2.0) \
        * inv(env, 0.50, 0.90)
    s["voice"] = (s["voice"] + voice_add) * mixdisc
    s["voice_range"] = (s["voice_range"] + voice_add) * mixdisc
    s["pad"] += p["p_pad_pitch"] * ramp(pitch_conf, 0.60, 0.85) \
        * presence * inv(env, 0.70, 1.10)
    s["percussive"] -= p["p_perc_chirp"] * ramp(presence, 0.70, 0.90) \
        * ramp(partial, 0.70, 0.90) * inv(bass, 0.30, 0.50)
    s["pad"] += p["p_pad_train"] * ramp(presence, 0.50, 0.90) \
        * ramp(partial, 0.70, 0.90) * inv(bass, 0.10, 0.30)
    s["percussive"] -= p["p_perc_onsetpitch"] * ramp(
        float(f.get("centroid_hz", 0) or 0), 800, 1200) \
        * ramp(presence, 0.50, 0.90) * ramp(partial, 0.70, 0.90)
    s["sparse"] *= 1.0 - p["p_sparse_reg"] * ramp(
        g("onset_regularity"), 0.15, 0.50) * ramp(
        g("syllabic_share"), 0.20, 0.50) * ramp(onset, 0.8, 1.5)
    s["bass"] -= p["p_bass_voice"] * ramp(formant, 0.20, 0.50) \
        * ramp(presence, 0.30, 0.80)
    return {k: round(max(0.0, min(1.0, v)), 6) for k, v in s.items()}


HARD_GATE_NAMES = {
    "silence / below audibility gate", "too short to name, content UNKNOWN",
    "DC offset, no audible oscillation",
    "ultrasonic content above audibility gate",
    "antiphase stereo, mono content UNKNOWN",
    "high-frequency tonal sound above core bound",
    "high-frequency noise-like sound above core bound",
}


def hard_gate_conf(f, name):
    """Card S3 formula; anchors A=0.85, B=13000 (stage 0)."""
    if name in ("high-frequency tonal sound above core bound",
                "high-frequency noise-like sound above core bound"):
        margin = max(ramp(float(f.get("above_core_share", 0) or 0), 0.50, 0.85),
                     ramp(float(f.get("centroid_hz", 0) or 0), 8000, 13000))
        conf = min(0.74, 0.60 + 0.14 * margin)
        if (float(f.get("quiet_fraction", 0) or 0) >= 0.85
                and float(f.get("active_quiet_fraction", 0) or 0) >= 0.85):
            conf = min(conf, 0.65)
        return round(conf, 2), round(margin, 6)
    if name == "ultrasonic content above audibility gate":
        conf = min(0.74, 0.60 + 0.14 * ramp(
            float(f.get("ultrasonic_share", 0) or 0), 0.90, 1.0))
        return round(conf, 2), None
    return 0.95, None


def layered_cap_condition(f):
    """Replacement cap L1 (for C5): layered winner carrying bursty
    single-source pitched-call texture (envelope bursts + quiet
    between calls + pitch present), contested as layered texture.
    One winner route, 3 single-feature tests."""
    return (float(f.get("env_cv", 0) or 0) > 0.75
            and float(f.get("quiet_fraction", 0) or 0) > 0.10
            and float(f.get("pitch_presence", 0) or 0) > 0.40)


def cap_fires(f, win):
    """All final caps (C1-C4, C6, N1, N2, L1 replacing C5)."""
    g = lambda k, d=0.0: float(f.get(k, d) or 0.0)
    bass = float((f.get("bands") or {}).get("bass", 0) or 0)
    fires = {}
    fires["C1"] = win == "percussive" and g("vt_formant") > 0.30 \
        and g("syllabic_share") > 0.50 and g("pitch_presence") > 0.40
    fires["C2"] = win == "percussive" and bass > 0.70 \
        and float(f.get("centroid_hz") or 9999) < 200
    fires["C3"] = win == "percussive" \
        and g("active_quiet_fraction", 1) < 0.02 and g("env_cv", 9) < 0.70 \
        and g("quiet_fraction", 1) < 0.02
    fires["C4"] = win == "pad" and g("onset_rate_per_sec") > 2.0
    fires["C6"] = win in ("voice", "voice_range") \
        and g("onset_rate_per_sec") > 8.0
    fires["N1"] = win == "sparse" and g("onset_regularity") > 0.60 \
        and g("syllabic_share") > 0.40
    fires["N2"] = win == "percussive" and g("pitch_presence") > 0.70 \
        and g("partial_frac") > 0.80 and bass < 0.30
    fires["L1"] = win == "layered" and layered_cap_condition(f)
    return fires


CAP_VALUES = {"C1": 0.62, "C2": 0.60, "C3": 0.60, "C4": 0.60,
              "C6": 0.60, "N1": 0.62, "N2": 0.62, "L1": 0.70}


def cand_name_conf(f, p):
    orig_name = _base(f)[1]
    if orig_name in HARD_GATE_NAMES:
        conf, gm = hard_gate_conf(f, orig_name)
        return orig_name, conf, None, None, gm
    s = cand_scores(f, p)
    ranked = sorted(s.items(),
                    key=lambda kv: (-kv[1], ROUTE_PRIORITY.index(kv[0])))
    (win, ws), (run, rs) = ranked[0], ranked[1]
    margin = round(ws - rs, 6)
    if ws < 0.35:
        return "mixed sound, texture only", 0.50, win, margin, None
    conf = 0.50 + 0.43 * ramp(margin, 0.0, 0.20)
    if margin < 0.02:
        conf = min(conf, 0.60)
    for cid, fired in cap_fires(f, win).items():
        if fired:
            conf = min(conf, CAP_VALUES[cid])
    return (ROUTE_LABELS[win], round(max(0.60, min(0.95, conf)), 2),
            win, margin, None)


def swing_ledger(p):
    return {
        "layered": round(p["p_lay_voice"] + p["p_mix_layered"], 4),
        "voice": round(p["p_voice_form"] + p["p_voice_move"]
                       + p["p_voice_mixdisc"], 4),
        "voice_range": round(p["p_voice_form"] + p["p_voice_move"]
                             + p["p_voice_mixdisc"], 4),
        "pad": round(p["p_pad_pitch"] + p["p_pad_train"], 4),
        "percussive": round(p["p_perc_chirp"] + p["p_perc_onsetpitch"], 4),
        "bass": round(p["p_bass_voice"], 4),
        "sparse": round(p["p_sparse_reg"], 4), "noise": 0.0,
    }


def evaluate(rows, p):
    out = []
    for r in rows:
        if r.get("technical_miss"):
            out.append({**{k: r.get(k) for k in
                           ("family", "shape", "slot", "stratum")},
                        "name": None, "conf": 0.60, "ok": False,
                        "winner": None, "margin": None})
            continue
        name, conf, win, margin, gm = cand_name_conf(r["features"], p)
        out.append({**{k: r.get(k) for k in
                       ("family", "shape", "slot", "stratum")},
                    "name": name, "conf": conf,
                    "ok": name in r["expected"], "winner": win,
                    "margin": margin, "gate_margin": gm})
    return out


def stats(out):
    m = [o["conf"] for o in out if o["ok"]]
    x = [o["conf"] for o in out if not o["ok"]]
    mean = lambda v: round(sum(v) / len(v), 4) if v else None
    per = defaultdict(lambda: [0, 0])
    for o in out:
        per[o["family"]][1] += 1
        per[o["family"]][0] += bool(o["ok"])
    return {
        "n": len(out), "ok": sum(bool(o["ok"]) for o in out),
        "misses": len(x), "mean_match": mean(m), "mean_miss": mean(x),
        "gap": round(mean(m) - mean(x), 4) if m and x else None,
        "max_miss_conf": max(x) if x else None,
        "high_miss": sum(1 for c in x if c >= 0.75),
        "miss_ge90": sum(1 for c in x if c >= 0.90),
        "ge75_matches": sum(1 for c in m if c >= 0.75),
        "clamp_share": round(sum(1 for c in m if c == 0.95) / len(m), 4)
        if m else None,
        "floor_share": round(sum(1 for c in m if c == 0.60) / len(m), 4)
        if m else None,
        "mixed": sum(1 for o in out
                     if o["name"] == "mixed sound, texture only"),
        "per_family": {k: tuple(v) for k, v in sorted(per.items())},
    }


def load_regression():
    sets = {}
    bp = json.loads((CB / "burned-pilot-features.json").read_text())
    pilot_exp = {"fan": ["noise-like sound, no stable pitch"],
                 "rain": ["noise-like sound, no stable pitch"],
                 "rickshaw": ["dense bass-heavy sound"],
                 "frying": ["noise-like sound, no stable pitch"],
                 "drum": ["percussive / rhythmic hits"],
                 "scratching": ["percussive / rhythmic hits"]}
    burned, pilot = [], []
    for r in bp:
        if r["kind"] == "burned":
            cls = r["name"].split(":")[1]
            stratum = r["name"].split(":")[2]
            burned.append({"family": stratum, "shape": cls, "slot": r["name"],
                           "expected": ELIGIBLE[cls][1],
                           "features": r["features"]})
        else:
            pilot.append({"family": "pilot", "shape": r["name"],
                          "slot": r["name"], "expected": pilot_exp[r["name"]],
                          "features": r["features"]})
    sets["burned"] = burned
    sets["pilot"] = pilot
    rows = json.loads((CB / "fix2/old96-cache.json").read_text())["rows"]
    sets["v2_96"] = [{"family": r["meta"]["family"],
                      "shape": str(r["meta"]["variant"]),
                      "slot": r["meta"]["variant"],
                      "expected": r["expected"], "features": r["features"]}
                     for r in rows]
    fix2 = []
    for fn in ("fix2/stage1-results.json", "fix2/stage4-holdout-results.json"):
        for r in json.loads((CB / fn).read_text())["rows"]:
            fix2.append({"family": r["family"], "shape": r["shape"],
                         "slot": r["slot"], "expected": r["expected"],
                         "features": r["features"]})
    sets["fix2_96"] = fix2
    sets["_kunweight"] = json.loads(
        (CB / "fix2/kun-weight-features.json").read_text())
    return sets


def kunweight(p, kw):
    out = {}
    for key in ("kun", "weight"):
        d = kw[key]
        whole, wconf, _, _, _ = cand_name_conf(d["whole_features"], p)
        wins = [cand_name_conf(w, p) for w in d["window_features"]]
        base = d.get("baseline_window_names") or kw.get(
            f"baseline_{key}_windows")
        voice = {ROUTE_LABELS["voice"], ROUTE_LABELS["voice_range"]}
        out[key] = {
            "whole": whole, "whole_conf": wconf,
            "baseline_whole": kw.get(f"baseline_{key}_whole_name"),
            "agree": sum(1 for (n, *_), b in zip(wins, base) if n == b)
            if base else None,
            "n_windows": len(wins),
            "voice_flips": sum(1 for (n, *_), b in zip(wins, base)
                               if n in voice and b not in voice)
            if base else None,
            "share": round(sum(1 for n, *_ in wins if n in (
                "dense bass-heavy sound",
                "tonal layered sound with rhythmic layer")) / len(wins), 4),
            "win_mean_conf": round(sum(c for _, c, *_ in wins) / len(wins), 4),
        }
    return out


def gate_check(sweep_out, reg_stats, kw_out, p, sweep_rows):
    """Card stage-1 numeric gate, all required. Returns (ok, detail)."""
    d = {}
    interp = [o for o in sweep_out if o["stratum"] == "interpolation"]
    extrap = [o for o in sweep_out if o["stratum"] == "extrapolation"]
    d["interp_ok"] = sum(o["ok"] for o in interp)
    d["extrap_ok"] = sum(o["ok"] for o in extrap)
    d["strata"] = d["interp_ok"] >= 23 and d["extrap_ok"] >= 21
    ff = {}
    for fam in ("pitched_calls", "true_mixed", "tonal_high"):
        ex = [o for o in extrap if o["family"] == fam]
        allf = [o for o in sweep_out if o["family"] == fam]
        ff[fam] = {"extrap_ok": sum(o["ok"] for o in ex),
                   "sweep_ok": sum(o["ok"] for o in allf)}
    d["failing_families"] = ff
    d["ff_gate"] = (sum(v["extrap_ok"] for v in ff.values()) >= 5
                    and all(v["extrap_ok"] >= 1 for v in ff.values())
                    and all(v["sweep_ok"] >= 3 for v in ff.values()))
    bark = [o for o in sweep_out if o["shape"] == "short_bark_caw"]
    d["bark"] = [{"name": o["name"], "conf": o["conf"], "ok": o["ok"]}
                 for o in bark]
    d["bark_gate"] = all(o["ok"] or o["conf"] <= 0.70 for o in bark)
    st = stats(sweep_out)
    d["sweep_stats"] = {k: v for k, v in st.items() if k != "per_family"}
    if st["misses"] >= 3:
        d["conf_gate"] = bool(
            st["max_miss_conf"] <= 0.70 and st["gap"] is not None
            and st["gap"] >= 0.15 and st["mean_match"] >= 0.70
            and st["ge75_matches"] * 2 >= st["ok"]
            and st["clamp_share"] <= 0.50 and st["floor_share"] <= 0.25)
        d["conf_gate_form"] = "sweep misses>=3"
    else:
        d["conf_gate"] = None  # LOFO handled by caller
        d["conf_gate_form"] = "LOFO (sweep misses<3)"
    # hard-gate attainability: bar-10 floors projected on sweep with
    # gate matches at capped values (already in sweep_out confs)
    d["hard_gate_floors"] = bool(
        st["mean_match"] >= 0.70 and st["ge75_matches"] * 2 >= st["ok"]
        and st["clamp_share"] <= 0.50 and st["floor_share"] <= 0.25)
    # regression bars 1-3, 7-9, 13-14
    b, pi = reg_stats["burned"], reg_stats["pilot"]
    floors = {"voice-pitched": 4, "bass-rhythmic": 2, "noise-bed": 3,
              "sparse": 2, "percussive": 3, "tonal-high": 3}
    d["burned_floors_ok"] = all(
        b["per_family"].get(k, (0, 0))[0] >= v for k, v in floors.items())
    v2, f2 = reg_stats["v2_96"], reg_stats["fix2_96"]
    f2_floors = {"pitched_calls": 5, "true_mixed": 5, "tonal_high": 6,
                 "motor_hum": 7, "noise_pops": 7, "sparse": 7}
    # family names in caches: true_sparse etc; map floor check by name
    f2_floors = {"pitched_calls": 5, "true_mixed": 5, "tonal_high": 6,
                 "motor_hum": 7, "noise_pops": 7, "true_sparse": 7,
                 "clap_trains": 8, "drum_hits": 8}
    d["fix2_floors_ok"] = all(
        f2["per_family"].get(k, (0, 0))[0] >= v
        for k, v in f2_floors.items()) and all(
        v[0] >= 8 for k, v in f2["per_family"].items()
        if k not in f2_floors)
    d["regression"] = bool(
        b["ok"] >= 18 and d["burned_floors_ok"] and pi["ok"] == 6
        and v2["ok"] >= 86 and v2["miss_ge90"] == 0
        and f2["ok"] >= 85 and d["fix2_floors_ok"]
        and v2["gap"] is not None and v2["gap"] >= 0.10
        and f2["gap"] is not None and f2["gap"] >= 0.10
        and b["gap"] is not None and b["gap"] >= 0.15
        and b["high_miss"] <= 1 and b["miss_ge90"] == 0
        and b["mean_match"] >= 0.70 and b["ge75_matches"] * 2 >= b["ok"]
        and pi["mean_match"] >= 0.65
        and kw_out["kun"]["agree"] >= 85
        and kw_out["kun"]["voice_flips"] == 0
        and kw_out["kun"]["win_mean_conf"] >= 0.65
        and kw_out["kun"]["whole"] == kw_out["kun"]["baseline_whole"]
        and kw_out["weight"]["agree"] >= 33
        and kw_out["weight"]["voice_flips"] == 0
        and kw_out["weight"]["win_mean_conf"] >= 0.65
        and kw_out["weight"]["whole"] == kw_out["weight"]["baseline_whole"])
    led = swing_ledger(p)
    d["swing_ledger"] = led
    d["swing_ok"] = all(v <= 0.25 for v in led.values()) \
        and all(p[k] <= 0.10 for k in
                ("p_mix_layered", "p_perc_chirp", "p_bass_voice",
                 "p_pad_train", "p_perc_onsetpitch"))
    ok = bool(d["strata"] and d["ff_gate"] and d["bark_gate"]
              and d["hard_gate_floors"] and d["regression"] and d["swing_ok"]
              and (d["conf_gate"] is not False))
    return ok, d


def search(sweep_rows, reg):
    """Deterministic random search over bounded candidate params."""
    rng = random.Random(20261215)
    best = None
    reg_rows = {k: v for k, v in reg.items() if not k.startswith("_")}
    for trial in range(30000):
        p = {
            "p_lay_voice": rng.choice([0, .05, .10, .15, .20, .25]),
            "p_voice_form": rng.choice([0, .05, .10, .15]),
            "p_mix_layered": rng.choice([0, .05, .10]),
            "p_voice_mixdisc": rng.choice([0, .05, .10, .15, .20]),
            "p_pad_pitch": rng.choice([0, .05, .10, .15, .20, .25]),
            "p_perc_chirp": rng.choice([0, .05, .10]),
            "p_bass_voice": rng.choice([0, .05, .10]),
            "p_sparse_reg": rng.choice([0, .05, .10, .15, .20, .25]),
            "p_pad_train": rng.choice([0, .05, .10]),
            "p_voice_move": rng.choice([0, .05, .10, .15]),
            "p_perc_onsetpitch": rng.choice([0, .05, .10]),
        }
        if p["p_lay_voice"] + p["p_mix_layered"] > 0.25:
            continue
        if p["p_voice_form"] + p["p_voice_move"] + p["p_voice_mixdisc"] > 0.25:
            continue
        if p["p_pad_pitch"] + p["p_pad_train"] > 0.25:
            continue
        if p["p_perc_chirp"] + p["p_perc_onsetpitch"] > 0.25:
            continue
        sweep_out = evaluate(sweep_rows, p)
        # quick strata screen before regression cost
        interp_ok = sum(o["ok"] for o in sweep_out
                        if o["stratum"] == "interpolation")
        extrap_ok = sum(o["ok"] for o in sweep_out
                        if o["stratum"] == "extrapolation")
        score = (min(interp_ok, 23) + min(extrap_ok, 21),
                 interp_ok + extrap_ok)
        reg_stats = {k: stats(evaluate(v, p)) for k, v in reg_rows.items()}
        kw_out = kunweight(p, reg["_kunweight"])
        ok, detail = gate_check(sweep_out, reg_stats, kw_out, p, sweep_rows)
        ff_extrap = sum(v["extrap_ok"]
                        for v in detail["failing_families"].values())
        full = (bool(ok), bool(detail["ff_gate"]),
                bool(detail["regression"]), score[0], ff_extrap, score[1],
                reg_stats["burned"]["ok"] + reg_stats["fix2_96"]["ok"]
                + reg_stats["v2_96"]["ok"],
                -kw_out["kun"]["voice_flips"] - kw_out["weight"]["voice_flips"])
        if best is None or full > best[0]:
            best = (full, p, sweep_out, reg_stats, kw_out, ok, detail)
            print("trial", trial, "score", full, p, "gate", ok,
                  "interp", interp_ok, "extrap", extrap_ok, flush=True)
    return best


def main():
    if "--from-rows" in sys.argv:
        rows = json.loads((HERE / "stage1-sweep-rows.json").read_text())["rows"]
    else:
        jobs = [(fam, slot) for fam in MANIFEST["families"]
                for slot in fam["sweep_slots"]]
        assert len(jobs) == 48
        with Pool(4) as pool:
            rows = pool.map(one_slot, jobs)
        rows.sort(key=lambda r: (r["family"], r["slot"]))
    drawn = [{"family": r["family"], "slot": r["slot"], "shape": r["shape"],
              "stratum": r["stratum"], "duration_sec": r["duration_sec"],
              "mechanism_value": r["mechanism_value"],
              "seed_digest": r["seed_digest"],
              "draw_index": r.get("draw_index"),
              "exclusions": r["exclusions"]} for r in rows]
    drawn_hash = hashlib.sha256(json.dumps(
        drawn, sort_keys=True).encode()).hexdigest()
    print("drawn_parameters_sha256", drawn_hash)
    cur_out = [{"family": r["family"], "shape": r["shape"],
                "slot": r["slot"], "stratum": r["stratum"],
                "name": r["name"], "conf": r["confidence_current"],
                "ok": r["ok"]} for r in rows]
    print("CURRENT sweep", stats(cur_out))
    for o in cur_out:
        if not o["ok"]:
            print("MISS", o)
    (HERE / "stage1-sweep-rows.json").write_text(json.dumps(
        {"drawn_parameters_sha256": drawn_hash, "rows": rows},
        indent=1, sort_keys=True))
    if "--baseline-only" in sys.argv:
        return 0
    reg = load_regression()
    key, p, sweep_out, reg_stats, kw_out, detail = choose_candidate(rows, reg)
    lofo_res = None
    if detail["conf_gate"] is None:
        lofo_res = lofo(rows, reg)
        detail["conf_gate"] = lofo_res["ok"]
        detail["lofo_pooled"] = lofo_res["pooled"]
    # identity counterexample rates (card A6)
    kw = reg["_kunweight"]
    wins = kw["kun"]["window_features"] + kw["weight"]["window_features"]
    calls = [r for r in reg["burned"]
             if r["shape"] in ("crow", "rooster", "dog", "sheep")]
    sv_rows = [r for r in rows if r["family"] == "sustained_voice"] + \
        [r for r in reg["v2_96"] + reg["fix2_96"]
         if r["family"] == "sustained_voice"]
    sv_base_ok = [r for r in sv_rows
                  if name_from_features(r["features"])["name"]
                  in r["expected"]]
    identity = {
        "kun_weight_condition_met": sum(
            layered_cap_condition(f) for f in wins),
        "kun_weight_n": len(wins),
        "kun_weight_whole_flips": int(
            kw_out["kun"]["whole"] != kw_out["kun"]["baseline_whole"])
        + int(kw_out["weight"]["whole"]
              != kw_out["weight"]["baseline_whole"]),
        "burned_calls_condition_met": sum(
            layered_cap_condition(r["features"]) for r in calls),
        "burned_calls": {r["shape"]: layered_cap_condition(r["features"])
                         for r in calls},
        "sustained_voice_condition_met": sum(
            layered_cap_condition(r["features"]) for r in sv_rows),
        "sustained_voice_n": len(sv_rows),
        "sustained_voice_winner_held": all(
            cand_name_conf(r["features"], p)[0] in r["expected"]
            for r in sv_base_ok),
    }
    identity["ok"] = bool(
        identity["kun_weight_condition_met"] <= 13
        and identity["kun_weight_whole_flips"] == 0
        and identity["burned_calls_condition_met"] >= 2
        and identity["sustained_voice_winner_held"])
    detail["identity"] = identity
    # cap sample-level firing: sweep+burned+pilot+old suites
    from collections import Counter as _Counter
    cap_counts = _Counter()
    for r in rows + reg["burned"] + reg["pilot"] + reg["v2_96"] \
            + reg["fix2_96"]:
        _, _, win, _, _ = cand_name_conf(r["features"], p)
        if win:
            for cid, fired in cap_fires(r["features"], win).items():
                if fired:
                    cap_counts[cid] += 1
    detail["cap_firing_counts"] = dict(cap_counts)
    detail["cap_firing_ok"] = all(cap_counts.get(c, 0) >= 1
                                  for c in CAP_VALUES)
    gate_ok = bool(detail["strata"] and detail["ff_gate"]
                   and detail["bark_gate"] and detail["conf_gate"]
                   and detail["hard_gate_floors"] and detail["regression"]
                   and detail["swing_ok"] and identity["ok"]
                   and detail["cap_firing_ok"])
    verdict = "GO" if gate_ok else "NO-GO"
    print("VERDICT", verdict, "params", p)
    print(json.dumps(detail, indent=1, default=str))
    confusion = Counter((o["family"], o["stratum"], o["name"], bool(o["ok"]))
                        for o in sweep_out)
    result = {
        "stage": 1, "owner_seed": 99, "half": "sweep",
        "manifest_sha256": hashlib.sha256(MANIFEST_BYTES).hexdigest(),
        "drawn_parameters_sha256": drawn_hash,
        "drawn_parameters": drawn,
        "verdict": verdict,
        "current_sweep_stats": stats(cur_out),
        "current_sweep_out": cur_out,
        "candidate_params": p,
        "candidate_description": {
            "p_sparse_reg": "sparse regularity discount coefficient "
                            "0.35 -> 0.35+p",
            "p_perc_chirp": "new percussive counter term: pitched "
                            "harmonic body without bass, weight p",
            "p_perc_onsetpitch": "new percussive counter term: "
                                 "core-band pitched train "
                                 "(centroid-gated), weight p",
            "p_pad_train": "new pad term: sustained pitched train "
                           "without bass, weight p",
            "cap_replacement": "C5 (bass partial<0.55, sample-"
                               "unreachable) replaced by L1 layered "
                               "cap 0.70: env_cv>0.75 and "
                               "quiet_fraction>0.10 and "
                               "pitch_presence>0.40",
            "hard_gate_confidence": "0.60+0.14*gate_margin capped "
                                    "<=0.74, anchors A=0.85 B=13000, "
                                    "sparse-duty proximity cap <=0.65; "
                                    "ultrasonic same form",
            "note": "offline probe only; no product code edited; "
                    "voice/layered/bass/mixed boundaries unchanged "
                    "in candidate (mixed sweep 4/4 current, bark "
                    "capped not flipped)",
        },
        "gate_detail": detail,
        "lofo": ({k: v for k, v in lofo_res.items() if k != "pooled_out"}
                 if lofo_res else None),
        "sweep_candidate_stats": stats(sweep_out),
        "regression_stats": reg_stats, "kunweight": kw_out,
        "confusion_sweep_candidate": [
            {"family": k[0], "stratum": k[1], "name": k[2], "ok": k[3],
             "count": v} for k, v in sorted(confusion.items(),
                                            key=lambda kv: str(kv[0]))],
        "sweep_rows": [{k: v for k, v in r.items() if k != "features"}
                       | {"features": r.get("features")} for r in rows],
        "sweep_candidate_out": sweep_out,
    }
    (HERE / "stage1-results.json").write_text(json.dumps(
        result, indent=1, sort_keys=True, default=str))
    return 0



def grid_candidates():
    import itertools
    for sr, pc, po, pt in itertools.product(
            [0, .05, .10, .15], [0, .05, .10], [0, .05, .10], [0, .05, .10]):
        p = {k: 0 for k in PARAMS}
        p.update(p_sparse_reg=sr, p_perc_chirp=pc,
                 p_perc_onsetpitch=po, p_pad_train=pt)
        yield p


def choose_candidate(sweep_rows, reg):
    """Deterministic grid; gate components first, then minimal swing."""
    reg_rows = {k: v for k, v in reg.items() if not k.startswith("_")}
    best = None
    for p in grid_candidates():
        out = evaluate(sweep_rows, p)
        reg_stats = {k: stats(evaluate(v, p)) for k, v in reg_rows.items()}
        kw_out = kunweight(p, reg["_kunweight"])
        ok, detail = gate_check(out, reg_stats, kw_out, p, sweep_rows)
        ff = sum(v["extrap_ok"] for v in detail["failing_families"].values())
        swing = sum(swing_ledger(p).values())
        key = (bool(detail["strata"]), bool(detail["ff_gate"]),
               bool(detail["regression"]), bool(detail["bark_gate"]),
               detail["interp_ok"] + detail["extrap_ok"], ff,
               reg_stats["fix2_96"]["ok"], -swing)
        if best is None or key > best[0]:
            best = (key, p, out, reg_stats, kw_out, detail)
    return best


def lofo(sweep_rows, reg):
    """Leave-one-family-out: re-choose candidate on 11 families,
    evaluate held family, pool. Card: pooled gap>=0.10, misses>=3."""
    pooled, per_family = [], {}
    for fam in sorted({r["family"] for r in sweep_rows}):
        train = [r for r in sweep_rows if r["family"] != fam]
        test = [r for r in sweep_rows if r["family"] == fam]
        # choose on train strata only (regression unchanged, full sets)
        best = None
        for p in grid_candidates():
            out = evaluate(train, p)
            interp = sum(o["ok"] for o in out
                         if o["stratum"] == "interpolation")
            extrap = sum(o["ok"] for o in out
                         if o["stratum"] == "extrapolation")
            key = (min(interp, 21) + min(extrap, 19), interp + extrap,
                   -sum(swing_ledger(p).values()))
            if best is None or key > best[0]:
                best = (key, p)
        out = evaluate(test, best[1])
        pooled.extend(out)
        per_family[fam] = {"params": best[1], "stats": stats(out)}
    pooled_stats = stats(pooled)
    ok = bool(pooled_stats["misses"] >= 3
              and pooled_stats["gap"] is not None
              and pooled_stats["gap"] >= 0.10
              and pooled_stats["mean_match"] >= 0.70
              and pooled_stats["ge75_matches"] * 2 >= pooled_stats["ok"]
              and pooled_stats["clamp_share"] <= 0.50
              and pooled_stats["floor_share"] <= 0.25)
    return {"pooled": pooled_stats, "per_family": per_family, "ok": ok,
            "pooled_out": pooled}


if __name__ == "__main__":
    raise SystemExit(main())
