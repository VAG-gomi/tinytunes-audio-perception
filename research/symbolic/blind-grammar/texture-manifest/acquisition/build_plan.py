#!/usr/bin/env python3
"""Deterministic acquisition plan extraction (texture manifest v6).

Metadata only. NO network, NO download, NO audio read (burned local
check is filename existence only), no seed/draw/training.

Reproduces recount_v6.py candidate generation + frozen
pool_freeze.py screens/allocation/acquisition_plan exactly, then
materialises the records recount_v6 only counted:

  capped 738 (cap 96/stratum, pad 66) + reserve 336 (48/stratum,
  pad 0) + fingerprint controls 48 (16/texture: pad/noise/sparse,
  priority burned-family > licence/burned/echo/reverb-excluded >
  allocation-lost/reserve, hash order texture-control-v6) +
  burned 115 (91 local by filename, 24 missing).

Control usability (licence/HEAD/duration) is NOT decided here:
selected_initial = first 16 in priority/hash order; the full
ordered fallback queue is exported so acquisition can skip
unusable clips in hash order later (manifest X5). See
PLAN-REPORT.md "Control selection ambiguity".

Every count/hash is verified against acquisition-scope/
counts-v6.json; any mismatch fails closed (exit nonzero, no
plan written). plan.json contains uploader/title/tags metadata:
LOCAL ONLY, do not publish or share.
"""
import collections, csv, hashlib, importlib.util, io, json, pathlib
import sys, zipfile

HERE = pathlib.Path(__file__).parent
TM = HERE.parent; BG = TM.parent; SYM = BG.parent
spec = importlib.util.spec_from_file_location(
    "pf", TM / "frozen_scripts/pool_freeze.py")
pf = importlib.util.module_from_spec(spec); spec.loader.exec_module(pf)

def sha(b): return hashlib.sha256(b).hexdigest()
def file_sha(p): return sha(p.read_bytes())

MANIFEST = TM / "MANIFEST.json"
COUNTS = TM / "acquisition-scope/counts-v6.json"
counts = json.loads(COUNTS.read_text())
burned_reg = json.loads((BG / "pre-seed/burned-registry.json").read_text())
assert len(pf.BURNED_IDS) == 115 and len(pf.BURNED_UPLOADERS) == 75
assert pf.burned_registry_hash() == pf.BURNED_REGISTRY_SHA256

# --- candidate generation: verbatim logic of recount_v6.py ---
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

screened, deduped, reasons_all = {}, {}, {}
for stratum in pf.SCARCEST_ORDER:
    dd = pf.dedupe_copies(candidates[stratum])
    deduped[stratum] = dd["chosen"]
    reasons = collections.Counter()
    reasons["duplicate-same-stratum-copies-discarded"] = len(dd["discarded"])
    reasons["duplicate-across-strata-quarantined-in-stratum"] = \
        len(dd["quarantined"])
    for r in dd["chosen"]:
        ok, reason = pf.screen_metadata(r)
        reasons["pass" if ok else reason] += 1
    screened[stratum] = [r for r in dd["chosen"]
                         if pf.screen_metadata(r)[0]]
    reasons_all[stratum] = {
        "candidates": len(candidates[stratum]),
        "unique_candidates": len(dd["chosen"]),
        "reasons": dict(sorted(reasons.items()))}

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

# --- controls: recount_v6 pool construction, ordered queue kept ---
CONTROL_TEXTURES = ("sustained_tonal_bed_pad",
                    "noise_like_no_stable_pitch", "sparse_events")
controls = {}
for texture in CONTROL_TEXTURES:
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
    queue, seen = [], set()
    for src_name, pool in (("source1_burned_family", src1),
                           ("source2_licence_burned_echo_reverb_excluded",
                            src2),
                           ("source3_allocation_lost_or_reserve", src3)):
        for ck in sorted(pool, key=lambda c: pf._sha(
                f"texture-control-v6:{texture}:{c}")):
            if ck in seen:
                continue
            seen.add(ck)
            queue.append((src_name, pool[ck]))
    controls[texture] = {"src_counts": (len(src1), len(src2), len(src3)),
                         "queue": queue}

# --- burned local existence: filenames only, no audio read ---
pool_dir = SYM / "world-rules/real-bark/acquisition/pool"
local_stems = {p.stem for p in pool_dir.glob("*.wav")} \
    if pool_dir.is_dir() else set()
