#!/usr/bin/env python3
"""A1 recount: Design A texture blind exam, amended manifest b5f7a8b2...

Amended stress (40/60) must-change A1: recount metadata under the
amended screens exactly as MANIFEST.json pins them; stop citing
pre-amendment T-d counts as current evidence. Metadata only, from
already-local FSD50K metadata (51,197 clips). NO network, NO audio
download, NO seed/draw, NO training, NO candidate run, no commit.

Amended pins applied:
- Families: sparse Bark+Knock (woodpecker absent/removed);
  HF Bird_vocalization...+Cricket (Alarm REMOVED, M4);
  noise Rain/Wind/Stream/Frying_(food)/Mechanical_fan;
  percussive Drum/Clapping/Typing; voice Speech;
  pad Organ sustained-only (sustained keyword REQUIRED, single-note
  excluded, organ-any forbidden, piano forbidden);
  bass Engine; layered Guitar.
  Tier-A allowed-label sets inherited from td-probe (manifest:
  exact label strings pinned at T-d), minus the Alarm family.
- Modifier screen per-family (M2): global exclude all strata
  imitation/echo/reverb/cartoon/ringtone; pad: synth/pad/drone/
  held/chord/ambient ALLOWED, sustained keyword required,
  single-note excluded; layered: layered/loop ALLOWED, synth
  excluded for Guitar; all other strata synth/layered/loop excluded.
- Burned 115 IDs / 75 uploaders (70 real-bark + 6 ESC-known, M3).
- Cross-strata uploader allocation scarcest-first FIXED order (M1):
  pad, sparse, bass, noise, HF, layered, voice, percussive.
- Minima 41 selectable (A20+B20+calibration1) + >=16 uploaders,
  constructive A/B/calibration uploader-disjoint partition
  certificate (<=5/uploader/set), exact DP subset-sum (not greedy).
  Any stratum below = STOP NOT ESTABLISHED; no shrink/synthetic/
  dropped stratum/rescue. Bars unchanged.

Keyword mechanics (unpinned in manifest, amended-stress B4; primary
reading inherits td-probe mechanics, disclosed): word-boundary
regex on title+tags+description; stems imitat\\w*, synth\\w*,
loop\\w*, sustain\\w*, chord\\w*, atmospher\\w*; exact words echo,
reverb, cartoon, ringtone, layered, drone, pad, held, ambient.
Manifest lists "imitation" only, so td-probe's impersonat\\w* is
dropped in the primary reading. Pad layered/loop is silent in the
manifest; primary literal reading excludes only listed keywords
(so layered/loop allowed for pad). Both ambiguities, plus stemmed
echo/reverb/etc., are run as sensitivity variants, never verdict.
"""
import collections, csv, hashlib, io, json, pathlib, re, zipfile

HERE = pathlib.Path(__file__).parent
TM = HERE.parent                      # texture-manifest/
BG = TM.parent                        # blind-grammar/
SYM = BG.parent                       # tinytunes-symbolic/
MANIFEST_SHA = ("b5f7a8b251d6433143d77a0116d84043c107d7b430be9455"
                "a4e13ddf73f18b99")
MIN_SELECTABLE, MIN_UPLOADERS = 41, 16
CROSS_ORDER = ["sustained_tonal_bed_pad", "sparse_events",
               "dense_bass_heavy", "noise_like_no_stable_pitch",
               "high_frequency_above_core", "tonal_layered_rhythmic",
               "sustained_pitched_voice_like",
               "percussive_rhythmic_hits"]

def sha_file(p): return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()

assert sha_file(TM / "MANIFEST.json") == MANIFEST_SHA, "manifest drift"
manifest = json.loads((TM / "MANIFEST.json").read_text())
assert manifest["counts"]["allocation_algorithm"].startswith(
    "cross-strata uploader allocation scarcest-first fixed order "
    "[sustained_tonal_bed_pad, sparse_events, dense_bass_heavy, "
    "noise_like_no_stable_pitch, high_frequency_above_core, "
    "tonal_layered_rhythmic, sustained_pitched_voice_like, "
    "percussive_rhythmic_hits]")
burned = json.loads((BG / "pre-seed/burned-registry.json").read_text())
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
assert len(info) == 51197, len(info)
vocab = set().union(*labels.values())

