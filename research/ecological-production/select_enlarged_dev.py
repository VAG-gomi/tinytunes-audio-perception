#!/usr/bin/env python3
"""Enlarge family-balance ecological dev: selection only.
Dev 30/cell + reserve 6/cell, family quotas per DEV-ENLARGE-PLAN.md.
Licence-clean screens reused from supply_counts_v5 head (Tier-A family,
CC0/CC-BY exact, burned/seen ID + burned uploader exclusion,
modifier/privacy/child). Constructive exam allocation (seen 40/cell,
unseen blow_liquid 30, S6 30) must also exist uploader-disjoint from
dev pool and across cells; exam IDs are NOT written out.
No sealed exam, no seed, no ear. Selection JSON is local only."""
import collections, hashlib, json, pathlib, zipfile
HERE = pathlib.Path(__file__).parent
src = (HERE / "supply_counts_v5.py").read_text()
head = src.split("\ncells={}")[0]
head = "\n".join(l for l in head.splitlines() if "MANIFEST-V5" not in l)
g = {"__file__": str(HERE / "supply_counts_v5.py")}
exec(head, g)
info, candidates, screen = g["info"], g["candidates"], g["screen"]

mz = zipfile.ZipFile(g["RAW"] / "FSD50K.metadata.zip")
split = {}
for fn, sp in [("dev_clips_info_FSD50K.json", "dev"),
               ("eval_clips_info_FSD50K.json", "eval")]:
    for k in json.loads(mz.read("FSD50K.metadata/" + fn)):
        split[k] = sp

CELLS = {  # cell: (action, body)
    "strike_metal": ("strike", "metal"),
    "strike_membrane": ("strike", "membrane"),
    "pluck_string": ("pluck", "string"),
    "blow_metal": ("blow", "metal"),
    "vocalize_vocal_tract": ("vocalize", "vocal-tract"),
    "liquid_liquid": ("liquid-event", "liquid"),
    "blow_liquid": ("blow", "liquid"),
    "S6_unidentifiable": ("UNKNOWN", "UNKNOWN"),
}
EXAMQ = {
    "strike_metal": {"Bell": 14, "Cymbal": 13, "Gong": 13},
    "strike_membrane": {"Bass_drum": 10, "Snare": 14, "Drum_only": 11, "Tabla": 5},
    "pluck_string": {"Guitar": 20, "Harp": 20},
    "blow_metal": {"Brass": 12, "Harmonica": 14, "Trumpet": 14},
    "vocalize_vocal_tract": {"Bark": 10, "Bird": 10, "Singing": 10, "Speech": 10},
    "liquid_liquid": {"Drip": 8, "Pour": 8, "Rain": 8, "Splash": 8, "Stream": 8},
    "blow_liquid": {"Boiling": 15, "Gurgling": 15},
    "S6_unidentifiable": {"Engine": 15, "Train": 15},
}
DEVQ = {
    "strike_metal": {"Bell": 10, "Cymbal": 10, "Gong": 10},
    "strike_membrane": {"Bass_drum": 8, "Snare": 8, "Drum_only": 7, "Tabla": 7},
    "pluck_string": {"Guitar": 15, "Harp": 15},
    "blow_metal": {"Brass": 10, "Harmonica": 10, "Trumpet": 10},
    "vocalize_vocal_tract": {"Bark": 8, "Bird": 8, "Singing": 7, "Speech": 7},
    "liquid_liquid": {"Drip": 6, "Pour": 6, "Rain": 6, "Splash": 6, "Stream": 6},
}
RESQ = {
    "strike_metal": {"Bell": 2, "Cymbal": 2, "Gong": 2},
    "strike_membrane": {"Bass_drum": 2, "Snare": 1, "Drum_only": 2, "Tabla": 1},
    "pluck_string": {"Guitar": 3, "Harp": 3},
    "blow_metal": {"Brass": 2, "Harmonica": 2, "Trumpet": 2},
    "vocalize_vocal_tract": {"Bark": 2, "Bird": 1, "Singing": 2, "Speech": 1},
    "liquid_liquid": {"Drip": 2, "Pour": 1, "Rain": 1, "Splash": 1, "Stream": 1},
}
ORDER = ["pluck_string", "blow_metal", "strike_membrane", "blow_liquid",
         "strike_metal", "vocalize_vocal_tract", "S6_unidentifiable",
         "liquid_liquid"]