burned_ids = burned_reg["freesound_burned_ids"]
burned_local = sorted(i for i in burned_ids if i in local_stems)
burned_missing = sorted(i for i in burned_ids if i not in local_stems)
esc50 = set(burned_reg["esc50_ids"])

# --- verification against counts-v6.json (fail closed) ---
checks = []
def check(name, expected, actual):
    checks.append({"check": name, "expected": expected,
                   "actual": actual, "pass": expected == actual})

def ids_hash(rs):
    return sha("\n".join(sorted(
        r["source"] + ":" + pf.identity_key(r["clip_id"])
        for r in rs)).encode())
def stats(rs):
    ups = collections.Counter(pf.identity_key(r["uploader"]) for r in rs)
    return {"clips": len(rs), "uploaders": len(ups),
            "cap2_selectable": sum(min(c, 2) for c in ups.values()),
            "sources": dict(sorted(collections.Counter(
                r["source"] for r in rs).items())),
            "ids_sha256": ids_hash(rs)}

for s in pf.SCARCEST_ORDER:
    for tranche, rs in (("eligible_allocated", alloc[s]),
                        ("capped", plan[s]["capped"]),
                        ("reserve", plan[s]["reserve"])):
        exp = counts["strata"][s][tranche]
        act = stats(rs)
        for k in ("clips", "uploaders", "cap2_selectable",
                  "sources", "ids_sha256"):
            check(f"strata.{s}.{tranche}.{k}", exp[k], act[k])
    check(f"strata.{s}.allocation", counts["strata"][s]["allocation"],
          alloc_report[s])
    exp_r = counts["screen_reasons"][s]
    check(f"screen_reasons.{s}.candidates", exp_r["candidates"],
          reasons_all[s]["candidates"])
    check(f"screen_reasons.{s}.unique_candidates",
          exp_r["unique_candidates"],
          reasons_all[s]["unique_candidates"])
    check(f"screen_reasons.{s}.reasons", exp_r["reasons"],
          reasons_all[s]["reasons"])
check("duplicate_clip_ids_across_strata_quarantined",
      counts["duplicate_clip_ids_across_strata_quarantined"], len(dup_ids))
initial_capped = sum(len(plan[s]["capped"]) for s in pf.SCARCEST_ORDER)
reserve_total = sum(len(plan[s]["reserve"]) for s in pf.SCARCEST_ORDER)
check("initial_capped_clips", counts["initial_capped_clips"], initial_capped)
check("reserve_clips", counts["reserve_clips_not_downloaded_unless_backfill"],
      reserve_total)
check("control_clips", counts["control_clips"], pf.CONTROL_CLIPS)
check("hard_cumulative_byte_cap", counts["hard_cumulative_byte_cap"],
      pf.acquisition_byte_cap(initial_capped))
for t in CONTROL_TEXTURES:
    exp = counts["fingerprint_control_sources"][t]
    q = controls[t]["queue"]
    check(f"controls.{t}.source1", exp["source1_burned_family"],
          controls[t]["src_counts"][0])
    check(f"controls.{t}.source2",
          exp["source2_licence_burned_echo_reverb_excluded"],
          controls[t]["src_counts"][1])
    check(f"controls.{t}.source3",
          exp["source3_allocation_lost_or_reserve"],
          controls[t]["src_counts"][2])
    check(f"controls.{t}.distinct_control_pool",
          exp["distinct_control_pool"], len(q))
    check(f"controls.{t}.distinct_uploaders_in_pool",
          exp["distinct_uploaders_in_pool"],
          len({pf.identity_key(r["uploader"]) for _, r in q}))
    check(f"controls.{t}.pool_ids_sha256", exp["pool_ids_sha256"],
          sha("\n".join(sorted(pf.identity_key(r["clip_id"])
                               for _, r in q)).encode()))
    check(f"controls.{t}.meets_16", exp["meets_16"], len(q) >= 16)
check("burned.present", counts["burned_audio_local"]["present"],
      len(burned_local))
check("burned.missing", counts["burned_audio_local"]["missing"],
      len(burned_missing))
check("burned.missing_ids", counts["burned_audio_local"]["missing_ids"],
      burned_missing)
check("burned.total_embedded", 115, len(pf.BURNED_IDS))
check("burned.registry_ids_eq_embedded", sorted(pf.BURNED_IDS),
      sorted(pf.identity_key(i) for i in burned_ids))