esc_in_fsd = [e for e in burned["esc50_ids"] if e in info]
esc_uploaders = sorted({info[e]["uploader"] for e in esc_in_fsd})
excl_ids = set(burned["freesound_burned_ids"])
excl_uploaders = set(burned["burned_uploaders_real_bark"]) | set(esc_uploaders)
assert len(excl_ids) == 115 and len(excl_uploaders) == 75, \
    (len(excl_ids), len(excl_uploaders))

PRIVACY = re.compile(r"([\w.]+@[\w.]+\.\w+|my name is|phone number)", re.I)
CHILD = re.compile(r"\b(child|kid|baby|toddler|infant)\b", re.I)
SUSTAINED_KW = re.compile(
    r"\b(sustain\w*|drone|pad|held|chord\w*|ambient|atmospher\w*)\b", re.I)

def modifier_regex(stratum, variant="primary"):
    stem = r"\w*" if variant == "stemmed_global" else ""
    glob = [r"imitat\w*", "echo" + stem, "reverb" + stem,
            "cartoon" + stem, "ringtone" + stem]
    if variant == "impersonat_retained":
        glob.append(r"impersonat\w*")
    if stratum == "sustained_tonal_bed_pad":
        if variant == "pad_layered_loop_excluded":
            glob += ["layered", r"loop\w*"]
        # primary: synth/pad/drone/held/chord/ambient allowed;
        # layered/loop silent in manifest -> not excluded (literal)
    elif stratum == "tonal_layered_rhythmic":
        glob += [r"synth\w*"]            # layered/loop allowed
    else:
        glob += [r"synth\w*", "layered", r"loop\w*"]
    return re.compile(r"\b(" + "|".join(glob) + r")\b", re.I)

# Tier-A families: td-probe allowed sets inherited; Alarm removed.
FAMILIES = {
    "sparse_events": {
        "Bark": ({"Bark"}, {"Animal", "Bark", "Dog",
                            "Domestic_animals_and_pets", "Growling",
                            "Whimper_(dog)"}),
        "Knock": ({"Knock"}, {"Knock", "Door",
                              "Domestic_sounds_and_home_sounds", "Wood"}),
    },
    "high_frequency_above_core": {
        "Bird_vocalization": (
            {"Bird_vocalization_and_bird_call_and_bird_song"},
            {"Animal", "Bird",
             "Bird_vocalization_and_bird_call_and_bird_song",
             "Chirp_and_tweet", "Caw", "Crow", "Duck", "Goose", "Owl",
             "Pigeon_and_dove", "Squawk", "Wild_animals"}),
        "Cricket": ({"Cricket"},
                    {"Cricket", "Insect", "Animal", "Wild_animals"}),
        # Alarm REMOVED (M4): beeps ~1-3 kHz below 8 kHz core bound
    },
    "noise_like_no_stable_pitch": {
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
        "Clapping": ({"Clapping"}, {"Clapping", "Hands"}),
        "Typing": ({"Typing"}, {"Typing",
                                "Domestic_sounds_and_home_sounds",
                                "Computer_keyboard", "Typewriter"}),
    },
    "sustained_pitched_voice_like": {
        "Speech": ({"Speech"}, {"Child_speech_and_kid_speaking",
                                "Conversation",
                                "Female_speech_and_woman_speaking",
                                "Human_voice",
                                "Male_speech_and_man_speaking",
                                "Narration_and_monologue", "Speech"}),
    },
    "sustained_tonal_bed_pad": {
        # Organ sustained-only; organ-any forbidden; piano forbidden
        "Organ": ({"Organ"}, {"Organ", "Keyboard_(musical)", "Music",
                              "Musical_instrument"}),
    },
    "dense_bass_heavy": {
        "Engine": ({"Engine"}, {"Accelerating_and_revving_and_vroom",
                                "Bus", "Car", "Engine", "Idling",
                                "Motor_vehicle_(road)", "Motorcycle",
                                "Traffic_noise_and_roadway_noise", "Truck",
                                "Vehicle"}),
    },
    "tonal_layered_rhythmic": {
        "Guitar": ({"Guitar"}, {"Acoustic_guitar", "Banjo", "Bass_guitar",
                                "Electric_guitar", "Guitar", "Mandolin",
                                "Music", "Musical_instrument",
                                "Plucked_string_instrument", "Ukulele"}),
    },
}
assert set(FAMILIES) == {s["id"] for s in manifest["strata"]}
assert set(CROSS_ORDER) == set(FAMILIES)

