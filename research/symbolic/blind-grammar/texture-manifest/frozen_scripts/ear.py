#!/usr/bin/env python3
"""Frozen ear scoring mechanics (v6, X2/E2). Pure; main() refuses.

Sealed phrases inside this script (202, zero normalized overlap at
build); no caller acceptable map. X2: truth derived from sealed
labels verified against sealed hash; machine stratum derived from
prediction records; prediction hash recomputed from chain artefact
-- caller truth/machine/booleans are not accepted anywhere.
E2 bounds: generic single words (voice, drone, engine, guitar,
sustained sound) ARE acceptable for their stratum and can therefore
agree for wrong material (choir heard as "voice", engine drone as
"drone") -- expansion trades false-disagreement for false-agreement,
named here and in manifest; answered counts non-empty normalized
answers only (empty string is not answered). Exact-match phrasing
bound remains: unlisted plausible variants disagree. Denominator
24, 3/stratum, missing/empty = disagreement, extra IDs raise.
Normalization NFC/lowercase/ZWNJ-ZWJ out/possessive and separator
handling as v5. Abandonment after prediction hash: consumed, A
burned, ear FAIL, no rescore/reseed.
"""
import hashlib
import json
import re
import sys
import unicodedata

SEALED_EAR_ACCEPTABLE = {'sparse_events': ['sparse events', 'single barks with silence between', 'knocking with gaps', 'dog barking', 'dog bark', 'barking with silence between', 'knocking with silence between', 'separate knocks', 'a dog barking', 'dogs barking', 'barking dog', 'dog bark sound', 'knocking sound', 'knock knock', 'separate barks', 'a knock', 'knocks with gaps', 'মাঝে মাঝে শব্দ, মাঝখানে নীরবতা', 'কুকুরের ঘেউ ঘেউ', 'কুকুর ডাকছে', 'কুকুরের ডাক', 'ঠক ঠক শব্দ', 'মাঝে মাঝে ঠক ঠক', 'কুকুর ঘেউ ঘেউ করছে', 'ঠক ঠক আওয়াজ'], 'high_frequency_above_core': ['high chirping', 'bird chirping', 'insect chirping', 'bird song', 'cricket chirping', 'high pitched chirping', 'bird sound', 'cricket sound', 'birds chirping', 'crickets chirping', 'bird chirp', 'birds singing', 'cricket', 'crickets', 'insect sound', 'high chirp sound', 'bird chirping sound', 'chirping birds', 'উঁচু কিচিরমিচির', 'পাখির ডাক', 'পাখি ডাকছে', 'ঝিঁঝিঁ পোকার ডাক', 'ঝিঁঝিঁ ডাকছে', 'পাখির কিচিরমিচির', 'ঝিঁঝিঁর ডাক'], 'noise_like_no_stable_pitch': ['noise like rain', 'rain', 'wind noise', 'water flowing', 'frying sound', 'fan noise', 'rain noise', 'stream water', 'frying', 'rain falling', 'rain sound', 'wind blowing', 'water sound', 'fan sound', 'stream sound', 'wind', 'frying pan sound', 'rainfall sound', 'বৃষ্টির শব্দ', 'বৃষ্টি পড়ছে', 'বাতাসের শব্দ', 'পানির শব্দ', 'পানি বইছে', 'ভাজার শব্দ', 'ফ্যানের শব্দ', 'বৃষ্টির আওয়াজ', 'বাতাস বইছে'], 'percussive_rhythmic_hits': ['drum hits', 'percussion beats', 'rhythmic hits', 'clapping', 'rhythmic typing', 'drumming', 'hand claps', 'drumming sound', 'drum beat', 'clapping hands', 'hands clapping', 'typing on keyboard', 'keyboard typing', 'typing sound', 'drum sounds', 'rhythmic drumming', 'ঢোলের আঘাত', 'ঢোল বাজছে', 'তালের শব্দ', 'হাততালি', 'তালে টাইপ করার শব্দ', 'ঢোল বাজানো', 'হাতে তালি'], 'sustained_pitched_voice_like': ['person speaking', 'human voice', 'speech', 'talking', 'someone speaking', 'voice speaking', 'person talking', 'someone talking', 'man speaking', 'woman speaking', 'man talking', 'woman talking', 'person is talking', 'person is speaking', 'someone is talking', 'human speaking', 'man is talking', 'woman is talking', 'voice', 'speaking voice', 'a person talking', 'মানুষ কথা বলছে', 'মানুষের কণ্ঠস্বর', 'কথা বলা', 'কেউ কথা বলছে', 'মানুষের কথা', 'কেউ কথা বলছেন'], 'sustained_tonal_bed_pad': ['sustained tonal bed', 'organ drone', 'choir pad', 'held chord pad', 'sustained organ', 'held organ chord', 'tonal pad', 'synth pad', 'ambient pad', 'sustained pad', 'pad chord', 'held chord', 'synth drone', 'ambient drone', 'drone pad', 'choir singing', 'organ playing', 'sustained drone', 'drone sound', 'sustained chord', 'pad sound', 'organ sound', 'choir sound', 'held pad', 'drone', 'sustained sound', 'chord pad sound', 'টানা সুরের স্তর', 'অর্গানের টানা সুর', 'সমবেত টানা গলা', 'টানা অর্গান', 'সিন্থ প্যাড', 'টানা কর্ড', 'টানা ড্রোন', 'অর্গানের আওয়াজ'], 'dense_bass_heavy': ['engine rumble', 'bass-heavy rumble', 'vehicle engine', 'deep machinery hum', 'engine idling', 'deep engine sound', 'engine sound', 'engine running', 'engine noise', 'motor sound', 'vehicle sound', 'deep rumble', 'engine', 'engine rumble sound', 'ইঞ্জিনের গর্জন', 'গভীর ভারী শব্দ', 'গাড়ির ইঞ্জিন', 'ইঞ্জিন চলছে', 'ইঞ্জিনের আওয়াজ', 'গাড়ির আওয়াজ'], 'tonal_layered_rhythmic': ['layered music', 'guitar music', 'tonal music with rhythm', 'instrumental music', 'guitar playing', 'music with guitar', 'guitar sound', 'guitar', 'music playing', 'guitar strumming', 'layered guitar', 'rhythmic music', 'instrumental guitar', 'guitar music playing', 'স্তরযুক্ত সুর', 'গিটারের সুর', 'গিটার বাজছে', 'তালসহ সুর', 'গিটার বাজানো', 'সুর বাজছে']}

