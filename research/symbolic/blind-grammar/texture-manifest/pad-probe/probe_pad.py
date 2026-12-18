#!/usr/bin/env python3
"""Pad metadata probe only: sustained_tonal_bed_pad new-source feasibility.

Context: amended manifest sha256 b5f7a8b2... approved design-only;
pad sustained-only STOP NOT ESTABLISHED in FSD50K (31/10/capped21
under pre-amendment screens, below minima 41 selectable/16 uploaders).
Owner approved this metadata probe: synth-pad sustained chord, organ
sustained chord, choir sustained families; CC0/CC-BY only; 2-30 s;
>=41 selectable / >=16 uploaders or STOP. Twin v4 governs, v5 shadow.

METADATA ONLY. No audio download, no seed/draw/training/candidate
run, no account creation. Sources are already-local FSD50K metadata,
BSD35k-CS + BSD10k metadata.zip files fetched once from Zenodo
(md5-verified against the record pages, kept in raw/), and Wikimedia
Commons Action API search responses saved in raw/commons/ (15 queries,
sequential, descriptive User-Agent, all HTTP 200). Freesound-direct
(403 in a prior session) and Openverse (429 in a prior session) were
NOT retried: a provider block is a hard stop for that provider.

Family definitions are the PAD-SOURCE-RESEARCH.md proposal, pinned
here mechanically (tag-token evidence for Freesound-namespace sources;
title+description+categories text for Commons, which has no tags):
  synth_pad: tag pad|synth-pad|synthpad
             AND tag chord|chords|drone|drones|sustained|sustain|ambient
  organ:     tag organ AND tag chord|chords|drone|drones|sustained|sustain
  choir:     tag choir|choral
             AND tag chord|chords|drone|drones|sustained|sustain|humming
Screens, first-match reason: licence CC0/CC-BY exact URL families ->
burned-id (115) -> burned-uploader (75 = 70 real-bark + 6 ESC-known)
-> exclusion keywords in title/tags/description (proposal list +
manifest global imitation/echo/reverb/cartoon/ringtone + privacy) ->
duration 2-30 s where known (Commons only; FSD50K/BSD metadata has
no per-clip duration field, datasets are <=30 s cropped, lower bound
unknown per clip, so Freesound-source counts are an UPPER BOUND and
duration eligibility is NOT ESTABLISHED, never zero).
Piano is forbidden as pad and appears nowhere as a family.
"""
import collections, csv, hashlib, io, json, pathlib, re, zipfile

HERE = pathlib.Path(__file__).parent
TM = HERE.parent
BG = TM.parent
SYM = BG.parent
MANIFEST_SHA = ("b5f7a8b251d6433143d77a0116d84043c107d7b430be9455a4e13ddf73f18b99")
MIN_CLIPS, MIN_UPLOADERS = 41, 16

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p): return sha_bytes(pathlib.Path(p).read_bytes())
def md5_file(p): return hashlib.md5(pathlib.Path(p).read_bytes()).hexdigest()

assert sha_file(TM / "MANIFEST.json") == MANIFEST_SHA, "manifest drift"
burned = json.loads((BG / "pre-seed/burned-registry.json").read_text())
assert burned["freesound_burned_ids_count"] == 115
assert burned["burned_uploaders_count"] == 70

# ---------- load FSD50K local metadata ----------
RAW_FSD = SYM / "world-rules/real-bark/metadata-probe/raw"
mz = zipfile.ZipFile(RAW_FSD / "FSD50K.metadata.zip")
gz = zipfile.ZipFile(RAW_FSD / "FSD50K.ground_truth.zip")
info = {}
for fn in ["dev_clips_info_FSD50K.json", "eval_clips_info_FSD50K.json"]:
    info.update(json.loads(mz.read("FSD50K.metadata/" + fn)))
labels = {}
for fn in ["dev.csv", "eval.csv"]:
    for row in csv.DictReader(io.StringIO(
            gz.read("FSD50K.ground_truth/" + fn).decode())):
        labels[row["fname"]] = set(row["labels"].split(","))
esc_uploaders = sorted({info[e]["uploader"] for e in burned["esc50_ids"]
                        if e in info})
