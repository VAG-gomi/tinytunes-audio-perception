# Fast exact-equivalent fp-waveform-v3 verifier — design, equivalence, benchmark

Scope: optimizer for drawn quarantine only. Pairs/round =
C(328,2) within-drawn (53,628) + 328×115 vs burned (37,720) =
**91,348 pairs/round, max 3 rounds**. No seed, draw, or prediction was
generated. Frozen scripts, `MANIFEST.json`, and pool files were read
only, not modified.

Deliverables in this directory:

- `fast_verify.py` — optimizer module (`fast-verify-v1`): per-clip
  features, compact landmarks, memmap feature/landmark stores,
  checkpointed parallel pair runner, guard-band frozen recompute.
- `benchmark_equivalence.py` — reproducible equivalence/benchmark
  script; output in `equivalence-benchmark.json`.
- `test_fast_verify.py` — synthetic edge-case equivalence vs frozen.

## Design (algebra, not approximation)

Frozen `fingerprint_v3.verify` rebuilds log-spectral frames, envelope,
coarse signal, and landmark denominators per pair; searches 20 coarse
candidates × 33 refine offsets with a multi-pass `_corr` each; and
computes the weighted landmark score with nested Python loops over
common-token occurrence cross-products. Profile of frozen on sample
pairs: `_corr` ≈74% of time, `weighted_score` ≈12%, coarse ≈6%.

`verify_fast` preserves every frozen decision rule and threshold:

1. **Per-clip features once, reused across all pairs**: int16 raw,
   prefix sums of x and x², decimated coarse signal + energy prefix,
   batched log-spectral frames (1024/512 Hann, identical formula) +
   column prefix sums + row-norm prefix, envelope + prefixes,
   compact landmark table (sorted token ids, occurrence times, IDF
   weights, precomputed weighted denominator).
2. **Coarse candidates**: same normalized correlation at every offset
   (convolution written as `irfft(Y·conj(X))`), same greedy choice
   (corr desc, coverage desc, offset asc — iterative argmax with
   exact tie handling replicates the frozen lexsort+greedy), same
   ±500 coarse-sample suppression, same appended zero offset.
3. **Refinement**: one FFT cross-correlation gives Sxy(s) for all
   20×33 offsets; window sums from prefix sums;
   corr = (Sxy − Sx·Sy/L)/√((Sxx−Sx²/L)(Syy−Sy²/L)), which is the
   frozen `_corr` expanded. First-max tie order and the
   wave=0 ⇒ coverage=0/coarse-offset rule are preserved.
4. **Spectral score**: per-frequency-mean-centred correlation expanded
   via column prefix sums + one flattened dot per candidate.
   **Envelope**: prefix sums + short dot; frozen std ≥ 0.005 gate kept.
5. **Weighted score**: identical vote definition, computed as a
   chunked flat cross-join + `bincount` (chunk cap 131,072 rows).
   IDF replicated from the 843-clip landmarks cache
   (vocab 45,347 tokens; sample-1000 weight diff vs frozen
   `idf_table` = 0.0).
6. **Pruning** only skips candidates that provably cannot beat the
   current best rank tuple (class potential + wave+1 bound).
7. FFT sizes are 2^k or 3·2^(k−1) (few cache buckets, pocketfft-fast);
   forward transforms are cached per clip under a shared per-worker
   byte budget.

Only floating-point summation order differs from frozen.

## Guard band (exact verdicts)

A row is guard-flagged if any verdict-relevant score is within 1e-4 of
a threshold (wave .50/.60/.95, spec .20/.35/.60/.65, envelope .35,
weighted .10/.30/.50, coverage .50/.90), top-two rank gap ≤ 1e-4,
refine argmax tie < 1e-9, coarse chosen-vs-remaining margin < 1e-10,
or a correlation exceeds 1+1e-9 (degenerate near-constant window;
correlations are clamped to [−1,1]). Flagged rows **must** be
recomputed with frozen `verify` via `recompute_flagged` before any
quarantine disposition; disposition must STOP on unresolved flags.
Even a 1% flag rate costs only ~913 × 0.40 s ≈ 6 min CPU/round.

## Equivalence results (88 quarantine pairs)

Sample: `acquisition/fingerprint-v9/quarantine-pairs.jsonl` — 88
same-uploader pairs, 72 clips, 86 distinct / 1 suspect / 1 verified,
74 pad–pad + 14 voice–voice. Frozen `verify` was rerun on all 88
(frozen vs stored verdict mismatches: 0).

| comparison | verdict mismatches | offset mismatches | max \|Δwave\| | max \|Δspec\| | max \|Δenvelope\| | max \|Δweighted\| | max \|Δcoverage\| |
|---|---|---|---|---|---|---|---|
| fast vs stored | 0/88 | 0/88 | 1.7e-15 | 4.7e-13 | 1.8e-11 | 2.0e-15 | 0 |
| fast vs frozen rerun | 0/88 | 0/88 | 1.7e-15 | 4.7e-13 | 1.8e-11 | 2.0e-15 | 0 |

Guard-flagged: 1/88 (`rank_gap`). Synthetic edge cases
(identical, gain/polarity, crop, distinct, silence, short <1 s,
1 s, periodic): all verdicts agree with frozen; non-degenerate score
diffs < 1e-11; silence cases are guard-flagged for frozen recompute
as designed.

