#!/usr/bin/env python3
"""Blind naming pre-seed gates G-a..G-d (stop before seed).

Owner approved manifest abfee5de... + I1-I10 on 2026-12-17.
This script executes only metadata/code/burned-audio checks:
candidate pin + adapter, burned-registry consolidation, metadata
pool build/reconcile, fingerprint positive controls on burned
audio. No seed, no draw, no pool audio download, no prediction,
no ear package, no training. Outputs deterministic JSON in this
directory. Candidate is NOT run on any pool clip.
"""
import ast, collections, csv, hashlib, io, itertools, json, pathlib
import re, subprocess, tempfile, wave, zipfile

import numpy as np

HERE = pathlib.Path(__file__).parent
SYM = HERE.parent.parent
HOME = pathlib.Path.home()
DATE = "2026-12-17"
MANIFEST_SHA = ("abfee5de74f0e8a1abeb662e8181ad0f22b6dea41670963043"
                "f31917092288d6")

def sha_bytes(b): return hashlib.sha256(b).hexdigest()
def sha_file(p): return sha_bytes(pathlib.Path(p).read_bytes())
def write_json(name, obj):
    p = HERE / name
    p.write_text(json.dumps(obj, indent=1, sort_keys=True,
                            ensure_ascii=False) + "\n")
    return p

# ---------- verify approved manifest ----------
manifest_path = SYM / "blind-grammar/manifest/MANIFEST.json"
assert sha_file(manifest_path) == MANIFEST_SHA, "manifest hash drift"
manifest = json.loads(manifest_path.read_text())
strata = {s["id"]: s for s in manifest["strata"]}

# ---------- G-a candidate pin ----------
CAND = HOME / "workspace/tinytunes-connections-clean"
cand_files = ["audio_perception.py", "ministries/naming.py",
              "ministries/decoder.py", "ministries/discards.py",
              "ministries/proof_state.py", "ministries/split.py",
              "ministries/confidence.py"]
file_hashes = {f: sha_file(CAND / f) for f in cand_files}
git_head = subprocess.run(["git", "-C", str(CAND), "rev-parse", "HEAD"],
                          capture_output=True, text=True).stdout.strip()
git_dirty = subprocess.run(["git", "-C", str(CAND), "status",
                            "--porcelain"], capture_output=True,
                           text=True).stdout.strip().splitlines()
# vocabulary: string constants assigned to `name` in naming.py
tree = ast.parse((CAND / "ministries/naming.py").read_text())
vocab = set()
for node in ast.walk(tree):
    if isinstance(node, ast.Assign):
        targets = [t.id for t in node.targets
                   if isinstance(t, ast.Name)]
        if "name" in targets and isinstance(node.value, ast.Constant) \
                and isinstance(node.value.value, str):
            vocab.add(node.value.value)
    if isinstance(node, ast.Tuple):
        elts = node.elts
        if len(elts) >= 2 and isinstance(elts[0], ast.Constant) \
                and isinstance(elts[0].value, str):
            pass
# tuple assignments name, unknown = "...", "..."
for node in ast.walk(tree):
    if isinstance(node, ast.Assign) and isinstance(node.value, ast.Tuple):
        tg = node.targets[0]
        if isinstance(tg, ast.Tuple) and tg.elts and \
                isinstance(tg.elts[0], ast.Name) and \
                tg.elts[0].id == "name" and node.value.elts and \
                isinstance(node.value.elts[0], ast.Constant):
            vocab.add(node.value.elts[0].value)
# conditional expression names (HF tonal/noise) + antiphase literal
src = (CAND / "ministries/naming.py").read_text()
for lit in re.findall(
        r'"((?:high-frequency[^"]*above core bound|'
        r'antiphase stereo, mono content UNKNOWN))"', src):
    vocab.add(lit)
vocab = sorted(vocab)

