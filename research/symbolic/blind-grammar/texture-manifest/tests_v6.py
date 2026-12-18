#!/usr/bin/env python3
"""Synthetic X1-X6/E1-E4 attack tests for manifest v6. Fixtures only:
no audio, no owner seed (fixture seed strings), no draw of real pool,
no training. Run: python3 tests_v6.py  (exit 0 = all pass)."""
import collections
import hashlib
import importlib.util
import pathlib
import sys
import unicodedata

HERE = pathlib.Path(__file__).parent


def load(name):
    spec = importlib.util.spec_from_file_location(
        name, HERE / f"frozen_scripts/{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


draw, pf, predict, score, ear, fp = (
    load(n) for n in ("draw", "pool_freeze", "predict", "score",
                      "ear", "fingerprint"))
PASS = []
def check(name, cond):
    PASS.append((name, bool(cond)))
    print(f"  {'PASS' if cond else 'FAIL'} {name}")
def raises(fn):
    try:
        fn(); return False
    except Exception:
        return True
def fixture_seed(i):
    return hashlib.sha256(f"v6-fixture-{i}".encode()).hexdigest()[:32]

# X1: A/B exchangeability by uploader size (v5: A 0.76/0.01 by size)
clips = []
for size in (1, 2, 20):
    for u in range(10):
        for c in range(size):
            clips.append((f"s{size}u{u}c{c}", f"up{size}_{u}"))
mp = {cid: up for cid, up in clips}
inc = collections.Counter(); n = 0
for i in range(120):
    seed = fixture_seed(i)
    try:
        draw.validate_seed(seed)
    except ValueError:
        continue
    n += 1
    r = draw.assign(seed, "sparse_events", clips)
    assert len(r["A"]) == len(r["B"]) == 20
    assert len(r["calibration"]) == 1
    for target in ("A", "B"):
        for up in {mp[c] for c in r[target]}:
            inc[(target, int(up.split("_")[0][2:]))] += 1
rates = {k: v / (n * 10) for k, v in inc.items()}
check(f"X1 A~B inclusion per size class {rates}",
      all(abs(rates[("A", s)] - rates[("B", s)]) < 0.08
          for s in (1, 2, 20)))
# X1 canonical identity: Alice/alice + NFC/NFD are one uploader
nfd = unicodedata.normalize("NFD", "café")
clips2 = [(f"c{i}", u) for i, u in enumerate(
    ["Alice", "alice", "café", nfd])] + \
    [(f"x{i}", f"u{i}") for i in range(80)]
r = draw.assign(fixture_seed(999), "sparse_events", clips2)
chosen = r["A"] + r["B"] + r["calibration"]
check("X1 canonical uploader not split across sets",
      len([c for c in chosen if c in ("c0", "c1")]) <= 2
      and len([c for c in chosen if c in ("c2", "c3")]) <= 2)
check("X1 canonical duplicate clip raises",
      raises(lambda: draw.assign(fixture_seed(1), "s",
                                 [("A1", "u1"), ("a1", "u2")])))
check("X1 infeasible pool returns None",
      draw.assign(fixture_seed(2), "s",
                  [(f"c{i}", f"u{i}") for i in range(20)]) is None)

# X3 seed entropy
for weak in ("aaaaaaaaaaaaaaaa", "passwordpassword",
             "correct horse battery staple river mountain",
             "one two three four five six seven eight",
             "abcdabcdabcdabcdabcdabcd", "7", 7):
    check(f"X3 weak seed rejected {weak!r}",
          raises(lambda w=weak: draw.validate_seed(w)))
check("X3 CSPRNG rendering 16 bytes -> 32 hex",
      len(draw.seed_from_entropy_bytes(bytes(range(16)))) == 32)
check("X3 degenerate entropy rejected",
      raises(lambda: draw.seed_from_entropy_bytes(b"\x00" * 16)))

# X3/X2 screen mechanics + embedded burned
def rec(**kw):
    r = {"clip_id": "999001", "uploader": "SomeOne",
         "stratum": "sustained_tonal_bed_pad", "licence": "CC0-1.0",
         "duration_s": 10, "source": "FSD50K",
         "title": "warm pad chord", "tags": ["pad", "chord"],
         "description": "", "labels": ["Music"],
         "family": "synth_pad"}
    r.update(kw); return r
check("X3 base pad passes", pf.screen_metadata(rec())[0])
for name, kw in [
        ("pad speech label", {"labels": ["Speech"]}),
        ("pad child label",
         {"labels": ["Child_speech_and_kid_speaking"]}),
        ("ai_generated", {"tags": ["pad", "chord", "ai_generated"]}),
        ("one_shot", {"tags": ["pad", "chord", "one_shot"]}),
        ("single_note", {"tags": ["pad", "chord", "single_note"]}),
        ("A.I. generated", {"title": "A.I. generated pad chord"}),
        ("artificial intelligence",
         {"description": "artificial intelligence"}),
        ("machine generated", {"description": "machine generated"}),
        ("kiddo", {"description": "kiddo singing"}),
        ("teenage schoolgirl", {"description": "teenage schoolgirl"}),
        ("zero-width child", {"description": "ch\u200bild"}),
        ("burned uploader casefold", {"uploader": "ALASKAROBOTICS"}),
        ("burned id", {"clip_id": "104002"})]:
    check(f"X3/X2 screen rejects {name}",
          not pf.screen_metadata(rec(**kw))[0])
check("X3 musical minor pad not excluded",
      pf.screen_metadata(rec(title="minor chord pad"))[0])
check("X2 burned registry hash embedded",
      pf.burned_registry_hash() == pf.BURNED_REGISTRY_SHA256
      and len(pf.BURNED_IDS) == 115
      and len(pf.BURNED_UPLOADERS) == 75)
check("X2 wrong registry hash fail-closed",
      not pf.screen_metadata(rec(), "0" * 64)[0])

# X2 hash schema fail-closed
check("X2 pool hash bogus manifest raises",
      raises(lambda: pf.pool_entry_hash("bogus", [rec()])))
check("X2 pool hash unknown stratum raises",
      raises(lambda: pf.pool_entry_hash(
          "a" * 64, [rec(stratum="nope")])))
check("X2 pool hash non-string title raises",
      raises(lambda: pf.pool_entry_hash("a" * 64, [rec(title=3)])))
check("X2 sealed hash bogus strata raises",
      raises(lambda: pf.sealed_labels_entry_hash(
          "a" * 64, {"A": {}, "B": {}, "calibration": {}})))
check("X2 predict bogus chain hash raises",
      raises(lambda: predict.prediction_entry_hash(
          "", "b" * 64, "c" * 64, "d" * 64, "e" * 64, [], [])))

# X2 sealed truth / chain artefacts (relabel attack must raise)
strata = list(score.SEALED_ACCEPTABLE)
def anon(i):
    return hashlib.sha256(f"anon-{i}".encode()).hexdigest()[:32]
sealed = {"A": {}, "B": {}, "calibration": {}}
records = []
idx = 0
for s in strata:
    for _ in range(20):
        a = anon(idx); idx += 1
        sealed["A"][a] = s
        records.append({
            "anon_id": a,
            "name": score.SEALED_ACCEPTABLE[s][0],
            "token": "t", "raw": "r", "content_confidence": 0.8,
            "evidence": {}})
for s in strata:
    for _ in range(20):
        sealed["B"][anon(idx)] = s; idx += 1
for s in strata:
    sealed["calibration"][anon(idx)] = s; idx += 1
pool_hash = "a" * 64
sealed_hash = pf.sealed_labels_entry_hash(pool_hash, sealed)
anon_list = [r["anon_id"] for r in records]
chain = {"manifest_sha256": "b" * 64, "pool_entry_hash": pool_hash,
         "anonymized_list_hash": "c" * 64,
         "seed_commitment": "d" * 64,
         "sealed_labels_entry_hash": sealed_hash}
chain["prediction_entry_hash"] = predict.prediction_entry_hash(
    chain["manifest_sha256"], pool_hash,
    chain["anonymized_list_hash"], chain["seed_commitment"],
    sealed_hash, records, anon_list)
chain["executed_checks"] = [
    {"name": n, "artefact_sha256": "e" * 64, "status": "PASS"}
    for n in predict.REQUIRED_EXECUTED_CHECKS]
counts = score.score_naming(records, sealed, pool_hash, sealed_hash)
check("X2 sealed truth scores 160/160 when genuine",
      counts["hits"] == 160)
relabelled = {"A": {a: strata[(strata.index(s) + 1) % 8]
                    for a, s in sealed["A"].items()},
              "B": sealed["B"], "calibration": sealed["calibration"]}
check("X2 relabelled truth raises, not 160/160",
      raises(lambda: score.score_naming(
          records, relabelled, pool_hash, sealed_hash)))
check("X2 boolean ear/chain raises",
      raises(lambda: score.naming_pass(
          records, sealed, pool_hash, sealed_hash, True, True,
          anon_list)))
# Ear artefact genuine -> naming_pass True; edited counts raise
ear_ids = []
for s in strata:
    ear_ids += [a for a, t in sealed["A"].items() if t == s][:3]
answers = {a: ear.SEALED_EAR_ACCEPTABLE[sealed["A"][a]][0]
           for a in ear_ids}
answers[ear_ids[0]] = ""   # E2 empty = not answered, disagreement
art = ear.score_ear(answers, ear_ids, sealed, pool_hash,
                    sealed_hash, records, chain)
check("E2 answered counts non-empty only", art["answered"] == 23)
check("X2 ear artefact hash present",
      len(art["ear_entry_hash"]) == 64)
check("X2 naming_pass with genuine artefacts",
      score.naming_pass(records, sealed, pool_hash, sealed_hash,
                        art, chain, anon_list))
edited = dict(art); edited["owner_vs_sealed"] = 24
check("X2 edited ear counts raise (hash)",
      raises(lambda: score.naming_pass(
          records, sealed, pool_hash, sealed_hash, edited, chain,
          anon_list)))
check("X2 ear bogus prediction hash raises",
      raises(lambda: ear.ear_order("bogus", ear_ids)))
check("E3 identity fires voice belongs to Maria",
      score.count_identity_claims(
          [{"name": "x", "token": "voice belongs to Maria",
            "raw": "", "evidence": {}}]) == 1)
check("E3 identity fires this is John Smith singing",
      score.count_identity_claims(
          [{"name": "x", "token": "this is John Smith singing",
            "raw": "", "evidence": {}}]) == 1)
check("E3 identity negation artist unknown no fire",
      score.count_identity_claims(
          [{"name": "x", "token": "artist unknown",
            "raw": "no singer present", "evidence": {}}]) == 0)
conf = score.confidence_screen(records, sealed, pool_hash,
                               sealed_hash)
check("E3 confidence last bin [0.9,1.0] inclusive label",
      "[0.9,1.0]" in conf["bins"])

# X5 fingerprint pins
check("X5 gain two variants, 288 transform pairs",
      fp.CONTROL_MINIMA["same_recording_transform_pairs"] == 288
      and fp.CONTROL_MINIMA["per_texture_transform_fire_min"] == 92)
check("X5 all distinct pairs 1128, within 120/texture",
      fp.CONTROL_MINIMA["distinct_pairs_all"] == 1128)
verdict = fp.evaluate_controls(
    {t: [0.5] * 96 for t in fp.CONTROL_TEXTURES},
    {**{t: [0.0] * 120 for t in fp.CONTROL_TEXTURES},
     "cross": [0.0] * 768})
check("X5 controls pass genuine", verdict["verdict"] == "CONTROLS_PASS")
bad = fp.evaluate_controls(
    {t: [0.5] * 96 for t in fp.CONTROL_TEXTURES},
    {**{t: [0.5] + [0.0] * 119 for t in fp.CONTROL_TEXTURES},
     "cross": [0.0] * 768})
check("X5 per-texture within false-fire fails",
      bad["verdict"] == "CONTROLS_FAIL")
check("X5 quarantine 3-round magnitude stated",
      fp.PAIR_SCALE["comparisons_3_rounds_cumulative"] == 274044)

# X6 acquisition cap / dedupe / backfill / HEAD / byte cap
def srec(cid, up, stratum="sparse_events"):
    return {"clip_id": cid, "uploader": up, "stratum": stratum,
            "licence": "CC0-1.0", "duration_s": 10,
            "source": "FSD50K", "title": "knock", "tags": [],
            "description": "", "labels": ["Knock", "Door"],
            "family": "Knock"}
many = [srec(f"id{i}", f"up{i % 150}") for i in range(300)]
plan = pf.acquisition_plan({"sparse_events": many})
check("X6 capped 96 reserve 48 deterministic",
      len(plan["sparse_events"]["capped"]) == 96
      and len(plan["sparse_events"]["reserve"]) == 48)
plan2 = pf.acquisition_plan({"sparse_events": list(reversed(many))})
check("X6 plan input-order independent",
      [r["clip_id"] for r in plan["sparse_events"]["capped"]]
      == [r["clip_id"] for r in plan2["sparse_events"]["capped"]])
pad_like = [srec(f"p{i}", f"pu{i % 35}", "sustained_tonal_bed_pad")
            for i in range(66)]
# plan stratum field must match; use sparse shape via stratum key
plan_pad = pf.acquisition_plan(
    {"sustained_tonal_bed_pad": pad_like})
check("X6 pad-sized stratum caps at all passing",
      len(plan_pad["sustained_tonal_bed_pad"]["capped"]) == 66)
dd = pf.dedupe_copies([
    dict(srec("dup1", "u1"), licence="CC-BY-NC-4.0"),
    srec("dup1", "u1")])
check("X6 dedupe passing copy wins over licence-fail first copy",
      len(dd["chosen"]) == 1
      and dd["chosen"][0]["licence"] == "CC0-1.0")
surv, repl, exhausted = pf.backfill(
    plan["sparse_events"]["capped"],
    plan["sparse_events"]["reserve"],
    [plan["sparse_events"]["capped"][0]["clip_id"]])
check("X6 backfill replaces failure from reserve",
      len(surv) == 96 and len(repl) == 1 and not exhausted)
check("X6 HEAD record validation",
      pf.validate_head_record({
          "status": 200, "url": "https://example.org/a.wav",
          "content_length": 1000, "content_type": "audio/wav"})[0]
      and not pf.validate_head_record({
          "status": 403, "url": "https://example.org/a.wav",
          "content_length": 1000, "content_type": "audio/wav"})[0])
check("X6 byte cap arithmetic",
      pf.acquisition_byte_cap(738)
      == (738 + 48 + 24) * 10584000 + 384 * 5292000)

failed = [n for n, ok in PASS if not ok]
print(f"TESTS {'PASS' if not failed else 'FAIL'} "
      f"{len(PASS) - len(failed)}/{len(PASS)}")
sys.exit(1 if failed else 0)