failed = [c for c in checks if not c["pass"]]
if failed:
    for c in failed:
        print("MISMATCH", c, file=sys.stderr)
    sys.exit(f"STOP: {len(failed)}/{len(checks)} verification checks "
             "failed vs counts-v6.json; no plan written")

# --- record materialisation (description omitted: privacy; bound
#     by canonical_record_sha256 which covers the full record) ---
def out_record(r, **extra):
    ok, reason = pf.screen_metadata(r)
    d = {"clip_id": r["clip_id"],
         "canonical_clip_id": pf.identity_key(r["clip_id"]),
         "source": r["source"], "stratum": r["stratum"],
         "family": r["family"], "uploader": r["uploader"],
         "licence": r["licence"],
         "licence_exact_cc0_ccby": r["licence"] in pf.LICENCE_OK,
         "title": r["title"], "tags": r["tags"],
         "labels": r["labels"], "duration_s": None,
         "screen_ok": ok, "screen_reason": reason,
         "canonical_record_sha256":
             pf._sha(pf.canonical(pf._canonical_record(r)))}
    d.update(extra)
    return d

capped_out, reserve_out = [], []
global_rank = 0
for s in pf.SCARCEST_ORDER:  # scarcest-first acquisition order
    for i, r in enumerate(plan[s]["capped"]):
        capped_out.append(out_record(
            r, tranche="capped", rank_in_stratum=i,
            global_acquisition_rank=global_rank))
        global_rank += 1
for s in pf.SCARCEST_ORDER:
    for i, r in enumerate(plan[s]["reserve"]):
        reserve_out.append(out_record(
            r, tranche="reserve", rank_in_stratum=96 + i,
            reserve_rank_in_stratum=i))

controls_out, control_diag = {}, {}
for t in CONTROL_TEXTURES:
    q = controls[t]["queue"]
    recs = [out_record(r, tranche="control", texture=t,
                       control_source=src, queue_rank=i,
                       selected_initial=i < 16)
            for i, (src, r) in enumerate(q)]
    controls_out[t] = {
        "selected_initial": recs[:16],
        "fallback_queue": recs[16:],
        "pool_counts": {
            "source1_burned_family": controls[t]["src_counts"][0],
            "source2_licence_burned_echo_reverb_excluded":
                controls[t]["src_counts"][1],
            "source3_allocation_lost_or_reserve":
                controls[t]["src_counts"][2],
            "distinct_control_pool": len(q)}}
    sel = recs[:16]
    licence_clean = [r for r in recs if r["licence_exact_cc0_ccby"]]
    clean16 = licence_clean[:16]
    control_diag[t] = {
        "selected_sources": dict(sorted(collections.Counter(
            r["control_source"] for r in sel).items())),
        "selected_source_split": dict(sorted(collections.Counter(
            r["source"] for r in sel).items())),
        "selected_uploaders": len({pf.identity_key(r["uploader"])
                                   for r in sel}),
        "selected_licence_not_exact": sum(
            not r["licence_exact_cc0_ccby"] for r in sel),
        "selected_screen_reasons": dict(sorted(collections.Counter(
            r["screen_reason"] for r in sel).items())),
        "licence_clean_pool": len(licence_clean),
        "queue_rank_of_16th_licence_clean":
            clean16[-1]["queue_rank"] if len(clean16) == 16 else None,
        "overlap_raw16_vs_licence_clean16": len(
            {r["canonical_clip_id"] for r in sel}
            & {r["canonical_clip_id"] for r in clean16})}

memberships = collections.defaultdict(list)
for s in pf.SCARCEST_ORDER:
    for r in deduped[s]:
        ck = pf.identity_key(r["clip_id"])
        if ck in pf.BURNED_IDS:
            memberships[ck].append(
                {"stratum": s, "family": r["family"],
                 "source": r["source"],
                 "screen_reason": pf.screen_metadata(r)[1]})
burned_out = []
for cid in sorted(burned_ids, key=lambda x: (len(x), x)):
    meta = info.get(cid)
    burned_out.append({
        "clip_id": cid, "canonical_clip_id": pf.identity_key(cid),
        "local_present_by_filename": cid in local_stems,
        "acquisition_needed_missing": cid not in local_stems,
        "esc50_id": cid in esc50,
        "metadata_source": "FSD50K" if meta else None,
        "uploader": meta["uploader"] if meta else None,
        "licence": meta["license"] if meta else None,
        "licence_exact_cc0_ccby":
            (meta["license"] in pf.LICENCE_OK) if meta else None,
        "title": meta["title"] if meta else None,
        "tags": meta["tags"] if meta else None,
        "labels": labels.get(cid) if meta else None,
        "candidate_memberships": memberships.get(
            pf.identity_key(cid), [])})