ADAPTER = {  # semantic, vocabulary-only, no pool material consulted
    "sparse events in silence": "dog_bark",
    "high-frequency tonal sound above core bound": "bird_vocal",
    "sustained pitched source, voice-like": "human_speech",
    "sustained pitched source, voice-like range": "human_speech",
    "sustained tonal bed / pad, no single pitch": "piano_tonal",
    "tonal layered sound with rhythmic layer": "guitar_plucked",
    "percussive / rhythmic hits": "drum_percussion",
    "noise-like sound, no stable pitch": "rain_water",
    "dense bass-heavy sound": "vehicle_engine",
    "mixed sound, texture only": "UNKNOWN",
    "silence / below audibility gate": "UNKNOWN",
    "too short to name, content UNKNOWN": "UNKNOWN",
    "DC offset, no audible oscillation": "UNKNOWN",
    "ultrasonic content above audibility gate": "UNKNOWN",
    "high-frequency noise-like sound above core bound": "UNKNOWN",
    "antiphase stereo, mono content UNKNOWN": "UNKNOWN",
}
routes = collections.Counter(v for v in ADAPTER.values()
                             if v != "UNKNOWN")
candidate = {
    "date": DATE,
    "tree": "tinytunes-connections-clean (local, uncommitted)",
    "base_commit": git_head,
    "base_version": "v0.28.2.0 (fdf622f) + confidence/proof local work",
    "dirty_files_count": len(git_dirty),
    "pinned_files_sha256": file_hashes,
    "entry": "ministries.naming.naming_audio_file via audio_perception.py",
    "confidence_field": ("content_confidence (null behind gates); "
                         "null stays null, never imputed"),
    "raw_vocabulary": vocab,
    "raw_vocabulary_size": len(vocab),
    "adapter_raw_to_canonical": ADAPTER,
    "adapter_unmapped_raw": sorted(set(vocab) - set(ADAPTER)),
    "routes_per_kind": dict(sorted(routes.items())),
    "identity_claims_in_raw": 0,
    "training_or_tuning_on_pool": "none; candidate not run on pool",
    "structural_finding": (
        "FAIL: raw vocabulary is texture names, not kind names. "
        "Roadmap intended strata = texture kinds candidate may "
        "output; manifest strata are real-world kinds. Adapter is "
        "many-kinds-to-one-texture forced 1-route-per-kind (speech "
        "2); it cannot create kind information the candidate does "
        "not emit (e.g. piano/guitar/bird/speech all pitched; "
        "bark/drum both percussive-or-sparse). Prior corpus-blind "
        "rubric acceptable-texture sets are many-to-many per real "
        "class, confirming the loss. Per-stratum floor >=14/20 for "
        "all 8 kinds is not credibly attainable by this adapter; "
        "seed must not be spent until owner rules design option."),
    "gate_G_a": "FAIL (identity pinned exactly; vocabulary mismatch)",
}
write_json("candidate-pin.json", candidate)

# ---------- G-b burned registry consolidation ----------
reg = json.loads((SYM / "world-rules/real-bark/acquisition/"
                  "registry.json").read_text())
truth = json.loads((HOME / "workspace/tinytunes-blind-test/"
                    "corpus-blind/run/truth.json").read_text())
esc_ids = [p["filename"].split("-")[1] for p in truth["picks"]]
pilot_hashes = [  # tinytunes-blind-test/INTAKE.md, owner clips
    "dbfb445687288905d0b848b9605b380c8a228cb75ed1656aecf25b0f814d75bc",
    "2618866c50b793af4a5ce0da93565a175966d97402b988a9571460ebd09f2cb3",
    "ba3caf0dd93c8be8f7abfed0e49b9cdb4ec8b21c9172230fd5be08fde2e16f19",
    "fdd3312da6aac1ec1ffabad1e4d8a52b7898fd53afcc1c293feee3d00086b55f",
    "a9d2eaf84cd3b3bbb3e927e10091ba502294ce674bef67a9bb2965be6ad3bd27",
    "7c716056386d3f95bf5aed9d7c6fb203754c90574a2c68bc17f70fb157005c4c",
]
def prog_entry(name, material, count, fsd_risk, ref):
    p = SYM / ref if not ref.startswith("~") else HOME / ref[2:]
    return {"programme": name, "material": material,
            "known_count": count, "fsd50k_contamination_risk": fsd_risk,
            "reference": ref,
            "reference_sha256": sha_file(p) if p.exists() else None}
