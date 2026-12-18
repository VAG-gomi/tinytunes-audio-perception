"""FIX2 stage-2 offline simulator: parameterised sparse/percussive/noise
route tweaks + candidate confidence, scored on fresh sweep + regression
sets (burned/pilot/old-sweep; old96 + Kun/Weight when caches exist).
Holdout never loaded here."""
from __future__ import annotations
import json, sys
from collections import defaultdict
from pathlib import Path

H = Path.home()
ROOT = H / "workspace/tinytunes-audio-perception"
CB = H / "workspace/tinytunes-blind-test/corpus-blind"
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(CB))
from ministries.naming import route_scores, ROUTE_LABELS, ROUTE_PRIORITY  # noqa
from sampler import ELIGIBLE  # noqa

def ramp(x, lo, hi): return max(0.0, min(1.0, (x - lo) / (hi - lo)))
def inv(x, lo, hi): return 1.0 - ramp(x, lo, hi)

DEFAULT = dict(
    # sparse counter-evidence multiplier strength
    sparse_reg_k=0.35,
    sparse_onset_gate=(1.0, 2.2),
    # percussive
    perc_env_band_hi=(0.85, 1.3),
    hit_leg2_coef=1.0, hit_leg2_env=(0.45, 0.75),
    hit_leg3_env=(0.42, 0.62), hit_leg3_onset=(3.0, 5.0), hit_leg3_bass=(0.75, 0.92),
    perc_syl_env=(0.30, 0.55),
    # noise env discount
    noise_env_k=0.30,
    # confidence
    conf=(0.05, 0.70, 0.65), n1_cap=0.70, n2_cap=0.70,
)

def scores(f, p):
    s = route_scores(f)
    g = lambda k, d=0.0: round(float(f.get(k, d) or 0.0), 6)
    onset, env = g("onset_rate_per_sec"), g("env_cv")
    quiet, aq = g("quiet_fraction"), g("active_quiet_fraction", g("quiet_fraction"))
    rq = g("relative_quiet_fraction", quiet)
    flat, partial = g("flatness"), g("partial_frac")
    residual = g("residual_frac", 1 - partial)
    presence, reg, syl = g("pitch_presence"), g("onset_regularity"), g("syllabic_share")
    hf = g("hf_tonal_share")
    bass = round(float((f.get("bands") or {}).get("bass", 0.0) or 0.0), 6)
    # sparse recompute with gate anchors + regularity counter-evidence
    lo, hi = p["sparse_onset_gate"]
    sparse = (0.50 * (0.40 * ramp(quiet, 0.55, 0.85)
                      + 0.10 * ramp(rq, 0.50, 0.85)
                      + 0.50 * ramp(aq, 0.30, 0.70))
              + (0.15 * inv(onset, 0.6, 2.5) + 0.10 * ramp(env, 0.8, 1.8)
                 + 0.10 * inv(flat, 0.15, 0.45)
                 + 0.15 * ramp(residual, 0.05, 0.18) * inv(residual, 0.25, 0.45))
              * ramp(max(quiet, rq), 0.25, 0.55) * max(inv(onset, lo, hi), inv(flat, 0.15, 0.45) * inv(onset, 2.5, 4.0)))
    sparse *= 1.0 - p["sparse_reg_k"] * ramp(reg, 0.15, 0.50) \
        * ramp(syl, 0.20, 0.50) * ramp(onset, 0.8, 1.5)
    s["sparse"] = round(max(0.0, min(1.0, sparse)), 6)
    # percussive recompute
    hit = max(
        ramp(onset, 1.0, 2.0) * ramp(aq, 0.20, 0.55)
        * ramp(env, 0.80, 1.60) * inv(presence, 0.50, 0.90),
        p["hit_leg2_coef"] * ramp(onset, 4.0, 7.0)
        * ramp(env, *p["hit_leg2_env"]) * inv(bass, 0.30, 0.60),
        ramp(onset, *p["hit_leg3_onset"]) * ramp(env, *p["hit_leg3_env"])
        * ramp(bass, *p["hit_leg3_bass"]))
    perc = (0.20 * ramp(onset, 0.5, 2.0) * inv(hf, 0.15, 0.50)
            + 0.15 * ramp(env, 0.35, 0.65) * inv(env, *p["perc_env_band_hi"])
            + 0.15 * (inv(presence, 0.35, 0.80) + inv(partial, 0.82, 0.95)
                      + inv(flat, 0.15, 0.45)) / 3.0
            + 0.15 * ramp(syl, 0.20, 0.50) * inv(hf, 0.15, 0.50)
            * ramp(env, *p["perc_syl_env"])
            + 0.15 * ramp(reg, 0.15, 0.50) * ramp(onset, 0.5, 1.5)
            + 0.20 * hit)
    s["percussive"] = round(max(0.0, min(1.0, perc)), 6)
    # noise discount
    if p["noise_env_k"]:
        s["noise"] = round(s["noise"] * (1.0 - p["noise_env_k"]
                           * ramp(env, 0.70, 1.10) * ramp(flat, 0.55, 0.70)
                           * ramp(onset, 3.0, 6.0)), 6)
    return s

