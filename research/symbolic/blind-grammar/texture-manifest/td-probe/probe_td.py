#!/usr/bin/env python3
"""T-d metadata-only probe: Design A texture blind exam pool feasibility.

Manifest approved hash f188ab50... (T-I1..T-I10), twin v4 governs /
v5 shadow, all bars must pass, no rescue. This script uses ONLY
already-local FSD50K metadata + ground-truth labels and the pre-seed
burned registry. No network, no audio download/acquisition, no seed,
no draw, no training/tuning, no candidate run, no push/release.

Tier-A mechanical: a clip is a candidate for a stratum iff some
pinned family f has required_f subset-of labels subset-of allowed_f.
Screens (first-match reason, pre-seed precedent order): licence exact
strings -> burned-id (115) -> burned-uploader (70 + ESC-known) ->
modifier keyword -> privacy keyword / child-speech -> cross-strata
uploader exclusion. Minima: 40 clips + 16 uploaders per stratum after
all metadata screens, else STOP NOT ESTABLISHED (no shrink, no
synthetic, no dropped stratum, no piano-as-pad substitution).

Cross-strata exclusion has no manifest-pinned order, so the primary
verdict uses a scarcest-first greedy constructive assignment (a
feasibility proof if it passes); sorted-order (pre-seed precedent)
is reported as sensitivity. Duration/session/fingerprint/privacy-
content screens cannot run metadata-only and stay NOT ESTABLISHED.
"""
import collections, csv, hashlib, io, json, pathlib, re, zipfile

HERE = pathlib.Path(__file__).parent
TM = HERE.parent                      # texture-manifest/
BG = TM.parent                        # blind-grammar/
SYM = BG.parent                       # tinytunes-symbolic/
MANIFEST_SHA = ("f188ab5082aa33c0cfb68c1f142dac0a412f0a181f7b269f"
                "bb1fdd5e6ce809e5")
MIN_CLIPS, MIN_UPLOADERS = 40, 16

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p): return sha_bytes(pathlib.Path(p).read_bytes())

assert sha_file(TM / "MANIFEST.json") == MANIFEST_SHA, "manifest drift"
manifest = json.loads((TM / "MANIFEST.json").read_text())
burned = json.loads((BG / "pre-seed/burned-registry.json").read_text())
assert burned["freesound_burned_ids_count"] == 115
assert burned["burned_uploaders_count"] == 70

# licence exact strings inherited from kind manifest pool_admission
kind = json.loads((BG / "manifest/MANIFEST.json").read_text())
ADMITTED_LIC = set(kind["pool_admission"]["licence_exact_strings"])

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
        labels[row["fname"]] = set(row["labels"].split(","))
vocab = set()
for l in labels.values():
    vocab |= l

esc_ids = burned["esc50_ids"]
esc_in_fsd = [e for e in esc_ids if e in info]
esc_uploaders = sorted({info[e]["uploader"] for e in esc_in_fsd})
excl_ids = set(burned["freesound_burned_ids"])
excl_uploaders = set(burned["burned_uploaders_real_bark"]) | set(esc_uploaders)

MODIFIER = re.compile(
    r"\b(imitat\w*|impersonat\w*|echo|reverb|layered|loop\w*|"
    r"ringtone|synth\w*|cartoon)\b", re.I)
PRIVACY = re.compile(r"([\w.]+@[\w.]+\.\w+|my name is|phone number)", re.I)
CHILD = re.compile(r"\b(child|kid|baby|toddler|infant)\b", re.I)
SUSTAINED_KW = re.compile(
    r"\b(sustain\w*|drone|pad|held|chord\w*|ambient|atmospher\w*)\b", re.I)

