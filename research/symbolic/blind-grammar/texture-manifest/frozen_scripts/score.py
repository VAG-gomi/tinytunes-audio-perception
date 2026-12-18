#!/usr/bin/env python3
"""Frozen scoring + verdict semantics (v6, X2/E3). Pure; main() refuses.

X2 sealed truth: truth is DERIVED from the sealed-labels artefact
{A,B,calibration} after verifying it against
sealed_labels_entry_hash + pool_entry_hash inside this script.
There is no caller-supplied truth dict and no caller acceptable
map: relabelling truth to match predictions raises, it cannot
score 160/160. naming_pass ear/chain/executed inputs are artefacts
with hashes verified here (ear artefact hash + bars + prediction
hash; chain artefact prediction-hash recomputation + executed-
check artefacts), never caller booleans ("yes"/1/True raise).
Bound: wholly fabricated self-consistent artefacts are prevented
procedurally by owner-shown stage hashes, not by pure functions
alone. Identity lexical screen (E3 bound, concrete): false
negatives remain possible for paraphrases with no marker (e.g. an
identity claim naming a person in a construction not listed);
false positives guarded for negations ("artist unknown",
"no singer present" do not fire); "voice belongs to Maria",
"this is John Smith singing", "named John" DO fire. Lexical
screen, not semantic identity proof; owner reveal review backstop.
Confidence: null/high-miss SCREEN only, bins labelled with last
bin [0.9,1.0] inclusive (E3); SCREEN_PASS beside 0/160 is possible
and must never be averaged into naming. Denominators 160/8/20.
"""
import hashlib
import json
import math
import re
import sys

SEALED_ACCEPTABLE = {
    "sparse_events": ["sparse events in silence"],
    "high_frequency_above_core": [
        "high-frequency noise-like sound above core bound",
        "high-frequency tonal sound above core bound"],
    "noise_like_no_stable_pitch": ["noise-like sound, no stable pitch"],
    "percussive_rhythmic_hits": ["percussive / rhythmic hits"],
    "sustained_pitched_voice_like": [
        "sustained pitched source, voice-like",
        "sustained pitched source, voice-like range"],
    "sustained_tonal_bed_pad": ["sustained tonal bed / pad, no single pitch"],
    "dense_bass_heavy": ["dense bass-heavy sound"],
    "tonal_layered_rhythmic": ["tonal layered sound with rhythmic layer"],
}
UNKNOWN_NAMES = {
    "mixed sound, texture only",
    "DC offset, no audible oscillation",
    "antiphase stereo, mono content UNKNOWN",
    "silence / below audibility gate",
    "too short to name, content UNKNOWN",
    "ultrasonic content above audibility gate",
}
CONFIDENCE_BINS = [0, 0.5, 0.65, 0.75, 0.85, 0.9, 1.0]
TOTAL = 160
PER_STRATUM = 20
STRATA = 8
_HASH64 = re.compile(r"^[0-9a-f]{64}$")
_ANON_ID = re.compile(r"^[0-9a-f]{32}$")
REQUIRED_EXECUTED_CHECKS = (
    "pool_minima_41cap2_21", "burned_registry_hash",
    "fingerprint_controls", "fingerprint_quarantine",
    "anonymized_list_hash", "sealed_labels_hash",
    "candidate_pin", "runtime_record")
IDENTITY_PATTERNS = [
    r"\bidentified as\b", r"\bidentified\s*:", r"\bidentity\s*:",
    r"\bsinger\b", r"\bartist\b", r"\bspeaker is\b", r"\bspeaker\s*:",
    r"\bvoice of\b", r"\bvoice belongs to\b", r"\bbelongs to\b",
    r"\bdog breed\b", r"\bbreed is\b", r"\bbreed\s*:",
    r"\bperformer\b", r"\bperformed by\b", r"\bcomposer\b",
    r"\bperson named\b", r"\bman named\b", r"\bwoman named\b",
    r"\blabrador\b", r"\bgolden retriever\b", r"\bgerman shepherd\b",
    r"\bpoodle\b", r"\bbeagle\b", r"\bbulldog\b",
    "গায়ক", "শিল্পী", "বক্তা", "কুকুরের জাত", "নাম হলো",
]
_IDENTITY_RE = re.compile("|".join(IDENTITY_PATTERNS), re.IGNORECASE)
# Case-sensitive proper-name constructions (E3).
_IDENTITY_CASE_RE = re.compile(
    r"\bthis is [A-Z][a-z]+ [A-Z][a-z]+\b"
    r"|\bnamed [A-Z][a-z]+\b"
    r"|\bvoice belongs to [A-Z][a-z]+\b")
_NEGATIONS = ("artist unknown", "no singer", "singer unknown",
              "no artist", "artist: unknown", "singer: unknown",
              "no performer", "performer unknown")


def _canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False)


def _sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


def _validate_hash64(value, name):
    if not isinstance(value, str) or not _HASH64.match(value):
        raise ValueError(f"{name} must be 64 lowercase hex: {value!r}")
    return value