def idset(recs): return {r["canonical_clip_id"] for r in recs}
sel_controls = [r for t in CONTROL_TEXTURES
                for r in controls_out[t]["selected_initial"]]
missing_set = {pf.identity_key(i) for i in burned_missing}
overlaps = {
    "capped_x_reserve": len(idset(capped_out) & idset(reserve_out)),
    "capped_x_controls_selected":
        len(idset(capped_out) & idset(sel_controls)),
    "reserve_x_controls_selected":
        len(idset(reserve_out) & idset(sel_controls)),
    "controls_selected_x_burned115":
        len(idset(sel_controls) & set(pf.BURNED_IDS)),
    "controls_selected_x_burned_missing24":
        len(idset(sel_controls) & missing_set),
    "capped_x_burned115": len(idset(capped_out) & set(pf.BURNED_IDS)),
    "distinct_initial_acquisition_ids":
        len(idset(capped_out) | idset(sel_controls) | missing_set)}

def source_split(recs):
    return dict(sorted(collections.Counter(
        r["source"] for r in recs).items()))

result = {
    "schema": "tinytunes-texture-acquisition-plan-v6",
    "date": "2026-12-17",
    "privacy": "LOCAL ONLY: contains uploader/title/tags metadata; "
               "do not publish, share, or upload. Description text "
               "omitted (bound by canonical_record_sha256).",
    "scope": "metadata only; no network/download/audio read/seed/"
             "draw/training; burned local = filename existence only",
    "inputs_sha256": {
        "texture-manifest/MANIFEST.json": file_sha(MANIFEST),
        "acquisition-scope/counts-v6.json": file_sha(COUNTS),
        "acquisition-scope/recount_v6.py":
            file_sha(TM / "acquisition-scope/recount_v6.py"),
        "frozen_scripts/pool_freeze.py":
            file_sha(TM / "frozen_scripts/pool_freeze.py"),
        "pre-seed/burned-registry.json":
            file_sha(BG / "pre-seed/burned-registry.json")},
    "selection_logic": {
        "capped_reserve": "pool_freeze.allocate_cross_strata "
            "(scarcest-first uploader claiming) then "
            "pool_freeze.acquisition_plan: per stratum uploader "
            "round-robin, uploaders by sha256(texture-acq-uploader-"
            "v6:{stratum}:{uploader}), clips within uploader by "
            "sha256(texture-acq-clip-v6:{stratum}:{clip_id}); "
            "capped = first 96 (pad: all 66), reserve = next 48 "
            "(pad: 0). rank_in_stratum is position in that order; "
            "global_acquisition_rank is scarcest-first strata order.",
        "controls": "16/texture (pad/noise/sparse); priority pools "
            "source1 burned-family > source2 licence/burned-uploader/"
            "echo/reverb-excluded > source3 allocation-lost/reserve; "
            "within pool sha256(texture-control-v6:{texture}:"
            "{canonical_clip_id}); dedupe across pools keeping first; "
            "selected_initial = queue ranks 0-15; fallback_queue = "
            "ranks 16+ in order for later licence/HEAD/duration "
            "skip-in-hash-order (usability NOT decided here).",
        "burned": "embedded 115 canonical IDs (pool_freeze); local "
            "91 by *.wav filename stem in world-rules/real-bark/"
            "acquisition/pool; missing 24 need acquisition."},
    "totals": {
        "capped": len(capped_out), "reserve": len(reserve_out),
        "controls_selected": len(sel_controls),
        "burned_total": len(burned_out),
        "burned_local": len(burned_local),
        "burned_missing": len(burned_missing),
        "initial_acquisition_clips": len(capped_out)
            + len(sel_controls) + len(burned_missing),
        "hard_cumulative_byte_cap": counts["hard_cumulative_byte_cap"],
        "per_file_head_max_bytes": counts["per_file_head_max_bytes"]},
    "source_split": {
        "capped": source_split(capped_out),
        "reserve": source_split(reserve_out),
        "controls_selected": source_split(sel_controls),
        "capped_by_stratum": {s: source_split(
            [r for r in capped_out if r["stratum"] == s])
            for s in pf.SCARCEST_ORDER}},
    "overlaps": overlaps,
    "control_diagnostics": control_diag,
    "verification_vs_counts_v6": {
        "checks_total": len(checks),
        "checks_passed": sum(c["pass"] for c in checks),
        "all_pass": all(c["pass"] for c in checks)},
    "capped": capped_out,
    "reserve": reserve_out,
    "controls": controls_out,
    "burned": burned_out}

