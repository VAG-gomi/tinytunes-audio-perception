"""FIX2 stage 4: generate + score fresh holdout ONCE.
Seed derivation and recipes per GENERATOR-SPEC.md; holdout boom
uses the v2 boom recipe (tau 0.15, interval 1.0-2.2) targeting
measured env_cv >=1.5. Run only after tuning is frozen; any
tuning after this burns the holdout and fails the card."""
from __future__ import annotations
import hashlib, json, math, random, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

H = Path.home()
ROOT = H / "workspace/tinytunes-audio-perception"
CB = H / "workspace/tinytunes-blind-test/corpus-blind"
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(CB / "fix2"))
sys.path.insert(0, str(ROOT / "research/tools"))
import stage1_probe as sp  # noqa
import naming_route_fixtures as fx  # noqa
from ministries.measure import naming_features  # noqa
from ministries.naming import name_from_features, _compete  # noqa

MANIFEST_BYTES = (CB / "fix2/MANIFEST.json").read_bytes()
OWNER_SEED = "54"
SR = sp.SR

def holdout_clap(rng, dur, shape, mech):
    n = int(dur * SR); out = [0.0] * n
    if shape == "boom_crackle_clap":
        # v2 boom variant exactly (spec: holdout boom decay /
        # crackle density set to target env_cv >=1.5)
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
    return sp.clap_trains(rng, dur, shape, mech)

SYNTH = dict(sp.SYNTH)
SYNTH["clap_trains"] = holdout_clap

def slot_rng(family, slot, draw_index):
    digest = hashlib.sha256(
        MANIFEST_BYTES + OWNER_SEED.encode() + family.encode()
        + b"holdout" + str(slot).encode()
        + str(draw_index).encode()).digest()
    return random.Random(int.from_bytes(digest, "big")), digest.hex()

def one_slot(job):
    fam, slot = job
    shape = fam["shapes_per_half"][slot]
    dur = fam["duration_multiset_sec_each_half"][
        (slot + fam["shape_duration_rotation_offset"]) % 4]
    lo, hi = fam["holdout_range"]
    exclusions = []
    for draw_index in (0, 1):
        rng, digest = slot_rng(fam["family"], slot, draw_index)
        mech = rng.uniform(lo, hi)
        samples = SYNTH[fam["family"]](rng, dur, shape, mech)
        fail = sp.technical_failure(samples)
        if fail is None:
            break
        exclusions.append({"draw_index": draw_index, "criterion": fail})
    else:
        return {"family": fam["family"], "slot": slot, "shape": shape,
                "duration_sec": dur, "mechanism_value": mech,
                "seed_digest": digest, "exclusions": exclusions,
                "technical_miss": True, "ok": False,
                "expected": fam["expected_labels_by_shape"][shape],
                "name": None, "confidence": None}
    feats = naming_features(samples)
    named = name_from_features(feats)
    win, win_score, run, run_score, margin = _compete(feats)
    return {"family": fam["family"], "slot": slot, "shape": shape,
            "duration_sec": dur,
            "mechanism_dimension": fam["mechanism_dimension"],
            "mechanism_value": round(mech, 6),
            "seed_digest": digest, "draw_index": draw_index,
            "exclusions": exclusions, "technical_miss": False,
            "expected": fam["expected_labels_by_shape"][shape],
            "name": named["name"],
            "ok": named["name"] in fam["expected_labels_by_shape"][shape],
            "confidence": named["confidence"]["confidence"],
            "evidence": named["evidence"],
            "winner_route": win, "winner_score": win_score,
            "runner_route": run, "runner_score": run_score,
            "margin": margin, "features": feats}

def main():
    manifest = json.loads(MANIFEST_BYTES)
    jobs = [(fam, slot) for fam in manifest["families"]
            for slot in range(4)]
    with ProcessPoolExecutor(max_workers=4) as ex:
        rows = list(ex.map(one_slot, jobs))
    params = [{"family": r["family"], "slot": r["slot"],
               "shape": r["shape"], "duration_sec": r["duration_sec"],
               "mechanism_value": r.get("mechanism_value"),
               "seed_digest": r["seed_digest"],
               "exclusions": r["exclusions"]} for r in rows]
    param_hash = hashlib.sha256(
        json.dumps(params, sort_keys=True).encode()).hexdigest()
    out = {"seed": OWNER_SEED, "half": "holdout",
           "drawn_parameters_sha256": param_hash, "rows": rows}
    path = CB / "fix2/stage4-holdout-results.json"
    path.write_text(json.dumps(out, indent=1))
    ok = sum(r["ok"] for r in rows)
    print(f"holdout {ok}/48  params sha256 {param_hash}")
    from collections import defaultdict
    per = defaultdict(lambda: [0, 0])
    for r in rows:
        per[r["family"]][1] += 1; per[r["family"]][0] += r["ok"]
        if not r["ok"]:
            print("MISS", r["family"], r["shape"], r["slot"],
                  "->", r["name"], r["confidence"],
                  "exp", r["expected"])
    print(dict(sorted(per.items())))
    print("wrote", path,
          hashlib.sha256(path.read_bytes()).hexdigest())

if __name__ == "__main__":
    main()
