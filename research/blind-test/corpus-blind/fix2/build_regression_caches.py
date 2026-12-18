"""Build FIX2 stage-2 regression feature caches.

Modes:
  fixtures   old v2 fixtures variants 0-7 via
             research/tools/naming_route_sweep.load_cache
             -> fix2/old96-cache.json (regenerated: the
             ../sweep-cache-v2.json rows predate the current
             ministries/measure.py -- they lack syllabic_share
             and differ on shared features -- so they are NOT
             reused)
  kunweight  Kun/Weight guard features with current
             uncommitted code + pre-v2 baseline (HEAD fdf622f
             worktree) window/whole names
             -> fix2/kun-weight-features.json

No product code edits; no fresh-holdout touching. Old
variants 4-7 are burned regression only.
"""
from __future__ import annotations

import array
import hashlib
import json
import sys
import time
from collections import Counter
from multiprocessing import Pool
from pathlib import Path

FIX2 = Path(__file__).resolve().parent
REPO = Path.home() / "workspace/tinytunes-audio-perception"
BASELINE_ROOT = Path("/tmp/tinytunes-head-fdf622f")
HEAD = "fdf622f2e932dc28dabbce9f97eae14b2b4645d7"
SR = 44100
WINDOW_SEC = 5.0
FILES = {
    "kun": Path.home() / "workspace/user/files/Kun_Faya_Kun_0_28d8.mp3",
    "weight": Path.home() / "workspace/your_files/weight-of-reason-with-voice.mp3",
}
BASS_LAYERED = {"dense bass-heavy sound",
                "tonal layered sound with rhythmic layer"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def load_naming(root: Path):
    """Import ministries.naming from root, purging any prior
    ministries.* modules so current and baseline code can
    share one worker pool."""
    for key in [k for k in sys.modules
                if k == "ministries" or k.startswith("ministries.")]:
        del sys.modules[key]
    sys.path = [p for p in sys.path
                if str(REPO) not in p and str(BASELINE_ROOT) not in p]
    sys.path.insert(0, str(root))
    from ministries import naming
    return naming


def windows_of(samples):
    width = int(WINDOW_SEC * SR)
    out = []
    for start in range(0, len(samples), width):
        segment = samples[start:start + width]
        if len(segment) < SR:
            break
        out.append((round(start / SR, 3),
                    round((start + len(segment)) / SR, 3), segment))
    return out


def _job(job):
    """job: (kind, key, index, start, end, payload)
    kind: current_whole/current_window/baseline_whole/
          baseline_window. Whole payload is a path (worker
    decodes); window payload is the sample slice."""
    kind, key, index, start, end, payload = job
    root = REPO if kind.startswith("current") else BASELINE_ROOT
    naming = load_naming(root)
    # Payload is (decoded_f64_path, start_sample, end_sample):
    # samples decoded once via _decode_mono_report (decoder.py
    # is unmodified vs HEAD, so baseline hears identical
    # samples) and shared through /tmp float64 files instead
    # of re-decoding MP3 per whole-file job.
    binpath, lo, hi = payload
    arr = array.array("d")
    with open(binpath, "rb") as fh:
        fh.seek(lo * 8)
        arr.frombytes(fh.read((hi - lo) * 8))
    samples = arr.tolist()
    features = naming.naming_features(samples)
    named = naming.name_from_features(features)
    result = {
        "kind": kind, "key": key, "index": index,
        "start_sec": start, "end_sec": end,
        "name": named["name"],
        "confidence": named["confidence"]["confidence"],
    }
    if kind.startswith("current"):
        result["features"] = features
        result["route_scores"] = naming.route_scores(features)
        result["confidence_detail"] = named["confidence"]
        result["evidence"] = named["evidence"]
        result["unknown"] = named["unknown"]
    return result


def _decode_job(job):
    key, path = job
    naming = load_naming(REPO)
    samples, report = naming._decode_mono_report(Path(path), None)
    binpath = f"/tmp/fix2-{key}-decoded.f64"
    array.array("d", samples).tofile(open(binpath, "wb"))
    return key, binpath, len(samples), report


def fixtures() -> int:
    sys.path.insert(0, str(REPO))
    sys.path.insert(0, str(REPO / "research/tools"))
    from naming_route_sweep import load_cache, score
    cache = FIX2 / "old96-cache.json"
    t0 = time.time()
    manifest_hash, rows = load_cache(cache, list(range(8)), 4)
    per_family = Counter(r["meta"]["family"] for r in rows)
    variants = Counter(r["meta"]["variant"] for r in rows)
    print(f"old96: {len(rows)} rows manifest {manifest_hash} "
          f"in {time.time() - t0:.1f}s", flush=True)
    print("per family:", dict(sorted(per_family.items())), flush=True)
    print("per variant:", dict(sorted(variants.items())), flush=True)
    assert len(rows) == 96, len(rows)
    assert all(v == 8 for v in per_family.values()), per_family
    assert len(per_family) == 12
    assert all(v == 12 for v in variants.values()), variants
    # Regression score with current router (burned fixtures).
    pf, _conf, _res = score(rows)
    total = sum(v[0] for v in pf.values())
    print(f"current-router score old96: {total}/96", flush=True)
    for fam in sorted(pf):
        print(f"  {fam}: {pf[fam][0]}/{pf[fam][1]}", flush=True)
    print(f"old96-cache.json sha256 {sha256(cache)} "
          f"bytes {cache.stat().st_size}", flush=True)
    return 0


def kunweight() -> int:
    t0 = time.time()
    with Pool(2) as pool:
        decoded_list = pool.map(
            _decode_job, [(k, str(p)) for k, p in FILES.items()])
    binpaths, lengths, reports = {}, {}, {}
    for key, binpath, n, report in decoded_list:
        binpaths[key], lengths[key], reports[key] = binpath, n, report
        print(f"{key}: decoded {n} samples ({n / SR:.3f}s) "
              f"decoder={report.get('decoder')}", flush=True)
    print(f"decode both in {time.time() - t0:.1f}s", flush=True)
    wins = {}
    for key, n in lengths.items():
        width = int(WINDOW_SEC * SR)
        lst = []
        for start in range(0, n, width):
            seg_len = min(width, n - start)
            if seg_len < SR:
                break
            lst.append((round(start / SR, 3),
                        round((start + seg_len) / SR, 3),
                        (binpaths[key], start, start + seg_len)))
        wins[key] = lst
    for key in FILES:
        print(f"{key}: {len(wins[key])} windows", flush=True)
    assert len(wins["kun"]) == 94, len(wins["kun"])
    assert len(wins["weight"]) == 36, len(wins["weight"])

    # Longest jobs first so the pool has no whole-file tail.
    jobs = []
    for kind in ("current_whole", "baseline_whole"):
        for key in ("kun", "weight"):
            jobs.append((kind, key, None, 0.0,
                         round(lengths[key] / SR, 3),
                         (binpaths[key], 0, lengths[key])))
    window_jobs = []
    for kind in ("current_window", "baseline_window"):
        for key in ("kun", "weight"):
            for i, (start, end, segment) in enumerate(wins[key]):
                window_jobs.append((kind, key, i, start, end, segment))
    # Interleave current/baseline windows.
    half = len(window_jobs) // 2
    interleaved = [j for pair in zip(window_jobs[:half],
                                     window_jobs[half:])
                   for j in pair]
    jobs.extend(interleaved)

    t0 = time.time()
    with Pool(4) as pool:
        results = pool.map(_job, jobs, chunksize=1)
    print(f"kunweight jobs: {len(results)} in "
          f"{time.time() - t0:.1f}s", flush=True)

    by = {}
    for r in results:
        by.setdefault((r["kind"], r["key"]), []).append(r)
    for v in by.values():
        v.sort(key=lambda r: -1 if r["index"] is None else r["index"])

    out = {
        "meta": {
            "purpose": "TinyTunes FIX2 stage-2 regression guard "
                       "features (Kun/Weight); current = "
                       "uncommitted v2 code, baseline = pre-v2 "
                       "HEAD naming",
            "repo": str(REPO),
            "repo_head": HEAD,
            "current_code": "uncommitted v2 working tree "
                            "(ministries/measure.py + naming.py)",
            "baseline_code": f"git worktree {BASELINE_ROOT} "
                             f"at HEAD {HEAD}",
            "sample_rate": SR,
            "window_sec": WINDOW_SEC,
            "window_rule": "naming_timeline rule: 5s windows "
                           "from 0, last partial window kept "
                           "if >=1s",
            "features_source": "ministries.measure."
                               "naming_features (current)",
            "names_source": "ministries.naming."
                            "name_from_features",
        },
    }
    summary = {}
    for key, path in FILES.items():
        whole = by[("current_whole", key)][0]
        cur_wins = by[("current_window", key)]
        base_whole = by[("baseline_whole", key)][0]
        base_wins = by[("baseline_window", key)]
        assert len(cur_wins) == len(base_wins) == len(wins[key])
        for cw, bw, (start, end, _seg) in zip(cur_wins, base_wins,
                                              wins[key]):
            assert cw["start_sec"] == bw["start_sec"] == start
            assert cw["end_sec"] == bw["end_sec"] == end
        entry = {
            "path": str(path),
            "sha256": sha256(path),
            "bytes": path.stat().st_size,
            "decoded_samples": lengths[key],
            "duration_sec": round(lengths[key] / SR, 3),
            "decoder_report": reports[key],
            "whole": {
                "features": whole["features"],
                "name": whole["name"],
                "confidence": whole["confidence"],
                "confidence_detail": whole["confidence_detail"],
                "route_scores": whole["route_scores"],
                "evidence": whole["evidence"],
                "unknown": whole["unknown"],
            },
            "windows": [{
                "index": w["index"],
                "start_sec": w["start_sec"],
                "end_sec": w["end_sec"],
                "features": w["features"],
                "name": w["name"],
                "confidence": w["confidence"],
                "route_scores": w["route_scores"],
            } for w in cur_wins],
            "baseline_whole_name": base_whole["name"],
            "baseline_whole_confidence": base_whole["confidence"],
            "baseline_windows": [{
                "index": w["index"],
                "start_sec": w["start_sec"],
                "end_sec": w["end_sec"],
                "name": w["name"],
                "confidence": w["confidence"],
            } for w in base_wins],
        }
        # Aliases consumed by fix2/stage2_sim.py.
        entry["whole_features"] = entry["whole"]["features"]
        entry["whole_name"] = entry["whole"]["name"]
        entry["whole_confidence"] = entry["whole"]["confidence"]
        entry["window_features"] = [w["features"]
                                    for w in entry["windows"]]
        entry["window_names"] = [w["name"] for w in entry["windows"]]
        entry["window_confidences"] = [w["confidence"]
                                       for w in entry["windows"]]
        entry["baseline_window_names"] = [
            w["name"] for w in entry["baseline_windows"]]
        out[key] = entry
        # Flat aliases named in the task.
        out[f"baseline_{key}_windows"] = entry["baseline_windows"]
        out[f"baseline_{key}_whole_name"] = entry["baseline_whole_name"]

        n = len(cur_wins)
        base_bl = sum(w["name"] in BASS_LAYERED for w in base_wins)
        cur_bl = sum(w["name"] in BASS_LAYERED for w in cur_wins)
        agree = sum(c["name"] == b["name"]
                    for c, b in zip(cur_wins, base_wins))
        summary[key] = {
            "windows": n,
            "baseline_bass_layered": base_bl,
            "baseline_bass_layered_share": round(base_bl / n, 6),
            "current_bass_layered": cur_bl,
            "current_bass_layered_share": round(cur_bl / n, 6),
            "current_baseline_agreement": agree,
            "current_baseline_agreement_share": round(agree / n, 6),
            "current_whole_name": whole["name"],
            "current_whole_confidence": whole["confidence"],
            "baseline_whole_name": base_whole["name"],
            "baseline_whole_confidence": base_whole["confidence"],
            "current_window_names": dict(sorted(Counter(
                w["name"] for w in cur_wins).items())),
            "baseline_window_names": dict(sorted(Counter(
                w["name"] for w in base_wins).items())),
        }
        print(f"{key}: baseline bass+layered {base_bl}/{n}="
              f"{base_bl / n:.4f} current {cur_bl}/{n}="
              f"{cur_bl / n:.4f} agreement {agree}/{n}", flush=True)
        print(f"{key}: whole current {whole['name']!r} "
              f"conf {whole['confidence']} baseline "
              f"{base_whole['name']!r} conf "
              f"{base_whole['confidence']}", flush=True)
    out["summary"] = summary
    dest = FIX2 / "kun-weight-features.json"
    dest.write_text(json.dumps(out, indent=1, default=str))
    print(f"kun-weight-features.json sha256 {sha256(dest)} "
          f"bytes {dest.stat().st_size}", flush=True)
    return 0


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "fixtures":
        raise SystemExit(fixtures())
    if mode == "kunweight":
        raise SystemExit(kunweight())
    print(__doc__)
    raise SystemExit(2)