AMBIGUOUS = {"knock", "typing", "beeping", "music", "noise"}
TOTAL = 24
PER_STRATUM = 3
_HASH64 = re.compile(r"^[0-9a-f]{64}$")
_ANON_ID = re.compile(r"^[0-9a-f]{32}$")
# Candidate name -> stratum, sealed (machine stratum derived from
# prediction records, never caller-supplied).
SEALED_NAME_TO_STRATUM = {
    "sparse events in silence": "sparse_events",
    "high-frequency noise-like sound above core bound":
        "high_frequency_above_core",
    "high-frequency tonal sound above core bound":
        "high_frequency_above_core",
    "noise-like sound, no stable pitch": "noise_like_no_stable_pitch",
    "percussive / rhythmic hits": "percussive_rhythmic_hits",
    "sustained pitched source, voice-like":
        "sustained_pitched_voice_like",
    "sustained pitched source, voice-like range":
        "sustained_pitched_voice_like",
    "sustained tonal bed / pad, no single pitch":
        "sustained_tonal_bed_pad",
    "dense bass-heavy sound": "dense_bass_heavy",
    "tonal layered sound with rhythmic layer":
        "tonal_layered_rhythmic",
}


def _canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False)


def _sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def _validate_hash64(value, name):
    if not isinstance(value, str) or not _HASH64.match(value):
        raise ValueError(f"{name} must be 64 lowercase hex: {value!r}")
    return value


def normalize(text):
    if not isinstance(text, str):
        return ""
    t = unicodedata.normalize("NFC", text).lower()
    t = t.replace("\u200c", "").replace("\u200d", "")
    t = re.sub(r"['’]s\b", "", t)
    t = re.sub(r"['’\-_/]", " ", t)
    t = "".join(" " if unicodedata.category(ch)[0] in "PS" else ch
                for ch in t)
    return re.sub(r"\s+", " ", t).strip()


def agrees(answer, stratum):
    n = normalize(answer)
    if not n or n in AMBIGUOUS or stratum not in SEALED_EAR_ACCEPTABLE:
        return False
    return n in {normalize(p) for p in SEALED_EAR_ACCEPTABLE[stratum]}


def ear_order(prediction_hash, anon_ids):
    _validate_hash64(prediction_hash, "prediction_entry_hash")
    ids = list(anon_ids)
    if len(ids) != TOTAL or len(set(ids)) != TOTAL:
        raise ValueError("ear order requires exactly 24 unique IDs")
    for a in ids:
        if not isinstance(a, str) or not _ANON_ID.match(a):
            raise ValueError(f"anon_id must be 32 lowercase hex: {a!r}")
    return sorted(ids, key=lambda a: hashlib.sha256(
        f"texture-ear-order-v6:{prediction_hash}:{a}"
        .encode()).hexdigest())


