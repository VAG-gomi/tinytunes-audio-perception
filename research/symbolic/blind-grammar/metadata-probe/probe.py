#!/usr/bin/env python3
"""Metadata-only blind-pool feasibility probe (G1 M6). No audio, no network.

Reads the already-local FSD50K metadata+ground_truth zips (real-bark
metadata-probe/raw) and the real-bark acquisition registry as the
burned-exclusion source. Tier-A = mechanical: required label present AND
every label inside the stratum's allowed family set (no cross-family
contamination). Licence: per-clip CC0 or CC-BY only.
"""
import zipfile, json, csv, io, collections, re, hashlib, pathlib

HERE = pathlib.Path(__file__).parent
RAW = HERE.parent.parent / "world-rules/real-bark/metadata-probe/raw"
REG = HERE.parent.parent / "world-rules/real-bark/acquisition/registry.json"

STRATA = {  # proposal strata; acceptable-name mapping needs owner ruling
 "dog_bark": ({"Bark"}, {"Animal","Dog","Domestic_animals_and_pets","Bark","Growling","Whimper_(dog)"}),
 "bird_vocal": ({"Bird_vocalization_and_bird_call_and_bird_song"},
   {"Animal","Wild_animals","Bird","Bird_vocalization_and_bird_call_and_bird_song","Chirp_and_tweet","Squawk","Caw","Owl","Pigeon_and_dove","Crow","Duck","Goose"}),
 "human_speech": ({"Speech"}, {"Human_voice","Speech","Male_speech_and_man_speaking",
   "Female_speech_and_woman_speaking","Child_speech_and_kid_speaking","Conversation","Narration_and_monologue"}),
 "piano_tonal": ({"Piano"}, {"Music","Musical_instrument","Keyboard_(musical)","Piano"}),
 "guitar_plucked": ({"Guitar"}, {"Music","Musical_instrument","Plucked_string_instrument","Guitar",
   "Acoustic_guitar","Electric_guitar","Bass_guitar","Banjo","Mandolin","Ukulele"}),
 "drum_percussion": ({"Drum"}, {"Music","Musical_instrument","Percussion","Drum","Drum_kit",
   "Snare_drum","Bass_drum","Hi-hat","Cymbal","Crash_cymbal","Tambourine","Mallet_percussion"}),
 "rain_water": ({"Rain"}, {"Water","Rain","Raindrop","Thunderstorm","Thunder","Stream","Ocean","Splash_and_splatter","Drip"}),
 "vehicle_engine": ({"Engine"}, {"Vehicle","Motor_vehicle_(road)","Engine","Car","Truck","Bus",
   "Motorcycle","Traffic_noise_and_roadway_noise","Idling","Accelerating_and_revving_and_vroom"}),
}
MIN_POOL, MIN_UPLOADERS = 40, 16  # 20 set A + 20 reserve B [proposal roadmap 2.2]

mz = zipfile.ZipFile(RAW/"FSD50K.metadata.zip"); gz = zipfile.ZipFile(RAW/"FSD50K.ground_truth.zip")
info = {}
for fn in ["dev_clips_info_FSD50K.json", "eval_clips_info_FSD50K.json"]:
    for k, v in json.loads(mz.read("FSD50K.metadata/"+fn)).items(): info[str(k)] = v
labels = {}
for fn in ["dev.csv", "eval.csv"]:
    for row in csv.DictReader(io.StringIO(gz.read("FSD50K.ground_truth/"+fn).decode())):
        labels[row["fname"]] = set(row["labels"].split(","))

reg = json.loads(REG.read_text())
burned_ids = {r["freesound_id"] for r in reg["registry"]} | set(reg.get("near_duplicate_quarantined", []))
burned_uploaders = {r["uploader"] for r in reg["registry"]}

def licence(f):
    lic = info[f]["license"]
    if "publicdomain/zero" in lic: return "CC0"
    if re.search(r"/licenses/by/\d", lic): return "CC-BY"
    return None

out = {"raw_zips": {n: {"bytes": (RAW/n).stat().st_size,
        "sha256": hashlib.sha256((RAW/n).read_bytes()).hexdigest()}
       for n in ["FSD50K.metadata.zip", "FSD50K.ground_truth.zip"]},
  "clips_total": len(info), "min_pool_per_kind": MIN_POOL, "min_uploaders_per_kind": MIN_UPLOADERS,
  "burned_exclusion": {"source": "world-rules/real-bark/acquisition/registry.json",
    "burned_ids": len(burned_ids), "burned_uploaders": len(burned_uploaders)},
  "strata": {}}
seen_uploaders = set()  # M2: same uploader across strata = exclusion (deterministic order)
for name in sorted(STRATA):
    req, allowed = STRATA[name]
    cand = [f for f, l in labels.items() if req <= l and l <= allowed]
    elig = [f for f in cand if licence(f)]
    disjoint = [f for f in elig if f not in burned_ids and info[f]["uploader"] not in burned_uploaders]
    cross = [f for f in disjoint if info[f]["uploader"] not in seen_uploaders]
    ups = collections.Counter(info[f]["uploader"] for f in cross)
    seen_uploaders |= set(ups)
    out["strata"][name] = {
      "tierA_candidates": len(cand), "cc0_ccby": len(elig),
      "after_burned_id_uploader_exclusion": len(disjoint),
      "after_cross_strata_uploader_exclusion": len(cross),
      "uploaders": len(ups), "max_uploader_share": round(max(ups.values())/len(cross), 3) if cross else None,
      "licences": dict(collections.Counter(licence(f) for f in cross)),
      "meets_minima": len(cross) >= MIN_POOL and len(ups) >= MIN_UPLOADERS}
out["kinds_meeting_minima"] = sum(s["meets_minima"] for s in out["strata"].values())
(HERE/"counts.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
print(json.dumps(out, indent=1, sort_keys=True))