text = json.dumps(result, indent=1, sort_keys=True,
                  ensure_ascii=False) + "\n"
(HERE / "plan.json").write_text(text, encoding="utf-8")
plan_sha = sha(text.encode())

# --- PLAN-REPORT.md: aggregates/hashes only, no titles/uploaders ---
L = ["# Acquisition plan v6 — extracted records (metadata only)",
     "",
     "Deterministic plan materialised from frozen `pool_freeze.py` + "
     "`recount_v6.py` logic. **No network, no download, no audio "
     "read** (burned local check = filename existence only), no "
     "seed/draw/training. `plan.json` contains uploader/title/tags "
     "metadata: **local only, do not publish/share** (description "
     "omitted, bound by per-record canonical hash). This report "
     "carries aggregates and hashes only.",
     "",
     f"- Manifest v6 sha256: `{result['inputs_sha256']['texture-manifest/MANIFEST.json']}`",
     f"- counts-v6.json sha256: `{result['inputs_sha256']['acquisition-scope/counts-v6.json']}`",
     f"- plan.json sha256: `{plan_sha}`",
     f"- Verification vs counts-v6: **{sum(c['pass'] for c in checks)}/{len(checks)} checks pass** "
     "(per-stratum eligible/capped/reserve clips, uploaders, cap2, "
     "sources, ids_sha256; allocation + lost hash; screen reasons; "
     "control pool counts/uploaders/pool hash; burned present/"
     "missing/missing IDs; totals; byte cap). Builder fails closed "
     "on any mismatch.",
     "",
     "## Totals",
     "",
     f"Capped **{len(capped_out)}** + controls **{len(sel_controls)}** "
     f"+ burned-missing **{len(burned_missing)}** = "
     f"**{len(capped_out)+len(sel_controls)+len(burned_missing)} initial "
     f"acquisition clips** (distinct canonical IDs: "
     f"{overlaps['distinct_initial_acquisition_ids']}); reserve "
     f"**{len(reserve_out)}** not downloaded unless backfill; burned "
     f"**{len(burned_local)}/115 local, {len(burned_missing)} missing** "
     f"(missing = ESC-50 IDs); hard byte cap "
     f"{counts['hard_cumulative_byte_cap']} B, per-file HEAD max "
     f"{counts['per_file_head_max_bytes']} B.",
     "",
     "| Stratum | Capped | Reserve | Capped sources |",
     "|---|---:|---:|---|"]
for s in pf.SCARCEST_ORDER:
    L.append(f"| {s} | "
             f"{sum(r['stratum']==s for r in capped_out)} | "
             f"{sum(r['stratum']==s for r in reserve_out)} | "
             f"{result['source_split']['capped_by_stratum'][s]} |")
L += ["",
      f"Source split — capped: {source_split(capped_out)}; reserve: "
      f"{source_split(reserve_out)}; controls selected: "
      f"{source_split(sel_controls)}; burned-missing: 24 ESC-50/"
      "Freesound IDs (metadata absent from FSD50K for "
      f"{sum(1 for r in burned_out if r['acquisition_needed_missing'] and not r['metadata_source'])}/24).",
      "",
      "## Selection logic (as reproduced)",
      "",
      "- **Capped/reserve:** scarcest-first cross-strata uploader "
      "allocation, then per-stratum uploader round-robin (uploaders "
      "and clips hash-ranked `texture-acq-*-v6`); capped = first 96 "
      "(pad all 66), reserve = next 48 (pad 0). Records carry "
      "`rank_in_stratum` and scarcest-first "
      "`global_acquisition_rank`.",
      "- **Controls:** 16/texture (pad/noise/sparse), priority "
      "burned-family > licence/burned/echo/reverb-excluded > "
      "allocation-lost/reserve, hash order "
      "`texture-control-v6:{texture}:{clip_id}` within pool. "
      "`selected_initial` = queue ranks 0–15; full ordered "
      "`fallback_queue` exported for later skip-in-hash-order.",
      "- **Burned:** 115 embedded canonical IDs; 91 local by "
      "filename, 24 missing flagged `acquisition_needed_missing`.",
      "",
      "## Control selection ambiguity (must rule before download)",
      ""]