adms, screens = {}, {}
for cell in CELLS:
    cand = candidates(cell)
    adm, reasons = screen(cell, cand)
    adms[cell] = adm
    screens[cell] = {"candidates": len(cand), "screened": len(adm),
                     "excluded": dict(sorted(reasons.items())),
                     "licences": dict(sorted(collections.Counter(
                         "CC0" if "publicdomain" in info[f]["license"]
                         else "CC-BY" for f in adm).items())),
                     "families_screened": dict(sorted(
                         collections.Counter(adm.values()).items()))}

existing = json.loads((HERE / "dev-acquisition.json").read_text())["records"]
existing_ids = {r["clip_id"] for r in existing}
existing_up = {r["uploader"] for r in existing}

fam_stats, fam_up_count = {}, {}
for cell, adm in adms.items():
    for fam in set(adm.values()):
        ids = [f for f in adm if adm[f] == fam]
        ups = collections.Counter(info[f]["uploader"] for f in ids)
        fam_stats[(cell, fam)] = {"screened": len(ids),
                                  "uploaders": len(ups),
                                  "capped_le3": sum(min(v, 3) for v in ups.values())}
    for f, fam in adm.items():
        k = (cell, fam, info[f]["uploader"])
        fam_up_count[k] = fam_up_count.get(k, 0) + 1


def allocate():
    used_up, used_ids = set(), set()
    selection, alloc = [], {}
    for cell in ORDER:
        tranches = [("exam", EXAMQ[cell])]
        if cell in DEVQ:
            tranches += [("dev", DEVQ[cell]), ("dev_reserve", RESQ[cell])]
        total_dem = collections.Counter()
        for _, q in tranches:
            for fam, n in q.items():
                total_dem[fam] += n
        tasks = []
        for ti, (tname, q) in enumerate(tranches):
            for fam, n in q.items():
                scarcity = total_dem[fam] / fam_stats[(cell, fam)]["capped_le3"]
                tasks.append((-scarcity, ti, fam, tname, n))
        tasks.sort()
        state = {t: {"chosen": [], "per": collections.Counter(),
                     "up": collections.Counter()} for t, _ in tranches}
        owner = {}  # uploader -> exam | devpool (dev+reserve one pool)
        adm = adms[cell]
        for neg_scarcity, ti, fam, tname, n in tasks:
            pool = "exam" if tname == "exam" else "devpool"
            scarce = -neg_scarcity > 0.35
            while state[tname]["per"][fam] < n:
                best, bestkey = None, None
                for f, fm in adm.items():
                    if fm != fam:
                        continue
                    u = info[f]["uploader"]
                    if f in used_ids or any(
                            f in state[t]["chosen"] for t, _ in tranches):
                        continue
                    if u in used_up or owner.get(u, pool) != pool:
                        continue
                    if tname == "exam" and u in existing_up:
                        continue
                    pool_up = sum(state[t]["up"][u] for t, _ in tranches
                                  if ("exam" if t == "exam" else "devpool") == pool)
                    if pool_up >= 3:
                        continue
                    pack = pool_up if scarce else -pool_up
                    if scarce:
                        # exact bin-packing for scarce families: prefer
                        # uploader capacity that just fits remaining quota
                        rem_q = n - state[tname]["per"][fam]
                        rem_cap = min(3, fam_up_count[(cell, fam, u)]) - pool_up
                        waste = rem_cap - rem_q
                        fit = (0, waste) if waste >= 0 else (1, -rem_cap)
                    else:
                        fit = (0, 0)
                    key = (-pack, fit,
                           0 if tname != "exam" and f in existing_ids else 1,
                           -min(fam_up_count[(cell, fam, u)], 3),
                           hashlib.sha256(
                               ("eco-dev-enlarge-v1:" + f).encode()).hexdigest())
                    if bestkey is None or key < bestkey:
                        bestkey, best = key, f
                if best is None:
                    break
                u = info[best]["uploader"]
                owner[u] = pool
                state[tname]["chosen"].append(best)
                state[tname]["per"][fam] += 1
                state[tname]["up"][u] += 1
        alloc[cell] = {}
        act, bod = CELLS[cell]
        for tname, q in tranches:
            st = state[tname]
            alloc[cell][tname] = {
                "need": sum(q.values()), "allocated": len(st["chosen"]),
                "families": dict(sorted(st["per"].items())),
                "quota": q, "uploaders": len(st["up"]),
                "existing_reused": sum(f in existing_ids for f in st["chosen"]),
                "pass": len(st["chosen"]) >= sum(q.values())
                        and all(st["per"][fam] >= n for fam, n in q.items())}
            used_ids.update(st["chosen"])
            used_up.update(st["up"])
            if tname != "exam":
                for rank, f in enumerate(st["chosen"]):
                    r = info[f]
                    selection.append({
                        "clip_id": f, "cell": cell, "action": act, "body": bod,
                        "family": adm[f], "uploader": r["uploader"],
                        "license": r["license"], "title": r["title"],
                        "split": split[f], "tranche": tname, "rank": rank})
    return selection, alloc