def _verified_sealed_a(sealed, pool_entry_hash, sealed_labels_hash):
    _validate_hash64(pool_entry_hash, "pool_entry_hash")
    _validate_hash64(sealed_labels_hash, "sealed_labels_entry_hash")
    if not isinstance(sealed, dict) \
            or set(sealed) != {"A", "B", "calibration"}:
        raise ValueError("sealed labels must be {A,B,calibration}")
    expect = {"A": (160, 20), "B": (160, 20), "calibration": (8, 1)}
    seen = set()
    for part, (total, per) in expect.items():
        labels = sealed[part]
        if not isinstance(labels, dict) or len(labels) != total:
            raise ValueError(f"sealed {part} must be exactly {total}")
        counts = {}
        for anon, stratum in labels.items():
            if not isinstance(anon, str) or not _ANON_ID.match(anon):
                raise ValueError(f"sealed anon_id invalid: {anon!r}")
            if anon in seen:
                raise ValueError("sealed anon_id in two parts: STOP")
            seen.add(anon)
            if stratum not in SEALED_EAR_ACCEPTABLE:
                raise ValueError(f"sealed stratum unknown: {stratum}")
            counts[stratum] = counts.get(stratum, 0) + 1
        if set(counts) != set(SEALED_EAR_ACCEPTABLE) \
                or any(v != per for v in counts.values()):
            raise ValueError(f"sealed {part} must be {per}/stratum x8")
    actual = _sha(_canonical({
        "schema": "texture-sealed-labels-v6",
        "pool_entry_hash": pool_entry_hash, "sealed": sealed}))
    if actual != sealed_labels_hash:
        raise ValueError("sealed labels do not match sealed hash: "
                         "relabelled ear truth rejected (X2)")
    return dict(sealed["A"])


def score_ear(answers, ear_ids, sealed, pool_entry_hash,
              sealed_labels_hash, prediction_records, chain):
    """X2 verified ear scoring. Truth derived from sealed A;
    machine stratum derived from prediction records; prediction
    hash recomputed from records + chain artefact fields. No
    caller truth/machine/boolean is trusted. Returns ear artefact
    with ear_entry_hash over its payload."""
    truth_a = _verified_sealed_a(sealed, pool_entry_hash,
                                 sealed_labels_hash)
    if not isinstance(chain, dict):
        raise ValueError("chain artefact must be dict, not boolean")
    for field in ("manifest_sha256", "pool_entry_hash",
                  "anonymized_list_hash", "seed_commitment",
                  "sealed_labels_entry_hash", "prediction_entry_hash"):
        _validate_hash64(chain.get(field), field)
    if chain["pool_entry_hash"] != pool_entry_hash \
            or chain["sealed_labels_entry_hash"] != sealed_labels_hash:
        raise ValueError("chain pool/sealed hash mismatch")
    if not isinstance(prediction_records, list) \
            or len(prediction_records) != 160:
        raise ValueError("prediction records must be exactly 160")
    payload = {
        "schema": "texture-prediction-v6",
        "manifest_sha256": chain["manifest_sha256"],
        "pool_entry_hash": chain["pool_entry_hash"],
        "anonymized_list_hash": chain["anonymized_list_hash"],
        "seed_commitment": chain["seed_commitment"],
        "sealed_labels_entry_hash":
            chain["sealed_labels_entry_hash"],
        "records": prediction_records}
    if _sha(_canonical(payload)) != chain["prediction_entry_hash"]:
        raise ValueError("prediction hash mismatch: ear order/score "
                         "against unverified predictions rejected")
    ear_ids = list(ear_ids)
    if len(ear_ids) != TOTAL or len(set(ear_ids)) != TOTAL:
        raise ValueError("ear denominator must be exactly 24 unique")
    for a in ear_ids:
        if not isinstance(a, str) or not _ANON_ID.match(a) \
                or a not in truth_a:
            raise ValueError(f"ear id not in sealed A: {a!r}")
    per = {}
    for a in ear_ids:
        per[truth_a[a]] = per.get(truth_a[a], 0) + 1
    if set(per) != set(SEALED_EAR_ACCEPTABLE) \
            or any(v != PER_STRATUM for v in per.values()):
        raise ValueError("ear truth must be exactly 3 per stratum")
    if not isinstance(answers, dict):
        raise ValueError("ear answers must be dict")
    extra = set(answers) - set(ear_ids)
    if extra:
        raise ValueError(f"extra ear answer IDs: {sorted(extra)}")
    machine = {}
    for r in prediction_records:
        if isinstance(r, dict) and r.get("anon_id") in set(ear_ids):
            machine[r["anon_id"]] = SEALED_NAME_TO_STRATUM.get(
                r.get("name"))
    if set(machine) != set(ear_ids):
        raise ValueError("prediction records missing ear IDs")
    vs_sealed = vs_machine = 0
    for anon_id in ear_ids:
        answer = answers.get(anon_id)
        if answer is None or not normalize(answer):
            continue
        if agrees(answer, truth_a[anon_id]):
            vs_sealed += 1
        if agrees(answer, machine.get(anon_id)):
            vs_machine += 1
    artefact = {
        "schema": "texture-ear-artefact-v6",
        "prediction_entry_hash": chain["prediction_entry_hash"],
        "ear_ids": ear_ids,
        "answers": {a: answers.get(a) for a in ear_ids},
        "owner_vs_sealed": vs_sealed,
        "owner_vs_machine": vs_machine,
        "total": TOTAL,
        # E2: answered counts non-empty normalized answers only.
        "answered": sum(1 for a in ear_ids
                        if normalize(answers.get(a))),
        "pass": vs_sealed >= 18 and vs_machine >= 15,
    }
    artefact["ear_entry_hash"] = _sha(_canonical(artefact))
    return artefact


if __name__ == "__main__":
    print("STOP: frozen ear scoring only; no ear package authorized "
          "at manifest stage.")
    sys.exit(2)
