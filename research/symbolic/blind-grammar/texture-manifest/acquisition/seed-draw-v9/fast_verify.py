#!/usr/bin/env python3
"""Fast exact-equivalent implementation of frozen fingerprint_v3.verify.

Design only / optimizer module. This module does NOT generate a seed,
draw, or prediction, and does not modify frozen scripts, the manifest,
or the pool. It reproduces frozen_scripts/fingerprint_v3.verify
(fp-waveform-v3) verdicts and scores by algebra, not by approximation:

* Per-clip features are built once and reused across pairs (the frozen
  verifier rebuilds log-spectral frames, envelope, coarse signal and
  landmark denominators for every pair).
* Coarse candidates: same decimation, same normalized correlation at
  every offset, same lexsort order (corr desc, coverage desc, offset
  asc), same greedy +-500 coarse-sample suppression, same appended
  zero offset. Only the convolution is written as
  irfft(Y * conj(X)) instead of irfft(X * rfft(reversed y)), and the
  sort is restricted to a provably sufficient top-K subset (expanded
  until 20 candidates are chosen or the full order is used).
* Full-rate refinement: Sxy(s) for all 20x33 candidate offsets comes
  from one FFT cross-correlation; window sums / sums of squares come
  from prefix sums. corr(s) is then exactly the frozen _corr formula
  expanded: (Sxy - Sx*Sy/L) / sqrt((Sxx-Sx^2/L)(Syy-Sy^2/L)).
* Spectral score: per-frequency-mean-centred correlation expanded with
  column prefix sums + one flattened dot per candidate.
* Envelope: prefix sums + one short dot per candidate; the frozen
  std>=0.005 gate is preserved.
* Weighted landmark score: identical vote definition
  (sum over common tokens of w(token) at delta=t2-t1, max vote /
  min denom), computed as a chunked flat cross-join + bincount
  instead of nested Python loops. Denominator is precomputed per clip.
* Candidate pruning only skips a candidate that provably cannot beat
  the current best rank tuple (class potential + wave+1 bound), so the
  returned row is unchanged.

Floating-point summation order differs from the frozen code, so scores
differ at ~1e-9..1e-12 level (measured in the equivalence benchmark).
Guard band: any row whose verdict-relevant score lies within
GUARD_EPS of a threshold, whose top-two rank gap is within GUARD_EPS,
whose refine argmax is tied within 1e-9, or whose coarse order has an
adjacent corr gap < 1e-10 in the top 64 must be recomputed with the
frozen verify before disposition (see recompute_flagged). Final
quarantine disposition must STOP if a flagged row is unresolved.

Memory bound (per worker):
* landmark compact store: memmapped, ~ (tokens*12 + occurrences*4)
  bytes per clip on disk; only touched pages resident.
* feature store: memmapped, ~36 bytes/sample on disk (see
  FEATURE_BYTES_PER_SAMPLE); only touched pages resident.
* FFT transform cache: shared byte-capped LRU per worker
  (TransformBudget, default 64 MiB/worker across all cached clips).
* pair temporaries: FFT arrays <= ~24 MiB at N=2^20, weighted chunk
  <= ~8 MiB (P_CHUNK cap), coarse arrays O(len/8).
No unbounded audio/feature dict accumulation: use FeatureCache with a
byte cap for in-RAM use, or the memmap stores for the drawn run.

Checkpoint / parallel plan (implemented below):
* Pairs are enumerated by the caller with a stable pair_index.
* run_parallel shards by a-clip groups (deterministic greedy balance),
  each worker loads the memmap stores once, writes its own
  shard-<id>.jsonl checkpoint, appends+fsyncs every `chunk` pairs.
* Resume reads existing shard files, refuses manifest/round mismatch,
  skips completed pair_index values.
* merge_checkpoints verifies completeness and uniqueness and returns
  rows sorted by pair_index. Disposition (quarantine/hub/minima) is
  the caller's job and is not implemented here.
"""
import collections
import json
import math
import os
import pathlib

import numpy as np

try:
    from scipy import fft as _sfft

    def _rfft(x, n):
        return _sfft.rfft(x, n)

    def _irfft(x, n):
        return _sfft.irfft(x, n)

except Exception:  # pragma: no cover
    def _rfft(x, n):
        return np.fft.rfft(x, n)

    def _irfft(x, n):
        return np.fft.irfft(x, n)


OPTIMIZER_VERSION = "fast-verify-v1"
GUARD_EPS = 1e-4
P_CHUNK = 131072
FEATURE_BYTES_PER_SAMPLE = 36  # approx, see module docstring

# Frozen constants, copied from fingerprint_v3.py (read-only reference).
SR = 16000
DECIMATE = 8
MIN_OVERLAP_SAMPLES = 16000
COVERAGE_MIN = 0.90
SUSPECT_COVERAGE_MIN = 0.50
WAVE_A_MIN = 0.60
SPEC_A_MIN = 0.35
WAVE_B_MIN = 0.95
WEIGHTED_B_MIN = 0.10
WEIGHTED_C_MIN = 0.50
SPEC_C_MIN = 0.60
SUSPECT_WAVE_MIN = 0.50
SUSPECT_SPEC_MIN = 0.20
SUSPECT_WEIGHTED_MIN = 0.30
REFINE_SAMPLES = 16

