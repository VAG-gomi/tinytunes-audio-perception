#!/usr/bin/env python3
"""Equivalence + benchmark for fast_verify against frozen fp-waveform-v3.

Sample: acquisition/fingerprint-v9/quarantine-pairs.jsonl (88 pairs,
stored frozen results). Reruns frozen verify on every sample pair and
compares fast vs stored and fast vs frozen rerun. Times warm fast
verify, feature build, and frozen verify. Estimates drawn-round cost
(328 within + 328x115 vs burned = 91348 pairs/round) from pool/burned
length metadata only. Validates memmap stores + parallel checkpoint
runner + resume on the sample pairs in a temp dir (deleted after).

No seed, draw, or prediction is generated. Frozen scripts, manifest,
and pool are read-only here.
"""
import collections
import glob
import importlib.util
import json
import os
import pathlib
import resource
import shutil
import statistics as st
import sys
import time
import wave

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")

import numpy as np

HERE = pathlib.Path(__file__).parent
TM = HERE.parent.parent
ACQ = HERE.parent
sys.path.insert(0, str(HERE))
import fast_verify as fv


def loadmod(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def rss_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024


def main():
    out = {"optimizer_version": fv.OPTIMIZER_VERSION,
           "loadavg_start": os.getloadavg(), "nproc": os.cpu_count()}
    fp = loadmod("fp", TM / "frozen_scripts/fingerprint.py")
    fv3 = loadmod("fv3", TM / "frozen_scripts/fingerprint_v3.py")

    t0 = time.perf_counter()
    cache = json.loads(
        (ACQ / "fingerprint-v9/landmarks-cache.json").read_text())
    out["landmarks_cache_load_s"] = time.perf_counter() - t0
    out["corpus_clips"] = len(cache)
    t0 = time.perf_counter()
    vocab, weights, n, unseen = fv.idf_from_cache(cache)
    out["idf_build_s"] = time.perf_counter() - t0
    out["idf_n"] = n
    out["vocab_tokens"] = len(vocab)
    # Frozen IDF cross-check on a token sample (string vs tuple keys
    # are the same identity; df counts must agree).
    idf_frozen, n_frozen = fv3.idf_table(list(cache.values()))
    assert n_frozen == n
    sample_toks = list(vocab)[:1000]
    out["idf_max_abs_diff_sample1000"] = max(
        abs(weights[vocab[t]] - idf_frozen[t]) for t in sample_toks)

    # Expected weighted cross-join size P for a random distinct pair
    # from the 843 corpus: sum_t ((sum occ)^2 - sum occ^2)/(M(M-1)).
    occ_sum = collections.Counter()
    occ_sq = collections.Counter()
    for lm in cache.values():
        for tok, ts in lm.items():
            occ_sum[tok] += len(ts)
            occ_sq[tok] += len(ts) ** 2
    m = len(cache)
    out["expected_P_random_corpus_pair"] = sum(
        occ_sum[t] ** 2 - occ_sq[t] for t in occ_sum) / (m * (m - 1))

    key_by_id = {k.rsplit("_", 1)[-1]: k for k in cache
                 if not k.startswith("burned_")}
    files = {}
    for f in glob.glob(str(ACQ / "decoded16k/*.wav")):
        base = os.path.basename(f)
        if base.startswith("burned_"):
            continue
        files[base.rsplit("_", 1)[-1][:-4]] = f
    rows = [json.loads(line) for line in
            (ACQ / "fingerprint-v9/quarantine-pairs.jsonl")
            .read_text().splitlines() if line.strip()]
    out["sample_pairs"] = len(rows)
    out["sample_verdicts"] = dict(collections.Counter(
        r["verdict"] for r in rows))
    out["sample_strata"] = {str(k): v for k, v in collections.Counter(
        tuple(r["strata"]) for r in rows).items()}
    clip_ids = sorted({r["a"] for r in rows} | {r["b"] for r in rows})
    out["sample_clips"] = len(clip_ids)

    def raw_i16(cid):
        w = wave.open(files[cid])
        assert (w.getframerate(), w.getnchannels(),
                w.getsampwidth()) == (16000, 1, 2)
        return np.frombuffer(w.readframes(w.getnframes()),
                             dtype=np.int16).copy()

    # Feature build timing (compact landmarks + audio features).
    feats, build_times, compact_times = {}, [], []
    for cid in clip_ids:
        t0 = time.perf_counter()
        lm = fv.build_compact(cache[key_by_id[cid]], vocab, weights,
                              unseen)
        compact_times.append(time.perf_counter() - t0)
        t0 = time.perf_counter()
        feats[cid] = fv.ClipFeatures.from_audio(
            None, lm, raw_i16=raw_i16(cid))
        build_times.append(time.perf_counter() - t0)
    out["feature_build_s_per_clip_median"] = st.median(build_times)
    out["feature_build_s_per_clip_mean"] = st.mean(build_times)
    out["compact_build_s_per_clip_median"] = st.median(compact_times)
    out["feature_bytes_per_clip_median"] = st.median(
        f.nbytes() for f in feats.values())
    out["feature_bytes_per_sample_median"] = st.median(
        f.nbytes() / f.length for f in feats.values())
    out["sample_clip_seconds_median"] = st.median(
        f.length for f in feats.values()) / 16000
    out["rss_mb_after_features"] = rss_mb()

    # Fast verify: first pass (FFT caches cold per bucket), then warm
    # repeats for timing. Equivalence from the first pass.
    fast_rows = []
    t0 = time.perf_counter(); c0 = time.process_time()
    for r in rows:
        fast_rows.append(fv.verify_fast(feats[r["a"]], feats[r["b"]]))
    out["fast_first_pass_wall_s"] = time.perf_counter() - t0
    out["fast_first_pass_cpu_s"] = time.process_time() - c0
    warm = []
    for _ in range(3):
        t0 = time.perf_counter(); c0 = time.process_time()
        for r in rows:
            fv.verify_fast(feats[r["a"]], feats[r["b"]])
        warm.append({"wall_s": time.perf_counter() - t0,
                     "cpu_s": time.process_time() - c0})
    out["fast_warm_repeats"] = warm
    med_wall = st.median(w["wall_s"] for w in warm)
    med_cpu = st.median(w["cpu_s"] for w in warm)
    out["fast_warm_wall_ms_per_pair"] = med_wall / len(rows) * 1000
    out["fast_warm_cpu_ms_per_pair"] = med_cpu / len(rows) * 1000
    out["fast_warm_pairs_per_s_wall"] = len(rows) / med_wall
    out["fast_warm_pairs_per_s_cpu"] = len(rows) / med_cpu
    out["guard_flagged"] = sum(1 for r in fast_rows if r["guard"])
    out["guard_reasons"] = dict(collections.Counter(
        reason for r in fast_rows for reason in r["guard_reasons"]))

    # Frozen rerun on every sample pair (direct equivalence + timing).
    audio = {cid: feats[cid].audio_float64() for cid in clip_ids}
    frozen_rows = []
    t0 = time.perf_counter(); c0 = time.process_time()
    for r in rows:
        frozen_rows.append(fv3.verify(
            audio[r["a"]], audio[r["b"]],
            cache[key_by_id[r["a"]]], cache[key_by_id[r["b"]]],
            idf_frozen, n_frozen))
    out["frozen_wall_s"] = time.perf_counter() - t0
    out["frozen_cpu_s"] = time.process_time() - c0
    out["frozen_wall_ms_per_pair"] = \
        out["frozen_wall_s"] / len(rows) * 1000
    out["frozen_cpu_ms_per_pair"] = \
        out["frozen_cpu_s"] / len(rows) * 1000

    fields = ["wave", "spec_centered", "envelope", "weighted",
              "coverage"]
    for label, ref in [("stored", rows), ("frozen_rerun", frozen_rows)]:
        out[f"equiv_vs_{label}"] = {
            "verdict_mismatches": sum(
                1 for f, r in zip(fast_rows, ref)
                if f["verdict"] != r["verdict"]),
            "offset_mismatches": sum(
                1 for f, r in zip(fast_rows, ref)
                if f["offset_samples"] != r["offset_samples"]),
            "max_abs_diff": {
                field: max(abs(f[field] - r[field])
                           for f, r in zip(fast_rows, ref))
                for field in fields},
        }
    out["frozen_vs_stored_verdict_mismatches"] = sum(
        1 for f, r in zip(frozen_rows, rows)
        if f["verdict"] != r["verdict"])

    # Drawn-round cost model from length metadata only. Drawn 328 =
    # 41 x 8 strata (minima); length distribution per stratum from
    # pool-freeze-v9 records, burned lengths from plan.json. This is
    # an expectation over the pool, not a draw.
    pool = json.loads((ACQ / "fingerprint-v9/pool-freeze-v9.json")
                      .read_text())
    plan = json.loads((ACQ / "plan.json").read_text())

    def wav_frames(path):
        w = wave.open(str(path))
        return w.getnframes()

    by_stratum = collections.defaultdict(list)
    for r in pool["records"]:
        by_stratum[r["stratum"]].append(wav_frames(
            ACQ / f"decoded16k/{r['source']}_{r['clip_id']}.wav"))
    burned_lens = [wav_frames(ACQ / f"decoded16k/burned_{r['clip_id']}.wav")
                   for r in plan["burned"]]
    drawn_lens = []
    for stratum, lens in sorted(by_stratum.items()):
        # 41 draws from this stratum: represent by the stratum's
        # empirical distribution scaled to 41 (expectation only).
        drawn_lens.extend(lens)
    # Mixture weights: each stratum contributes 41/328 regardless of
    # pool size, so weight stratum lens by 41/len(lens).
    drawn_weighted = [(length, 41 / len(lens))
                      for lens in by_stratum.values() for length in lens]
    total_w = sum(w for _, w in drawn_weighted)
    assert abs(total_w - 328) < 1e-6, total_w
    out["pool_clips"] = len(pool["records"])
    out["burned_clips"] = len(burned_lens)
    out["drawn_expected_mean_seconds"] = sum(
        length * w for length, w in drawn_weighted) / 328 / 16000
    out["burned_mean_seconds"] = st.mean(burned_lens) / 16000
    out["stratum_mean_seconds"] = {
        s: st.mean(lens) / 16000 for s, lens in sorted(by_stratum.items())}

    def expected_fft_size(pairs_weighted):
        # pairs_weighted: iterable of (len_a, len_b, weight)
        tot_w = sum(w for _, _, w in pairs_weighted)
        return sum(fv._fft_size(a + b) * w
                   for a, b, w in pairs_weighted) / tot_w

    within = [(a, b, wa * wb / 328)
              for a, wa in drawn_weighted for b, wb in drawn_weighted]
    vs_burned = [(a, b, wa / 328)
                 for a, wa in drawn_weighted for b in burned_lens]
    out["expected_fft_size_within"] = expected_fft_size(within)
    out["expected_fft_size_vs_burned"] = expected_fft_size(vs_burned)
    sample_fft = [fv._fft_size(feats[r["a"]].length +
                               feats[r["b"]].length) for r in rows]
    out["sample_mean_fft_size"] = st.mean(sample_fft)
    out["sample_mean_length_s"] = st.mean(
        (feats[r["a"]].length + feats[r["b"]].length) / 2
        for r in rows) / 16000
    # Sample weighted cross-join P distribution.
    ps = []
    for r in rows:
        ca, cb = feats[r["a"]].landmarks, feats[r["b"]].landmarks
        pos = np.searchsorted(cb.tok, ca.tok)
        valid = (pos < len(cb.tok)) & \
            (cb.tok[np.minimum(pos, len(cb.tok) - 1)] == ca.tok)
        ia = np.flatnonzero(valid)
        ps.append(int(np.sum(ca.counts[ia].astype(np.int64) *
                             cb.counts[pos[ia]].astype(np.int64))))
    out["sample_P_median"] = st.median(ps)
    out["sample_P_mean"] = st.mean(ps)
    out["sample_P_max"] = max(ps)

    pairs_per_round = 328 * 327 // 2 + 328 * 115
    out["pairs_per_round"] = pairs_per_round
    # Conservative projection: sample warm cpu/pair applied to all
    # pairs (sample is pad/voice, longer than drawn mixture mean).
    out["projection_sample_rate_cpu_min_per_round"] = \
        pairs_per_round * out["fast_warm_cpu_ms_per_pair"] / 1000 / 60
    out["projection_sample_rate_wall_min_per_round"] = \
        pairs_per_round * out["fast_warm_wall_ms_per_pair"] / 1000 / 60
    out["projection_frozen_cpu_h_per_round"] = \
        pairs_per_round * out["frozen_cpu_ms_per_pair"] / 1000 / 3600
    # Feature-store size estimate for 328 drawn + 115 burned.
    total_samples = (328 * out["drawn_expected_mean_seconds"] * 16000 +
                     sum(burned_lens))
    out["feature_store_est_gb"] = \
        total_samples * out["feature_bytes_per_sample_median"] / 1e9

    # Store + parallel checkpoint runner validation on sample pairs.
    tmp = HERE / "_bench_tmp"
    if tmp.exists():
        shutil.rmtree(tmp)
    try:
        t0 = time.perf_counter()
        fv.write_feature_store(
            tmp / "features",
            [(cid, feats[cid], {}) for cid in clip_ids])
        fv.write_landmark_store(
            tmp / "landmarks",
            [(cid, feats[cid].landmarks) for cid in clip_ids])
        out["store_build_s_sample72"] = time.perf_counter() - t0
        store_bytes = sum(p.stat().st_size for p in tmp.rglob("*.bin"))
        out["store_bytes_sample72"] = store_bytes
        pairs = [(i, r["a"], r["b"]) for i, r in enumerate(rows)]
        manifest_sha = rows[0]["manifest_sha256"]
        t0 = time.perf_counter(); c0 = time.process_time()
        merged, shard_results = fv.run_parallel(
            pairs, str(tmp / "features"), str(tmp / "landmarks"),
            str(tmp / "ckpt"), manifest_sha, "bench-sample",
            workers=2, chunk=16)
        out["parallel2_wall_s"] = time.perf_counter() - t0
        out["parallel2_cpu_s"] = time.process_time() - c0
        out["parallel2_shards"] = shard_results
        out["parallel2_verdict_mismatches_vs_fast"] = sum(
            1 for mrow, f in zip(merged, fast_rows)
            if mrow["verdict"] != f["verdict"])
        out["parallel2_max_wave_diff_vs_fast"] = max(
            abs(mrow["wave"] - f["wave"])
            for mrow, f in zip(merged, fast_rows))
        # Resume: second run must write nothing new.
        merged2, shard_results2 = fv.run_parallel(
            pairs, str(tmp / "features"), str(tmp / "landmarks"),
            str(tmp / "ckpt"), manifest_sha, "bench-sample",
            workers=2, chunk=16)
        out["resume_shards"] = shard_results2
        assert len(merged2) == len(rows)
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)

    out["rss_mb_peak"] = rss_mb()
    out["loadavg_end"] = os.getloadavg()
    dest = HERE / "equivalence-benchmark.json"
    dest.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