programmes = [
    prog_entry("pilot-6", "owner real clips, hashes only", 6,
               "no FSD id; fingerprint screen at audio stage",
               "~/workspace/tinytunes-blind-test/INTAKE.md"),
    prog_entry("corpus-blind-seed7", "ESC-50 Freesound field recordings",
               24, "YES: 24 Freesound ids inventoried below",
               "~/workspace/tinytunes-blind-test/corpus-blind/run/truth.json"),
    prog_entry("FIX2", "synthetic generator fixtures", 96,
               "none (synthetic)",
               "~/workspace/tinytunes-blind-test/corpus-blind/fix2/MANIFEST.json"),
    prog_entry("FIX3", "synthetic generator fixtures", 96,
               "none (synthetic)",
               "~/workspace/tinytunes-blind-test/corpus-blind/fix3/MANIFEST.json"),
    prog_entry("seed-11-story-fix", "synthetic story families", 256,
               "none (synthetic)",
               "merged-gate-mini/story-fix/BURNED-REGISTRY.json"),
    prog_entry("seed-62-harder", "synthetic/rendered music+words+story",
               None, "none (synthetic/rendered)",
               "merged-gate-mini/harder/BURNED-REGISTRY.json"),
    prog_entry("merged-seed-22", "synthetic", None, "none (synthetic)",
               "merged-gate-mini/BURNED-REGISTRY.json"),
    prog_entry("displacement-run8-run9", "synthetic", None,
               "none (synthetic)", "displacement/run8/FREEZE.json"),
    prog_entry("shadow-mini", "synthetic reconstruction", 24,
               "none (synthetic)", "shadow-ai/recon-manifest.json"),
    prog_entry("synthetic-before-ear", "synthetic", 12,
               "none (synthetic)",
               "world-rules/before-ear/SEALED-BEFORE-EAR.json"),
    prog_entry("real-bark-acquisition+ear-before",
               "FSD50K/Freesound real bark+rivals", 88,
               "YES: 88 registry + 3 quarantined ids below",
               "world-rules/real-bark/acquisition/registry.json"),
    prog_entry("confidence-fixtures", "synthetic fixtures", None,
               "none (synthetic)",
               "confidence-proof/FIXTURE-EXPANSION-REPORT.md"),
]
burned_ids = sorted({r["freesound_id"] for r in reg["registry"]}
                    | set(reg.get("near_duplicate_quarantined", []))
                    | set(esc_ids))
burned_uploaders = sorted({r["uploader"] for r in reg["registry"]})
burned = {
    "date": DATE,
    "programmes_inventoried": programmes,
    "freesound_burned_ids": burned_ids,
    "freesound_burned_ids_count": len(burned_ids),
    "real_bark_ids": len({r["freesound_id"] for r in reg["registry"]}),
    "real_bark_quarantined": reg.get("near_duplicate_quarantined", []),
    "esc50_ids": sorted(esc_ids),
    "burned_uploaders_real_bark": burned_uploaders,
    "burned_uploaders_count": len(burned_uploaders),
    "pilot_audio_sha256": pilot_hashes,
    "bounds": [
        "ESC-50 uploaders known only for ids also in FSD50K metadata "
        "(see pool report); other ESC uploaders UNKNOWN, id-level "
        "exclusion still executed",
        "synthetic programmes inventoried at programme level with "
        "existing burned-registry hashes; no FSD contamination path",
        "candidate training/fixtures are synthetic designer fixtures; "
        "no FSD50K training material found in candidate tree reports",
        "YAMNet shadow (AudioSet-trained) is not the candidate; if "
        "candidate ever becomes shadow/mini, this registry is void",
    ],
    "gate_G_b": "PASS-BOUNDED (bounds above named)",
}
burned["registry_sha256"] = sha_bytes(json.dumps(
    {k: v for k, v in burned.items()}, sort_keys=True).encode())
write_json("burned-registry.json", burned)

# ---------- G-d metadata pool build/reconcile ----------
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
ADMITTED_LIC = set(manifest["pool_admission"]["licence_exact_strings"])
MODIFIER = re.compile(
    r"\b(imitat\w*|impersonat\w*|echo|reverb|layered|loop\w*|"
    r"ringtone|synth\w*|cartoon)\b", re.I)
PRIVACY = re.compile(
    r"([\w.]+@[\w.]+\.\w+|my name is|phone number)", re.I)
CHILD = re.compile(r"\b(child|kid|baby|toddler|infant)\b", re.I)

esc_in_fsd = [e for e in esc_ids if e in info]
esc_uploaders = sorted({info[e]["uploader"] for e in esc_in_fsd})
excl_ids = set(burned_ids)
excl_uploaders = set(burned_uploaders) | set(esc_uploaders)

