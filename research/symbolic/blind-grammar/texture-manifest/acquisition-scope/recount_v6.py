#!/usr/bin/env python3
"""Acquisition scope recount v6 (X5/X6/E4). Metadata only, no audio.

Under v6 frozen screens (embedded burned 115/75 canonical, widened
keyword mechanics, pad label screen), with dedupe copy selection
(passing copy wins, never first-encountered), scarcest-first
allocation, deterministic capped acquisition plan (cap 96/stratum,
reserve 48, max 3/uploader capped), allocation losses (E4),
fingerprint control-source counts (X5: burned-family >
licence/burned-excluded family > allocation-lost/reserve overflow),
and burned-audio local file-existence check (filenames only, no
audio read). Exact capped clip count + hard byte cap computed.
No network, no audio download/read, no seed/draw/training.
"""
import collections, csv, hashlib, importlib.util, io, json, pathlib
import re, zipfile
HERE = pathlib.Path(__file__).parent
TM = HERE.parent; BG = TM.parent; SYM = BG.parent
spec = importlib.util.spec_from_file_location(
    "pf", TM / "frozen_scripts/pool_freeze.py")
pf = importlib.util.module_from_spec(spec); spec.loader.exec_module(pf)
def sha(b): return hashlib.sha256(b).hexdigest()
burned = json.loads((BG / "pre-seed/burned-registry.json").read_text())
RAW = SYM / "world-rules/real-bark/metadata-probe/raw"
mz = zipfile.ZipFile(RAW / "FSD50K.metadata.zip")
gz = zipfile.ZipFile(RAW / "FSD50K.ground_truth.zip")
info = {}
for fn in ["dev_clips_info_FSD50K.json", "eval_clips_info_FSD50K.json"]:
    info.update(json.loads(mz.read("FSD50K.metadata/" + fn)))
labels = {}
for fn in ["dev.csv", "eval.csv"]:
    for row in csv.DictReader(io.StringIO(
            gz.read("FSD50K.ground_truth/" + fn).decode())):
        labels[row["fname"]] = sorted(set(row["labels"].split(",")))
assert len(pf.BURNED_IDS) == 115 and len(pf.BURNED_UPLOADERS) == 75
assert pf.burned_registry_hash() == pf.BURNED_REGISTRY_SHA256

def rec(cid, up, stratum, lic, source, title, tags, desc, labs, fam):
    return {"clip_id": str(cid), "uploader": up, "stratum": stratum,
            "licence": lic, "duration_s": None, "source": source,
            "title": title, "tags": tags, "description": desc,
            "labels": labs, "family": fam}

candidates = {s: [] for s in pf.SCARCEST_ORDER}
for stratum, fams in pf.TIER_A.items():
    for fid, r in info.items():
        labs = labels.get(fid, []); ls = set(labs)
        for fam, (req, allowed) in fams.items():
            if req <= ls <= allowed:
                candidates[stratum].append(rec(
                    fid, r["uploader"], stratum, r["license"],
                    "FSD50K", r["title"], r["tags"], r["description"],
                    labs, fam)); break

def tag_tokens(tags):
    t = set()
    for x in tags:
        norm = pf.normalize_text(x)
        if norm:
            t.add(norm.replace(" ", "-")); t.update(norm.split())
    return t

pad_rows = []
for fid, r in info.items():
    pad_rows.append(("FSD50K", fid, r["uploader"], r["license"],
                     r["title"], r["tags"], r["description"],
                     labels.get(fid, [])))
def load_bsd(zname, csvname, source, md5):
    p = TM / "pad-probe/raw" / zname
    assert hashlib.md5(p.read_bytes()).hexdigest() == md5
    z = zipfile.ZipFile(p)
    for r in csv.DictReader(io.StringIO(
            z.read(csvname).decode("utf-8", "replace"))):
        pad_rows.append((source, r["sound_id"], r["uploader"],
                         r["license"], r["title"],
                         [t.strip() for t in r["tags"].split(",")
                          if t.strip()],
                         r.get("description", "") or "",
                         [r["class"]]))
load_bsd("bsd35k-cs-metadata.zip", "metadata/BSD35k-CS_metadata.csv",
         "BSD35k-CS", "9876254ce2ed845691a9a76efe13fe5a")