def text_of(f):
    r = info[f]
    return r["title"] + " " + " ".join(r["tags"]) + " " + r["description"]

def single_note(f):
    return ("single-note" in " ".join(info[f]["tags"]).lower()
            or "single note" in text_of(f).lower())

def screen(stratum, cand, seen_uploaders, variant="primary"):
    """First-match exclusion reasons; returns (admitted, reasons)."""
    mod = modifier_regex(stratum, variant)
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
        elif stratum == "sustained_tonal_bed_pad" and \
                not SUSTAINED_KW.search(text_of(f)):
            reasons["pad-not-sustained-keyword"] += 1
        elif stratum == "sustained_tonal_bed_pad" and single_note(f):
            reasons["pad-single-note"] += 1
        elif mod.search(text_of(f)):
            reasons["modifier-keyword-per-family"] += 1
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
        "admitted_ids_sha256": hashlib.sha256(
            "\n".join(sorted(admitted)).encode()).hexdigest(),
    }

def partition_certificate(admitted):
    """Exact A20+B20+calibration1 uploader-disjoint feasibility.

    Uploaders partitioned into A / B / calibration groups, disjoint;
    A and B each capped capacity >=20 at <=5 clips/uploader/set,
    calibration 1 clip from its own uploader. Exact DP subset-sum
    over capped capacities for every calibration-uploader choice
    (deterministic order); also exact max partition-selectable
    min(Acap,20)+min(Bcap,20)+1. Certificate is existence proof
    only -- not a draw, not clip selection for the exam.
    """
    by_up = collections.defaultdict(list)
    for f in admitted:
        by_up[info[f]["uploader"]].append(f)
    def rank(u):  # manifest hash-rank over clip_id, min per uploader
        return min(hashlib.sha256(
            ("texture-pool-partition-v2:" + f).encode()).hexdigest()
            for f in by_up[u])
    ups = sorted(by_up, key=rank)
    caps = {u: min(len(by_up[u]), 5) for u in ups}
    best_max, cert = 0, None
    # calibration candidates: smallest cap first (preserves capacity),
    # then hash-rank; every candidate tried exactly (bitset subset-sum)
    for cal in sorted(ups, key=lambda u: (caps[u], rank(u))):
        rest = [u for u in ups if u != cal]
        total = sum(caps[u] for u in rest)
        bits = 1
        for u in rest:
            bits |= bits << caps[u]
        sums = [s for s in range(total + 1) if bits >> s & 1]
        for s in sums:
            best_max = max(best_max,
                           min(s, 20) + min(total - s, 20) + 1)
        if cert is None:
            feasible = [s for s in sums
                        if s >= 20 and total - s >= 20]
            if feasible:
                s = min(feasible,
                        key=lambda x: (abs(x - (total - x)), x))
                # reconstruct one exact A set for this sum (DP dict)
                reach = {0: None}
                for u in rest:
                    for prev_s in sorted(reach, reverse=True):
                        ns = prev_s + caps[u]
                        if ns not in reach:
                            reach[ns] = (prev_s, u)
                a_ups, cur = [], s
                while reach[cur] is not None:
                    prev, u = reach[cur]
                    a_ups.append(u)
                    cur = prev
                assert sum(caps[u] for u in a_ups) == s
                b_ups = [u for u in rest if u not in set(a_ups)]
                lines = (["A:%s:%d" % (u, caps[u]) for u in sorted(a_ups)]
                         + ["B:%s:%d" % (u, caps[u]) for u in sorted(b_ups)]
                         + ["CAL:%s:1" % cal])
                cert = {
                    "feasible": True,
                    "a_capped_capacity": s,
                    "b_capped_capacity": total - s,
                    "calibration_clips": 1,
                    "a_uploaders": len(a_ups),
                    "b_uploaders": len(b_ups),
                    "calibration_uploaders": 1,
                    "certificate_sha256": hashlib.sha256(
                        "\n".join(lines).encode()).hexdigest(),
                }
    if cert is None:
        cert = {"feasible": False}
    cert["max_partition_selectable_20_20_1"] = best_max
    cert["method"] = ("exact DP subset-sum over <=5/uploader capped "
                      "capacities, all calibration-uploader choices; "
                      "existence certificate only, not a draw")
    return cert