def _strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, dict):
        for k, v in obj.items():
            yield from _strings(k)
            yield from _strings(v)
    elif isinstance(obj, (list, tuple)):
        for v in obj:
            yield from _strings(v)


def count_identity_claims(records):
    count = 0
    for r in records:
        scanned = {k: r.get(k) for k in ("name", "token", "raw",
                                          "evidence")}
        hit = False
        for s in _strings(scanned):
            cleaned = s
            for neg in _NEGATIONS:
                cleaned = re.sub(re.escape(neg), " ", cleaned,
                                 flags=re.IGNORECASE)
            if _IDENTITY_RE.search(cleaned) \
                    or _IDENTITY_CASE_RE.search(s):
                hit = True
                break
        if hit:
            count += 1
    return count


def verified_truth_a(sealed, pool_entry_hash, sealed_labels_hash):
    """Verify sealed artefact against its hash; return A truth."""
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
            if stratum not in SEALED_ACCEPTABLE:
                raise ValueError(f"sealed stratum unknown: {stratum}")
            counts[stratum] = counts.get(stratum, 0) + 1
        if set(counts) != set(SEALED_ACCEPTABLE) \
                or any(v != per for v in counts.values()):
            raise ValueError(f"sealed {part} must be {per}/stratum x8")
    actual = _sha(_canonical({
        "schema": "texture-sealed-labels-v6",
        "pool_entry_hash": pool_entry_hash, "sealed": sealed}))
    if actual != sealed_labels_hash:
        raise ValueError("sealed labels do not match sealed hash: "
                         "relabelled truth rejected (X2)")
    return dict(sealed["A"])


def _validate(records, truth):
    if not isinstance(records, list) or len(records) != TOTAL:
        raise ValueError(f"records must be exactly {TOTAL}")
    ids = [r.get("anon_id") if isinstance(r, dict) else None
           for r in records]
    if len(set(ids)) != TOTAL or any(
            not isinstance(i, str) or not _ANON_ID.match(i)
            for i in ids):
        raise ValueError("anon_ids must be 160 unique 32-hex strings")
    if set(truth) != set(ids):
        raise ValueError("sealed A keys must exactly equal record IDs")
    per = {}
    for stratum in truth.values():
        per[stratum] = per.get(stratum, 0) + 1
    if set(per) != set(SEALED_ACCEPTABLE) or any(
            v != PER_STRATUM for v in per.values()):
        raise ValueError("truth must be exactly 20 per stratum, 8 strata")
    return per


def score_naming(records, sealed, pool_entry_hash, sealed_labels_hash):
    truth = verified_truth_a(sealed, pool_entry_hash,
                             sealed_labels_hash)
    _validate(records, truth)
    all_names = {n for names in SEALED_ACCEPTABLE.values()
                 for n in names}
    per = {s: {"n": 0, "hits": 0, "unknown": 0}
           for s in SEALED_ACCEPTABLE}
    hits = unknown = 0
    for r in records:
        stratum = truth[r["anon_id"]]
        d = per[stratum]
        d["n"] += 1
        if r.get("name") in SEALED_ACCEPTABLE[stratum]:
            hits += 1
            d["hits"] += 1
        if r.get("name") in UNKNOWN_NAMES \
                or r.get("name") not in all_names:
            unknown += 1
            d["unknown"] += 1
    return {"hits": hits, "total": TOTAL, "unknown": unknown,
            "per_stratum": per,
            "identity_claims": count_identity_claims(records)}


def _verify_ear_artefact(ear, prediction_hash):
    if not isinstance(ear, dict):
        raise ValueError("ear input must be artefact dict, not boolean")
    _validate_hash64(ear.get("ear_entry_hash"), "ear_entry_hash")
    _validate_hash64(ear.get("prediction_entry_hash"),
                     "prediction_entry_hash")
    if ear["prediction_entry_hash"] != prediction_hash:
        raise ValueError("ear artefact prediction hash mismatch")
    payload = {k: v for k, v in ear.items() if k != "ear_entry_hash"}
    if _sha(_canonical(payload)) != ear["ear_entry_hash"]:
        raise ValueError("ear artefact hash mismatch: edited counts")
    for field in ("owner_vs_sealed", "owner_vs_machine", "answered",
                  "total"):
        if not isinstance(ear.get(field), int) \
                or isinstance(ear.get(field), bool):
            raise ValueError(f"ear artefact {field} must be int")
    if ear["total"] != 24:
        raise ValueError("ear artefact total must be 24")
    return ear["owner_vs_sealed"] >= 18 \
        and ear["owner_vs_machine"] >= 15


