"""TinyTunes blind-naming integrity checker library (G0+G1 card S2-S4).

Pure stdlib, no audio, no network, no draw/seed. Implements refusal
logic only: producer-versioned cache keys, burned/near-duplicate
admission, hash-chain ordering, pool licence/tier/disjointness/
minima checks. Adoption by a programme requires including this file
in that programme's producer fingerprint + manifest (card S7).
Rollback: delete this directory; nothing else references it.
"""
import hashlib
import json

LIBRARY_VERSION = "g0g1-integrity-1"

CHAIN_STAGES = ("manifest", "pool", "seed", "sealed_labels",
                "prediction", "ear", "score")

ADMITTED_LICENCES = frozenset({
    "CC0-1.0", "CC-BY-3.0", "CC-BY-4.0",
    "http://creativecommons.org/publicdomain/zero/1.0/",
    "https://creativecommons.org/publicdomain/zero/1.0/",
    "http://creativecommons.org/licenses/by/3.0/",
    "https://creativecommons.org/licenses/by/3.0/",
    "http://creativecommons.org/licenses/by/4.0/",
    "https://creativecommons.org/licenses/by/4.0/",
})


class IntegrityError(ValueError):
    pass


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False)


def sha256_text(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def _require_sha(value, name):
    if not isinstance(value, str) or len(value) != 64:
        raise IntegrityError(f"{name} must be a sha256 hex string")
    try:
        int(value, 16)
    except ValueError:
        raise IntegrityError(f"{name} must be hex") from None
    return value.lower()


def producer_fingerprint(files):
    """files: iterable of (relative_path, file_sha256). Order-free.

    Refuses an empty producer: a freeze that names no code is the
    audit M4 defect, not a freeze.
    """
    items = sorted((str(p), _require_sha(h, f"sha for {p}"))
                   for p, h in files)
    if not items:
        raise IntegrityError("producer fingerprint needs >=1 file")
    paths = [p for p, _ in items]
    if len(set(paths)) != len(paths):
        raise IntegrityError("duplicate path in producer fingerprint")
    return sha256_text(canonical(
        {"library": LIBRARY_VERSION, "files": items}))


def cache_key(audio_sha256, producer_fp, config_sha256,
              schema_version, stage):
    """Full cache key (card S2.1). Audio-only keys are refused by
    construction: every component is required and validated."""
    if not schema_version or not stage:
        raise IntegrityError("schema_version and stage are required")
    return sha256_text(canonical({
        "audio_sha256": _require_sha(audio_sha256, "audio_sha256"),
        "producer_fingerprint": _require_sha(producer_fp,
                                             "producer_fingerprint"),
        "config_sha256": _require_sha(config_sha256, "config_sha256"),
        "schema_version": str(schema_version),
        "stage": str(stage),
    }))


def checkpoint_reusable(stored_producer_fp, current_producer_fp):
    """Checkpoint reuse only under identical producer (card S2.1)."""
    return (_require_sha(stored_producer_fp, "stored producer")
            == _require_sha(current_producer_fp, "current producer"))


def _jaccard(a, b):
    a, b = set(a), set(b)
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def burned_collision(candidate, burned_entries,
                     jaccard_threshold=0.80, duration_tol=0.10):
    """Return (reason, entry) if candidate collides with burned set.

    candidate/entry keys: audio_sha256, recording_id, session_id,
    uploader_id, duration_sec, fingerprint_tokens (iterable).
    Exact hash, shared recording/session/uploader, or near-duplicate
    (fingerprint Jaccard + duration ratio) all exclude (card S2.3).
    """
    if not 0.0 < jaccard_threshold <= 1.0:
        raise IntegrityError("jaccard_threshold must be in (0,1]")
    cand_sha = _require_sha(candidate["audio_sha256"], "audio_sha256")
    for entry in burned_entries:
        if entry.get("audio_sha256") == cand_sha:
            return ("exact-hash", entry)
        for field in ("recording_id", "session_id", "uploader_id"):
            if candidate.get(field) and \
                    candidate[field] == entry.get(field):
                return (f"shared-{field}", entry)
        cand_dur = candidate.get("duration_sec")
        entry_dur = entry.get("duration_sec")
        if cand_dur and entry_dur:
            ratio_ok = abs(cand_dur - entry_dur) / max(cand_dur,
                                                       entry_dur) \
                <= duration_tol
            if ratio_ok and _jaccard(
                    candidate.get("fingerprint_tokens", ()),
                    entry.get("fingerprint_tokens", ())) \
                    >= jaccard_threshold:
                return ("near-duplicate", entry)
    return None


class HashChain:
    """Append-only stage ledger (card S3). Stages in fixed order,
    each exactly once; prediction must precede ear and score."""

    def __init__(self):
        self.entries = []

    def append(self, stage, artifact_sha256, producer_fp):
        if stage not in CHAIN_STAGES:
            raise IntegrityError(f"unknown chain stage {stage!r}")
        expected_index = len(self.entries)
        if expected_index >= len(CHAIN_STAGES) or \
                CHAIN_STAGES[expected_index] != stage:
            expected = CHAIN_STAGES[expected_index] \
                if expected_index < len(CHAIN_STAGES) else "<complete>"
            raise IntegrityError(
                f"out-of-order chain stage {stage!r}; expected "
                f"{expected!r}")
        entry = {
            "stage": stage,
            "artifact_sha256": _require_sha(artifact_sha256,
                                            "artifact_sha256"),
            "producer_fingerprint": _require_sha(producer_fp,
                                                 "producer_fp"),
            "prev_entry_sha256": self.entries[-1]["entry_sha256"]
            if self.entries else None,
        }
        entry["entry_sha256"] = sha256_text(canonical(entry))
        self.entries.append(entry)
        return entry["entry_sha256"]

    def verify(self, require_complete=False):
        prev = None
        for i, entry in enumerate(self.entries):
            if entry["stage"] != CHAIN_STAGES[i]:
                raise IntegrityError("chain stage order broken")
            if entry["prev_entry_sha256"] != prev:
                raise IntegrityError("chain prev-hash link broken")
            body = {k: v for k, v in entry.items()
                    if k != "entry_sha256"}
            if sha256_text(canonical(body)) != entry["entry_sha256"]:
                raise IntegrityError("chain entry hash mismatch")
            prev = entry["entry_sha256"]
        if require_complete and len(self.entries) != len(CHAIN_STAGES):
            raise IntegrityError("chain incomplete")
        return True


def pool_admission(clips, burned_entries, strata_minima,
                   jaccard_threshold=0.80, duration_tol=0.10):
    """Mechanical G1 admission (card S4.1) over metadata dicts.

    clip keys: clip_id, stratum, licence, tier, audio_sha256,
    recording_id, session_id, uploader_id, duration_sec,
    fingerprint_tokens, licence_evidence_sha256, checked_by.
    Returns dict with admitted ids, excluded {clip_id: reason},
    per-stratum counts, not_established strata (below minima --
    declared, never silently dropped), and reconciled counts.
    """
    admitted, excluded, counts = [], {}, {}
    seen_recordings, seen_uploaders = {}, {}
    for clip in clips:
        cid = clip["clip_id"]
        reason = None
        if clip.get("licence") not in ADMITTED_LICENCES:
            reason = "licence-not-cc0-ccby"
        elif clip.get("tier") != "A":
            reason = "label-tier-not-A"
        elif not clip.get("checked_by") or not clip.get(
                "licence_evidence_sha256") or not clip.get(
                "fingerprint_tokens"):
            # Missing fingerprint = near-duplicate screen cannot run;
            # unchecked is excluded, never passed silently.
            reason = "asserted-not-checked"
        else:
            try:
                _require_sha(clip["licence_evidence_sha256"],
                             "licence_evidence_sha256")
            except IntegrityError:
                reason = "licence-evidence-not-a-hash"
        if reason is None:
            hit = burned_collision(clip, burned_entries,
                                   jaccard_threshold, duration_tol)
            if hit:
                reason = f"burned:{hit[0]}"
        if reason is None:
            rec, upl = clip.get("recording_id"), clip.get("uploader_id")
            if rec and rec in seen_recordings:
                reason = "duplicate-recording-in-pool"
            elif upl and upl in seen_uploaders and \
                    seen_uploaders[upl] != clip.get("stratum"):
                # Same uploader across strata leaks identity/style
                # across kinds; within-stratum repeats are counted
                # by the stage manifest's uploader cap, not here.
                reason = "uploader-across-strata"
            else:
                if rec:
                    seen_recordings[rec] = cid
                if upl:
                    seen_uploaders.setdefault(upl, clip.get("stratum"))
        if reason:
            excluded[cid] = reason
        else:
            admitted.append(cid)
            counts[clip["stratum"]] = counts.get(clip["stratum"], 0) + 1
    not_established = sorted(
        s for s, minimum in strata_minima.items()
        if counts.get(s, 0) < minimum)
    return {
        "admitted": admitted,
        "excluded": excluded,
        "stratum_counts": counts,
        "not_established": not_established,
        "counts_reconciled": len(admitted) + len(excluded) == len(clips),
        "candidate_count": len(clips),
    }