def run(variant="primary"):
    strata, cand_of = {}, {}
    for name, fams in FAMILIES.items():
        per_family, cand = {}, set()
        for fam, (req, allowed) in fams.items():
            fc = {f for f, l in labels.items()
                  if req <= l and l <= allowed}
            fam_adm, _ = screen(name, fc, set(), variant)
            per_family[fam] = {
                "tierA_candidates": len(fc),
                "admitted_pre_cross": summarize(fam_adm),
                "required_labels": sorted(req),
                "allowed_family_labels": sorted(allowed),
                "required_labels_in_vocabulary":
                    {r: r in vocab for r in sorted(req)},
            }
            cand |= fc
        cand_of[name] = cand
        adm, reasons = screen(name, cand, set(), variant)
        assert len(adm) + sum(reasons.values()) == len(cand), name
        strata[name] = {
            "families": per_family,
            "tierA_candidates_union": len(cand),
            "excluded_by_reason_pre_cross":
                dict(sorted(reasons.items())),
            "counts_reconciled_pre_cross": True,
            "pre_cross": summarize(adm),
        }
    seen = set()
    for name in CROSS_ORDER:
        adm, reasons = screen(name, cand_of[name], seen, variant)
        assert len(adm) + sum(reasons.values()) == len(cand_of[name]), name
        seen |= {info[f]["uploader"] for f in adm}
        post = summarize(adm)
        cert = partition_certificate(adm)
        post["partition_certificate_A20_B20_cal1"] = cert
        post["meets_minima_41selectable_16uploaders"] = bool(
            post["capped_selectable_le5_per_uploader"] >= MIN_SELECTABLE
            and post["uploaders"] >= MIN_UPLOADERS
            and cert["feasible"])
        strata[name]["excluded_by_reason_post_cross"] = \
            dict(sorted(reasons.items()))
        strata[name]["counts_reconciled_post_cross"] = True
        strata[name]["post_cross"] = post
    return strata

primary = run("primary")
variants = {}
for v in ["pad_layered_loop_excluded", "impersonat_retained",
          "stemmed_global"]:
    vs = run(v)
    variants[v] = {name: {
        "clips": vs[name]["post_cross"]["clips"],
        "uploaders": vs[name]["post_cross"]["uploaders"],
        "capped_selectable":
            vs[name]["post_cross"]["capped_selectable_le5_per_uploader"],
        "partition_feasible":
            vs[name]["post_cross"]
              ["partition_certificate_A20_B20_cal1"]["feasible"],
        "meets_minima":
            vs[name]["post_cross"]
              ["meets_minima_41selectable_16uploaders"],
    } for name in FAMILIES}

# single-note spelling sensitivity (pad, pre-cross admitted organ-any
# under licence/burned only would conflate; count variant spellings
# among sustained-keyword organ candidates passing licence/burned)
organ_cand = {f for f, l in labels.items()
              if {"Organ"} <= l <= FAMILIES["sustained_tonal_bed_pad"]
              ["Organ"][1]}
sn_variants = {}
for pat in ["single-note", "single note", "single_note", "singlenote"]:
    sn_variants[pat] = sum(
        1 for f in organ_cand
        if info[f]["license"] in ADMITTED_LIC and f not in excl_ids
        and info[f]["uploader"] not in excl_uploaders
        and SUSTAINED_KW.search(text_of(f))
        and pat in text_of(f).lower())

# Pad diagnostic: which global keyword excludes sustained organ, and
# would the verdict hinge on it? (Diagnostic only, NOT a proposed
# waiver; global screen stands as pinned.)
pad_sustained_pass = [
    f for f in organ_cand
    if info[f]["license"] in ADMITTED_LIC and f not in excl_ids
    and info[f]["uploader"] not in excl_uploaders
    and SUSTAINED_KW.search(text_of(f))]
