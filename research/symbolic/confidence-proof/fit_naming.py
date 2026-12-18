"""Fit-half naming recalibration (FIXTURE-EXPANSION-PLAN.md s3).

Runs ONLY fit-half naming rows: overall fit fixtures (old
order-parity + expanded explicit) through the same WAV door
as calibration, plus naming-kind fit rows on samples.
Score fixtures are never generated-and-named here
(naming_kind_fixtures(split='fit')).  Chooses smallest delta
in {0.00..0.05} with fit stated mean >= fit measured - 0.10,
recomputing stated exactly through _margin_confidence with
NAMING_EDGE_SHIFT monkeypatched per grid value.
"""
import sys, tempfile
from pathlib import Path

ROOT = Path.home() / "workspace/tinytunes-connections-clean"
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "research/tools"))
import confidence_calibration as cc
import ministries.naming as nm

rows = []  # (fixture, name, features, correct)

old = cc.fixtures()
split_of = {name: ("fit" if i % 2 == 0 else "score")
            for i, (name, _s, _t) in enumerate(old)}
expanded = cc.expanded_fixtures()
split_of.update({name: t["split"] for name, _s, t in expanded})

with tempfile.TemporaryDirectory() as td:
    for name, samples, truth in old + expanded:
        if "name_any" not in truth or split_of[name] != "fit":
            continue
        p = Path(td) / f"{name}.wav"
        cc.write_wav(p, samples)
        decoded, _report = nm._decode_mono_report(str(p), None)
        f = nm.naming_features(decoded)
        result = nm.name_from_features(f)
        correct = any(k in result["name"]
                      for k in truth["name_any"])
        rows.append((name, result["name"], f, correct))
        print(name, "->", result["name"],
              result["confidence"]["confidence"], "correct", correct)

for fx in cc.naming_kind_fixtures(split="fit"):
    f = nm.naming_features(fx["samples"])
    result = nm.name_from_features(f)
    correct = any(k in result["name"] for k in fx["acceptable"])
    rows.append((fx["name"], result["name"], f, correct))
    print(fx["name"], "->", result["name"],
          result["confidence"]["confidence"], "correct", correct)

n = len(rows)
measured = sum(r[3] for r in rows) / n
print(f"\nfit rows n={n} measured={measured:.4f} "
      f"target stated >= {measured - 0.10:.4f}")
chosen = None
for step in range(6):
    delta = step / 100
    nm.NAMING_EDGE_SHIFT = delta
    stated = [nm._margin_confidence(name, f)[0]
              for _fx, name, f, _c in rows]
    mean = sum(stated) / n
    ok = mean >= measured - 0.10
    print(f"delta={delta:.2f} fit stated mean={mean:.4f} "
          f"diff={mean - measured:+.4f} satisfies={ok}")
    if ok and chosen is None:
        chosen = delta
if chosen is None:
    chosen = 0.05
    print("no delta satisfies; cap binds, delta=0.05 per plan")
print(f"CHOSEN DELTA = {chosen:.2f}")