pool = {"date": DATE, "clips_total": len(info),
        "esc_ids_in_fsd50k": len(esc_in_fsd),
        "esc_uploaders_excluded": esc_uploaders,
        "screens_executed_metadata": [
            "Tier-A mechanical (required label + family subset)",
            "licence exact strings from manifest",
            "burned id exclusion (real-bark+quarantine+ESC)",
            "burned uploader exclusion (real-bark + ESC-known)",
            "modifier keyword screen title/tags/description",
            "privacy keyword screen + child-speech exclusion",
            "cross-strata uploader exclusion (sorted strata order, "
            "as probe)"],
        "screens_not_established": [
            "duration 2-30s: no duration field in clips_info; "
            "needs audio acquisition (not authorized/performed)",
            "recording/session disjoint: no session field; uploader "
            "proxy + fingerprint at audio stage",
            "near-duplicate fingerprint vs burned/pool: needs pool "
            "audio; algorithm+controls in fingerprint-controls.json",
            "privacy beyond keywords (names in speech content): "
            "cannot screen metadata-only"],
        "strata": {}}
seen_uploaders = set()
for name in sorted(strata):
    s = strata[name]
    req, allowed = set(s["required_labels"]), set(s["allowed_family_labels"])
    cand = [f for f, l in labels.items() if req <= l and l <= allowed]
    reasons = collections.Counter()
    admitted = []
    for f in cand:
        rec = info[f]
        text = (rec["title"] + " " + " ".join(rec["tags"]) + " "
                + rec["description"])
        if rec["license"] not in ADMITTED_LIC:
            reasons["licence"] += 1
        elif f in excl_ids:
            reasons["burned-id"] += 1
        elif rec["uploader"] in excl_uploaders:
            reasons["burned-uploader"] += 1
        elif MODIFIER.search(text):
            reasons["modifier-keyword"] += 1
        elif PRIVACY.search(text) or (
                name == "human_speech" and (
                    "Child_speech_and_kid_speaking" in labels[f]
                    or CHILD.search(rec["title"] + " "
                                    + " ".join(rec["tags"])))):
            reasons["privacy/child"] += 1
        elif rec["uploader"] in seen_uploaders:
            reasons["cross-strata-uploader"] += 1
        else:
            admitted.append(f)
    ups = collections.Counter(info[f]["uploader"] for f in admitted)
    seen_uploaders |= set(ups)
    lic = collections.Counter(
        "CC0" if "publicdomain" in info[f]["license"] else "CC-BY"
        for f in admitted)
    # uploader-cap feasibility: clips selectable with <=5/uploader
    capped = sum(min(c, 5) for c in ups.values())
    pool["strata"][name] = {
        "tierA_candidates": len(cand),
        "excluded_by_reason": dict(sorted(reasons.items())),
        "metadata_admitted": len(admitted),
        "counts_reconciled": len(admitted) + sum(reasons.values())
        == len(cand),
        "uploaders": len(ups),
        "licences": dict(sorted(lic.items())),
        "max_uploader_share": round(max(ups.values()) / len(admitted), 3)
        if admitted else None,
        "capped_selectable_le5_per_uploader": capped,
        "min_pool": s["min_admitted_pool_clips"],
        "min_uploaders": s["min_uploaders_in_pool"],
        "meets_metadata_minima": len(admitted) >= s["min_admitted_pool_clips"]
        and len(ups) >= s["min_uploaders_in_pool"] and capped >= 40,
        "admitted_ids_sha256": sha_bytes(
            "\n".join(sorted(admitted)).encode()),
    }
pool["strata_meeting_metadata_minima"] = sum(
    v["meets_metadata_minima"] for v in pool["strata"].values())
pool["gate_G_d"] = (
    "NOT ESTABLISHED at pool-freeze level: metadata minima met "
    f"{pool['strata_meeting_metadata_minima']}/8, but duration/"
    "session/fingerprint screens need pool audio acquisition, "
    "which was not authorized or performed in this stage; counts "
    "remain an upper bound, no shrink/synthetic substitution")
write_json("pool-metadata.json", pool)

# ---------- G-c fingerprint algorithm + positive controls ----------
def load_wav(p):
    w = wave.open(str(p))
    n, sr, ch, sw = (w.getnframes(), w.getframerate(),
                     w.getnchannels(), w.getsampwidth())
    raw = w.readframes(n)
    dt = {1: np.uint8, 2: np.int16, 4: np.int32}[sw]
    x = np.frombuffer(raw, dtype=dt).astype(np.float64)
    x = (x - 128) / 128 if sw == 1 else x / 2 ** (8 * sw - 1)
    if ch > 1:
        x = x.reshape(-1, ch).mean(1)
    return x, sr