pad_kw_hits = {}
for kw, pat in [("imitat", r"\bimitat\w*\b"), ("echo", r"\becho\b"),
                ("reverb", r"\breverb\b"), ("cartoon", r"\bcartoon\b"),
                ("ringtone", r"\bringtone\b"),
                ("synth_allowed", r"\bsynth\w*\b"),
                ("layered_silent", r"\blayered\b"),
                ("loop_silent", r"\bloop\w*\b")]:
    hits = [f for f in pad_sustained_pass
            if re.search(pat, text_of(f), re.I)]
    pad_kw_hits[kw] = {"clips": len(hits),
                       "uploaders": len({info[f]["uploader"]
                                         for f in hits})}
pad_ups_all = collections.Counter(
    info[f]["uploader"] for f in pad_sustained_pass)
pad_diagnostics = {
    "sustained_organ_licence_burned_pass": {
        "clips": len(pad_sustained_pass),
        "uploaders": len(pad_ups_all),
        "capped_selectable_le5": sum(min(c, 5)
                                     for c in pad_ups_all.values()),
        "per_uploader_counts_sorted_desc":
            sorted(pad_ups_all.values(), reverse=True),
        "note": "before modifier screen; even this superset is "
                "below 41 selectable / 16 uploaders, so pad STOP "
                "does not hinge on the global echo/reverb screen",
    },
    "keyword_hits_within_sustained_pass": pad_kw_hits,
}

TD_POST = {  # td-probe post-cross scarcest-first, pre-amendment screens
    "sparse_events": [271, 194], "high_frequency_above_core": [423, 266],
    "noise_like_no_stable_pitch": [560, 350],
    "percussive_rhythmic_hits": [1052, 297],
    "sustained_pitched_voice_like": [347, 113],
    "sustained_tonal_bed_pad": [186, 36], "dense_bass_heavy": [414, 210],
    "tonal_layered_rhythmic": [563, 140],
}
for name in FAMILIES:
    p = primary[name]["post_cross"]
    primary[name]["td_probe_post_cross_pre_amendment"] = {
        "clips": TD_POST[name][0], "uploaders": TD_POST[name][1],
        "delta_clips": p["clips"] - TD_POST[name][0],
        "delta_uploaders": p["uploaders"] - TD_POST[name][1],
    }

meeting = [n for n in FAMILIES
           if primary[n]["post_cross"]
           ["meets_minima_41selectable_16uploaders"]]