load_bsd("bsd10k-metadata.zip", "metadata/BSD10k_metadata.csv",
         "BSD10k", "7569ecaae70e0ec5eb05c1b59196eef3")
for source, cid, up, lic, title, tags, desc, labs in pad_rows:
    toks = tag_tokens(tags)
    for fam, (fset, sset) in pf.PAD_FAMILIES.items():
        if toks & fset and toks & sset:
            candidates["sustained_tonal_bed_pad"].append(rec(
                cid, up, "sustained_tonal_bed_pad", lic, source,
                title, tags, desc, labs, fam)); break

# Dedupe copy selection per stratum (X6), then screen.
screened = {}; reasons_all = {}; deduped = {}
for stratum in pf.SCARCEST_ORDER:
    dd = pf.dedupe_copies(candidates[stratum])
    deduped[stratum] = dd["chosen"]
    reasons = collections.Counter()
    reasons["duplicate-same-stratum-copies-discarded"] = \
        len(dd["discarded"])
    reasons["duplicate-across-strata-quarantined-in-stratum"] = \
        len(dd["quarantined"])
    false_lic = 0
    for r in dd["chosen"]:
        ok, reason = pf.screen_metadata(r)
        reasons["pass" if ok else reason] += 1
        if reason == "licence not exact CC0/CC-BY" and (
                "publicdomain/zero" in r["licence"]
                or "/licenses/by/" in r["licence"]
                or r["licence"].lower().startswith(
                    ("cc0", "cc by", "cc-by"))):
            false_lic += 1
    screened[stratum] = [r for r in dd["chosen"]
                         if pf.screen_metadata(r)[0]]
    reasons_all[stratum] = {
        "candidates": len(candidates[stratum]),
        "unique_candidates": len(dd["chosen"]),
        "reasons": dict(sorted(reasons.items())),
        "licence_false_exclusions_cc_like_not_exact": false_lic}
    assert reasons["pass"] == len(screened[stratum])

id_strata = collections.defaultdict(set)
for s, rs in screened.items():
    for r in rs:
        id_strata[pf.identity_key(r["clip_id"])].add(s)
dup_ids = {i for i, ss in id_strata.items() if len(ss) > 1}
for s in screened:
    screened[s] = [r for r in screened[s]
                   if pf.identity_key(r["clip_id"]) not in dup_ids]

all_screened = [r for rs in screened.values() for r in rs]
alloc = pf.allocate_cross_strata(all_screened)
alloc_report = pf.allocation_report(all_screened)
plan = pf.acquisition_plan(alloc)
released = pf.released_uploaders(all_screened, plan)

def partition_cap2(rs):
    caps = [min(c, 2) for c in collections.Counter(
        pf.identity_key(r["uploader"]) for r in rs).values()]
    states = {(0, 0, 0)}
    for cap in caps:
        new = set(states)
        for a, b, c in states:
            new.add((min(20, a + cap), b, c))
            new.add((a, min(20, b + cap), c))
            new.add((a, b, min(1, c + cap)))
        states = new
    return (20, 20, 1) in states

def stats(rs):
    ups = collections.Counter(pf.identity_key(r["uploader"])
                              for r in rs)
    return {"clips": len(rs), "uploaders": len(ups),
            "cap2_selectable": sum(min(c, 2) for c in ups.values()),
            "partition_A20_B20_cal1_cap2": partition_cap2(rs),
            "meets_minima_41cap2_21uploaders":
                sum(min(c, 2) for c in ups.values()) >= 41
                and len(ups) >= 21,
            "sources": dict(sorted(collections.Counter(
                r["source"] for r in rs).items())),
            "ids_sha256": sha("\n".join(sorted(
                r["source"] + ":" + pf.identity_key(r["clip_id"])
                for r in rs)).encode())}

strata = {}
for s in pf.SCARCEST_ORDER:
    strata[s] = {
        "eligible_allocated": stats(alloc[s]),
        "capped": stats(plan[s]["capped"]),
        "reserve": stats(plan[s]["reserve"]),
        "allocation": alloc_report[s],
        "released_uploaders_to_stratum": len(released[s])}