# Pinned Tier-A families per texture stratum (manifest source-family
# proposals -> exact FSD50K label strings). A proposed family whose
# label does not exist is recorded absent, never substituted.
FAMILIES = {
    "sparse_events": {
        "Bark": ({"Bark"}, {"Animal", "Bark", "Dog",
                            "Domestic_animals_and_pets", "Growling",
                            "Whimper_(dog)"}),
        "Knock": ({"Knock"}, {"Knock", "Door",
                              "Domestic_sounds_and_home_sounds", "Wood"}),
        # woodpecker drumming: no such FSD50K label -> absent
    },
    "high_frequency_above_core": {
        "Bird_vocalization": (
            {"Bird_vocalization_and_bird_call_and_bird_song"},
            {"Animal", "Bird",
             "Bird_vocalization_and_bird_call_and_bird_song",
             "Chirp_and_tweet", "Caw", "Crow", "Duck", "Goose", "Owl",
             "Pigeon_and_dove", "Squawk", "Wild_animals"}),
        # insect chirp pinned as Cricket; broader Insect/Buzz not pinned
        "Cricket": ({"Cricket"},
                    {"Cricket", "Insect", "Animal", "Wild_animals"}),
        "Alarm": ({"Alarm"}, {"Alarm"}),
    },
    "noise_like_no_stable_pitch": {
        # Thunder/Thunderstorm/Ocean dropped from kind rain family:
        # thunder is bass-rumble texture, cross-stratum; disclosed.
        "Rain": ({"Rain"}, {"Drip", "Rain", "Raindrop",
                            "Splash_and_splatter", "Stream", "Water"}),
        "Wind": ({"Wind"}, {"Wind", "Water", "Ocean", "Waves_and_surf"}),
        "Stream": ({"Stream"}, {"Stream", "Water", "Liquid",
                                "Trickle_and_dribble", "Gurgling",
                                "Splash_and_splatter"}),
        "Frying": ({"Frying_(food)"},
                   {"Frying_(food)", "Domestic_sounds_and_home_sounds",
                    "Crackle"}),
        "Mechanical_fan": ({"Mechanical_fan"},
                           {"Mechanical_fan", "Mechanisms"}),
    },
    "percussive_rhythmic_hits": {
        "Drum": ({"Drum"}, {"Bass_drum", "Crash_cymbal", "Cymbal", "Drum",
                            "Drum_kit", "Hi-hat", "Mallet_percussion",
                            "Music", "Musical_instrument", "Percussion",
                            "Snare_drum", "Tambourine"}),
        # Applause/Cheering/Crowd excluded: crowd/voice texture
        "Clapping": ({"Clapping"}, {"Clapping", "Hands"}),
        "Typing": ({"Typing"}, {"Typing",
                                "Domestic_sounds_and_home_sounds",
                                "Computer_keyboard", "Typewriter"}),
    },
    "sustained_pitched_voice_like": {
        # speech only; singing excluded per manifest; Speech_synthesizer
        # not in allowed set, so synthetic voice is subset-excluded
        "Speech": ({"Speech"}, {"Child_speech_and_kid_speaking",
                                "Conversation",
                                "Female_speech_and_woman_speaking",
                                "Human_voice",
                                "Male_speech_and_man_speaking",
                                "Narration_and_monologue", "Speech"}),
    },
    "sustained_tonal_bed_pad": {
        # Organ only. Choir: no FSD50K label. Synthesizer pad: no
        # FSD50K label (only Speech_synthesizer). Piano FORBIDDEN as
        # pad substitution (percussive-decay pitched, manifest rule).
        "Organ": ({"Organ"}, {"Organ", "Keyboard_(musical)", "Music",
                              "Musical_instrument"}),
    },
    "dense_bass_heavy": {
        # "bass-heavy machinery" not pinned: Mechanisms label is too
        # broad (fan/printer/...); engine family only, disclosed.
        "Engine": ({"Engine"}, {"Accelerating_and_revving_and_vroom",
                                "Bus", "Car", "Engine", "Idling",
                                "Motor_vehicle_(road)", "Motorcycle",
                                "Traffic_noise_and_roadway_noise", "Truck",
                                "Vehicle"}),
    },
    "tonal_layered_rhythmic": {
        # "music ensemble" not pinned: Music label alone admits any
        # music incl. piano/drum/singing; guitar family only.
        "Guitar": ({"Guitar"}, {"Acoustic_guitar", "Banjo", "Bass_guitar",
                                "Electric_guitar", "Guitar", "Mandolin",
                                "Music", "Musical_instrument",
                                "Plucked_string_instrument", "Ukulele"}),
    },
}
ABSENT_PROPOSALS = {
    "sparse_events": ["woodpecker drumming bursts (no FSD50K label)"],
    "sustained_tonal_bed_pad": [
        "choir sustained (no Choir label in FSD50K vocabulary)",
        "synthesizer pad (no synthesizer/pad label; only "
        "Speech_synthesizer, which is synthetic voice, not pad)"],
    "dense_bass_heavy": ["bass-heavy machinery (Mechanisms label too "
                         "broad to pin as bass texture)"],
    "tonal_layered_rhythmic": ["music ensemble (Music label alone too "
                               "broad; admits piano/drum/singing)"],
}
assert set(FAMILIES) == {s["id"] for s in manifest["strata"]}