if __name__ == "__main__":
    selection, alloc = allocate()
    assert len({r["clip_id"] for r in selection}) == len(selection), \
        "duplicate clip in selection"
    assert all(r["license"] in g["LIC"] for r in selection)
    for cell, quota in DEVQ.items():
        got = collections.Counter(r["family"] for r in selection
                                  if r["cell"] == cell
                                  and r["tranche"] == "dev")
        assert dict(got) == quota, (cell, got, quota)
    up_cell = collections.Counter((r["cell"], r["uploader"])
                                  for r in selection)
    assert max(up_cell.values()) <= 3
    up_cells = collections.defaultdict(set)
    for r in selection:
        up_cells[r["uploader"]].add(r["cell"])
    assert all(len(v) == 1 for v in up_cells.values())
    ok = all(a[t]["pass"] for a in alloc.values() for t in a)
    supply = {
        "schema": "ecological-dev-enlarge-supply-v1", "date": "2026-12-20",
        "plan": "DEV-ENLARGE-PLAN.md",
        "screens": screens,
        "family_stats": {f"{c}|{f}": v for (c, f), v in sorted(fam_stats.items())},
        "allocation": alloc,
        "dev_selection_n": len(selection),
        "existing_reused": sum(r["clip_id"] in existing_ids for r in selection),
        "licences_selected": dict(sorted(collections.Counter(
            "CC0" if "publicdomain" in r["license"] else "CC-BY"
            for r in selection).items())),
        "exam_ids_written": False,
        "not_established": ["isolation", "two-annotator truth",
                            "fingerprint/session", "privacy content",
                            "annotation attrition reserve scarce families"],
        "verdict": "metadata allocation pass (upper bound)" if ok
                   else "STOP allocation shortfall",
    }
    (HERE / "dev-enlarged-supply.json").write_text(
        json.dumps(supply, indent=1, sort_keys=True) + "\n")
    (HERE / "dev-enlarged-selection.json").write_text(json.dumps(
        {"schema": "ecological-dev-enlarged-selection-v1",
         "clips": selection}, indent=1) + "\n")
    for cell in ORDER:
        for tname, a in alloc[cell].items():
            print(cell, tname, a["allocated"], "/", a["need"], a["families"],
                  "up", a["uploaders"], "existing", a["existing_reused"],
                  "pass", a["pass"])
    print(supply["verdict"], "| selection", len(selection),
          "| existing reused", supply["existing_reused"],
          "| licences", supply["licences_selected"])