## Benchmark (this VM, contended)

Load average during benchmark 2.4–3.9 on 4 vCPU with a 1.5-CPU shared
quota, so wall times are pessimistic; CPU time is the stable measure.
Sample pairs are long pad/voice clips (mean length 17.95 s, mean FFT
size 681k, weighted cross-join P mean 302k) — harder than the drawn
mixture (expected drawn mean 12.48 s at 41/stratum, burned mean
4.95 s, expected FFT size 483k within / 337k vs burned, expected P
for a random corpus pair 39.5k). Sample-rate projections are
therefore conservative.

| measure | frozen | fast |
|---|---|---|
| warm CPU ms/pair | 396 | **43.2** |
| warm wall ms/pair | 828 | 87.6 |
| warm pairs/s (CPU) | 2.5 | **23.1** |
| warm pairs/s (wall, contended) | 1.2 | 11.4 |
| projected CPU/round (91,348 pairs) | 10.1 h | **65.8 min** |
| projected wall/round, single process, contended | 21.0 h | 133 min |

Speedup ≈9.2× CPU warm on the hard sample; first pass including FFT
cache builds was 69 ms CPU/pair on the sample (each clip reused only
~2.4× there vs 442× in a drawn round, so amortized build cost in the
real run is far smaller). Feature build: median 56 ms/clip +
7 ms compact landmarks; 443 clips ≈ 28 s CPU once, append-only across
rounds (only replacement clips are new). Landmarks cache parse
8.8 s + IDF build 2.2 s once in the parent.

Parallel projection: total CPU ≈66 min/round at sample rate (drawn
mixture expected faster). With the observed 1.5-CPU quota fully
available, ideal wall ≥44 min/round; realistically 60–90 min/round
with 4 workers. That is >2.7× inside the frozen 4 h/round budget
even single-process under contention. Max 3 rounds ≈197 min CPU
total at sample rate, sequential by disposition.

Bottleneck split (warm profile): FFT irfft ≈40%, weighted score
≈36% (sample P is inflated by same-uploader pad similarity), coarse
+ spectral/envelope + overhead the rest.

## Checkpoint / parallel plan (implemented)

- Caller enumerates pairs with stable `pair_index` (within-drawn then
  vs-burned, or any fixed order); module never enumerates a draw.
- `run_parallel` shards by a-clip groups, greedily balanced by pair
  count; each worker loads memmap stores once, writes its own
  `shard-<id>.jsonl`, appends + fsyncs every 256 pairs (chunk size
  parameter).
- Resume reads shard files, refuses manifest-sha / round-id /
  optimizer-version mismatch, skips completed `pair_index` values.
- `merge_checkpoints` asserts completeness and uniqueness, returns
  rows sorted by `pair_index`. Guard-flagged rows are then recomputed
  with frozen verify in the parent; only then may disposition run.
- Validated on the 88 sample pairs with 2 workers through the memmap
  stores: merged 88/88, verdict mismatches vs in-RAM fast = 0, max
  wave diff = 0; resume run wrote 0 new rows (44+44 already done).
  Re-validated after the transform-budget change on 16 pairs with an
  8 MiB transform cap: merged 16/16, resume wrote 0.

## Memory bound

- Feature store on disk ≈36.6 bytes/sample (measured median);
  estimated 328 drawn + 115 burned ≈ **2.73 GB** memmap, append-only
  across rounds. Landmark store ≈12 B/token + 4 B/occurrence per clip
  (tens of MB total). Only touched pages resident; page cache is
  shared across workers and reclaimable.
- Per worker: feature-view LRU cap 128 MiB (counted by array bytes),
  shared FFT transform budget 64 MiB across all cached clips,
  pair temporaries ≤ ~32 MiB (FFT arrays at N=2^20, weighted chunk
  cap, coarse arrays). Target RSS ≤ ~384 MiB/worker excluding page
  cache; set `OMP_NUM_THREADS=OPENBLAS_NUM_THREADS=MKL_NUM_THREADS=1`
  in workers to avoid thread oversubscription.
- Parent must not hold the landmarks-cache JSON dict (843 clips,
  ~1 GB RAM with features in the benchmark process; peak RSS
  1.99 GB there) while workers run: build stores, release the dict,
  then spawn workers.

## Assumptions and limits

- IDF corpus is the existing 843-clip landmarks cache (728 survivors
  + 115 burned), n=843, as tasked. If a future ruling recomputes IDF
  over a different corpus, compact denominators/weights must be
  rebuilt (module takes weights as input; verdict semantics unchanged).
- Drawn clips are assumed to be in the landmarks cache and
  `decoded16k` as int16 mono 16 kHz (verified format for sample and
  pool/burned files checked). Unseen landmark tokens use frozen
  `_w` unseen weight log(n+1).
- Equivalence sample is pad/voice same-uploader pairs only; other
  strata are covered by synthetic tests and by the guard band, not by
  real-pair equivalence. Score tolerance achieved ≤1.8e-11 on the
  sample, far inside the 1e-4 guard band.
- Wall-time projections depend on VM contention/quota at run time;
  CPU-time projection (66 min/round at hard-sample rate) is the
  planning number. If projected wall exceeds 4 h/round at run time,
  the frozen budget STOP applies unchanged.