def text_of(f):
    r = info[f]
    return r["title"] + " " + " ".join(r["tags"]) + " " + r["description"]

def screen(stratum, cand, seen_uploaders):
    """First-match exclusion reasons; returns (admitted, reasons)."""
    reasons = collections.Counter()
    admitted = []
    for f in sorted(cand):
        rec = info[f]
        if rec["license"] not in ADMITTED_LIC:
            reasons["licence"] += 1
        elif f in excl_ids:
            reasons["burned-id"] += 1
        elif rec["uploader"] in excl_uploaders:
            reasons["burned-uploader"] += 1
        elif MODIFIER.search(text_of(f)):
            reasons["modifier-keyword"] += 1
        elif PRIVACY.search(text_of(f)) or (
                stratum == "sustained_pitched_voice_like" and (
                    "Child_speech_and_kid_speaking" in labels[f]
                    or CHILD.search(rec["title"] + " "
                                    + " ".join(rec["tags"])))):
            reasons["privacy/child"] += 1
        elif rec["uploader"] in seen_uploaders:
            reasons["cross-strata-uploader"] += 1
        else:
            admitted.append(f)
    return admitted, reasons

def summarize(admitted):
    ups = collections.Counter(info[f]["uploader"] for f in admitted)
    lic = collections.Counter(
        "CC0" if "publicdomain" in info[f]["license"] else "CC-BY"
        for f in admitted)
    return {
        "clips": len(admitted),
        "uploaders": len(ups),
        "licences": dict(sorted(lic.items())),
        "max_uploader_share": round(max(ups.values()) / len(admitted), 3)
        if admitted else None,
        "capped_selectable_le5_per_uploader":
            sum(min(c, 5) for c in ups.values()),
        "meets_minima_40_16": len(admitted) >= MIN_CLIPS
        and len(ups) >= MIN_UPLOADERS,
        "admitted_ids_sha256": sha_bytes(
            "\n".join(sorted(admitted)).encode()),
    }

def ab_split_feasible(admitted):
    """Constructive A/B check: partition uploaders into two disjoint
    groups, each able to supply 20 clips at <=5/uploader."""
    ups = collections.Counter(info[f]["uploader"] for f in admitted)
    caps = sorted((min(c, 5) for c in ups.values()), reverse=True)
    a = b = 0
    for c in caps:  # greedy balance
        if a <= b:
            a += c
        else:
            b += c
    return {"capped_capacity_split_greedy": [a, b],
            "ab_20_20_le5_disjoint_feasible": a >= 20 and b >= 20}

# ---- per-stratum candidates + pre-cross screens ----
strata = {}
for name, fams in FAMILIES.items():
    per_family = {}
    cand = set()
    for fam, (req, allowed) in fams.items():
        fc = {f for f, l in labels.items() if req <= l and l <= allowed}
        fam_adm, _ = screen(name, fc, seen_uploaders=set())
        per_family[fam] = {
            "admitted_pre_cross": summarize(fam_adm),
            "required_labels": sorted(req),
            "allowed_family_labels": sorted(allowed),
            "required_labels_in_vocabulary":
                {r: r in vocab for r in sorted(req)},
            "tierA_candidates": len(fc),
        }
        cand |= fc
    admitted, reasons = screen(name, cand, seen_uploaders=set())
    assert len(admitted) + sum(reasons.values()) == len(cand)
    strata[name] = {
        "families": per_family,
        "absent_proposals_not_substituted": ABSENT_PROPOSALS.get(name, []),
        "tierA_candidates_union": len(cand),
        "excluded_by_reason_pre_cross": dict(sorted(reasons.items())),
        "counts_reconciled_pre_cross": True,
        "pre_cross": summarize(admitted),
        "_admitted_pre_cross": admitted,
        "_cand": cand,
    }

# ---- cross-strata uploader exclusion, two orders ----
def cross_run(order):
    seen, out = set(), {}
    for name in order:
        admitted, reasons = screen(name, strata[name]["_cand"], seen)
        assert len(admitted) + sum(reasons.values()) == \
            len(strata[name]["_cand"])
        seen |= {info[f]["uploader"] for f in admitted}
        out[name] = (admitted, reasons)
    return out