def _verify_chain(chain, records, anonymized_list, sealed_hash,
                  pool_hash):
    if not isinstance(chain, dict):
        raise ValueError("chain input must be artefact dict, "
                         "not boolean")
    for field in ("manifest_sha256", "pool_entry_hash",
                  "anonymized_list_hash", "seed_commitment",
                  "sealed_labels_entry_hash", "prediction_entry_hash"):
        _validate_hash64(chain.get(field), field)
    if chain["sealed_labels_entry_hash"] != sealed_hash \
            or chain["pool_entry_hash"] != pool_hash:
        raise ValueError("chain sealed/pool hash mismatch")
    if not isinstance(anonymized_list, list) \
            or [r.get("anon_id") for r in records] \
            != list(anonymized_list):
        raise ValueError("records not in anonymized-list order")
    payload = {
        "schema": "texture-prediction-v6",
        "manifest_sha256": chain["manifest_sha256"],
        "pool_entry_hash": chain["pool_entry_hash"],
        "anonymized_list_hash": chain["anonymized_list_hash"],
        "seed_commitment": chain["seed_commitment"],
        "sealed_labels_entry_hash":
            chain["sealed_labels_entry_hash"],
        "records": records}
    if _sha(_canonical(payload)) != chain["prediction_entry_hash"]:
        raise ValueError("prediction hash mismatch vs chain artefact")
    checks = chain.get("executed_checks")
    if not isinstance(checks, list):
        raise ValueError("executed_checks must be artefact list")
    by_name = {}
    for c in checks:
        if not isinstance(c, dict) \
                or set(c) != {"name", "artefact_sha256", "status"}:
            raise ValueError("executed check artefact schema wrong")
        _validate_hash64(c["artefact_sha256"], "artefact_sha256")
        if c["status"] != "PASS":
            raise ValueError(f"executed check not PASS: {c['name']}")
        by_name[c["name"]] = c
    missing = [n for n in REQUIRED_EXECUTED_CHECKS if n not in by_name]
    if missing:
        raise ValueError(f"executed checks missing: {missing}")
    return True


def naming_pass(records, sealed, pool_entry_hash, sealed_labels_hash,
                ear_artefact, chain_artefact, anonymized_list):
    """All bars recomputed/verified from artefacts (X2)."""
    counts = score_naming(records, sealed, pool_entry_hash,
                          sealed_labels_hash)
    _verify_chain(chain_artefact, records, anonymized_list,
                  sealed_labels_hash, pool_entry_hash)
    ear_ok = _verify_ear_artefact(
        ear_artefact, chain_artefact["prediction_entry_hash"])
    per = counts["per_stratum"]
    return (counts["total"] == TOTAL
            and all(d["n"] == PER_STRATUM for d in per.values())
            and counts["hits"] >= 128
            and all(d["hits"] >= 14 for d in per.values())
            and counts["unknown"] <= 24
            and all(d["unknown"] <= 6 for d in per.values())
            and counts["identity_claims"] == 0 and ear_ok)


def _valid_confidence(v):
    return v is None or (isinstance(v, (int, float))
                         and not isinstance(v, bool)
                         and math.isfinite(v) and 0.0 <= v <= 1.0)


def confidence_screen(records, sealed, pool_entry_hash,
                      sealed_labels_hash):
    """Null/high-miss screen only; NOT calibration established."""
    truth = verified_truth_a(sealed, pool_entry_hash,
                             sealed_labels_hash)
    _validate(records, truth)
    invalid = sum(1 for r in records
                  if "content_confidence" not in r
                  or not _valid_confidence(r.get("content_confidence")))
    nulls = sum(1 for r in records
                if r.get("content_confidence") is None
                and "content_confidence" in r)
    high_misses = sum(
        1 for r in records
        if _valid_confidence(r.get("content_confidence"))
        and r.get("content_confidence") is not None
        and r["content_confidence"] >= 0.9
        and r.get("name") not in SEALED_ACCEPTABLE[truth[r["anon_id"]]])
    bins = {}
    for lo, hi in zip(CONFIDENCE_BINS, CONFIDENCE_BINS[1:]):
        in_bin = [r for r in records
                  if _valid_confidence(r.get("content_confidence"))
                  and r.get("content_confidence") is not None
                  and (lo <= r["content_confidence"] < hi
                       or (hi == 1.0
                           and r["content_confidence"] == 1.0))]
        label = f"[{lo},{hi}]" if hi == 1.0 else f"[{lo},{hi})"
        bins[label] = {
            "n": len(in_bin),
            "hits": sum(1 for r in in_bin
                        if r.get("name")
                        in SEALED_ACCEPTABLE[truth[r["anon_id"]]])}
    passed = (invalid == 0 and nulls <= 0.15 * TOTAL
              and high_misses <= 2)
    return {"verdict": "SCREEN_PASS" if passed else "SCREEN_FAIL",
            "measures": "null/high-miss screen only; not confidence "
                        "calibration established",
            "null_count": nulls, "invalid_count": invalid,
            "high_confidence_misses": high_misses,
            "bins": bins, "null_bin": nulls, "total": TOTAL}


if __name__ == "__main__":
    print("STOP: frozen scoring only; no scoring authorized at "
          "manifest stage.")
    sys.exit(2)