BURN_IDS = set(burned["freesound_burned_ids"])
BURN_UP = set(burned["burned_uploaders_real_bark"]) | set(esc_uploaders)
assert len(BURN_IDS) == 115 and len(BURN_UP) == 75, (len(BURN_IDS), len(BURN_UP))

def licence_norm(raw):
    if "publicdomain/zero" in raw:
        return "CC0"
    if "/licenses/by/" in raw:
        return "CC-BY"
    return "other"

def make_row(source, cid, uploader, lic_raw, title, tags, description, cls,
             duration=None):
    text = title + " " + tags + " " + description
    tag_tokens = set()
    for t in tags.split(","):
        t = t.strip().lower()
        if t:
            tag_tokens.add(t)
            tag_tokens.update(re.findall(r"[a-z0-9]+", t))
    return {
        "source": source, "id": str(cid), "uploader": uploader,
        "licence": licence_norm(lic_raw), "licence_raw": lic_raw,
        "title": title, "tags": tags, "description": description,
        "cls": cls, "duration": duration,
        "_text": text, "_tag_tokens": tag_tokens,
        "_text_tokens": set(re.findall(r"[a-z0-9]+", text.lower())),
    }

fsd = [make_row("FSD50K", fid, rec["uploader"], rec["license"], rec["title"],
                ",".join(rec["tags"]), rec["description"],
                ",".join(sorted(labels.get(fid, []))))
       for fid, rec in info.items()]

def load_bsd(zip_name, csv_name, source, expected_md5):
    path = HERE / "raw" / zip_name
    assert md5_file(path) == expected_md5, f"{zip_name} md5 drift"
    z = zipfile.ZipFile(path)
    rows = []
    for r in csv.DictReader(io.StringIO(
            z.read(csv_name).decode("utf-8", errors="replace"))):
        rows.append(make_row(source, r["sound_id"], r["uploader"],
                             r["license"], r["title"], r["tags"],
                             r.get("description", "") or "", r["class"]))
    return rows

bsd35 = load_bsd("bsd35k-cs-metadata.zip", "metadata/BSD35k-CS_metadata.csv",
                 "BSD35k-CS", "9876254ce2ed845691a9a76efe13fe5a")
bsd10 = load_bsd("bsd10k-metadata.zip", "metadata/BSD10k_metadata.csv",
                 "BSD10k", "7569ecaae70e0ec5eb05c1b59196eef3")

# ---------- load Wikimedia Commons saved API responses ----------
commons_by_family = collections.defaultdict(dict)
commons_log = json.loads((HERE / "raw/commons/fetch-log.json").read_text())
for entry in commons_log:
    assert entry.get("http") == 200, entry
    data = json.loads((HERE / "raw/commons" / entry["file"]).read_text())
    pages = (data["response"].get("query") or {}).get("pages") or {}
    for page in pages.values():
        ii = (page.get("imageinfo") or [{}])[0]
        em = ii.get("extmetadata") or {}
        lic_short = (em.get("LicenseShortName") or {}).get("value", "")
        lic_raw = ("http://creativecommons.org/publicdomain/zero/1.0/"
                   if lic_short == "CC0" else
                   "https://creativecommons.org/licenses/by/4.0/"
                   if re.fullmatch(r"CC BY( \d\.\d)?", lic_short or "") else
                   "other:" + lic_short)
        desc = re.sub(r"<[^>]+>", " ",
                      (em.get("ImageDescription") or {}).get("value", ""))
        cats = (em.get("Categories") or {}).get("value", "").replace("|", " ")
        row = make_row("WikimediaCommons", page["pageid"], ii.get("user", ""),
                       lic_raw, page["title"], "", desc + " " + cats,
                       lic_short, duration=ii.get("duration"))
        row["licence_short_name"] = lic_short
        commons_by_family[entry["family"]][row["id"]] = row

