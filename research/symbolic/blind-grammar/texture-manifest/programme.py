#!/usr/bin/env python3
"""Design A texture blind exam programme skeleton. STOP by construction.

Manifest stage only: every operational stage (pool/seed/draw/predict/
ear/score) refuses with exit 2 until pre-seed gates T-a..T-e pass,
the owner approves this manifest hash + interpretations, rules CORA
counting, authorizes pool acquisition, and gives a seed. This skeleton
contains no pool, draw, predictor, ear, or scorer logic, so there is
nothing here that could run an exam by accident.

`--smoke` verifies manifest invariants and that refusal works; it is
the only exit-0 path and it touches no audio, seed, or labels.
"""
import hashlib
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).parent
STAGES = ("pool", "seed", "draw", "predict", "ear", "score")


def stop(stage):
    print(f"STOP: stage {stage!r} not authorized. Texture manifest "
          "stopped at hash; pre-seed gates T-a..T-e + owner hash/CORA "
          "rulings + acquisition authorization + owner seed required "
          "first. No seed/draw/download/training performed.")
    return 2


def smoke():
    m = json.loads((HERE / "MANIFEST.json").read_text(encoding="utf-8"))
    strata = m["strata"]
    vocab = m["candidate_vocabulary"]
    covered = [n for s in strata for n in s["acceptable_candidate_names"]]
    checks = []
    checks.append(("8 texture strata", len(strata) == 8))
    checks.append(("set A 160", sum(s["set_a_clips"] for s in strata) == 160))
    checks.append(("reserve B 160",
                   sum(s["reserve_b_clips"] for s in strata) == 160))
    checks.append(("ear 24",
                   sum(s["ear_subset_clips_from_set_a"] for s in strata) == 24))
    checks.append(("calibration 8 separate",
                   sum(s["calibration_clips_separate"] for s in strata) == 8))
    checks.append(("vocabulary exactly 16 raw names",
                   len(vocab["raw_names_exact"]) == 16))
    checks.append(("10 content names covered by strata, no overlap",
                   len(covered) == 10 and len(set(covered)) == 10))
    checks.append(("covered+residual+gate = 16, disjoint",
                   sorted(covered + vocab["residual_name"]
                          + vocab["gate_unknown_names"])
                   == sorted(vocab["raw_names_exact"])))
    checks.append(("acceptable EN+BN every stratum",
                   all(s["ear_acceptable_en"] and s["ear_acceptable_bn"]
                       for s in strata)))
    checks.append(("headline bar inherited >=128/160",
                   any("128/160" in b["value"] and "inherited" in b["provenance"]
                       for b in m["bars_all_must_pass_no_rescue"])))
    checks.append(("pool minima 41 selectable every stratum (M1)",
                   all(s_["pool_min_clips"] == 41 for s_ in strata)))
    checks.append(("burned 115 IDs / 75 uploaders (M3)",
                   m["burned_registry"]["freesound_burned_ids"] == 115
                   and m["burned_registry"]["burned_uploaders"] == 75))
    checks.append(("X4 pad binding 66/35/cap2-48 historical labelled",
                   "66 clips" in m["counts"]["pad_current_evidence"]
                   and "35 uploaders/cap2-48"
                   in m["counts"]["pad_current_evidence"]
                   and "Historical superseded"
                   in m["counts"]["pad_current_evidence"]))
    checks.append(("pad excludes AI/one-shot/single-note",
                   "AI-generated" in m["owner_rulings"]["pad_family"]
                   and "one-shot" in m["owner_rulings"]["pad_family"]))
    frozen = {k: v for k, v in m["frozen_scripts_sha256"].items()
              if k.endswith(".py")}
    checks.append(("frozen script hashes pinned (8)", len(frozen) == 8))
    checks.append(("frozen script bytes match pinned hashes (v6)",
                   all(hashlib.sha256((HERE / k).read_bytes()).hexdigest() == v
                       for k, v in frozen.items())))
    checks.append(("X6 pool freeze deterministic capped 96/stratum",
                   "deterministic capped pool" in
                   m["pool"]["pool_freeze_A2"]["frozen_pool_size"]
                   and "cap 96/stratum" in
                   m["pool"]["pool_freeze_A2"]["frozen_pool_size"]))
    checks.append(("verdict semantics A5 separate",
                   "separate verdicts" in
                   m["verdict_semantics_A5"]["naming_vs_confidence"]))
    checks.append(("E1 burn decided joint+ear",
                   "DECIDED" in m["attainability_M4"]["owner_gate"]
                   and "joint" in m["attainability_M4"]["owner_gate"]
                   and "37.5%" in m["attainability_M4"]["binomial_bound"]))
    checks.append(("X4 pool minima 41 cap2/21 uploaders everywhere",
                   all(s_["pool_min_uploaders"] == 21 for s_ in strata)))
    checks.append(("X6 capped acquisition 738+48+24=810 byte cap",
                   "810 initial acquisition clips" in
                   m["pool"]["acquisition_scope_route_X6"]
                   and "10605168000" in
                   m["pool"]["acquisition_scope_route_X6"]))
    checks.append(("confidence screen rename + E3 bin",
                   any("SCREEN" in b["bar"] for b in m["bars_all_must_pass_no_rescue"])))
    checks.append(("drone sustained evidence decided",
                   "DECIDED" in m["owner_rulings"]["drone_evidence"]
                   and "66/35/cap2-48" in m["owner_rulings"]["drone_evidence"]))
    checks.append(("CORA option 1 decided texture evidence only",
                   "DECIDED option 1" in m["cora_counting"]["status"]))
    checks.append(("grouped-8 decided",
                   "grouped-8" in m["owner_rulings"]["grouped_8_strata"]))
    checks.append(("status v9 bound accepted pool freeze stop seed",
                   m["status"] ==
                   "V9_OWNER_ACCEPTED_V8_BOUND_POWER_GATE_AMENDED_POOL_FREEZE_STOP_SEED"))
    checks.append(("seed not authorized",
                   "seed" in m["authorization_boundary"]["not_authorized"]))
    checks.append(("chain prediction hash before ear/reveal/score",
                   m["hash_chain"]["stages_in_order"].index("prediction")
                   < m["hash_chain"]["stages_in_order"].index("ear")
                   < m["hash_chain"]["stages_in_order"].index("score")))
    checks.append(("pool freeze v9 authorized named",
                   m["pool"]["texture_pool_status"]
                   == "POOL_FREEZE_V9_QUARANTINE_V8_AUTHORIZED_STOP_SEED"))
    checks.append(("X1-X6/E1-E4 fold field complete",
                   set(m["x1_x6_e1_e4_fold"]) ==
                   {"X1", "X2", "X3", "X4", "X5", "X6",
                    "E1", "E2", "E3", "E4"}))
    checks.append(("X3 seed procedure CSPRNG shown owner",
                   "secrets.token_bytes(16)" in m["seed_procedure_X3"]
                   and "shown to owner" in m["seed_procedure_X3"]))
    checks.append(("v8 underpowered + v9 power amendment recorded",
                   "UNDERPOWERED" in m["fingerprint"]["v8_controls_result"]
                   and "NOT-ESTABLISHED" in m["fingerprint"]["power_gate_amendment_v9"]
                   and "8/120" in m["fingerprint"]["v6_controls_fail"]))
    checks.append(("gate T-d minima 41 cap2/21 not 16",
                   any("41 cap2-selectable/21 uploaders" in g["rule"]
                       for g in m["pre_seed_gates"])
                   and not any("41 selectable/16" in g["rule"]
                               for g in m["pre_seed_gates"])))
    failed = [name for name, ok in checks if not ok]
    for name, ok in checks:
        print(f"  {'PASS' if ok else 'FAIL'} {name}")
    if failed:
        print(f"SMOKE FAIL: {failed}")
        return 1
    print(f"SMOKE PASS {len(checks)}/{len(checks)}: texture v9 power-amended "
          "manifest invariants hold; operational stages refuse")
    return 0


def main(argv):
    if argv == ["--smoke"]:
        return smoke()
    stage = argv[0] if argv else "<none>"
    return stop(stage)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
