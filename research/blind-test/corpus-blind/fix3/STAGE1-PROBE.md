# FIX3 stage 1 probe — GO (owner gate)

Date 2026-12-15. Owner approved manifest + two interpretations,
seed **99** locked (second number; symbolic seed 21 separate, not
touched). Card amended v2 sha256 `2c43ec59…`, manifest sha256
`f29caa1bbff054101807f94be71f724fb3f8a166e54f57231b69cbaa51bf3b47`.
Sweep half only generated (48 slots); **holdout never drawn,
generated, or scored**. No product code edited; candidate changes
evaluated offline only. Repo preserved: HEAD `fdf622f`, `git diff`
sha256 `c379315432ec0c5ca448ead80489c8e7b770eea41a141504873403ee6f6f68bb`.

Artifacts: `stage1_probe.py`, `stage1-results.json`,
`stage1-sweep-rows.json` (hashes in report footer / final message).
Drawn-parameters sha256
`78ae556e893d85c8ea22ca752a293706012af320187ba0fc4822908025acc6c8`.
No technical exclusions.

## Current implementation on fresh sweep (seed 99)

**44/48** — interpolation **24/24**, extrapolation **20/24**.
Mean match conf 0.8634, mean miss 0.7325, gap 0.1309, max miss
0.91, high-confidence misses 2, clamp share 0%, floor share 11.4%.
All four misses extrapolation:

| Family/shape | Mech | → name | Conf |
|---|---|---|---:|
| clap slow_regular | onset 1.204/s | sparse events in silence | 0.60 |
| noise dense_pops | pop 21.43/s | HF noise-like (hard gate) | 0.80 |
| pitched short_bark_caw | call 0.951 s | tonal layered | **0.91** |
| tonal chirp_train | carrier 1370 Hz | percussive | 0.62 |

Per family current: pitched 3/4, mixed 4/4, tonal 3/4, motor 4/4,
clap 3/4, noise_pops 3/4, rest 4/4. Frog (interp) → percussive
0.65, margin 0.070 (expected set includes percussive; not worsened
under candidate, same margin). am_hum (extrap) → bass 0.81,
margin 0.145 over voice (unchanged under candidate; motor floor
held). Dense_pops hard gate: gate_margin 0.059 (centroid path,
8296 Hz) — marginal gate at fixed 0.80, exactly D4.

## Candidate (offline, bounded, swing ledger)

Deterministic grid over four parameters; gate components first,
then minimal swing. Chosen:

- sparse regularity discount coefficient 0.35 → 0.40
  (`p_sparse_reg` 0.05; swing sparse 0.05) — flips slow clap.
- new percussive counter term, pitched harmonic body without
  bass, weight 0.10 (`p_perc_chirp`; swing percussive +0.10).
- new percussive counter term, core-band pitched train
  (centroid-gated), weight 0.05 (`p_perc_onsetpitch`;
  swing percussive total 0.15).
- new pad term, sustained pitched train without bass, weight
  0.10 (`p_pad_train`; swing pad 0.10) — chirp flips to pad 0.60,
  margin 0.031.
- **Cap replacement (named, hashed here): C5** (bass partial<0.55,
  sample-unreachable) **replaced by L1 layered cap 0.70**:
  winner layered ∧ env_cv>0.75 ∧ quiet_fraction>0.10 ∧
  pitch_presence>0.40 (bursty single-source pitched-call texture
  contested as layered). Budget stays 8. Bark capped 0.91 → 0.70,
  label not flipped (margin 0.191; flip attainability still not
  shown — cap path taken, as card allows).
- Hard-gate confidence per card formula: 0.60+0.14·gate_margin
  capped ≤0.74 (anchors A=0.85, B=13000), sparse-duty proximity
  cap ≤0.65, ultrasonic same form. Dense_pops 0.80 → 0.61.

Voice/layered/bass/mixed route boundaries are **unchanged** in
this candidate: mixed sweep already 4/4 current, bark handled by
cap. Stage 2 may still sweep those routes inside budget; this
probe shows a bounded separating change exists per failing
family (pitched: cap; tonal: percussive/pad terms; mixed: no
change needed on sweep, holdout extrap remains the risk).

Swing ledger: layered 0, voice 0, voice_range 0, pad 0.10,
percussive 0.15, bass 0, sparse 0.05, noise 0 — all ≤0.25;
new-term weights ≤0.10 each.

## Numeric gate (card stage 1, all required)

| Gate | Result |
|---|---|
| Sweep interp ≥23/24, extrap ≥21/24 | **24/24, 22/24** ✓ (candidate 46/48) |
| Pitched/mixed/tonal extrap ≥5/6, each ≥1/2, each sweep ≥3/4 | 1+2+2=**5/6**, sweep 3/4, 4/4, 4/4 ✓ |
| Bark flipped or capped ≤0.70 | capped **0.70** ✓ |
| Confidence: sweep misses 2 <3 → LOFO pooled | pooled 44/48, misses 4, gap **0.2309** ≥0.10, mean match 0.8634, ≥0.75 share 36/44, clamp 0%, floor 11.4% ✓ |
| Hard-gate floors attainable under ≤0.74 cap | sweep mean match 0.852 ≥0.70, ≥0.75 matches 36/46 ≥half, clamp 0%, floor 15.2% ✓ (gate matches counted capped) |
| Cap replacement named; every final cap sample-level firing | C5→L1 named; firing counts sweep+burned+pilot+old: C1 4, C2 6, C3 11, C4 7, C6 2, N1 3, N2 2, L1 2 ✓ |
| Identity rates (A6) | Kun+Weight condition-met **3/130** ≤13, whole-file flips 0; burned calls **3/4** (rooster/sheep/dog; crow no) ≥2/4; sustained_voice condition-met 0/20, winner held on all baseline-correct ✓ |
| Regression bars 1–3, 7–9, 13–14 | burned 18/24 floors exact, gap 0.186; pilot 6/6 mean 0.808; v2-96 95/96 gap 0.268 zero ≥0.90; FIX2-96 87/96 floors all held (pitched 5, mixed 5, tonal 8, motor 7, noise 7, sparse 7, clap/drum 8), gap 0.182, only ≥0.90/high miss is named bark→layered 0.93 ≤0.93 (L1 does not fire on that FIX2 case — named bound); Kun agree 87/94, voice flips 0, whole held, share 0.872, win mean conf 0.845; Weight agree 33/36, flips 0, whole held, share 0.750, mean 0.841 ✓ |
| Frog / am_hum margins | frog unchanged 0.070 (expected percussive); am_hum unchanged margin 0.145, motor 4/4 sweep ✓ |

Candidate sweep misses (2): dense_pops → HF noise 0.61 (hard
gate, margin-priced), bark → layered 0.70 (capped). Gap 0.197,
max miss 0.70, zero high-confidence misses.

## Verdict: GO

All stage-1 numeric gate components pass with a bounded,
swing-accounted candidate and named cap replacement. Risks named
for stage 2: bark label still wrong (cap only; holdout pitched
extrap ≥1/2 and combined ≥5/6 must hold there), mixed holdout
extrapolation untested by sweep success, L1 does not fire on the
FIX2 bark case, chirp flip margin thin (0.031). Difficulty
honesty: half the sweep/holdout is interpolation; a FIX3 pass
remains weaker generalization evidence than FIX2 all-disjoint.

**Owner gate: approve stage 1 to enter stage 2 boundary contest,
or stop/amend.** No code edit before approval. Holdout sealed.
