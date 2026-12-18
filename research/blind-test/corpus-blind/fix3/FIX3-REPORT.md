# FIX3 final report — FAIL, no commit/push/release

Date 2026-12-15. Owner approved stage-1 GO (seed 99). Card amended
v2 sha256 `2c43ec59…`, manifest `f29caa1b…`, probe `53a4182e…`.
Candidate implemented exactly as probed, Python + Rust mirror;
holdout generated and scored **once** and is now burned; no tuning
after scoring. GitHub main unchanged `fdf622f` (v0.28.2.0, zip+SHA,
no APK); implementation uncommitted for owner ruling.
Difficulty honesty (card A1): half the fresh suite is
interpolation; this evidence is weaker generalization evidence
than FIX2's all-disjoint design, pass or fail.

## Implemented candidate (swing ledger)

Sparse regularity extra discount 0.05 (swing sparse 0.05);
percussive counter-terms −0.10 pitched harmonic body without
bass, −0.05 core-band pitched train (swing percussive 0.15);
pad +0.10 sustained pitched train without bass (swing pad 0.10);
cap replacement C5→L1 layered cap 0.70 (env_cv>0.75 ∧
quiet>0.10 ∧ presence>0.40), budget 8; hard-gate confidence
`0.60+0.14·gate_margin` capped ≤0.74, anchors A=0.85/B=13000,
sparse-duty proximity cap ≤0.65, ultrasonic same form, basis
names gate margin/path. Voice/layered/bass/mixed boundaries
unchanged, as probed. Tests updated: C5 feature test replaced by
L1 test (both languages); percussive-cap fixture centroid pinned
below the new core-band term. Docs `docs/naming-routing.md`
updated. Product code reproduced probe sweep exactly: 46/48.

## Results

Sweep 46/48 (interp 24/24, extrap 22/24), misses dense_pops
HF-noise 0.61 (gate-margin priced), bark→layered 0.70 (L1 cap).

**Holdout 43/48** (interp 24/24, extrap **19/24**), parity on
scored artefacts 48/48 exact. Drawn parameters sha256
`a1f31d4a…`; results file sha256 `b45ded53…`. Misses, all
extrapolation: bark→layered **0.93** (L1 did not fire),
frog→bass 0.60, noise_heavy_hum→voice 0.60,
voice_pad_hits→voice 0.60, voice_pad_hits→pad 0.80.

Fresh 96: **89/96** (interp 48/48, extrap 41/48); per family
pitched 5/8, mixed 6/8, motor 7/8, noise 7/8, rest 8/8
(clap/drum/tonal 8/8). Confidence gap 0.157, mean match 0.849,
high-confidence misses 2, one ≥0.90. Holdout gap 0.139, high 2.

Regression held: burned 18/24 floors exact (voice 4/5, bass 2/3,
noise 3/4, sparse 2/4, percussive 4/4, tonal 3/4), gap 0.186;
pilot 6/6 mean 0.808; v2-96 95/96 gap 0.268 zero ≥0.90;
FIX2-96 87/96 all no-trade floors held, gap 0.182, only ≥0.90
miss named bark 0.93; Kun agree 87/94, Weight 33/36, zero voice
flips, whole labels held, shares 0.872/0.750, window mean conf
0.845/0.841. Mixed 0 on every set. Distribution clamp 0% every
set, floor ≤17.2%.

Suites: Python 158 OK (exit 0), Rust 33 OK. Parity exact
label+confidence+evidence+basis: sweep 48/48, holdout 48/48,
v2 old96 96/96, burned+pilot 30/30, Kun 94 windows + Weight 36
windows whole+windows exact; `rust/gate_step6.py` GATE PASS.
Every final cap sample-level firing (probe counts sweep+burned+
pilot+old: C1 4, C2 6, C3 11, C4 7, C6 2, N1 3, N2 2, L1 2).
Performance: Python burned-24 decode+whole naming 40.18 s vs
42.50 s original baseline (ratio 0.95); Rust naming burned-24
1.19 s vs v2-candidate 2.45 s reference (bound stated, method
whole-file naming per clip).

## Bar table (1–18)

| # | Result | Verdict |
|---|---|---|
| 1 burned ≥18/24 | 18/24 | PASS |
| 2 burned floors | exact | PASS |
| 3 pilot 6/6 | 6/6 | PASS |
| 4 fresh ≥88, interp ≥46/48, extrap ≥42/48 | 89, 48/48, **41/48** | **FAIL extrap** |
| 5 per family ≥7/8 | pitched 5, mixed 6 | **FAIL** |
| 6 holdout ≥44, ≥3/4 fam, interp ≥23, extrap ≥21, failing extrap ≥5/6 each ≥1/2 | 43, pitched/mixed 2/4, 24/24, 19/24, **2/6 (0,0,2)** | **FAIL** |
| 7 no-trade regression | v2 95/96, FIX2 87/96 floors held | PASS |
| 8 burned confidence | gap .186 high 0 mean .789 | PASS |
| 9 pilot mean ≥0.65 | 0.808 | PASS |
| 10 fresh confidence | gap .157, high **2** (>⌊10%·7⌋=0), ≥0.90 **1** | **FAIL** |
| 11 holdout confidence | gap .139, high **2**>1, ≥0.90 **1** | **FAIL** |
| 12 anti-retreat | mixed 0 all sets | PASS |
| 13 Kun guard | 87/94, flips 0 | PASS |
| 14 Weight guard | 33/36, flips 0 | PASS |
| 15 performance ≤150% | Py 0.95×, Rust bound stated | PASS |
| 16 suites ≥158/33 | 158 / 33 | PASS |
| 17 parity + cap firing + gate | exact sets above; **FIX2-96 timeline parity not re-run** | **INCOMPLETE (deviation)** |
| 18 distribution | clamp 0%, floor ≤17.2% | PASS |

## Diagnosis / deviations

- The candidate repaired tonal/clap/hard-gate confidence and
  held every regression, but pitched and mixed extrapolation
  failed exactly where the probe could not see: L1 cap condition
  does not fire on the holdout bark shape (0.93, same failure as
  FIX2 bark), frog→bass persists, and both mixed extrap slots
  miss (voice and pad winners) — mixed boundary was unchanged
  in the candidate because sweep was 4/4; holdout extrap risk
  named at stage 1 materialized.
- Deviation: bar-17 FIX2-96 (seed-54 suite) timeline parity was
  not re-run; parity exactness is shown on sweep, holdout, v2-96,
  burned+pilot, Kun/Weight. Sweep parity artifact file was
  overwritten by the old96/burned run (`parity-results.json`
  now holds those two sets; sweep 48/48 result recorded here
  from the run output).
- No commit, push, or release. Proof stays `tuned-on-known` /
  `calibrated-on-fixtures`; fresh blind test still owed; CORA
  waits. Holdout seed 99 burned — no tuning against it.