initial_capped = sum(len(plan[s]["capped"])
                     for s in pf.SCARCEST_ORDER)
reserve_total = sum(len(plan[s]["reserve"])
                    for s in pf.SCARCEST_ORDER)
byte_cap = pf.acquisition_byte_cap(initial_capped)

# X5 control sources per texture.
controls = {}
for texture in ("sustained_tonal_bed_pad",
                "noise_like_no_stable_pitch", "sparse_events"):
    src1, src2 = {}, {}
    for r in deduped[texture]:
        ck = pf.identity_key(r["clip_id"])
        ok, reason = pf.screen_metadata(r)
        if ck in pf.BURNED_IDS:
            src1[ck] = r
        elif not ok and reason in ("licence not exact CC0/CC-BY",
                                   "burned-uploader",
                                   "excluded keyword: echo*",
                                   "excluded keyword: reverb*"):
            src2[ck] = r
    src3 = {}
    capped_ids = {pf.identity_key(r["clip_id"])
                  for r in plan[texture]["capped"]}
    for r in plan[texture]["reserve"]:
        src3[pf.identity_key(r["clip_id"])] = r
    alloc_ids = {pf.identity_key(r["clip_id"]) for r in alloc[texture]}
    for r in screened[texture]:
        ck = pf.identity_key(r["clip_id"])
        if ck not in alloc_ids and ck not in capped_ids:
            src3[ck] = r
    chosen, seen_up = [], set()
    for pool in (src1, src2, src3):
        for ck in sorted(pool, key=lambda c: pf._sha(
                f"texture-control-v6:{texture}:{c}")):
            if ck in {pf.identity_key(r["clip_id"]) for r in chosen}:
                continue
            chosen.append(pool[ck])
    controls[texture] = {
        "source1_burned_family": len(src1),
        "source2_licence_burned_echo_reverb_excluded": len(src2),
        "source3_allocation_lost_or_reserve": len(src3),
        "distinct_control_pool": len(chosen),
        "distinct_uploaders_in_pool": len({
            pf.identity_key(r["uploader"]) for r in chosen}),
        "meets_16": len(chosen) >= 16,
        "pool_ids_sha256": sha("\n".join(sorted(
            pf.identity_key(r["clip_id"]) for r in chosen)).encode())}

# Burned audio local existence: filenames only, no audio read.
pool_dir = SYM / "world-rules/real-bark/acquisition/pool"
local_stems = {p.stem for p in pool_dir.glob("*.wav")} \
    if pool_dir.is_dir() else set()
burned_local = sorted(i for i in burned["freesound_burned_ids"]
                      if i in local_stems)
burned_missing = sorted(i for i in burned["freesound_burned_ids"]
                        if i not in local_stems)

result = {
    "schema": "tinytunes-texture-acquisition-scope-v6",
    "date": "2026-12-17",
    "scope": "metadata only; deterministic capped acquisition plan "
             "under v6 frozen screens; no audio/seed/draw/training",
    "screens": "pool_freeze.screen_metadata v6 (embedded burned "
               "115/75 canonical, widened X3 mechanics, pad label "
               "screen); duration/session/fingerprint/privacy-"
               "content/texture NOT ESTABLISHED",
    "cap_rule": f"cap {pf.ACQ_CAP_PER_STRATUM}/stratum, reserve "
                f"{pf.ACQ_RESERVE_PER_STRATUM}/stratum, "
                "uploader round-robin hash-rank texture-acq-v6, "
                "scarcest-first order",
    "duplicate_clip_ids_across_strata_quarantined": len(dup_ids),
    "screen_reasons": reasons_all,
    "strata": strata,
    "initial_capped_clips": initial_capped,
    "reserve_clips_not_downloaded_unless_backfill": reserve_total,
    "control_clips": pf.CONTROL_CLIPS,
    "burned_missing_local_clips": len(burned_missing),
    "initial_acquisition_clips": initial_capped + pf.CONTROL_CLIPS
                                 + len(burned_missing),
    "backfill_max_clips": pf.BACKFILL_MAX_CLIPS,
    "per_file_head_max_bytes": pf.PER_FILE_HEAD_MAX_BYTES,
    "planning_bytes_per_clip": pf.PLANNING_BYTES_PER_CLIP,
    "hard_cumulative_byte_cap": byte_cap,
    "fingerprint_control_sources": controls,
    "burned_audio_local": {
        "checked": "filename existence in world-rules/real-bark/"
                   "acquisition/pool/*.wav only; no audio read",
        "present": len(burned_local), "missing": len(burned_missing),
        "missing_ids": burned_missing},
    "route": "HEAD-verify every initial/control/burned-missing URL "
             "before any GET (200, https, content-length <= "
             "per-file cap, audio/octet-stream); FSD50K per-file "
             "HF mirror, BSD pad per-Freesound-ID only, direct "
             "block = STOP-incomplete, no freeze/retry",
    "bounds": [
        "counts upper bound before duration/session/fingerprint/"
        "privacy/texture audio screens",
        "partial acquisition = STOP-incomplete, no freeze, "
        "quarantined partial, amended hash to retry",
        "backfill only from pinned reserve then reallocation "
        "release, within byte cap"]}