# ---------- screens ----------
FAMILIES = {
    "synth_pad": ({"pad", "synth-pad", "synthpad"},
                  {"chord", "chords", "drone", "drones", "sustained",
                   "sustain", "ambient"}),
    "organ": ({"organ"},
              {"chord", "chords", "drone", "drones", "sustained", "sustain"}),
    "choir": ({"choir", "choral"},
              {"chord", "chords", "drone", "drones", "sustained", "sustain",
               "humming"}),
}
EXCL = re.compile(
    r"\b(single[-\s]?note|multisample|multi[-\s]?sample|melody|melodic|"
    r"lead|bass|drum|drums|piano|practice|shout|shouting|clap|clapping|"
    r"children|child|speech|imitation|imitating|impersonat\w*|cartoon|"
    r"echo|reverb|ringtone)\b", re.I)
PRIVACY = re.compile(r"([\w.]+@[\w.]+\.\w+|my name is|phone number)", re.I)

def screen(rows, family, evidence="tags"):
    fset, sset = FAMILIES[family]
    cand, elig, reasons = [], [], collections.Counter()
    for r in rows:
        toks = r["_tag_tokens"] if evidence == "tags" else r["_text_tokens"]
        if not (toks & fset and toks & sset):
            continue
        cand.append(r)
        if r["licence"] not in ("CC0", "CC-BY"):
            reasons["licence"] += 1
        elif r["source"] != "WikimediaCommons" and r["id"] in BURN_IDS:
            reasons["burned-id"] += 1
        elif r["source"] != "WikimediaCommons" and r["uploader"] in BURN_UP:
            reasons["burned-uploader"] += 1
        elif EXCL.search(r["_text"]) or PRIVACY.search(r["_text"]):
            reasons["exclusion/privacy-keyword"] += 1
        elif r["duration"] is not None and not (2 <= r["duration"] <= 30):
            reasons["duration-outside-2-30s"] += 1
        else:
            elig.append(r)
    assert len(elig) + sum(reasons.values()) == len(cand)
    return cand, elig, reasons

def partition_certificate(elig):
    """Exact DP: can uploaders split into A20/B20/calibration1 groups,
    uploader-disjoint, <=5 clips per uploader per set?"""
    caps = [min(c, 5) for c in
            collections.Counter(r["uploader"] for r in elig).values()]
    states = {(0, 0, 0)}
    for cap in caps:
        new = set(states)
        for a, b, c in states:
            new.add((min(20, a + cap), b, c))
            new.add((a, min(20, b + cap), c))
            new.add((a, b, min(1, c + cap)))
        states = new
    return (20, 20, 1) in states

def summarize(elig):
    ups = collections.Counter(r["uploader"] for r in elig)
    capped = sum(min(c, 5) for c in ups.values())
    return {
        "clips": len(elig),
        "uploaders": len(ups),
        "capped_selectable_le5_per_uploader": capped,
        "licences": dict(sorted(collections.Counter(
            r["licence"] for r in elig).items())),
        "max_uploader_share": round(max(ups.values()) / len(elig), 3)
        if elig else None,
        "meets_41_selectable_16_uploaders": capped >= MIN_CLIPS
        and len(ups) >= MIN_UPLOADERS,
        "partition_A20_B20_cal1_uploader_disjoint_le5":
            partition_certificate(elig),
        "eligible_ids_sha256": sha_bytes(
            "\n".join(sorted(r["source"] + ":" + r["id"]
                             for r in elig)).encode()),
    }