result = {
    "schema": "tinytunes-texture-a1-recount-v1",
    "date": "2026-12-17",
    "manifest_sha256": MANIFEST_SHA,
    "task": "amended-stress must-change A1 metadata recount only",
    "source": "already-local FSD50K metadata + ground truth; no network",
    "source_files_sha256": {
        "FSD50K.metadata.zip": sha_file(RAW / "FSD50K.metadata.zip"),
        "FSD50K.ground_truth.zip":
            sha_file(RAW / "FSD50K.ground_truth.zip"),
        "pre-seed/burned-registry.json":
            sha_file(BG / "pre-seed/burned-registry.json"),
        "texture-manifest/MANIFEST.json": MANIFEST_SHA,
        "td-probe/counts.json": sha_file(TM / "td-probe/counts.json"),
    },
    "clips_total": len(info),
    "vocabulary_labels": len(vocab),
    "licence_exact_strings_admitted": sorted(ADMITTED_LIC),
    "burned_exclusion": {
        "freesound_ids": len(excl_ids),
        "uploaders_real_bark": len(burned["burned_uploaders_real_bark"]),
        "esc_ids_in_fsd50k": len(esc_in_fsd),
        "esc_uploaders_excluded": esc_uploaders,
        "total_uploaders_excluded": len(excl_uploaders),
    },
    "screens_executed_metadata": [
        "Tier-A mechanical per pinned family (required subset-of "
        "labels subset-of allowed; allowed sets inherited from "
        "td-probe, Alarm family removed)",
        "per-clip licence exact strings CC0/CC-BY only",
        "burned ID exclusion (115 IDs)",
        "burned uploader exclusion (75: 70 real-bark + 6 ESC-known)",
        "pad sustained-keyword required + single-note excluded "
        "(Organ sustained-only)",
        "modifier keyword screen per-family (M2) title/tags/"
        "description; global imitation/echo/reverb/cartoon/ringtone; "
        "pad synth/etc allowed; layered/loop allowed for layered "
        "stratum, synth excluded there; synth/layered/loop excluded "
        "all other strata",
        "privacy keyword screen + child-speech exclusion (voice)",
        "cross-strata uploader exclusion, manifest fixed "
        "scarcest-first order",
        "exact A20+B20+calibration1 uploader-disjoint partition "
        "certificate (<=5/uploader/set), DP subset-sum",
    ],
    "screens_not_established_metadata_only": [
        "duration 2-30 s (no duration field in clips_info)",
        "recording/session disjoint (no session field; uploader "
        "proxy + fingerprint at audio stage)",
        "near-duplicate fingerprint vs burned/within pool (audio)",
        "privacy beyond keywords (speech content)",
        "actual texture / mapping validity (labels only)",
        "pad new source (Freesound-direct etc.): not probed here, "
        "counts NOT ESTABLISHED",
    ],
    "keyword_mechanics_primary_reading": (
        "word-boundary regex title+tags+description; stems "
        "imitat/synth/loop/sustain/chord/atmospher; exact echo/"
        "reverb/cartoon/ringtone/layered/drone/pad/held/ambient; "
        "impersonat dropped (manifest lists imitation only); pad "
        "layered/loop silent -> not excluded. Variants below."),
    "minima": {"selectable_per_stratum": MIN_SELECTABLE,
               "uploaders_per_stratum": MIN_UPLOADERS,
               "rule": "41 selectable = A20+B20+calibration1 with "
                       "uploader-disjoint partition certificate "
                       "(<=5/uploader/set) AND >=16 uploaders AND "
                       "capped-selectable >=41; below = STOP NOT "
                       "ESTABLISHED, no shrink/synthetic/drop/rescue"},
    "cross_strata_order_fixed": CROSS_ORDER,
    "strata": primary,
    "sensitivity_variants_post_cross": variants,
    "pad_single_note_spelling_counts_sustained_organ_licence_burned_pass":
        sn_variants,
    "pad_diagnostics": pad_diagnostics,
    "strata_meeting_minima_post_cross": len(meeting),
    "strata_meeting_minima_names": sorted(meeting),
    "verdict": (
        f"{len(meeting)}/8 strata meet amended 41-selectable/16-"
        "uploader minima post-cross at metadata level (upper bound; "
        "duration/session/fingerprint/privacy-content screens still "
        "NOT ESTABLISHED). Pad sustained-only verdict in REPORT.md. "
        "No audio/seed/draw/training/candidate run."),
}
(HERE / "counts.json").write_text(
    json.dumps(result, indent=1, sort_keys=True, ensure_ascii=False) + "\n")

print(f"clips={len(info)} vocab={len(vocab)} burned={len(excl_ids)}ids/"
      f"{len(excl_uploaders)}up cross={CROSS_ORDER}")
for name in CROSS_ORDER:
    s = primary[name]
    pre, post = s["pre_cross"], s["post_cross"]
    cert = post["partition_certificate_A20_B20_cal1"]
    print(f"{name:34s} tierA={s['tierA_candidates_union']:5d} "
          f"pre={pre['clips']:4d}/{pre['uploaders']:3d}up "
          f"cap={pre['capped_selectable_le5_per_uploader']:4d} "
          f"post={post['clips']:4d}/{post['uploaders']:3d}up "
          f"lic={post['licences']} "
          f"cap={post['capped_selectable_le5_per_uploader']:4d} "
          f"part={cert['feasible']} maxpart="
          f"{cert['max_partition_selectable_20_20_1']} "
          f"minima={post['meets_minima_41selectable_16uploaders']} "
          f"excl={s['excluded_by_reason_post_cross']}")
    for fam, fd in s["families"].items():
        fa = fd["admitted_pre_cross"]
        print(f"    {fam:24s} tierA={fd['tierA_candidates']:5d} "
              f"pre-cross admitted={fa['clips']:4d}/{fa['uploaders']:3d}up "
              f"cap={fa['capped_selectable_le5_per_uploader']}")
for v, vs in variants.items():
    print(v, {n: (d["clips"], d["uploaders"], d["capped_selectable"],
                  d["meets_minima"]) for n, d in vs.items()})
print("single-note spellings", sn_variants)
print(result["verdict"])
print("counts.json sha256", sha_file(HERE / "counts.json"))