text = json.dumps(result, indent=1, sort_keys=True,
                  ensure_ascii=False) + "\n"
(HERE / "counts-v6.json").write_text(text, encoding="utf-8")
lines = ["# Acquisition scope recount v6 (X5/X6) — counted, "
         "metadata only", "",
         f"Deterministic capped pool: **{initial_capped} initial "
         f"clips** (cap {pf.ACQ_CAP_PER_STRATUM}/stratum) + "
         f"{pf.CONTROL_CLIPS} controls + {len(burned_missing)} "
         f"burned-missing = **{initial_capped + pf.CONTROL_CLIPS + len(burned_missing)} "
         f"initial acquisition clips**; reserve {reserve_total} "
         f"not downloaded unless backfill (max "
         f"{pf.BACKFILL_MAX_CLIPS}); hard cumulative byte cap "
         f"**{byte_cap} B** ({byte_cap/1e9:.2f} GB), per-file "
         f"HEAD max {pf.PER_FILE_HEAD_MAX_BYTES} B.", "",
         "| Stratum | Eligible alloc | Capped | Capped up | "
         "Capped cap2 | Reserve | Alloc lost |",
         "|---|---:|---:|---:|---:|---:|---:|"]
for s in pf.SCARCEST_ORDER:
    v = strata[s]
    lines.append(
        f"| {s} | {v['eligible_allocated']['clips']} | "
        f"{v['capped']['clips']} | {v['capped']['uploaders']} | "
        f"{v['capped']['cap2_selectable']} | "
        f"{v['reserve']['clips']} | "
        f"{v['allocation']['lost_to_earlier_claim']} |")
lines += ["", "Fingerprint control sources (X5): " + "; ".join(
    f"{t} pool={c['distinct_control_pool']} "
    f"(burned {c['source1_burned_family']}, excluded "
    f"{c['source2_licence_burned_echo_reverb_excluded']}, "
    f"lost/reserve {c['source3_allocation_lost_or_reserve']}) "
    f"meets16={c['meets_16']}" for t, c in controls.items()) + ".",
    f"Burned audio local (filename existence only): "
    f"{len(burned_local)}/115 present, {len(burned_missing)} "
    f"missing (ESC-50 IDs).",
    "Route: HEAD-verify all initial URLs before any GET; "
    "scarcest-first; partial = STOP-incomplete, no freeze/retry. "
    "No audio/seed/draw in this recount."]
(HERE / "REPORT-v6.md").write_text("\n".join(lines) + "\n",
                                   encoding="utf-8")
print(initial_capped, reserve_total, byte_cap)
print({s: (strata[s]['eligible_allocated']['clips'],
           strata[s]['capped']['clips'],
           strata[s]['capped']['uploaders'],
           strata[s]['capped']['cap2_selectable'],
           strata[s]['reserve']['clips'],
           strata[s]['allocation']['lost_to_earlier_claim'])
       for s in pf.SCARCEST_ORDER})
print(controls)
print("burned local", len(burned_local), len(burned_missing),
      "sha", sha(text.encode()))
