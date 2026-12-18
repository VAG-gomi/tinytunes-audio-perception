#!/usr/bin/env python3
"""Pad combined sustained-chord recount (metadata only).

Owner ruling 2026-12-17: pad = combined sustained-chord family
(synth-pad + organ + choir), exclude AI-generated, one-shot and
single-note. Ambient alone is NOT sustained-chord evidence.
Sources: already-local FSD50K metadata + BSD35k-CS/BSD10k
metadata.zip in ../pad-probe/raw (md5-verified there). No network,
no audio, no seed/draw/training/candidate run.

Family tag definitions (tag-token evidence, Freesound namespace):
  synth_pad: tag pad|synth-pad|synthpad
             AND tag chord|chords|drone|drones|sustained|sustain
  organ:     tag organ AND tag chord|chords|drone|drones|sustained|sustain
  choir:     tag choir|choral
             AND tag chord|chords|drone|drones|sustained|sustain|humming
Screens first-match: licence CC0/CC-BY -> burned-id (115) ->
burned-uploader (75) -> exclusion keywords (single-note,
multisample, melody/melodic, lead, bass, drum(s), piano, practice,
shout, clap, children/child, speech, imitation/impersonation,
cartoon, echo, reverb, ringtone, privacy patterns) ->
AI-generated -> one-shot. Union dedupes by Freesound ID; canonical
row = first eligible in family order synth_pad, organ, choir and
source order FSD50K, BSD35k-CS, BSD10k (deterministic).
Duration per clip NOT ESTABLISHED (no duration field): counts are
metadata upper bound. Cross-strata: pad is first in scarcest-first
order, so pad count is not reduced by cross-claiming; later strata
recount at pool freeze.
"""
import collections, csv, hashlib, io, json, pathlib, re, zipfile

HERE = pathlib.Path(__file__).parent
TM = HERE.parent
BG = TM.parent
SYM = BG.parent
MIN_CLIPS, MIN_UPLOADERS = 41, 16

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p): return sha_bytes(pathlib.Path(p).read_bytes())
def md5_file(p): return hashlib.md5(pathlib.Path(p).read_bytes()).hexdigest()

burned = json.loads((BG / "pre-seed/burned-registry.json").read_text())
assert burned["freesound_burned_ids_count"] == 115
assert burned["burned_uploaders_count"] == 70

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
assert len(BURN_IDS) == 115 and len(BURN_UP) == 75

def licence_norm(raw):
    if "publicdomain/zero" in raw:
        return "CC0"
    if "/licenses/by/" in raw:
        return "CC-BY"
    return "other"

def make_row(source, cid, uploader, lic_raw, title, tags, description, cls):
    text = title + " " + tags + " " + description
    tag_tokens = set()
    for t in tags.split(","):
        t = t.strip().lower()
        if t:
            tag_tokens.add(t)
            tag_tokens.update(re.findall(r"[a-z0-9]+", t))
    return {"source": source, "id": str(cid), "uploader": uploader,
            "licence": licence_norm(lic_raw), "cls": cls,
            "_text": text, "_tag_tokens": tag_tokens}

fsd = [make_row("FSD50K", fid, rec["uploader"], rec["license"],
                rec["title"], ",".join(rec["tags"]), rec["description"],
                ",".join(sorted(labels.get(fid, []))))
       for fid, rec in info.items()]

def load_bsd(zip_name, csv_name, source, expected_md5):
    path = TM / "pad-probe/raw" / zip_name
    assert md5_file(path) == expected_md5, f"{zip_name} md5 drift"
    z = zipfile.ZipFile(path)
    return [make_row(source, r["sound_id"], r["uploader"], r["license"],
                     r["title"], r["tags"],
                     r.get("description", "") or "", r["class"])
            for r in csv.DictReader(io.StringIO(
                z.read(csv_name).decode("utf-8", errors="replace")))]

bsd35 = load_bsd("bsd35k-cs-metadata.zip",
                 "metadata/BSD35k-CS_metadata.csv", "BSD35k-CS",
                 "9876254ce2ed845691a9a76efe13fe5a")
bsd10 = load_bsd("bsd10k-metadata.zip", "metadata/BSD10k_metadata.csv",
                 "BSD10k", "7569ecaae70e0ec5eb05c1b59196eef3")
SOURCES = [("FSD50K", fsd), ("BSD35k-CS", bsd35), ("BSD10k", bsd10)]

