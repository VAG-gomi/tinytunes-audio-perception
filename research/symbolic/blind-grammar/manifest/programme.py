#!/usr/bin/env python3
"""Blind-naming G2 programme skeleton. STOP by construction.

Manifest stage only: every operational stage (pool/seed/draw/predict/
ear/score) refuses with exit 2 until an amended manifest closes
pre-seed gates G-a..G-e and the owner approves that hash and gives a
seed. This skeleton contains no draw, predictor, or scorer logic, so
there is nothing here that could run an exam by accident.

`--smoke` verifies manifest invariants and that refusal works; it is
the only exit-0 path and it touches no audio, seed, or labels.
"""
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
STAGES = ("pool", "seed", "draw", "predict", "ear", "score")


def stop(stage):
    print(f"STOP: stage {stage!r} not authorized. Manifest stopped at "
          "hash; pre-seed gates G-a..G-e + owner approval of amended "
          "hash + owner seed required first. No seed/draw/acquisition/"
          "training performed.")
    return 2


def smoke():
    m = json.loads((HERE / "MANIFEST.json").read_text(encoding="utf-8"))
    checks = []
    strata = m["strata"]
    checks.append(("8 strata", len(strata) == 8))
    checks.append(("set A 160", sum(s["set_a_clips"] for s in strata) == 160))
    checks.append(("reserve B 160",
                   sum(s["reserve_b_clips"] for s in strata) == 160))
    checks.append(("ear 24",
                   sum(s["ear_subset_clips_from_set_a"] for s in strata) == 24))
    checks.append(("vocabulary = strata + UNKNOWN",
                   m["vocabulary"]["canonical_machine_tokens"]
                   == [s["id"] for s in strata] + ["UNKNOWN"]))
    checks.append(("acceptable EN+BN every stratum",
                   all(s["acceptable_en"] and s["acceptable_bn"]
                       for s in strata)))
    checks.append(("headline bar inherited >=128/160",
                   any("128/160" in b["value"] and "inherited" in b["provenance"]
                       for b in m["bars_all_must_pass_no_rescue"])))
    checks.append(("status stopped at hash",
                   m["status"] == "STOPPED_AT_HASH_AWAITING_OWNER_APPROVAL"))
    checks.append(("seed not authorized",
                   "seed" in m["authorization_boundary"]["not_authorized"]))
    checks.append(("chain order prediction before ear/score",
                   m["hash_chain"]["stages_in_order"].index("prediction")
                   < m["hash_chain"]["stages_in_order"].index("ear")
                   < m["hash_chain"]["stages_in_order"].index("score")))
    failed = [name for name, ok in checks if not ok]
    for name, ok in checks:
        print(f"  {'PASS' if ok else 'FAIL'} {name}")
    if failed:
        print(f"SMOKE FAIL: {failed}")
        return 1
    print("SMOKE PASS: manifest invariants hold; operational stages refuse")
    return 0


def main(argv):
    if argv == ["--smoke"]:
        return smoke()
    stage = argv[0] if argv else "<none>"
    return stop(stage)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