for t in CONTROL_TEXTURES:
    d = control_diag[t]
    L.append(
        f"- **{t}**: pool {controls_out[t]['pool_counts']}; selected "
        f"sources {d['selected_sources']}, sources-by-dataset "
        f"{d['selected_source_split']}, uploaders "
        f"{d['selected_uploaders']}/16, screen reasons "
        f"{d['selected_screen_reasons']}, licence-not-exact in "
        f"selected {d['selected_licence_not_exact']}/16. "
        f"Licence-clean pool {d['licence_clean_pool']}, 16th "
        f"licence-clean at queue rank "
        f"{d['queue_rank_of_16th_licence_clean']}, overlap raw-16 vs "
        f"licence-clean-16 = {d['overlap_raw16_vs_licence_clean16']}/16.")
L += ["",
      "Ambiguities, in order of consequence:",
      "",
      "1. **Licence skip timing.** Manifest X5 says licence/route "
      "HEAD usability is skip-in-hash-order, but does not state "
      "whether licence-failing controls are skipped *before* the "
      "initial 16 are fixed (licence-clean-16) or only when HEAD/"
      "download is attempted (raw-16, replace on failure). The two "
      "sets differ wherever selected licence-not-exact > 0 (above). "
      "This plan exports raw-16 + full queue + licence flags so "
      "either ruling is executable without re-derivation; it does "
      "not choose.",
      "2. **HEAD/duration usability unknown.** Duration is absent "
      "from metadata (`duration_s: null` everywhere); a too-short, "
      "oversize, or route-blocked control can only be skipped at "
      "acquisition time, walking `fallback_queue` in order. Queue "
      "exhaustion = STOP (manifest), not silent substitution.",
      "3. **No uploader cap/diversity rule for controls** (unlike "
      "capped round-robin): selected uploaders per texture are "
      "reported above; any diversity requirement would be a new "
      "ruling, not in v6.",
      "4. **Source-3 reserve burn risk:** if skips exhaust sources "
      "1–2, controls would consume reserve/allocation-lost clips "
      "(burned after use, never selectable), shrinking backfill. "
      "Selected-16 currently reach source 3 only where shown above.",
      f"5. **Overlaps:** capped∩reserve {overlaps['capped_x_reserve']}, "
      f"capped∩controls {overlaps['capped_x_controls_selected']}, "
      f"reserve∩controls {overlaps['reserve_x_controls_selected']}, "
      f"controls∩burned115 {overlaps['controls_selected_x_burned115']}, "
      f"controls∩burned-missing {overlaps['controls_selected_x_burned_missing24']}, "
      f"capped∩burned {overlaps['capped_x_burned115']} — initial "
      f"810 distinct IDs = {overlaps['distinct_initial_acquisition_ids']} "
      "(810 arithmetic holds only if controls∩burned-missing = 0).",
      "",
      "## Bounds",
      "",
      "- Counts are upper bounds before duration/session/"
      "fingerprint/privacy-content/texture audio screens.",
      "- Partial acquisition = STOP-incomplete, no freeze/retry "
      "under v6 hash (manifest X6); HEAD-verify before any GET.",
      "- Reproduce: `python3 build_plan.py` in this directory "
      "(reads only local metadata zips/registry/filename listing; "
      "rewrites plan.json + this report deterministically).",
      ""]
(HERE / "PLAN-REPORT.md").write_text("\n".join(L), encoding="utf-8")
print(f"capped={len(capped_out)} reserve={len(reserve_out)} "
      f"controls={len(sel_controls)} burned_local={len(burned_local)} "
      f"burned_missing={len(burned_missing)} "
      f"checks={sum(c['pass'] for c in checks)}/{len(checks)}")
print("source_split capped", source_split(capped_out),
      "reserve", source_split(reserve_out),
      "controls", source_split(sel_controls))
print("overlaps", overlaps)
print("control_diag", json.dumps(control_diag, indent=1))
print("plan.json sha256", plan_sha)
