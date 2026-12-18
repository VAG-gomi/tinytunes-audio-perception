#!/usr/bin/env python3
"""Shadow run over burned sets. Rules frozen in RULES-v1.md (hashed first)."""
import hashlib, json, sys
from pathlib import Path
from symbolic import infer, atoms, residue_for, LABEL_TO_STORY

H = Path.home(); CB = H / "workspace/tinytunes-blind-test/corpus-blind"
sys.path.insert(0, str(H / "workspace/tinytunes-audio-perception"))
sys.path.insert(0, str(CB))
from ministries.naming import name_from_features  # read-only weighted namer
from sampler import ELIGIBLE

def load():
    sets = {"corpus24": [], "pilot6": [], "fresh96": []}
    pilot_exp = {"fan": ["noise-like sound, no stable pitch"],
                 "rain": ["noise-like sound, no stable pitch"],
                 "rickshaw": ["dense bass-heavy sound"],
                 "frying": ["noise-like sound, no stable pitch"],
                 "drum": ["percussive / rhythmic hits"],
                 "scratching": ["percussive / rhythmic hits"]}
    for r in json.loads((CB / "burned-pilot-features.json").read_text()):
        if r["kind"] == "burned":
            cls = r["name"].split(":")[1]
            sets["corpus24"].append(dict(id=r["name"], family=r["name"].split(":")[2],
                shape=cls, expected=ELIGIBLE[cls][1], features=r["features"]))
        else:
            sets["pilot6"].append(dict(id=r["name"], family="pilot", shape=r["name"],
                expected=pilot_exp[r["name"]], features=r["features"]))
    for half, path in [("sweep", CB / "fix2/stage1-results.json"),
                       ("holdout", CB / "fix2/stage4-holdout-results.json")]:
        for r in json.loads(path.read_text())["rows"]:
            sets["fresh96"].append(dict(
                id=f"{half}:{r['family']}:{r['shape']}:{r['slot']}",
                family=r["family"], shape=r["shape"], half=half,
                expected=r["expected"], features=r["features"],
                recorded_weighted=dict(name=r["name"],
                    confidence=r.get("confidence", r.get("confidence_current")))))
    return sets

def run():
    out = {}
    for set_name, rows in load().items():
        cases = []
        for r in rows:
            sym = infer(r["features"])
            w = name_from_features(r["features"])
            wname, wconf = w["name"], w["confidence"]["confidence"]
            a = atoms(r["features"])
            cases.append(dict(
                id=r["id"], family=r["family"], shape=r["shape"],
                half=r.get("half"), expected=r["expected"],
                symbolic=sym, symbolic_match=sym["label"] in r["expected"],
                weighted=dict(name=wname, confidence=wconf,
                              match=wname in r["expected"],
                              residue=residue_for(LABEL_TO_STORY.get(wname, "mixed"), a)),
                recorded_weighted=r.get("recorded_weighted")))
        def mean(key, src):
            vals = [c[src][key] if src else c[key] for c in cases]
            return round(sum(vals) / len(vals), 4)
        out[set_name] = dict(
            n=len(cases),
            symbolic_matches=sum(c["symbolic_match"] for c in cases),
            weighted_matches=sum(c["weighted"]["match"] for c in cases),
            symbolic_mean_residue=round(sum(c["symbolic"]["unknown_residue"] for c in cases)/len(cases),4),
            weighted_mean_residue=round(sum(c["weighted"]["residue"] for c in cases)/len(cases),4),
            symbolic_mixed=sum(c["symbolic"]["story"]=="mixed" for c in cases),
            weighted_mixed=sum(c["weighted"]["name"]=="mixed sound, texture only" for c in cases),
            symbolic_mean_conf=round(sum(c["symbolic"]["confidence"] for c in cases)/len(cases),4),
            weighted_mean_conf=round(sum(c["weighted"]["confidence"] for c in cases)/len(cases),4),
            cases=cases)
    return out

if __name__ == "__main__":
    rules = Path(__file__).with_name("RULES-v1.md").read_bytes()
    result = dict(rules_sha256=hashlib.sha256(rules).hexdigest(), sets=run())
    Path(__file__).with_name("shadow-results.json").write_text(
        json.dumps(result, indent=2, sort_keys=True))
    for name, s in result["sets"].items():
        print(name, {k: v for k, v in s.items() if k != "cases"})