SOURCES = [("FSD50K", fsd), ("BSD35k-CS", bsd35), ("BSD10k", bsd10)]
result = {
    "schema": "tinytunes-pad-metadata-probe-v1",
    "date": "2026-12-17",
    "manifest_sha256": MANIFEST_SHA,
    "scope": "metadata only; no audio download, seed, draw, training, "
             "candidate run, account creation",
    "minima": {"selectable_clips": MIN_CLIPS, "uploaders": MIN_UPLOADERS,
               "rule": ">=41 selectable (A20+B20+calibration1, "
                       "<=5/uploader/set, uploader-disjoint partition) "
                       "and >=16 uploaders, or STOP NOT ESTABLISHED; "
                       "no synthetic filling, piano forbidden as pad"},
    "burned_exclusion": {"freesound_ids": len(BURN_IDS),
                         "uploaders": len(BURN_UP),
                         "esc_known_uploaders": esc_uploaders},
    "providers": {
        "FSD50K_local": {"clips": len(fsd),
                         "metadata_zip_sha256":
                             sha_file(RAW_FSD / "FSD50K.metadata.zip"),
                         "ground_truth_zip_sha256":
                             sha_file(RAW_FSD / "FSD50K.ground_truth.zip"),
                         "duration": "no per-clip field; dataset range "
                                     "0.3-30 s; 2 s lower bound NOT "
                                     "ESTABLISHED per clip"},
        "BSD35k-CS_Zenodo_19187100": {
            "clips": len(bsd35),
            "metadata_zip_md5": md5_file(HERE / "raw/bsd35k-cs-metadata.zip"),
            "metadata_zip_sha256": sha_file(HERE / "raw/bsd35k-cs-metadata.zip"),
            "note": "33,829 Freesound clips uploaded 2025-04-01..2026-01-27, "
                    "cropped <=30 s; metadata.zip only fetched (4.4 MB), "
                    "audio.zip NOT fetched; no per-clip duration field"},
        "BSD10k_Zenodo_17233905": {
            "clips": len(bsd10),
            "metadata_zip_md5": md5_file(HERE / "raw/bsd10k-metadata.zip"),
            "metadata_zip_sha256": sha_file(HERE / "raw/bsd10k-metadata.zip"),
            "note": "10,309 expert-labelled Freesound clips, cropped "
                    "<=30 s; metadata.zip only fetched (1.8 MB), audio "
                    "NOT fetched; title/tags only, no description field; "
                    "no per-clip duration field"},
        "WikimediaCommons_API": {
            "queries": commons_log,
            "note": "15 sequential Action API search queries, all HTTP 200, "
                    "gsrlimit=100; duration+licence+uploader known per "
                    "returned page; search recall is query-bound, so "
                    "Commons totals are NOT ESTABLISHED (returned-page "
                    "counts only, never quoted as Commons-wide zero); "
                    "Commons usernames are a different namespace from "
                    "Freesound burned uploaders, identity equivalence "
                    "UNKNOWN, so burned-uploader exclusion not applied "
                    "by name coincidence"},
        "Freesound_direct": "NOT retried (403 in prior session; provider "
                            "block = hard stop)",
        "Openverse": "NOT retried (429 in prior sessions; provider block "
                     "= hard stop)",
    },
    "family_definitions_primary": {
        fam: {"family_tag_tokens": sorted(f), "sustained_tag_tokens": sorted(s)}
        for fam, (f, s) in FAMILIES.items()},
    "exclusion_keywords": "single-note, multisample, melody/melodic, lead, "
                          "bass, drum(s), piano, practice, shout(ing), "
                          "clap(ping), children/child, speech, imitation/"
                          "impersonation, cartoon, echo, reverb, ringtone, "
                          "privacy patterns; searched in title+tags+"
                          "description",
    "families": {},
}

union_elig = {}
for fam in FAMILIES:
    fam_out = {"per_source": {}}
    seen = {}
    for src_name, rows in SOURCES:
        cand, elig, reasons = screen(rows, fam, evidence="tags")
        fam_out["per_source"][src_name] = {
            "candidates_tag_evidence": len(cand),
            "excluded_by_reason": dict(sorted(reasons.items())),
            "counts_reconciled": True,
            **summarize(elig),
            "classes_or_labels_top": dict(collections.Counter(
                r["cls"] for r in elig).most_common(8)),
        }
        for r in elig:
            seen.setdefault(r["id"], r)  # Freesound ID dedupe across sources
    union = list(seen.values())
    union_elig[fam] = union
    fam_out["union_freesound_namespace_deduped_by_id"] = {
        **summarize(union),
        "by_source_of_first_occurrence": dict(sorted(collections.Counter(
            r["source"] for r in union).items())),
        "duration_status": "NOT ESTABLISHED per clip (<=30 s dataset crop; "
                           ">=2 s unknown); counts are upper bound",
    }
    # Commons: text evidence on returned pages only
    c_rows = list(commons_by_family[fam].values())
    c_cand, c_elig, c_reasons = screen(c_rows, fam, evidence="text")
    fam_out["wikimedia_commons_returned_pages_only"] = {
        "unique_pages_returned": len(c_rows),
        "candidates_text_evidence": len(c_cand),
        "excluded_by_reason": dict(sorted(c_reasons.items())),
        **summarize(c_elig),
        "status": "query-bound NOT ESTABLISHED for Commons as a whole",
    }
    # sensitivity: text-wide evidence instead of tag evidence (union)
    seen_text = {}
    for src_name, rows in SOURCES:
        _, elig_text, _ = screen(rows, fam, evidence="text")
        for r in elig_text:
            seen_text.setdefault(r["id"], r)
    fam_out["sensitivity_text_wide_evidence_union"] = summarize(
        list(seen_text.values()))
    result["families"][fam] = fam_out