scarcest = sorted(FAMILIES,
                  key=lambda n: strata[n]["pre_cross"]["clips"])
primary = cross_run(scarcest)          # constructive feasibility proof
sorted_run = cross_run(sorted(FAMILIES))  # pre-seed precedent sensitivity

for name in FAMILIES:
    adm, reasons = primary[name]
    srt, _ = sorted_run[name]
    strata[name]["excluded_by_reason_primary"] = dict(sorted(reasons.items()))
    strata[name]["counts_reconciled_primary"] = True
    strata[name]["post_cross_primary_scarcest_first"] = summarize(adm)
    strata[name]["post_cross_primary_scarcest_first"].update(
        ab_split_feasible(adm))
    strata[name]["post_cross_sorted_order_sensitivity"] = summarize(srt)
    # calibration needs 1 further disjoint clip beyond A20+B20
    strata[name]["margin_over_40_primary"] = len(adm) - MIN_CLIPS
    strata[name]["calibration_surplus_clip_available"] = len(adm) >= 41
    del strata[name]["_admitted_pre_cross"], strata[name]["_cand"]

# ---- sensitivities: pad + sparse (the two named risks) ----
def family_only(stratum, fam):
    req, allowed = FAMILIES[stratum][fam]
    cand = {f for f, l in labels.items() if req <= l and l <= allowed}
    admitted, reasons = screen(stratum, cand, seen_uploaders=set())
    return {"tierA_candidates": len(cand),
            "excluded_by_reason": dict(sorted(reasons.items())),
            **summarize(admitted)}

pad_adm, _ = screen(
    "sustained_tonal_bed_pad",
    {f for f, l in labels.items()
     if {"Organ"} <= l <= FAMILIES["sustained_tonal_bed_pad"]["Organ"][1]},
    seen_uploaders=set())
pad_kw = [f for f in pad_adm if SUSTAINED_KW.search(text_of(f))]
pad_single = [f for f in pad_adm
              if "single-note" in " ".join(info[f]["tags"]).lower()
              or "single note" in text_of(f).lower()]
piano_cand = {f for f, l in labels.items()
              if {"Piano"} <= l <= {"Keyboard_(musical)", "Music",
                                    "Musical_instrument", "Piano"}}
piano_adm, _ = screen("sustained_tonal_bed_pad", piano_cand, set())

sensitivities = {
    "sparse_events_bark_only_pre_cross":
        family_only("sparse_events", "Bark"),
    "sparse_events_knock_only_pre_cross":
        family_only("sparse_events", "Knock"),
    "pad_organ_sustained_keyword_subset_pre_cross": {
        "rule": "title/tags/description matches sustain*/drone/pad/"
                "held/chord*/ambient/atmospher* (mechanical proxy "
                "for manifest 'organ sustained'; NOT a pinned screen)",
        **summarize(pad_kw)},
    "pad_organ_single_note_tagged_pre_cross": {
        "rule": "single-note tag/text: sustained SINGLE pitch, "
                "texture opposite of 'pad, no single pitch' "
                "(mapping-risk indicator, not a screen)",
        **summarize(pad_single)},
    "pad_piano_forbidden_reference_only": {
        "rule": "piano admitted count shown ONLY to prove it was not "
                "used; piano != pad substitution forbidden",
        "tierA_candidates": len(piano_cand), **summarize(piano_adm)},
    "noise_rain_pinned_family_pre_cross":
        family_only("noise_like_no_stable_pitch", "Rain"),
}