def resample(x, sr, tgt=16000):
    if sr == tgt:
        return x
    n = int(len(x) * tgt / sr)
    return np.interp(np.linspace(0, len(x) - 1, n),
                     np.arange(len(x)), x)

def landmarks(x, sr):
    """fp-landmark-v1: 16k mono, STFT 1024/512 Hann, top-4 peaks
    >4x median, quarter-semitone q, pairs dt=1..3 frames."""
    x = resample(x, sr)
    x = x / (np.sqrt(np.mean(x * x)) + 1e-12)
    N, HOP = 1024, 512
    win = np.hanning(N)
    peaks = []
    for i in range(0, max(1, len(x) - N + 1), HOP):
        seg = x[i:i + N]
        if len(seg) < N:
            seg = np.pad(seg, (0, N - len(seg)))
        mag = np.abs(np.fft.rfft(seg * win))
        lo, hi = 3, int(7500 / 16000 * N)
        cand = [b for b in range(lo, hi)
                if mag[b] > mag[b - 1] and mag[b] >= mag[b + 1]]
        cand.sort(key=lambda b: -mag[b])
        top = []
        for b in cand:
            if all(abs(b - t) > 2 for t in top):
                top.append(b)
            if len(top) >= 4:
                break
        thresh = np.median(mag[lo:hi]) * 4
        peaks.append(sorted({int(round(24 * np.log2(
            (b * 16000 / N) / 55))) for b in top if mag[b] > thresh}))
    lm = collections.defaultdict(list)
    for t, qs in enumerate(peaks):
        for dt in range(1, 4):
            if t + dt < len(peaks):
                for a in qs:
                    for b in peaks[t + dt]:
                        lm[(a, b, dt)].append(t)
    return lm

def offset_score(A, B):
    votes = collections.Counter()
    for tok, ts in A.items():
        if tok in B:
            for t1 in ts:
                for t2 in B[tok]:
                    votes[t2 - t1] += 1
    best = max(votes.values()) if votes else 0
    denom = min(sum(len(v) for v in A.values()),
                sum(len(v) for v in B.values()))
    return best / max(1, denom)

clips = []
for r in reg["registry"]:
    p = SYM / "world-rules/real-bark/acquisition" / r["local_file"]
    if p.exists() and r["duration_s"] >= 3:
        clips.append((r["freesound_id"], p, r["stratum"]))
clips = clips[:16]
base = {}
for cid, p, s in clips:
    x, sr = load_wav(p)
    base[cid] = (x, sr, landmarks(x, sr))

def mp3_roundtrip(x, sr):
    with tempfile.TemporaryDirectory() as td:
        wav_p, mp3_p, out_p = (pathlib.Path(td) / n for n in
                               ("a.wav", "a.mp3", "b.wav"))
        with wave.open(str(wav_p), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr)
            w.writeframes((np.clip(x, -1, 1) * 32767)
                          .astype(np.int16).tobytes())
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wav_p),
                        "-codec:a", "libmp3lame", "-b:a", "64k",
                        str(mp3_p)], check=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp3_p),
                        str(out_p)], check=True)
        return load_wav(out_p)

transforms = []
for cid, p, s in clips[:8]:
    x, sr, lm = base[cid]
    mx, msr = mp3_roundtrip(x, sr)
    variants = {
        "crop20-90pct": (x[int(.2 * len(x)):int(.9 * len(x))], sr),
        "crop30-70pct": (x[int(.3 * len(x)):int(.7 * len(x))], sr),
        "gain0.3": (x * 0.3, sr),
        "quantize8bit": (np.round(x * 127) / 127, sr),
        "lowpass8k": (resample(resample(x, sr, 8000), 8000, sr), sr),
        "mp3-64k": (mx, msr),
    }
    for name, (y, ysr) in variants.items():
        transforms.append({"clip": cid, "transform": name,
                           "offset_score": round(
                               offset_score(lm, landmarks(y, ysr)), 3)})
distinct = []
for (a, _, sa), (b, _, sb) in itertools.combinations(clips, 2):
    distinct.append({"a": a, "b": b, "strata": [sa, sb],
                     "offset_score": round(offset_score(
                         base[a][2], base[b][2]), 3)})