# combined pad stratum pool (all three families, dedupe by Freesound ID)
combined_seen = {}
for fam in FAMILIES:
    for r in union_elig[fam]:
        combined_seen.setdefault(r["id"], r)
result["combined_three_families_union"] = summarize(list(combined_seen.values()))

# ---------- sensitivities / refutation attempts (synth_pad) ----------
synth = union_elig["synth_pad"]
def has_kw(r, words):
    return any(re.search(r"\b" + w + r"\b", r["_text"], re.I) for w in words)
sens = {}
sens["synth_no_ambient_only_evidence"] = summarize(
    [r for r in synth if r["_tag_tokens"] &
     {"chord", "chords", "drone", "drones", "sustained", "sustain"}])
sens["synth_excl_one_shot_and_ai_generated"] = summarize(
    [r for r in synth if not has_kw(r, ["one-shot", "one shot",
                                        "ai-generated", "ai generated"])])
sens["synth_excl_strict_mapping_keywords"] = summarize(
    [r for r in synth if not has_kw(
        r, ["one-shot", "burst", "sweep", "pluck", "percussive", "groove",
            "progression", "arp", "arpeggio", "ai-generated", "rain",
            "screeching", "bleep", "note"])])
sens["synth_combined_strict_no_ambient_only_plus_mapping_kw"] = summarize(
    [r for r in synth
     if r["_tag_tokens"] & {"chord", "chords", "drone", "drones",
                            "sustained", "sustain"}
     and not has_kw(r, ["one-shot", "burst", "sweep", "pluck", "percussive",
                        "groove", "progression", "arp", "arpeggio",
                        "ai-generated", "rain", "screeching", "bleep"])])
sens["synth_bsd_class_music_synth_soundscape_only_no_is_e"] = summarize(
    [r for r in synth if r["source"] == "FSD50K" or r["cls"] in
     ("m-si", "m-m", "m-other", "ss-s")])
sens["synth_requires_synth_or_electronic_text_evidence"] = summarize(
    [r for r in synth if has_kw(
        r, ["synth", "synthesizer", "synthesiser", "electronic", "analog",
            "analogue", "digital"])])
result["sensitivities"] = sens

# manifest organ-label route recount under amended screens
allowed_organ = {"Organ", "Keyboard_(musical)", "Music", "Musical_instrument"}
SUST_KW = re.compile(r"\b(sustain\w*|drone|pad|held|chord\w*|ambient|"
                     r"atmospher\w*)\b", re.I)
GLOBAL_KW = re.compile(r"\b(imitat\w*|echo|reverb|cartoon|ringtone)\b", re.I)
cand, elig, reasons = [], [], collections.Counter()
for r in fsd:
    labs = set(r["cls"].split(",")) if r["cls"] else set()
    if not ({"Organ"} <= labs <= allowed_organ):
        continue
    if not SUST_KW.search(r["_text"]):
        continue
    cand.append(r)
    if r["licence"] not in ("CC0", "CC-BY"):
        reasons["licence"] += 1
    elif r["id"] in BURN_IDS:
        reasons["burned-id"] += 1
    elif r["uploader"] in BURN_UP:
        reasons["burned-uploader"] += 1
    elif "single-note" in r["_text"].lower() or \
            "single note" in r["_text"].lower():
        reasons["single-note"] += 1
    elif GLOBAL_KW.search(r["_text"]):
        reasons["global-imitation/echo/reverb/cartoon/ringtone"] += 1
    else:
        elig.append(r)