FAMILIES = {
    "synth_pad": ({"pad", "synth-pad", "synthpad"},
                  {"chord", "chords", "drone", "drones", "sustained",
                   "sustain"}),
    "organ": ({"organ"},
              {"chord", "chords", "drone", "drones", "sustained",
               "sustain"}),
    "choir": ({"choir", "choral"},
              {"chord", "chords", "drone", "drones", "sustained",
               "sustain", "humming"}),
}
EXCL = re.compile(
    r"\b(single[-\s]?note|multisample|multi[-\s]?sample|melody|melodic|"
    r"lead|bass|drum|drums|piano|practice|shout|shouting|clap|clapping|"
    r"children|child|speech|imitation|imitating|impersonat\w*|cartoon|"
    r"echo|reverb|ringtone)\b", re.I)
PRIVACY = re.compile(r"([\w.]+@[\w.]+\.\w+|my name is|phone number)", re.I)
AI = re.compile(r"\b(ai[-\s]generated|generated (with|by) ai|"
                r"ai[-\s]music|generative ai)\b", re.I)
ONE_SHOT = re.compile(r"\b(one[-\s]?shot|oneshot)\b", re.I)

def screen(rows, family):
    fset, sset = FAMILIES[family]
    cand, elig, reasons = [], [], collections.Counter()
    for r in rows:
        if not (r["_tag_tokens"] & fset and r["_tag_tokens"] & sset):
            continue
        cand.append(r)
        if r["licence"] not in ("CC0", "CC-BY"):
            reasons["licence"] += 1
        elif r["id"] in BURN_IDS:
            reasons["burned-id"] += 1
        elif r["uploader"] in BURN_UP:
            reasons["burned-uploader"] += 1
        elif EXCL.search(r["_text"]) or PRIVACY.search(r["_text"]):
            reasons["exclusion/privacy-keyword"] += 1
        elif AI.search(r["_text"]):
            reasons["ai-generated"] += 1
        elif ONE_SHOT.search(r["_text"]):
            reasons["one-shot"] += 1
        else:
            elig.append(r)
    assert len(elig) + sum(reasons.values()) == len(cand)
    return cand, elig, reasons

def partition_certificate(elig):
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
        "clips": len(elig), "uploaders": len(ups),
        "capped_selectable_le5_per_uploader": capped,
        "licences": dict(sorted(collections.Counter(
            r["licence"] for r in elig).items())),
        "sources": dict(sorted(collections.Counter(
            r["source"] for r in elig).items())),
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

families_out = {}
combined_seen = {}
for fam in ["synth_pad", "organ", "choir"]:
    seen, per_source = {}, {}
    for sname, rows in SOURCES:
        cand, elig, reasons = screen(rows, fam)
        per_source[sname] = {
            "candidates": len(cand), "eligible": len(elig),
            "excluded_by_reason": dict(sorted(reasons.items())),
            "counts_reconciled": True}
        for r in elig:
            seen.setdefault(r["id"], r)
    families_out[fam] = {"per_source": per_source,
                         "union": summarize(list(seen.values()))}
    for cid, r in seen.items():
        combined_seen.setdefault(cid, r)

combined = summarize(list(combined_seen.values()))
result = {
    "schema": "tinytunes-pad-combined-sustained-chord-recount-v1",
    "date": "2026-12-17",
    "scope": "metadata only; no audio download, seed, draw, training, "
             "candidate run, account creation",
    "owner_ruling": "pad combined sustained chord family; exclude "
                    "AI-generated, one-shot, single-note; ambient "
                    "alone is not sustained-chord evidence",
    "family_definitions": {
        k: {"family_tags": sorted(a), "sustained_tags": sorted(b)}
        for k, (a, b) in FAMILIES.items()},
    "burned_exclusion": {"freesound_ids": 115, "uploaders": 75},
    "minima": {"selectable_clips": MIN_CLIPS,
               "uploaders": MIN_UPLOADERS},
    "families": families_out,
    "combined_union": combined,
    "bounds": [
        "per-clip duration 2-30 s NOT ESTABLISHED (no duration field); "
        "counts are metadata upper bound",
        "session/pack disjointness, fingerprint, privacy-content and "
        "actual texture NOT ESTABLISHED metadata-only",
        "pad first in cross-strata order: pad not reduced by "
        "cross-claiming; later strata recount at pool freeze",
        "Wikimedia Commons excluded from pool sources (0 eligible "
        "among returned pages in pad-probe; namespace differs)",
        "Freesound-direct/Openverse not retried (provider blocks)"],
    "verdict": ("combined sustained-chord pad clears 41 selectable / "
                "16 uploaders at metadata upper bound"
                if combined["meets_41_selectable_16_uploaders"]
                and combined["partition_A20_B20_cal1_uploader_disjoint_le5"]
                else "combined pad STOP below minima at metadata level"),
}
text = json.dumps(result, indent=1, sort_keys=True,
                  ensure_ascii=False) + "\n"
(HERE / "counts.json").write_text(text, encoding="utf-8")
print("combined", combined)
print("wrote counts.json sha256", sha_bytes(text.encode()))
