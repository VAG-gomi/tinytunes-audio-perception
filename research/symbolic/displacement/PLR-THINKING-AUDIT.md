# P+L+R thinking rerun — displacement programme (2026-12-16)

Owner-provided methods applied: quality-adjusted psychological
throughput, AI = Processing + Learning + Reasoning, Amdahl serial
fines, less-work redesign. Audit only: manifest v3 unchanged
(sha256 `4e28345e…`), no seed, no draw, no bars change.
Smoke benchmarks only (declared fixtures + synthetic tensors in
/tmp; no programme material).

## Verdict first

Producer P is ~570x wall measured. **Programme end-to-end is not
570x.** After P optimisation, the serial fines moved: generator
(codec surfaces + planted-inversion renders), dependency chain
(calibration -> freeze -> admission -> probe -> holdout), and the
owner ear. Estimated machine wall ~25–35 min (vs ~96 h old
producer-only baseline) = **~165–230x end-to-end machine**;
including ear listening/judging ~40–50 min = ~115–145x.
Quality-adjusted S_Q = S_time x (Q_new/Q_old) is **UNKNOWN**
until run: Q_old programme never ran, Q_new is bars 1–14 + ear.
Speed claim must stay producer-scoped until S_Q measured.

## P / L / R / Q map

| Layer | Programme parts | State |
|---|---|---|
| P processing | generator synth/surfaces, bundle producer, hashing/IO | producer measured 798 ms CPU/8 s case, ~10 min wall/1024; generator unbuilt, benchmarked below |
| L learning | Platt calibration, classical params, learned MLP (256 calibration cases), channel/connection admission | training compute trivial (below); real L fine = sample efficiency + unspecified epoch budget |
| R reasoning | displacement channels, jurisdiction/veto/min-gate arbiter, filters, ablations | unbuilt; numpy channel arithmetic ~0.6 ms/case; Python-loop implementation is the risk, not math |
| Q quality | bars 1–14, parity gates, NPC trace, ear >=13/16, UNKNOWN honesty | gates defined; frame rule 38/40 agreement is the declared Q risk in P |

## Measured smoke fines (this audit, 8 s-equivalent)

- Dense synth (48 partials+bed+bursts, stereo): 409 ms CPU.
  Typical family synth unknown, assume 100–250 ms.
- Room convolution (FFT, RT60 0.9): 114 ms.
- Codec round-trip incl 2 ffmpeg spawns: AAC64 640 ms,
  MP3-64 398 ms, AAC128 697 ms. Half of all cases are codec
  surfaces (padded-codec + lossy).
- Codec batching invention measured: 8 AAC64 encodes, separate
  spawns 4.5 s vs one invocation 8 outputs 3.09 s (1.45x),
  output bytes sha256-identical on checked files.
- JSON load candidate files: 5.1 ms/4 s case (~10 ms/8 s).
  SHA-256 all 14 files: 4.4 ms/2.7 MB (4 s). Hashing/IO is
  not a fine (~13 s programme).
- Channel ops (balance/flow/appearance/optical-flow/phase,
  numpy 32x64): 0.58 ms/case. Classical Wiener: 0.20 ms.
  MLP inference: 0.08 ms/case. Ablation arbiter recompute
  512 cases: 0.03 ms toy; Platt fit 256: 0.93 ms; AUC: 0.02 ms.
- Learned MLP training (numpy manual backprop, 256x32 windows,
  64->32->64): 71.5 ms/epoch -> 200 epochs 14 s, 1000 epochs
  72 s. 2 h cap is not binding; epoch/early-stop budget is
  unspecified in manifest = reproducibility fine, not speed fine.

## End-to-end serial-fine estimate

Cases: 1024 main + **512 planted-inversion sweep renders**
(every calibration+admission case re-rendered gains swapped,
GENERATOR-SPEC §7 — producer form for these is **not declared**
in manifest input_production; ambiguity fine) + 128
invented-movement (production form also undeclared) + 16 ear
(subset of holdout).

| Stage | CPU est | Wall est (2 workers, 1.5 CPU cap) |
|---|---|---|
| Generator main+planted (synth~200ms + room .25x114 + codec .5x~520 per case, x1536) | ~12.5 min | ~9 min (codec batching -> ~7) |
| Producer main 1024 | 13.6 min | ~10 min measured basis |
| Producer planted 512 full bundle | +6.8 min | +5 min (core-only form -> ~1.7 min wall) |
| Sub-tool channels/arbiter/filters, cached | <1 min numpy; 2–5 min if Python loops | same, serial after production per half |
| Learning (Platt+classical+MLP train) | <2 min | serial dependency: freeze before admission |
| Ablations/admission from channel cache | seconds–1 min | uncached channel recompute x~21 = +3–18 min |
| Hashing/IO/scoring | ~0.5 min | overlap-able |
| Ear (owner, 16 A/B) | human | ~10–20 min, irreducible Q gate |

Critical path dependencies (cannot parallelise away):
seed -> sweep generate/produce -> calibrate + train + freeze ->
admission + probe-stop gate -> holdout scoring -> ear.
Holdout generate/produce can overlap calibration sealed
(waste if probe stops; CPU cap limits gain).

## Inventions / amendments ranked (no bars weakening)

1. **Declare planted/invented production forms** (ambiguity is
   the fine): planted-inversion needs picture/balance (+ filter
   inputs) only -> core-only producer form, ~65% planted
   producer saving; invented-movement form declared likewise.
   Amendment + rehash before seed.
2. **Channel-value cache / feature store:** compute channels
   once per case; admission, ablation (permutation = index
   shuffle), filter scoring, arbiter all read cached tensors.
   Exact, quality-identical; kills the uncached-ablation fine.
3. **Generator stem sharing:** cross-surface groups share base
   synthesis (identical truth params by design), surfaces branch;
   planted inversion = gain-swap remix of retained core/bed
   stems; room convolution is linear (convolve stems once,
   remix exact); codec nonlinear, must redo — batch invocation
   (measured 1.45x, byte-identical smoke).
4. **Numeric learned-training budget** in manifest (epochs,
   early-stop patience, batch size): L reproducibility, cap
   already 2 h. Amendment + rehash.
5. **Pipeline overlap:** sealed holdout generation/production
   during calibration/admission; checkpoint per case already
   declared. Declare probe-stop waste acceptance.
6. **Lazy jurisdiction reasoning:** after admission, compute
   required defining channels first; common channels only if
   min-gate/tie needs them. Exact if logic preserved; small
   gain, mainly R clarity.
7. **Quality-adjusted reporting amendment:** report S_P
   (producer), S_L, S_R, programme wall incl/excl ear, and
   S_Q with Q = bars/ear outcome; never producer ratio as
   programme ratio.

Rejected: analytic generator shortcut (truth feeding
measurement = cheating, codec/room break it), dropping
ablation/ear/planted subsets (bars), .ttml-only reconstruction
(bar 8 meaning), noise-bed reuse across cases (correlation).

## Amdahl reading

Old total ~96 h was ~100% producer fine. Producer /570 moved
the bottleneck, it did not remove programme time: new serial
fraction is generator codec + planted renders + dependency
chain + ear. Next 2x programme speed comes from items 1–3+5,
not from producer micro-optimisation. Q must not drop:
every invention above is exact/cache/declare, none touches
bars, denominators, ranges, or scoring.