assert len(elig) + sum(reasons.values()) == len(cand)
result["manifest_organ_label_route_recount_amended_screens"] = {
    "rule": "FSD50K Tier-A Organ label subset + sustained keyword in "
            "title/tags/description + not single-note + manifest global "
            "exclusions + licence/burned (amended manifest definition; "
            "pre-amendment count was 31/10/capped21 under the old "
            "modifier screen)",
    "candidates": len(cand),
    "excluded_by_reason": dict(sorted(reasons.items())),
    **summarize(elig),
}

result["verdict"] = (
    "synth_pad tag family clears 41 selectable/16 uploaders at metadata "
    "upper bound in the deduped Freesound-namespace union and under "
    "strict sensitivity, but per-clip duration >=2 s, session/pack "
    "disjointness, fingerprint and privacy-content screens are NOT "
    "ESTABLISHED metadata-only, so pool minima are NOT ESTABLISHED yet; "
    "organ and choir families remain below minima (STOP) in every "
    "source probed; Commons returned-page eligible count is 0 with "
    "Commons-wide total NOT ESTABLISHED (query-bound). No seed/draw/"
    "acquisition authorized by this probe.")

(HERE / "counts.json").write_text(
    json.dumps(result, indent=1, sort_keys=True, ensure_ascii=False) + "\n")

for fam in FAMILIES:
    f = result["families"][fam]
    for src_name, _ in SOURCES:
        s = f["per_source"][src_name]
        print(f"{fam:10s} {src_name:10s} cand={s['candidates_tag_evidence']:4d} "
              f"elig={s['clips']:4d}/{s['uploaders']:3d}up "
              f"cap5={s['capped_selectable_le5_per_uploader']:3d} "
              f"minima={s['meets_41_selectable_16_uploaders']} "
              f"excl={s['excluded_by_reason']}")
    u = f["union_freesound_namespace_deduped_by_id"]
    c = f["wikimedia_commons_returned_pages_only"]
    t = f["sensitivity_text_wide_evidence_union"]
    print(f"{fam:10s} UNION      elig={u['clips']:4d}/{u['uploaders']:3d}up "
          f"cap5={u['capped_selectable_le5_per_uploader']:3d} "
          f"minima={u['meets_41_selectable_16_uploaders']} "
          f"partition={u['partition_A20_B20_cal1_uploader_disjoint_le5']} "
          f"lic={u['licences']}")
    print(f"{fam:10s} COMMONS    returned={c['unique_pages_returned']:4d} "
          f"cand={c['candidates_text_evidence']:4d} elig={c['clips']}/"
          f"{c['uploaders']}up excl={c['excluded_by_reason']}")
    print(f"{fam:10s} TEXT-WIDE  elig={t['clips']:4d}/{t['uploaders']:3d}up "
          f"cap5={t['capped_selectable_le5_per_uploader']:3d}")
cb = result["combined_three_families_union"]
print(f"COMBINED   elig={cb['clips']}/{cb['uploaders']}up "
      f"cap5={cb['capped_selectable_le5_per_uploader']} "
      f"minima={cb['meets_41_selectable_16_uploaders']} "
      f"partition={cb['partition_A20_B20_cal1_uploader_disjoint_le5']}")
for k, v in sens.items():
    print(f"SENS {k}: {v['clips']}/{v['uploaders']}up "
          f"cap5={v['capped_selectable_le5_per_uploader']} "
          f"minima={v['meets_41_selectable_16_uploaders']} "
          f"partition={v['partition_A20_B20_cal1_uploader_disjoint_le5']}")
o = result["manifest_organ_label_route_recount_amended_screens"]
print(f"ORGAN-LABEL recount cand={o['candidates']} elig={o['clips']}/"
      f"{o['uploaders']}up cap5={o['capped_selectable_le5_per_uploader']} "
      f"minima={o['meets_41_selectable_16_uploaders']} "
      f"excl={o['excluded_by_reason']}")
print("counts.json sha256", sha_file(HERE / "counts.json"))