_THRESHOLDS = {
    "wave": (SUSPECT_WAVE_MIN, WAVE_A_MIN, WAVE_B_MIN),
    "spec_centered": (SUSPECT_SPEC_MIN, SPEC_A_MIN, SPEC_C_MIN, 0.65),
    "envelope": (0.35,),
    "weighted": (WEIGHTED_B_MIN, SUSPECT_WEIGHTED_MIN, WEIGHTED_C_MIN),
    "coverage": (SUSPECT_COVERAGE_MIN, COVERAGE_MIN),
}


def _pow2_at_least(m):
    return 1 << int(math.ceil(math.log2(max(2, m))))


def _fft_size(m):
    """Smallest >= m of form 2^k or 3*2^(k-1): pocketfft-fast sizes
    with few cache buckets (vs next_fast_len's many distinct sizes)."""
    p = _pow2_at_least(m)
    cand = 3 * (p // 4) if p >= 4 else p
    return cand if cand >= m else p


# ---------------------------------------------------------------- landmarks
class CompactLandmarks:
    """Token-id sorted landmark table for one clip.

    tok: int32 token ids ascending; starts: int32 (len(tok)+1) offsets
    into times; times: int32 frame indices; w: float64 IDF weight per
    token (aligned with tok); denom: sum(w * count); t_max: max time.
    """

    __slots__ = ("tok", "starts", "times", "w", "denom", "t_max",
                 "counts")

    def __init__(self, tok, starts, times, w, denom, t_max):
        self.tok = tok
        self.starts = starts
        self.times = times
        self.w = w
        self.denom = float(denom)
        self.t_max = int(t_max)
        self.counts = np.diff(starts.astype(np.int64)).astype(np.int32)

    def nbytes(self):
        return int(self.tok.nbytes + self.starts.nbytes +
                   self.times.nbytes + self.w.nbytes)


def idf_from_cache(cache):
    """Replicate fingerprint_v3.idf_table over a landmarks-cache dict.

    cache: {clip_key: {token_str: [times]}}. Token identity is the
    string key itself, which is equivalent to the frozen tuple key.
    Returns (vocab, weights, n, unseen_weight) with
    weights[token_id] = log((n+1)/(df+0.5)), unseen = log(n+1).
    """
    df = collections.Counter()
    for lm in cache.values():
        for tok in lm:
            df[tok] += 1
    n = len(cache)
    vocab = {tok: i for i, tok in enumerate(sorted(df))}
    weights = np.empty(len(vocab), dtype=np.float64)
    for tok, i in vocab.items():
        weights[i] = math.log((n + 1) / (df[tok] + 0.5))
    assert np.all(weights > 0), "IDF weights must be positive"
    return vocab, weights, n, math.log(n + 1)


def build_compact(lm, vocab, weights, unseen_weight):
    """Compact one clip's {token: [times]} dict. Tokens absent from
    vocab get ids >= len(vocab) (weight = unseen_weight), matching
    fingerprint_v3._w."""
    items = []
    next_id = len(vocab)
    extra = {}
    for tok, ts in lm.items():
        tid = vocab.get(tok)
        if tid is None:
            tid = extra.get(tok)
            if tid is None:
                tid = next_id
                extra[tok] = tid
                next_id += 1
        items.append((tid, ts))
    items.sort(key=lambda kv: kv[0])
    tok = np.array([t for t, _ in items], dtype=np.int32)
    counts = np.array([len(ts) for _, ts in items], dtype=np.int64)
    # cumsum into int32 starts via int64 temporary (aggregate counts
    # far below int32 for any real clip; asserted).
    cs = np.concatenate(([0], np.cumsum(counts)))
    assert cs[-1] < 2**31
    starts = cs.astype(np.int32)
    if items:
        times = np.concatenate(
            [np.asarray(ts, dtype=np.int32) for _, ts in items])
    else:
        times = np.zeros(0, dtype=np.int32)
    w = np.where(tok < len(weights),
                 weights[np.minimum(tok, max(0, len(weights) - 1))],
                 unseen_weight) if len(tok) else np.zeros(0)
    denom = float(np.dot(w, counts)) if len(tok) else 0.0
    t_max = int(times.max()) if len(times) else 0
    return CompactLandmarks(tok, starts, times, w.astype(np.float64),
                            denom, t_max)


def weighted_score_fast(ca, cb):
    """Exact-equivalent fingerprint_v3.weighted_score."""
    denom = min(ca.denom, cb.denom)
    if denom == 0 or len(ca.tok) == 0 or len(cb.tok) == 0:
        return 0.0
    pos = np.searchsorted(cb.tok, ca.tok)
    pos_clip = np.minimum(pos, len(cb.tok) - 1)
    valid = (pos < len(cb.tok)) & (cb.tok[pos_clip] == ca.tok)
    ia = np.flatnonzero(valid).astype(np.int32)
    if len(ia) == 0:
        return 0.0
    ib = pos[ia].astype(np.int32)
    na = ca.counts[ia].astype(np.int64)
    nb = cb.counts[ib].astype(np.int64)
    w = ca.w[ia]
    offset = ca.t_max
    votes = np.zeros(ca.t_max + cb.t_max + 1, dtype=np.float64)
    # Chunk common tokens so each flat cross-join has <= P_CHUNK rows.
    prod = na * nb
    bounds = [0]
    acc = 0
    for i, p in enumerate(prod):
        if acc + p > P_CHUNK and i > bounds[-1]:
            bounds.append(i)
            acc = 0
        acc += int(p)
    bounds.append(len(ia))
    for lo, hi in zip(bounds[:-1], bounds[1:]):
        if hi <= lo:
            continue
        c_na, c_nb, c_w = na[lo:hi], nb[lo:hi], w[lo:hi]
        counts = c_na * c_nb
        total = int(counts.sum())
        if total == 0:
            continue
        tok_of = np.repeat(np.arange(hi - lo, dtype=np.int32),
                           counts.astype(np.int64))
        starts_c = np.concatenate(([0], np.cumsum(counts)))
        within = (np.arange(total, dtype=np.int64) -
                  starts_c[tok_of]).astype(np.int32)
        nb_t = c_nb[tok_of].astype(np.int32)
        ta = ca.times[ca.starts[ia[lo:hi][tok_of]] + within // nb_t]
        tb = cb.times[cb.starts[ib[lo:hi][tok_of]] + within % nb_t]
        delta = tb - ta + offset
        votes += np.bincount(delta, weights=c_w[tok_of],
                             minlength=len(votes))
    return float(votes.max() / denom) if len(votes) else 0.0


# ------------------------------------------------------------------- audio
class TransformBudget:
    """Shared byte cap for FFT transform caches across all clips in
    one worker. Evicts least-recently-added transforms globally."""

    def __init__(self, cap_bytes=64 * 1024 * 1024):
        self.cap_bytes = int(cap_bytes)
        self.bytes_used = 0
        self._entries = collections.OrderedDict()

    def register(self, feat, kind, n, nbytes):
        key = (id(feat), kind, n)
        self._entries[key] = (feat, kind, n, nbytes)
        self.bytes_used += nbytes
        while self.bytes_used > self.cap_bytes and \
                len(self._entries) > 1:
            _, (old_feat, old_kind, old_n, old_bytes) = \
                self._entries.popitem(last=False)
            cache = (old_feat._fft_cache if old_kind == "full"
                     else old_feat._coarse_fft_cache)
            if cache.pop(old_n, None) is not None:
                old_feat._fft_bytes -= old_bytes
            self.bytes_used -= old_bytes


class ClipFeatures:
    """Reusable per-clip features. Arrays may be memmap views."""

    __slots__ = ("raw_i16", "x", "length", "px", "px2", "coarse",
                 "coarse_e", "frames", "colpref", "rownormpref", "env",
                 "env_p", "env_p2", "landmarks", "_fft_cache",
                 "_coarse_fft_cache", "_fft_bytes", "fft_cap_bytes",
                 "transform_budget")

    def __init__(self, *, length, px, px2, coarse, coarse_e, frames,
                 colp, rownormpref, env, env_p, env_p2, landmarks,
                 raw_i16=None, x=None, fft_cap_bytes=64 * 1024 * 1024,
                 transform_budget=None):
        self.length = int(length)
        self.px, self.px2 = px, px2
        self.coarse, self.coarse_e = coarse, coarse_e
        self.frames, self.colpref = frames, colp
        self.rownormpref = rownormpref
        self.env, self.env_p, self.env_p2 = env, env_p, env_p2
        self.landmarks = landmarks
        self.raw_i16 = raw_i16
        self.x = x
        self._fft_cache = collections.OrderedDict()
        self._coarse_fft_cache = collections.OrderedDict()
        self._fft_bytes = 0
        self.fft_cap_bytes = int(fft_cap_bytes)
        self.transform_budget = transform_budget

    @classmethod
    def from_audio(cls, x, landmarks, raw_i16=None,
                   fft_cap_bytes=64 * 1024 * 1024):
        """x: float64 mono 16 kHz exactly as fingerprint.load_wav
        returns (int16/32768). raw_i16, if given, is the exact source
        and x may be None."""
        if x is None:
            x = raw_i16.astype(np.float64) / 32768.0
        x = np.asarray(x, dtype=np.float64).ravel()
        length = len(x)
        px = np.concatenate(([0.0], np.cumsum(x)))
        px2 = np.concatenate(([0.0], np.cumsum(x * x)))
        # coarse: frozen _coarse
        xc = x - x.mean() if length else x
        nc = (length // DECIMATE) * DECIMATE
        coarse = (xc[:nc].reshape(-1, DECIMATE).mean(axis=1)
                  if nc else np.zeros(0))
        coarse_e = np.concatenate(([0.0], np.cumsum(coarse * coarse)))
        # frames: frozen _frames, batched
        n_fft, hop = 1024, 512
        win = np.hanning(n_fft)
        starts = np.arange(0, max(1, length - n_fft + 1), hop)
        xp = np.zeros(int(starts[-1]) + n_fft, dtype=np.float64)
        xp[:min(length, len(xp))] = x[:min(length, len(xp))]
        segs = np.lib.stride_tricks.as_strided(
            xp, shape=(len(starts), n_fft),
            strides=(hop * 8, 8))
        frames = np.log(np.abs(_rfft(segs * win, n_fft)) + 1e-6)
        colp = np.vstack([np.zeros((1, frames.shape[1])),
                          np.cumsum(frames, axis=0)])
        rownormpref = np.concatenate(
            ([0.0], np.cumsum(np.einsum("ij,ij->i", frames, frames))))
        # envelope: frozen _envelope
        ewin, ehop = 4096, 512
        if length < ewin:
            env = np.zeros(1)
        else:
            estarts = np.arange(0, length - ewin + 1, ehop)
            rms = np.sqrt((px2[estarts + ewin] - px2[estarts]) / ewin)
            env = np.log(rms + 1e-9)
        env_p = np.concatenate(([0.0], np.cumsum(env)))
        env_p2 = np.concatenate(([0.0], np.cumsum(env * env)))
        return cls(length=length, px=px, px2=px2, coarse=coarse,
                   coarse_e=coarse_e, frames=frames, colp=colp,
                   rownormpref=rownormpref, env=env, env_p=env_p,
                   env_p2=env_p2, landmarks=landmarks,
                   raw_i16=raw_i16,
                   x=None if raw_i16 is not None else x,
                   fft_cap_bytes=fft_cap_bytes)

    def audio_float64(self):
        if self.x is not None:
            return self.x
        return self.raw_i16.astype(np.float64) / 32768.0

    def _cached_fft(self, cache, kind, signal_fn, n):
        hit = cache.get(n)
        if hit is not None:
            cache.move_to_end(n)
            return hit
        val = _rfft(signal_fn(), n)
        cache[n] = val
        self._fft_bytes += val.nbytes
        if self.transform_budget is not None:
            self.transform_budget.register(self, kind, n, val.nbytes)
        else:
            while self._fft_bytes > self.fft_cap_bytes and \
                    len(cache) > 1:
                _, evicted = cache.popitem(last=False)
                self._fft_bytes -= evicted.nbytes
        return val

    def fft(self, n):
        return self._cached_fft(self._fft_cache, "full",
                                self.audio_float64, n)

    def coarse_fft(self, n):
        return self._cached_fft(self._coarse_fft_cache, "coarse",
                                lambda: self.coarse, n)

    def nbytes(self):
        total = self._fft_bytes + self.landmarks.nbytes()
        for arr in (self.raw_i16, self.x, self.px, self.px2,
                    self.coarse, self.coarse_e, self.frames,
                    self.colpref, self.rownormpref, self.env,
                    self.env_p, self.env_p2):
            if arr is not None:
                total += int(arr.nbytes)
        return total


class FeatureCache:
    """Byte-capped LRU for in-RAM feature use (benchmark / small runs).
    For the drawn run prefer the memmap stores below."""

    def __init__(self, cap_bytes=256 * 1024 * 1024):
        self.cap_bytes = int(cap_bytes)
        self._cache = collections.OrderedDict()
        self._bytes = 0

    def get(self, key, builder):
        hit = self._cache.get(key)
        if hit is not None:
            self._cache.move_to_end(key)
            return hit
        feat = builder()
        self._cache[key] = feat
        self._bytes += feat.nbytes()
        while self._bytes > self.cap_bytes and len(self._cache) > 1:
            _, evicted = self._cache.popitem(last=False)
            self._bytes -= evicted.nbytes()
        return feat

    @property
    def bytes_used(self):
        return self._bytes


# ------------------------------------------------------------------ verify
def coarse_candidates_fast(fa, fb, top=20):
    """Exact-equivalent fingerprint_v3.coarse_candidates.
    Returns (candidates_full_rate_offsets, diag dict)."""
    a, b = fa.coarse, fb.coarse
    min_overlap = SR // DECIMATE
    if len(a) < min_overlap or len(b) < min_overlap:
        return [], {"coarse_gap": None}
    n_fft = _fft_size(len(a) + len(b))
    cc = _irfft(fb.coarse_fft(n_fft) * np.conj(fa.coarse_fft(n_fft)),
                n_fft)
    s_min = -(len(a) - min_overlap)
    s_max = len(b) - min_overlap
    s_vals = np.arange(s_min, s_max + 1)
    # num[i] = sum_j a[j] * b[j + s_vals[i]]; cc[s mod N] holds it.
    num = np.concatenate([cc[n_fft + s_min:], cc[:s_max + 1]])
    assert len(num) == len(s_vals)
    a0 = np.maximum(0, -s_vals)
    b0 = np.maximum(0, s_vals)
    length = np.minimum(len(a) - a0, len(b) - b0)
    den = np.sqrt(np.maximum(
        0.0, (fa.coarse_e[a0 + length] - fa.coarse_e[a0]) *
        (fb.coarse_e[b0 + length] - fb.coarse_e[b0])))
    corr = np.where(den > 0, np.abs(num) / np.maximum(den, 1e-30), 0.0)
    cov = length / min(len(a), len(b))
    total = len(corr)
    suppress = SR // DECIMATE // 4
    # Iterative argmax replicates the frozen lexsort+greedy exactly:
    # each step picks highest corr among unsuppressed, ties broken by
    # coverage desc then offset asc (first index). Guard diagnostic:
    # smallest margin between a chosen corr and the best corr that
    # remained unsuppressed after its suppression window was applied.
    work = corr.copy()
    chosen = []
    gap = None
    for _ in range(top):
        idx = int(np.argmax(work))
        if work[idx] < 0:
            break
        equals = np.flatnonzero(work == work[idx])
        if len(equals) > 1:
            idx = int(equals[int(np.argmax(cov[equals]))])
        chosen_corr = float(work[idx])
        chosen.append(int(s_vals[idx]))
        lo = max(0, idx - suppress)
        work[lo:idx + suppress + 1] = -1.0
        remaining = float(work.max()) if total else -1.0
        if remaining >= 0:
            margin = chosen_corr - remaining
            gap = margin if gap is None else min(gap, margin)
    if 0 not in chosen:
        chosen = chosen[:top - 1] + [0]
    return [s * DECIMATE for s in chosen], {"coarse_gap": gap}


def verify_fast(fa, fb):
    """Exact-equivalent fingerprint_v3.verify for prebuilt features.
    Returns the frozen row dict plus guard diagnostics:
    guard (bool), guard_reasons (list), rank_gap (float|None)."""
    weighted = weighted_score_fast(fa.landmarks, fb.landmarks)
    candidates, diag = coarse_candidates_fast(fa, fb)
    reasons = []
    if diag["coarse_gap"] is not None and diag["coarse_gap"] < 1e-10:
        reasons.append("coarse_order_tie")
    if not candidates:
        row = {"verdict": "distinct", "wave": 0.0, "spec_centered": 0.0,
               "envelope": 0.0, "weighted": weighted, "coverage": 0.0,
               "offset_samples": 0}
        return _finish(row, reasons, None)
    lx, ly = fa.length, fb.length
    n_fft = _fft_size(lx + ly)
    cc = _irfft(fb.fft(n_fft) * np.conj(fa.fft(n_fft)), n_fft)
    cand = np.asarray(candidates, dtype=np.int64)
    s_all = cand[:, None] + np.arange(-REFINE_SAMPLES,
                                      REFINE_SAMPLES + 1)[None, :]
    a0 = np.maximum(0, -s_all)
    b0 = np.maximum(0, s_all)
    length = np.minimum(lx - a0, ly - b0)
    valid = length >= MIN_OVERLAP_SAMPLES
    lclip = np.maximum(length, 1)
    a0c = np.minimum(a0, lx)
    b0c = np.minimum(b0, ly)
    a1 = np.minimum(a0c + lclip, lx)
    b1 = np.minimum(b0c + lclip, ly)
    sx = fa.px[a1] - fa.px[a0c]
    sy = fb.px[b1] - fb.px[b0c]
    sxx = fa.px2[a1] - fa.px2[a0c]
    syy = fb.px2[b1] - fb.px2[b0c]
    sxy = cc[s_all % n_fft]
    varx = sxx - sx * sx / lclip
    vary = syy - sy * sy / lclip
    ok = valid & (varx > 0) & (vary > 0)
    wave_all = np.where(
        ok, np.abs(sxy - sx * sy / lclip) /
        np.sqrt(np.maximum(varx * vary, 1e-300)), 0.0)
    if np.any(wave_all > 1.0 + 1e-9):
        # Degenerate (near-constant) window: prefix-sum cancellation.
        reasons.append("degenerate_variance")
    wave_all = np.minimum(wave_all, 1.0)
    best_j = np.argmax(wave_all, axis=1)
    rows_i = np.arange(len(cand))
    cand_wave = wave_all[rows_i, best_j]
    # Refine tie diagnostic per candidate.
    sorted_wave = np.sort(wave_all, axis=1)
    tie_gap = sorted_wave[:, -1] - sorted_wave[:, -2]
    cand_s = np.where(cand_wave > 0, s_all[rows_i, best_j], cand)
    cand_cov = np.where(cand_wave > 0,
                        length[rows_i, best_j] / min(lx, ly), 0.0)
    best = None
    second_rank = None
    fx, fy = fa.frames, fb.frames
    ex, ey = fa.env, fb.env
    for i in range(len(cand)):
        wave = float(cand_wave[i])
        cov = float(cand_cov[i])
        s = int(cand_s[i])
        if tie_gap[i] < 1e-9 and wave > 0:
            reasons.append("refine_tie")
        # Provable pruning: potential class given cov/wave/weighted.
        if cov >= COVERAGE_MIN and (wave >= WAVE_A_MIN or
                                    wave >= WAVE_B_MIN or
                                    weighted >= WEIGHTED_C_MIN):
            potential = 2
        elif cov >= SUSPECT_COVERAGE_MIN and (
                wave >= SUSPECT_WAVE_MIN or
                weighted >= SUSPECT_WEIGHTED_MIN):
            potential = 1
        else:
            potential = 0
        if best is not None:
            bclass, bscore, _ = best[0]
            if potential < bclass or (
                    potential == bclass and
                    wave + 1.000001 <= bscore):
                continue
        lag = round(s / 512)
        fa0, fb0 = max(0, -lag), max(0, lag)
        flen = min(len(fx) - fa0, len(fy) - fb0)
        if flen >= 16:
            dot = float(np.dot(fx[fa0:fa0 + flen].ravel(),
                               fy[fb0:fb0 + flen].ravel()))
            colx = fa.colpref[fa0 + flen] - fa.colpref[fa0]
            coly = fb.colpref[fb0 + flen] - fb.colpref[fb0]
            num = dot - float(np.dot(colx, coly)) / flen
            varx_s = (fa.rownormpref[fa0 + flen] -
                      fa.rownormpref[fa0] -
                      float(np.dot(colx, colx)) / flen)
            vary_s = (fb.rownormpref[fb0 + flen] -
                      fb.rownormpref[fb0] -
                      float(np.dot(coly, coly)) / flen)
            spec = (num / math.sqrt(varx_s * vary_s)
                    if varx_s > 0 and vary_s > 0 else 0.0)
            if abs(spec) > 1.0 + 1e-9:
                reasons.append("degenerate_variance")
            spec = max(-1.0, min(1.0, spec))
        else:
            spec = 0.0
        ea0, eb0 = max(0, -lag), max(0, lag)
        elen = min(len(ex) - ea0, len(ey) - eb0)
        env = 0.0
        if elen >= 16:
            esx = fa.env_p[ea0 + elen] - fa.env_p[ea0]
            esy = fb.env_p[eb0 + elen] - fb.env_p[eb0]
            esxx = fa.env_p2[ea0 + elen] - fa.env_p2[ea0]
            esyy = fb.env_p2[eb0 + elen] - fb.env_p2[eb0]
            evarx = esxx - esx * esx / elen
            evary = esyy - esy * esy / elen
            if (math.sqrt(max(evarx, 0.0) / elen) >= 0.005 and
                    math.sqrt(max(evary, 0.0) / elen) >= 0.005 and
                    evarx > 0 and evary > 0):
                edot = float(np.dot(ex[ea0:ea0 + elen],
                                    ey[eb0:eb0 + elen]))
                env = ((edot - esx * esy / elen) /
                       math.sqrt(evarx * evary))
                if abs(env) > 1.0 + 1e-9:
                    reasons.append("degenerate_variance")
                env = max(-1.0, min(1.0, env))
        micro = env >= 0.35 or spec >= 0.65
        verified = (
            cov >= COVERAGE_MIN and (
                (wave >= WAVE_A_MIN and spec >= SPEC_A_MIN and micro) or
                (wave >= WAVE_B_MIN and weighted >= WEIGHTED_B_MIN
                 and micro) or
                (weighted >= WEIGHTED_C_MIN and spec >= SPEC_C_MIN
                 and env >= 0.35)))
        suspect = (not verified) and cov >= SUSPECT_COVERAGE_MIN and (
            (wave >= SUSPECT_WAVE_MIN and spec >= SUSPECT_SPEC_MIN)
            or weighted >= SUSPECT_WEIGHTED_MIN)
        rank = (2 if verified else 1 if suspect else 0,
                wave + max(0.0, spec), cov)
        row = {"verdict": "verified" if verified else
               "suspect" if suspect else "distinct",
               "wave": wave, "spec_centered": float(spec),
               "envelope": float(env), "weighted": weighted,
               "coverage": cov, "offset_samples": s}
        if best is None or rank > best[0]:
            second_rank = best[0] if best is not None else second_rank
            best = (rank, row)
        elif second_rank is None or rank > second_rank:
            second_rank = rank
    rank_gap = None
    if best is not None and second_rank is not None and \
            best[0][0] == second_rank[0]:
        rank_gap = float(best[0][1] - second_rank[1])
    return _finish(best[1], reasons, rank_gap)


def _finish(row, reasons, rank_gap):
    reasons = list(dict.fromkeys(reasons))
    for field, thresholds in _THRESHOLDS.items():
        for thr in thresholds:
            if abs(row[field] - thr) <= GUARD_EPS:
                reasons.append(f"near_threshold:{field}")
                break
    if rank_gap is not None and rank_gap <= GUARD_EPS:
        reasons.append("rank_gap")
    row = dict(row)
    row["guard"] = bool(reasons)
    row["guard_reasons"] = reasons
    row["rank_gap"] = rank_gap
    return row


def recompute_flagged(rows, frozen_verify, load_pair):
    """Replace guard-flagged rows with frozen verify results.

    load_pair(row) -> (x, y, lm_x, lm_y, idf, n). Returns new list;
    raises if a flagged row cannot be recomputed. Disposition must
    only run on the returned rows."""
    out = []
    for row in rows:
        if row.get("guard"):
            x, y, lm_x, lm_y, idf, n = load_pair(row)
            frozen = frozen_verify(x, y, lm_x, lm_y, idf, n)
            merged = dict(row)
            merged.update(frozen)
            merged["guard"] = False
            merged["guard_recomputed_frozen"] = True
            out.append(merged)
        else:
            out.append(row)
    return out


# ------------------------------------------------------------ memmap stores
_FEATURE_ARRAYS = [
    ("raw_i16", np.int16), ("px", np.float64), ("px2", np.float64),
    ("coarse", np.float64), ("coarse_e", np.float64),
    ("frames", np.float64), ("colp", np.float64),
    ("rownormpref", np.float64), ("env", np.float64),
    ("env_p", np.float64), ("env_p2", np.float64),
]
_LANDMARK_ARRAYS = [
    ("tok", np.int32), ("starts", np.int32), ("times", np.int32),
    ("w", np.float64),
]


class StoreWriter:
    """Append-only concatenated-array store with a JSON index.
    Rebuilding/appending only new clips across quarantine rounds:
    existing keys are kept, new keys appended."""

    def __init__(self, directory, array_specs):
        self.dir = pathlib.Path(directory)
        self.dir.mkdir(parents=True, exist_ok=True)
        self.specs = array_specs
        self.index_path = self.dir / "index.json"
        self.index = (json.loads(self.index_path.read_text())
                      if self.index_path.exists() else {})
        self._offsets = {name: 0 for name, _ in array_specs}
        for entry in self.index.values():
            for name, _ in array_specs:
                end = entry[name][0] + entry[name][1]
                self._offsets[name] = max(self._offsets[name], end)
        self._files = {name: open(self.dir / f"{name}.bin", "ab")
                       for name, _ in array_specs}

    def add(self, key, arrays, meta):
        if key in self.index:
            return False
        entry = {"meta": meta}
        for name, dtype in self.specs:
            arr = np.asarray(arrays[name], dtype=dtype).ravel()
            entry[name] = [self._offsets[name], int(len(arr))]
            self._files[name].write(arr.tobytes())
            self._offsets[name] += len(arr)
        self.index[key] = entry
        return True

    def close(self):
        for fh in self._files.values():
            fh.flush()
            os.fsync(fh.fileno())
            fh.close()
        tmp = self.index_path.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(self.index, sort_keys=True))
        os.replace(tmp, self.index_path)


class StoreReader:
    def __init__(self, directory, array_specs):
        self.dir = pathlib.Path(directory)
        self.specs = dict(array_specs)
        self.index = json.loads((self.dir / "index.json").read_text())
        self._maps = {}
        for name, dtype in array_specs:
            path = self.dir / f"{name}.bin"
            count = path.stat().st_size // np.dtype(dtype).itemsize
            self._maps[name] = np.memmap(path, dtype=dtype, mode="r",
                                         shape=(count,))

    def __contains__(self, key):
        return key in self.index

    def keys(self):
        return list(self.index)

    def arrays(self, key):
        entry = self.index[key]
        out = {}
        for name in self.specs:
            off, length = entry[name]
            out[name] = self._maps[name][off:off + length]
        return out, entry["meta"]


def write_feature_store(directory, items):
    """items: iterable of (key, ClipFeatures with raw_i16, meta)."""
    writer = StoreWriter(directory, _FEATURE_ARRAYS)
    added = 0
    for key, feat, meta in items:
        assert feat.raw_i16 is not None, "store requires raw_i16"
        arrays = {"raw_i16": feat.raw_i16, "px": feat.px,
                  "px2": feat.px2, "coarse": feat.coarse,
                  "coarse_e": feat.coarse_e, "frames": feat.frames,
                  "colp": feat.colpref,
                  "rownormpref": feat.rownormpref, "env": feat.env,
                  "env_p": feat.env_p, "env_p2": feat.env_p2}
        meta = dict(meta, length=feat.length,
                    n_frames=int(feat.frames.shape[0]),
                    frame_width=int(feat.frames.shape[1]))
        added += writer.add(key, arrays, meta)
    writer.close()
    return added


def read_feature(reader, key, landmarks,
                 fft_cap_bytes=64 * 1024 * 1024,
                 transform_budget=None):
    arrays, meta = reader.arrays(key)
    t, width = meta["n_frames"], meta["frame_width"]
    return ClipFeatures(
        length=meta["length"], px=arrays["px"], px2=arrays["px2"],
        coarse=arrays["coarse"], coarse_e=arrays["coarse_e"],
        frames=arrays["frames"].reshape(t, width),
        colp=arrays["colp"].reshape(t + 1, width),
        rownormpref=arrays["rownormpref"], env=arrays["env"],
        env_p=arrays["env_p"], env_p2=arrays["env_p2"],
        landmarks=landmarks, raw_i16=arrays["raw_i16"],
        fft_cap_bytes=fft_cap_bytes,
        transform_budget=transform_budget)


def write_landmark_store(directory, items):
    """items: iterable of (key, CompactLandmarks)."""
    writer = StoreWriter(directory, _LANDMARK_ARRAYS)
    added = 0
    for key, lm in items:
        added += writer.add(
            key, {"tok": lm.tok, "starts": lm.starts,
                  "times": lm.times, "w": lm.w},
            {"denom": lm.denom, "t_max": lm.t_max})
    writer.close()
    return added


def read_landmarks(reader, key):
    arrays, meta = reader.arrays(key)
    return CompactLandmarks(arrays["tok"], arrays["starts"],
                            arrays["times"], arrays["w"],
                            meta["denom"], meta["t_max"])


# ------------------------------------------------------- checkpointed runner
_WORKER = {}


def _init_worker(feature_dir, landmark_dir, fft_cap_bytes):
    _WORKER["features"] = StoreReader(feature_dir, _FEATURE_ARRAYS)
    _WORKER["landmarks"] = StoreReader(landmark_dir, _LANDMARK_ARRAYS)
    _WORKER["fft_cap"] = fft_cap_bytes
    _WORKER["feat_cache"] = FeatureCache(
        cap_bytes=128 * 1024 * 1024)
    _WORKER["transform_budget"] = TransformBudget(
        cap_bytes=fft_cap_bytes)


def _worker_feature(key):
    def build():
        lm = read_landmarks(_WORKER["landmarks"], key)
        return read_feature(
            _WORKER["features"], key, lm,
            fft_cap_bytes=_WORKER["fft_cap"],
            transform_budget=_WORKER["transform_budget"])
    return _WORKER["feat_cache"].get(key, build)


def _run_shard(job):
    shard_id, pairs, checkpoint_dir, manifest_sha256, round_id, \
        chunk = job
    path = pathlib.Path(checkpoint_dir) / f"shard-{shard_id}.jsonl"
    done = set()
    if path.exists():
        for line in path.read_text().splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            assert row["manifest_sha256"] == manifest_sha256, \
                "checkpoint manifest mismatch"
            assert row["round_id"] == round_id, \
                "checkpoint round mismatch"
            assert row["optimizer_version"] == OPTIMIZER_VERSION
            done.add(row["pair_index"])
    todo = [p for p in pairs if p[0] not in done]
    written = 0
    with open(path, "a") as fh:
        buf = []
        for pair_index, a_key, b_key in todo:
            row = verify_fast(_worker_feature(a_key),
                              _worker_feature(b_key))
            buf.append(json.dumps(
                {"pair_index": pair_index, "a": a_key, "b": b_key,
                 "manifest_sha256": manifest_sha256,
                 "round_id": round_id,
                 "optimizer_version": OPTIMIZER_VERSION, **row},
                sort_keys=True))
            if len(buf) >= chunk:
                fh.write("\n".join(buf) + "\n")
                fh.flush()
                os.fsync(fh.fileno())
                written += len(buf)
                buf = []
        if buf:
            fh.write("\n".join(buf) + "\n")
            fh.flush()
            os.fsync(fh.fileno())
            written += len(buf)
    return shard_id, len(todo), written, len(done)


def run_parallel(pairs, feature_dir, landmark_dir, checkpoint_dir,
                 manifest_sha256, round_id, workers=4, chunk=256,
                 fft_cap_bytes=64 * 1024 * 1024):
    """pairs: [(pair_index, a_key, b_key)] enumerated by the caller.
    Shards by a-key groups, greedily balanced by pair count.
    Returns merged rows sorted by pair_index (guard rows unresolved;
    caller must recompute_flagged before disposition)."""
    import multiprocessing as mp

    checkpoint_dir = pathlib.Path(checkpoint_dir)
    checkpoint_dir.mkdir(parents=True, exist_ok=True)
    by_a = collections.OrderedDict()
    for pair in pairs:
        by_a.setdefault(pair[1], []).append(pair)
    shards = [[] for _ in range(workers)]
    loads = [0] * workers
    for group in by_a.values():
        target = min(range(workers), key=lambda i: loads[i])
        shards[target].extend(group)
        loads[target] += len(group)
    jobs = [(i, shards[i], str(checkpoint_dir), manifest_sha256,
             round_id, chunk) for i in range(workers) if shards[i]]
    if workers == 1:
        _init_worker(feature_dir, landmark_dir, fft_cap_bytes)
        results = [_run_shard(job) for job in jobs]
    else:
        with mp.Pool(workers, initializer=_init_worker,
                     initargs=(feature_dir, landmark_dir,
                               fft_cap_bytes)) as pool:
            results = pool.map(_run_shard, jobs)
    rows = merge_checkpoints(checkpoint_dir, manifest_sha256, round_id,
                             expected={p[0] for p in pairs})
    return rows, results


def merge_checkpoints(checkpoint_dir, manifest_sha256, round_id,
                      expected=None):
    rows = {}
    for path in sorted(pathlib.Path(checkpoint_dir).glob("shard-*.jsonl")):
        for line in path.read_text().splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            assert row["manifest_sha256"] == manifest_sha256
            assert row["round_id"] == round_id
            idx = row["pair_index"]
            assert idx not in rows, f"duplicate pair_index {idx}"
            rows[idx] = row
    if expected is not None:
        missing = expected - set(rows)
        assert not missing, f"missing {len(missing)} pairs"
        extra = set(rows) - expected
        assert not extra, f"extra {len(extra)} pairs"
    return [rows[i] for i in sorted(rows)]