result = {
    "schema": "tinytunes-texture-td-metadata-probe-v1",
    "date": "2026-12-17",
    "manifest_sha256": MANIFEST_SHA,
    "gate": "T-d texture pool, metadata-only stage",
    "source": "already-local FSD50K metadata + ground truth; no network",
    "source_files_sha256": {
        "FSD50K.metadata.zip": sha_file(RAW / "FSD50K.metadata.zip"),
        "FSD50K.ground_truth.zip": sha_file(RAW / "FSD50K.ground_truth.zip"),
        "pre-seed/burned-registry.json":
            sha_file(BG / "pre-seed/burned-registry.json"),
    },
    "clips_total": len(info),
    "vocabulary_labels": len(vocab),
    "licence_exact_strings_admitted": sorted(ADMITTED_LIC),
    "licence_strings_observed_in_metadata": dict(sorted(
        collections.Counter(r["license"] for r in info.values()).items())),
    "burned_exclusion": {
        "freesound_ids": len(excl_ids),
        "uploaders_real_bark": len(burned["burned_uploaders_real_bark"]),
        "esc_ids_in_fsd50k": len(esc_in_fsd),
        "esc_uploaders_excluded": esc_uploaders,
        "total_uploaders_excluded": len(excl_uploaders),
    },
    "screens_executed_metadata": [
        "Tier-A mechanical per pinned family (required subset-of "
        "labels subset-of allowed)",
        "per-clip licence exact strings CC0/CC-BY only",
        "burned ID exclusion (115 IDs)",
        "burned uploader exclusion (70 real-bark + ESC-known)",
        "modifier keyword screen title/tags/description "
        "(imitation/echo/reverb/layered/loop/ringtone/synth/cartoon)",
        "privacy keyword screen + child-speech exclusion (voice stratum)",
        "cross-strata uploader exclusion (scarcest-first primary; "
        "sorted-order sensitivity)",
        "A/B uploader-disjoint <=5/uploader/set capacity check "
        "(constructive greedy, metadata level)",
    ],
    "screens_not_established_metadata_only": [
        "duration 2-30 s: clips_info fields are title/description/"
        "tags/license/uploader only, no duration field; needs "
        "owner-authorized audio acquisition",
        "recording/session disjoint: no session field; uploader "
        "proxy executed, fingerprint at audio stage",
        "near-duplicate fingerprint fp-landmark-v1 >=0.10 vs burned "
        "and within pool: needs pool audio",
        "privacy beyond keywords (names/words in speech content): "
        "cannot screen metadata-only",
        "actual texture of admitted clips (mapping validity T-I3): "
        "metadata labels only; ear subset grounds material later",
    ],
    "minima": {"clips_per_stratum": MIN_CLIPS,
               "uploaders_per_stratum": MIN_UPLOADERS,
               "rule": "any stratum below minima = STOP NOT "
                       "ESTABLISHED; no smaller exam, no synthetic, "
                       "no dropped stratum, no rescue"},
    "cross_strata_order_primary_scarcest_first": scarcest,
    "strata": strata,
    "sensitivities": sensitivities,
    "strata_meeting_minima_post_cross_primary": sum(
        v["post_cross_primary_scarcest_first"]["meets_minima_40_16"]
        for v in strata.values()),
    "strata_meeting_minima_post_cross_sorted": sum(
        v["post_cross_sorted_order_sensitivity"]["meets_minima_40_16"]
        for v in strata.values()),
}
result["verdict_metadata_stage"] = (
    f"{result['strata_meeting_minima_post_cross_primary']}/8 strata meet "
    "40/16 metadata minima post-cross (scarcest-first constructive); "
    "pool freeze NOT ESTABLISHED until duration/session/fingerprint/"
    "privacy-content audio screens under owner acquisition ruling; "
    "counts are an upper bound")
(HERE / "counts.json").write_text(
    json.dumps(result, indent=1, sort_keys=True, ensure_ascii=False) + "\n")

print(f"clips={len(info)} vocab={len(vocab)} burned_ids={len(excl_ids)} "
      f"burned_uploaders_total={len(excl_uploaders)}")
print("scarcest-first order:", scarcest)
for name in FAMILIES:
    s = strata[name]
    p, x, so = (s["pre_cross"], s["post_cross_primary_scarcest_first"],
                s["post_cross_sorted_order_sensitivity"])
    print(f"{name:34s} tierA={s['tierA_candidates_union']:5d} "
          f"pre={p['clips']:4d}/{p['uploaders']:3d}up "
          f"post={x['clips']:4d}/{x['uploaders']:3d}up "
          f"lic={x['licences']} cap5={x['capped_selectable_le5_per_uploader']} "
          f"AB={x['ab_20_20_le5_disjoint_feasible']} "
          f"sorted={so['clips']}/{so['uploaders']} "
          f"minima={x['meets_minima_40_16']} excl={s['excluded_by_reason_primary']}")
for k, v in sensitivities.items():
    print(k, {kk: v[kk] for kk in ("clips", "uploaders", "licences",
                                   "meets_minima_40_16") if kk in v})
print(result["verdict_metadata_stage"])
print("counts.json sha256", sha_file(HERE / "counts.json"))