THRESH = 0.10
fp = {
    "date": DATE,
    "algorithm": "fp-landmark-v1 (see landmarks() in build script)",
    "score": "offset-consistent landmark votes / min landmark count",
    "threshold_proposed": THRESH,
    "threshold_note": ("fitted on burned controls only, disclosed; "
                       "re-verify on fresh controls at pool freeze. "
                       "Replaces manifest jaccard>=0.8+duration+-10% "
                       "proposal, which crops fail by construction"),
    "control_clips": [c[0] for c in clips],
    "transforms": transforms,
    "transform_fire_rate_at_threshold": (
        f"{sum(t['offset_score'] >= THRESH for t in transforms)}"
        f"/{len(transforms)}"),
    "transform_min_score": min(t["offset_score"] for t in transforms),
    "distinct_pairs": len(distinct),
    "distinct_max_score": max(d["offset_score"] for d in distinct),
    "distinct_false_fire_at_threshold": sum(
        d["offset_score"] >= THRESH for d in distinct),
    "gate_G_c": ("PASS-BOUNDED on burned controls if fire rate is "
                 "complete and false fires zero; extreme crops "
                 "removing the main event remain a named bound"),
}
write_json("fingerprint-controls.json", fp)

# ---------- amended manifest proposal (owner must approve) ----------
amended = {
    "amends_manifest_sha256": MANIFEST_SHA,
    "date": DATE,
    "status": "STOPPED_PRE_SEED_GATES_NOT_ALL_PASS_NO_SEED",
    "bars_unchanged": manifest["bars_all_must_pass_no_rescue"],
    "counts_unchanged": manifest["counts"],
    "strata_unchanged": [s["id"] for s in manifest["strata"]],
    "candidate_pin_sha256": sha_file(HERE / "candidate-pin.json"),
    "burned_registry_sha256": burned["registry_sha256"],
    "pool_metadata_sha256": sha_file(HERE / "pool-metadata.json"),
    "fingerprint": {"algorithm": fp["algorithm"],
                    "threshold": THRESH,
                    "controls_sha256": sha_file(
                        HERE / "fingerprint-controls.json")},
    "gate_verdicts": {
        "G_a_candidate_adapter": candidate["gate_G_a"],
        "G_b_burned_registry": burned["gate_G_b"],
        "G_c_fingerprint": fp["gate_G_c"],
        "G_d_pool": pool["gate_G_d"],
        "G_e_cora_ruling_and_amended_approval":
            "OWNER OWED: CORA-counting ruling (proposal in report) "
            "+ design option for G-a mismatch + approve amended hash; "
            "seed only after all gates pass",
    },
    "design_options_for_owner": [
        "A texture-strata exam (roadmap original): strata = texture "
        "kinds candidate emits, source-label mapping sealed; new "
        "manifest hash; headline texture >=80% inherited fits",
        "B kind candidate first: build kind namer (grammar only "
        "after fresh ear-before PASS), then this kind exam",
        "C accept adapter exam as-is knowing structural bound "
        "(not recommended: burns pool+ear on near-impossible floors)",
    ],
    "cora_proposal": "see PRE-SEED-REPORT.md; owner rules, not decided",
    "not_authorized": ["seed", "draw", "pool audio download",
                       "prediction", "ear package/session",
                       "training", "commit/push/release", "claim"],
    "proof_state": "tuned-on-known / calibrated-on-fixtures (+U31 debt)",
    "published_version_unchanged": "v0.28.2.0 zip+SHA, no APK",
    "cora": "waits",
}
write_json("AMENDED-MANIFEST-PROPOSAL.json", amended)

print(json.dumps({
    "candidate_vocab": len(vocab), "adapter_unmapped":
    candidate["adapter_unmapped_raw"], "routes": dict(routes),
    "burned_ids": len(burned_ids), "burned_uploaders":
    len(burned_uploaders), "esc_in_fsd": len(esc_in_fsd),
    "pool": {k: (v["metadata_admitted"], v["uploaders"],
                 v["licences"], v["meets_metadata_minima"])
             for k, v in pool["strata"].items()},
    "fp_transform_min": fp["transform_min_score"],
    "fp_fire": fp["transform_fire_rate_at_threshold"],
    "fp_distinct_max": fp["distinct_max_score"],
    "fp_false": fp["distinct_false_fire_at_threshold"],
    "amended_sha256": sha_file(HERE / "AMENDED-MANIFEST-PROPOSAL.json"),
}, indent=1))
