#!/usr/bin/env python3
"""Ecological v6.1 supply allocation recheck + dev selection.
Metadata/local only for counts; dev selection list written for acquisition.
Reuses v5 family definitions/screens by exec of its source head.
Demand: seen exam40+dev10 gate60; unseen exam30 gate45; S6 exam30 gate45.
"""
import collections, hashlib, json, math, pathlib
HERE = pathlib.Path(__file__).parent
src = (HERE / "supply_counts_v5.py").read_text()
head = src.split("\ncells={}")[0]
# remove manifest assert (v5) - keep screens/families/burned sets
head = "\n".join(l for l in head.splitlines() if "MANIFEST-V5" not in l)
g = {"__file__": str(HERE / "supply_counts_v5.py")}
exec(head, g)
info, labels, F = g["info"], g["labels"], g["F"]
candidates, screen, capped, composition_capped = g["candidates"], g["screen"], g["capped"], g["composition_capped"]
# split membership dev/eval from metadata files
import zipfile
mz = zipfile.ZipFile(g["RAW"] / "FSD50K.metadata.zip")
split = {}
for fn, sp in [("dev_clips_info_FSD50K.json", "dev"), ("eval_clips_info_FSD50K.json", "eval")]:
    for k in json.loads(mz.read("FSD50K.metadata/" + fn)):
        split[k] = sp

CELLS = {  # cell: (exam, dev, gate, action, body)
 "strike_metal": (40, 10, 60, "strike", "metal"),
 "strike_membrane": (40, 10, 60, "strike", "membrane"),
 "pluck_string": (40, 10, 60, "pluck", "string"),
 "blow_metal": (40, 10, 60, "blow", "metal"),
 "vocalize_vocal_tract": (40, 10, 60, "vocalize", "vocal-tract"),
 "liquid_liquid": (40, 10, 60, "liquid-event", "liquid"),
 "blow_liquid": (30, 0, 45, "blow", "liquid"),
 "S6_unidentifiable": (30, 0, 45, "UNKNOWN", "UNKNOWN"),
}
cells, adms = {}, {}
for cell, (exam, dev, gate, act, bod) in CELLS.items():
    cand = candidates(cell); adm, reasons = screen(cell, cand)
    adms[cell] = adm
    cap, ups = capped(adm); comp, fam_c = composition_capped(adm, cell, exam)
    cells[cell] = {"exam": exam, "dev": dev, "gate": gate, "action": act, "body": bod,
      "candidates": len(cand), "screened": len(adm), "uploaders": ups,
      "capped_le3": cap, "composition_capped": comp, "family_capped": fam_c,
      "excluded": dict(sorted(reasons.items())),
      "licences": dict(sorted(collections.Counter(
          "CC0" if "publicdomain" in info[f]["license"] else "CC-BY" for f in adm).items())),
      "gate_pass_metadata_upper_bound": comp >= gate}

# constructive allocation scarcest first: exam tranche, then dev, then
# dev reserve candidates (extra 8/cell seen) for duration/isolation attrition.
# Uploader-disjoint across cells and tranches; cap<=3/uploader/tranche;
# family cap ceil(frac*N), floor >=1 dev / >=5 exam for families >=10% supply.
order = sorted(CELLS, key=lambda c: cells[c]["composition_capped"] / CELLS[c][2])
used_up, alloc, dev_sel = set(), {}, []
for cell in order:
    exam, dev, gate, act, bod = CELLS[cell]; adm = adms[cell]
    frac = 0.60 if cell == "blow_metal" else 0.50
    fam_share = collections.Counter(adm.values())
    big_fams = {f for f, n in fam_share.items() if n >= 0.10 * len(adm)}
    tranches = [("exam", exam), ("dev", dev), ("dev_reserve", 8 if dev else 0)]
    state, chosen_all = {}, []
    for phase in ["floor", "fill"]:
        for tname, tn in tranches:
            if not tn: continue
            st = state.setdefault(tname, {"chosen": [], "per_fam": collections.Counter(), "up": collections.Counter()})
            fam_cap = {f: max(1, math.ceil(frac * tn)) for f in fam_share}
            if len(fam_share) == 1: fam_cap = {list(fam_share)[0]: tn}
            floor = 5 if tname == "exam" else 1
            for f in sorted(adm, key=lambda f: (cells[cell]["family_capped"].get(adm[f], 0), hashlib.sha256(f.encode()).hexdigest())):
                if len(st["chosen"]) >= tn: break
                u = info[f]["uploader"]
                if f in chosen_all or f in st["chosen"] or u in used_up or st["up"][u] >= 3: continue
                if any(u in o["up"] for k, o in state.items() if k != tname): continue
                if st["per_fam"][adm[f]] >= fam_cap.get(adm[f], 0): continue
                if phase == "floor" and (adm[f] not in big_fams or st["per_fam"][adm[f]] >= floor): continue
                st["chosen"].append(f); st["up"][u] += 1; st["per_fam"][adm[f]] += 1
        # after floor phase, do not lock uploaders yet
    for tname, tn in tranches:
        if not tn: continue
        st = state[tname]; chosen_all += st["chosen"]
    alloc[cell] = {"tranches": {t: {"need": n, "allocated": len(state[t]["chosen"]),
        "families": dict(state[t]["per_fam"]), "pass": len(state[t]["chosen"]) >= n}
        for t, n in tranches if n},
      "uploaders": len({info[f]["uploader"] for f in chosen_all}),
      "disjoint_pass": all(len(state[t]["chosen"]) >= n for t, n in tranches if n)
                       and cells[cell]["gate_pass_metadata_upper_bound"]}
    used_up |= {info[f]["uploader"] for f in chosen_all}
    if dev:
        for rank, f in enumerate(state["dev"]["chosen"] + state["dev_reserve"]["chosen"]):
            r = info[f]
            dev_sel.append({"clip_id": f, "cell": cell, "action": act, "body": bod,
              "family": adm[f], "uploader": r["uploader"], "license": r["license"],
              "title": r["title"], "split": split[f],
              "tranche": "dev" if rank < dev else "dev_reserve", "rank": rank})
    # exam ids are NOT written out (no sealed exam material created here);
    # only counts. Exam allocation existence is the supply proof.
result = {"schema": "ecological-supply-counts-v6", "date": "2026-12-19",
  "manifest_sha256": hashlib.sha256((HERE / "MANIFEST-V6.md").read_bytes()).hexdigest(),
  "source": "local FSD50K metadata+ground truth; counts upper bounds",
  "seen_burned_ids_excluded": len(g["seen_ids"]), "burned_uploaders_excluded": len(g["excl_up"]),
  "cells": cells, "allocation_order_scarcest_first": order, "allocation": alloc,
  "not_established": ["isolation", "duration", "two-annotator truth", "fingerprint/session", "privacy content"],
  "verdict": "metadata gate pass (upper bound)" if all(a["disjoint_pass"] for a in alloc.values())
             else "STOP shortfall: " + ",".join(c for c, a in alloc.items() if not a["disjoint_pass"])}
(HERE / "supply-counts-v6.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")
(HERE / "dev-selection.json").write_text(json.dumps(
    {"schema": "ecological-dev-selection-v6", "clips": dev_sel}, indent=1) + "\n")
for c in CELLS:
    v, a = cells[c], alloc[c]
    print(f"{c:24s} gate={v['gate']} screened={v['screened']}/{v['uploaders']}up comp={v['composition_capped']} "
          f"alloc={ {t: s['allocated'] for t, s in a['tranches'].items()} } pass={a['disjoint_pass']} fam={v['family_capped']}")
print(result["verdict"], "| dev selection", len(dev_sel))
