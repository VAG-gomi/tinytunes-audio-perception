"""Sweep/score route-competition naming on fixture families.

Corpus-blind fix v2: weights are swept on the 48 sweep
fixtures (variants 0-3 of naming_route_fixtures); holdout
variants 4-7 are scored only with --holdout at final
scoring. Feature computation is cached to JSON because
pure-Python naming_features is slow; the cache stores the
exact feature dicts the router saw.

Usage:
  python3 research/tools/naming_route_sweep.py [--holdout]
      [--cache PATH] [--workers N]
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).parent))


def _one(job):
    family_idx, variant = job
    import naming_route_fixtures as fx
    from ministries.measure import naming_features
    samples, expected, meta = fx.fixture(family_idx, variant)
    return {"meta": meta, "expected": expected,
            "features": naming_features(samples)}


def load_cache(cache_path: Path, variants, workers: int):
    import naming_route_fixtures as fx
    manifest_hash = hashlib.sha256(
        json.dumps(fx.MANIFEST, sort_keys=True).encode()).hexdigest()
    jobs = [(fi, v) for fi in range(len(fx.FAMILIES)) for v in variants]
    cached = {}
    if cache_path.is_file():
        data = json.loads(cache_path.read_text())
        if data.get("manifest_hash") == manifest_hash:
            cached = {(r["meta"]["family"], r["meta"]["variant"]): r
                      for r in data["rows"]}
    rows, todo = [], []
    for fi, v in jobs:
        key = (fx.FAMILIES[fi][0], v)
        if key in cached:
            rows.append(cached[key])
        else:
            todo.append((fi, v))
    if todo:
        with Pool(workers) as pool:
            rows.extend(pool.map(_one, todo))
        rows.sort(key=lambda r: (r["meta"]["family"],
                                 r["meta"]["variant"]))
        merged = dict(cached)
        for r in rows:
            merged[(r["meta"]["family"], r["meta"]["variant"])] = r
        cache_path.write_text(json.dumps(
            {"manifest_hash": manifest_hash,
             "rows": sorted(merged.values(),
                            key=lambda r: (r["meta"]["family"],
                                           r["meta"]["variant"]))}))
    return manifest_hash, rows


def score(rows):
    from ministries.naming import name_from_features
    per_family = defaultdict(lambda: [0, 0])
    confusion = Counter()
    results = []
    for r in rows:
        named = name_from_features(r["features"])
        ok = named["name"] in r["expected"]
        fam = r["meta"]["family"]
        per_family[fam][1] += 1
        per_family[fam][0] += ok
        confusion[(fam, named["name"], ok)] += 1
        results.append({**r["meta"], "name": named["name"],
                        "confidence": named["confidence"]["confidence"],
                        "ok": ok, "expected": r["expected"]})
    return per_family, confusion, results


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--holdout", action="store_true",
                    help="score holdout variants 4-7 (final only)")
    ap.add_argument("--cache", default=str(
        ROOT / "research" / "tools" / "naming_route_cache.json"))
    ap.add_argument("--workers", type=int, default=4)
    args = ap.parse_args()
    variants = [4, 5, 6, 7] if args.holdout else [0, 1, 2, 3]
    manifest_hash, rows = load_cache(Path(args.cache), variants,
                                     args.workers)
    per_family, confusion, results = score(rows)
    total = sum(v[0] for v in per_family.values())
    print(f"manifest sha256 {manifest_hash}")
    print(f"{'holdout' if args.holdout else 'sweep'}: "
          f"{total}/{len(rows)}")
    for fam in sorted(per_family):
        ok, n = per_family[fam]
        print(f"  {fam}: {ok}/{n}")
    for r in results:
        if not r["ok"]:
            print(f"  MISS {r['family']} v{r['variant']} "
                  f"-> {r['name']} conf {r['confidence']} "
                  f"expected {r['expected']}")
    match_conf = [r["confidence"] for r in results if r["ok"]]
    miss_conf = [r["confidence"] for r in results if not r["ok"]]
    if match_conf and miss_conf:
        print(f"confidence mean match {sum(match_conf)/len(match_conf):.3f} "
              f"miss {sum(miss_conf)/len(miss_conf):.3f} "
              f"high-conf misses "
              f"{sum(1 for c in miss_conf if c >= 0.75)}/{len(miss_conf)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
