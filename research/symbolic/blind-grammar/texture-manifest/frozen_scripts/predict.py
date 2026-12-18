#!/usr/bin/env python3
"""Frozen prediction interface (v6, X2). Pure; main() refuses.

Record schema exactly {anon_id, name, token, raw,
content_confidence, evidence}: token/raw verbatim for identity scan.
Records exactly 160, unique 32-hex anon_ids, anonymized-list order.
prediction_entry_hash REQUIRES the anonymized list and validates
every chain hash as 64 lowercase hex (bogus/empty chain strings
raise, X2), strict JSON (NaN raises), evidence keys must be strings
(int keys raise, never hash as string keys). Owner-shown BEFORE
ear/reveal. Chain artefact (X2): executed checks are artefacts
{name, artefact_sha256, status} verified here, never caller
booleans; verify_chain_artefact recomputes the prediction hash
from records + chain fields.
"""
import hashlib
import json
import math
import re
import sys

RECORD_KEYS = {"anon_id", "name", "token", "raw",
               "content_confidence", "evidence"}
_HASH64 = re.compile(r"^[0-9a-f]{64}$")
_ANON_ID = re.compile(r"^[0-9a-f]{32}$")
CHAIN_HASH_FIELDS = ("manifest_sha256", "pool_entry_hash",
                     "anonymized_list_hash", "seed_commitment",
                     "sealed_labels_entry_hash",
                     "prediction_entry_hash")
REQUIRED_EXECUTED_CHECKS = (
    "pool_minima_41cap2_21", "burned_registry_hash",
    "fingerprint_controls", "fingerprint_quarantine",
    "anonymized_list_hash", "sealed_labels_hash",
    "candidate_pin", "runtime_record")


def canonical(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False,
                      separators=(",", ":"), allow_nan=False)


def validate_hash64(value, name="hash"):
    if not isinstance(value, str) or not _HASH64.match(value):
        raise ValueError(f"{name} must be 64 lowercase hex: {value!r}")
    return value


def _validate_evidence(obj, path="evidence"):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if not isinstance(k, str):
                raise ValueError(f"{path} keys must be str: {k!r}")
            _validate_evidence(v, path)
    elif isinstance(obj, list):
        for v in obj:
            _validate_evidence(v, path)
    elif isinstance(obj, float) and not math.isfinite(obj):
        raise ValueError(f"{path} non-finite number forbidden")


def validate_records(records, anonymized_list):
    if not isinstance(records, list) \
            or not isinstance(anonymized_list, list) \
            or len(records) != 160 or len(anonymized_list) != 160:
        raise ValueError("prediction requires exactly 160 records/list")
    for a in anonymized_list:
        if not isinstance(a, str) or not _ANON_ID.match(a):
            raise ValueError(f"anon_id must be 32 lowercase hex: {a!r}")
    if len(set(anonymized_list)) != 160:
        raise ValueError("anonymized list must be 160 unique IDs")
    if [r.get("anon_id") if isinstance(r, dict) else None
            for r in records] != list(anonymized_list):
        raise ValueError("records not in anonymized-list order")
    for r in records:
        if set(r) != RECORD_KEYS:
            raise ValueError(f"record schema keys wrong: {sorted(r)}")
        for field in ("name", "token", "raw"):
            if not isinstance(r[field], str) or not r[field]:
                raise ValueError(f"record {field} must be non-empty str")
        v = r["content_confidence"]
        if v is not None and not (isinstance(v, (int, float))
                                  and not isinstance(v, bool)
                                  and math.isfinite(v)
                                  and 0.0 <= v <= 1.0):
            raise ValueError(
                "content_confidence must be null or finite [0,1]")
        if not isinstance(r["evidence"], dict):
            raise ValueError("evidence must be an object")
        _validate_evidence(r["evidence"])
        canonical(r["evidence"])
    return True


def prediction_entry_hash(manifest_sha256, pool_entry_hash,
                          anonymized_list_hash, seed_commitment,
                          sealed_labels_entry_hash, records,
                          anonymized_list):
    for name, value in (
            ("manifest_sha256", manifest_sha256),
            ("pool_entry_hash", pool_entry_hash),
            ("anonymized_list_hash", anonymized_list_hash),
            ("seed_commitment", seed_commitment),
            ("sealed_labels_entry_hash", sealed_labels_entry_hash)):
        validate_hash64(value, name)
    validate_records(records, anonymized_list)
    payload = {
        "schema": "texture-prediction-v6",
        "manifest_sha256": manifest_sha256,
        "pool_entry_hash": pool_entry_hash,
        "anonymized_list_hash": anonymized_list_hash,
        "seed_commitment": seed_commitment,
        "sealed_labels_entry_hash": sealed_labels_entry_hash,
        "records": records,
    }
    return hashlib.sha256(canonical(payload).encode()).hexdigest()


def verify_chain_artefact(chain, records, anonymized_list):
    """X2: chain/executed inputs are artefacts+hashes verified here.

    A caller boolean, a relabelled hash, or a missing/failed
    executed-check artefact raises; nothing is taken on trust.
    Bound: a wholly fabricated self-consistent chain is prevented
    procedurally by owner-shown hashes at each stage, not by this
    pure function alone (manifest hash_chain bound)."""
    if not isinstance(chain, dict):
        raise ValueError("chain artefact must be dict, not boolean")
    for field in CHAIN_HASH_FIELDS:
        validate_hash64(chain.get(field), field)
    actual = prediction_entry_hash(
        chain["manifest_sha256"], chain["pool_entry_hash"],
        chain["anonymized_list_hash"], chain["seed_commitment"],
        chain["sealed_labels_entry_hash"], records, anonymized_list)
    if actual != chain["prediction_entry_hash"]:
        raise ValueError("prediction hash mismatch vs chain artefact")
    checks = chain.get("executed_checks")
    if not isinstance(checks, list):
        raise ValueError("executed_checks must be artefact list")
    by_name = {}
    for c in checks:
        if not isinstance(c, dict) \
                or set(c) != {"name", "artefact_sha256", "status"}:
            raise ValueError("executed check artefact schema wrong")
        validate_hash64(c["artefact_sha256"], "artefact_sha256")
        if c["status"] != "PASS":
            raise ValueError(f"executed check not PASS: {c['name']}")
        if c["name"] in by_name:
            raise ValueError(f"duplicate executed check: {c['name']}")
        by_name[c["name"]] = c
    missing = [n for n in REQUIRED_EXECUTED_CHECKS if n not in by_name]
    if missing:
        raise ValueError(f"executed checks missing: {missing}")
    return True


if __name__ == "__main__":
    print("STOP: frozen prediction interface only; no prediction "
          "authorized at manifest stage.")
    sys.exit(2)