HARD = {}  # name override cache by id(f) not used; hard gates via original name check below

def name_conf(f, p, orig_name=None):
    # hard-gate detection: if original name is a hard-gate label, keep it
    from ministries.naming import name_from_features
    orig = name_from_features(f)
    route_labels = set(ROUTE_LABELS.values()) | {"mixed sound, texture only"}
    if orig["name"] not in route_labels:
        return orig["name"], orig["confidence"]["confidence"], None, None
    s = scores(f, p)
    ranked = sorted(s.items(), key=lambda kv: (-kv[1], ROUTE_PRIORITY.index(kv[0])))
    (win, ws), (run, rs) = ranked[0], ranked[1]
    margin = round(ws - rs, 6)
    if ws < 0.35:
        return "mixed sound, texture only", 0.50, win, margin
    a, b, c = p["conf"]
    conf = a + b * ws + c * margin
    if margin < 0.02: conf = min(conf, 0.60)
    g = lambda k, d=0: f.get(k, d) or 0
    if win == "percussive":
        if g("vt_formant") > 0.30 and g("syllabic_share") > 0.50 and g("pitch_presence") > 0.40:
            conf = min(conf, 0.70)
        if (f.get("bands") or {}).get("bass", 0) > 0.70 and (f.get("centroid_hz") or 9999) < 200:
            conf = min(conf, 0.65)
        if g("active_quiet_fraction", 1) < 0.02 and g("env_cv", 9) < 0.70 and g("quiet_fraction", 1) < 0.02:
            conf = min(conf, 0.65)
        if g("pitch_presence") > 0.70 and g("partial_frac") > 0.80 and (f.get("bands") or {}).get("bass", 0) < 0.30:
            conf = min(conf, p["n2_cap"])
    if win == "pad" and g("onset_rate_per_sec") > 2.0: conf = min(conf, 0.65)
    if win in ("voice", "voice_range") and g("onset_rate_per_sec") > 8.0: conf = min(conf, 0.65)
    if win == "bass" and g("partial_frac", 1) < 0.55: conf = min(conf, 0.62)
    if win == "sparse" and g("onset_regularity") > 0.60 and g("syllabic_share") > 0.40:
        conf = min(conf, p["n1_cap"])
    return ROUTE_LABELS[win], round(max(0.60, min(0.95, conf)), 2), win, margin

def load_sets():
    sets = {}
    s1 = json.loads((CB / "fix2/stage1-results.json").read_text())["rows"]
    sets["fresh_sweep"] = [dict(family=r["family"], shape=r["shape"], slot=r["slot"],
                                expected=r["expected"], features=r["features"]) for r in s1]
    bp = json.loads((CB / "burned-pilot-features.json").read_text())
    pilot_exp = {"fan": ["noise-like sound, no stable pitch"], "rain": ["noise-like sound, no stable pitch"],
                 "rickshaw": ["dense bass-heavy sound"], "frying": ["noise-like sound, no stable pitch"],
                 "drum": ["percussive / rhythmic hits"], "scratching": ["percussive / rhythmic hits"]}
    burned, pilot = [], []
    for r in bp:
        if r["kind"] == "burned":
            cls = r["name"].split(":")[1]; stratum = r["name"].split(":")[2]
            burned.append(dict(family=stratum, shape=cls, slot=r["name"],
                               expected=ELIGIBLE[cls][1], features=r["features"]))
        else:
            pilot.append(dict(family="pilot", shape=r["name"], slot=r["name"],
                              expected=pilot_exp[r["name"]], features=r["features"]))
    sets["burned"] = burned; sets["pilot"] = pilot
    old_path = CB / "fix2/old96-cache.json"
    if old_path.is_file():
        rows = json.loads(old_path.read_text())["rows"]
        sets["old96"] = [dict(family=r["meta"]["family"], shape=str(r["meta"]["variant"]),
                              slot=r["meta"]["variant"], expected=r["expected"],
                              features=r["features"], variant=r["meta"]["variant"]) for r in rows]
    else:
        rows = json.loads((CB / "sweep-cache-v2.json").read_text())["rows"]
        sets["old_sweep"] = [dict(family=r["meta"]["family"], shape=str(r["meta"]["variant"]),
                                  slot=r["meta"]["variant"], expected=r["expected"],
                                  features=r["features"], variant=r["meta"]["variant"]) for r in rows]
    kw_path = CB / "fix2/kun-weight-features.json"
    if kw_path.is_file():
        sets["_kunweight"] = json.loads(kw_path.read_text())
    return sets

def evaluate(rows, p):
    out = []
    for r in rows:
        name, conf, win, margin = name_conf(r["features"], p)
        out.append({**{k: r[k] for k in ("family", "shape", "slot")},
                    "name": name, "conf": conf, "ok": name in r["expected"],
                    "expected": r["expected"], "margin": margin})
    return out

def stats(out):
    m = [o["conf"] for o in out if o["ok"]]; x = [o["conf"] for o in out if not o["ok"]]
    mean = lambda v: round(sum(v) / len(v), 4) if v else None
    per = defaultdict(lambda: [0, 0])
    for o in out:
        per[o["family"]][1] += 1; per[o["family"]][0] += o["ok"]
    return dict(n=len(out), ok=sum(o["ok"] for o in out), misses=len(x),
                mean_match=mean(m), mean_miss=mean(x),
                gap=round(mean(m) - mean(x), 4) if m and x else None,
                high_miss=sum(1 for c in x if c >= 0.75),
                miss_ge90=sum(1 for c in x if c >= 0.90),
                ge75=sum(1 for c in m if c >= 0.75),
                clamp=round(sum(1 for c in m if c == 0.95) / len(m), 4) if m else None,
                floor=round(sum(1 for c in m if c == 0.60) / len(m), 4) if m else None,
                mixed=sum(1 for o in out if o["name"] == "mixed sound, texture only"),
                per_family={k: tuple(v) for k, v in sorted(per.items())})

def report(p, sets, label=""):
    print(f"=== {label} { {k: v for k, v in p.items()} }")
    for name, rows in sets.items():
        if name.startswith("_"): continue
        out = evaluate(rows, p); st = stats(out)
        print(name, {k: v for k, v in st.items() if k != "per_family"})
        print("  per_family", st["per_family"])
        for o in out:
            if not o["ok"]:
                print("  MISS", o["family"], o["shape"], o["slot"], "->", o["name"], o["conf"], "exp", o["expected"])
    kw = sets.get("_kunweight")
    if kw:
        for key in ("kun", "weight"):
            d = kw[key]
            whole, wconf, _, _ = name_conf(d["whole_features"], p)
            wins = [name_conf(w, p) for w in d["window_features"]]
            base = d.get("baseline_window_names")
            agree = sum(1 for (n, *_), b in zip(wins, base) if n == b) if base else None
            voice = {"sustained pitched source, voice-like", "sustained pitched source, voice-like range"}
            flips = sum(1 for (n, *_), b in zip(wins, base) if n in voice and b not in voice) if base else None
            share = sum(1 for n, *_ in wins if n in ("dense bass-heavy sound", "tonal layered sound with rhythmic layer")) / len(wins)
            print(key, "whole", whole, wconf, "agree", agree, "/", len(wins),
                  "voice_flips", flips, "share", round(share, 3),
                  "win_mean_conf", round(sum(c for _, c, *_ in wins) / len(wins), 4))

if __name__ == "__main__":
    sets = load_sets()
    report(DEFAULT, sets, "candidate-conf only, no route change")
