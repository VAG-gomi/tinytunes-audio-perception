# CFAR Stream/Event Ledger — STATUS (2026-12-19, redesign v5 dev verdict)

## Verdict

**Dev FAIL 48/59 — fresh 0a NOT run (seed 20261221 NOT burned,
runner refused) — freeze REFUSED — stage 0b NOT spent. No rescue.**
Owner authorized conditional-residual subset scoring + reverb
robustness, dev seeds only (20261218 burned + 777001 tuning).
Dev joint bootstrap **0.000**. No stage 1, gate entry, merge,
release, CORA. Backup staging updated at
`~/workspace/cfar-backup-src/`; **push requires owner approval
on the approval card — not pushed.** Remote
`backup-clean-2026-12-18` unchanged by this work.

v4 dev verdict (45/59), v3 (48/59) and v2 fresh verdict (seed
20261220, 43/59, burned) stand; v4 code/params/results archived
in `archive-v4/`, v3 in `archive-v3/`, v1 in `archive-v1/`.
Bar count 48/59 equals v3 but is not the same bars; count mix
and stratum 3 are worse than v4, abstention/exact-label/codec
repaired. All bars must pass — FAIL stands either way.

## Dev v5 results (seed 777001 tuning-validation, 2,046 clips)

Improved vs v4: bars 45→48/59, stratum 4 0.688→0.700,
buried -6 dB 0.813→0.825, sham reverb 0.594→0.625, codec
0.781→0.813 PASS, exact label mismatch 0.763→0.813 PASS,
abstention gap 0.241→0.450 PASS, wash/babble/rain/silence/
pad_bg false events 0.00/min PASS, tests **15/15**.

Remaining failures (11, all bars must pass):
| bar | value | threshold |
|---|---|---|
| count_exact_mix | 0.798 | >=0.85 |
| count_exact_stratum_3 / _4 | 0.575 / 0.700 | >=0.75 |
| buried_second_-6db | 0.825 | >=0.85 |
| crossing distinct / unknown-unidentifiable | 0.833 / 0.767 | >=0.85 / >=0.90 |
| nucleus mismatch alt-synthesis | 0.750 | >=0.80 |
| transform_f0_up | 0.800 | >=0.90 |
| sham clipping / reverb / time_reverse | 0.781/0.625/0.656 | >=0.80 |

Regressed vs v4: count mix 0.793→0.798 (flat), stratum 3
0.525→0.575 (better, still binding), sham time_reverse
0.719→0.656, nucleus mismatch 0.763→0.750.

## What v5 changed

- Conditional-residual subset scoring: harmonic candidates claim
  spectral cells (track-point frames x 36/octave log-freq bins,
  h=1..16, claimant-independent squared-excess x frequency
  rolloff weight); subset score += resid_weight*explained_share
  - overclaim_weight*overclaim_share, shares vs
  max(pool_total, floor=150) absolute-evidence denominator.
  Chosen dev calibration: resid 3.0, over 3.0, prior +0.25,
  penalty_scale 0.15, count_prior_weight 1.0.
- Existence features += resid_unique_frac, resid_missing_frac
  (missing expected harmonics h<=8, odd double weight);
  claimed_share deliberately not a head feature.
- Reverb robustness: double-reverb augmentation added (single
  kept); sham reverb improved 0.594→0.625, still FAIL; flips
  count 8/32, label 7/32.
- Offline scorer is the identical subset function (per-mask
  explained shares carried in posterior); cache schema-versioned
  per-seed files; calibration objective adds stratum-3/4,
  buried, reverb shortfall terms.

## Mechanism evidence (honest)

Pooled dev offline (in-sample): mix neither 0.804, resid-only
0.807, over-only 0.797, both 0.811; strata 3/4 both 0.650/0.713
vs neither 0.644/0.638; buried both 0.844 vs neither 0.772.
**Cross-seed falsifiers do not confirm the mechanism:**
fit 20261218→eval 777001 mix 0.803 with residual vs 0.813
ablation; fit 777001→eval 20261218 mix 0.795 vs 0.797 ablation.
Residual term earns a small pooled gain, not a cross-seed one;
it is not established as the dense-mix fix. Oracle pool recall
0.955 unchanged — pool recall is not the ceiling, existence
discrimination in stratum 3 is.

## Bounds / next

Real-stem mismatch NOT ESTABLISHED (alt-synthesis labelled);
proof tuned-on-known/calibrated-on-fixtures; producer confidence
uncalibrated; texture FAIL 28/160 and ear-incomplete stand;
published v0.28.2.0 unchanged; CORA waits; shadow only.
Binding: stratum-3 tonal-vs-ghost discrimination, sham
invariance (reverb/time-reverse), crossing identity-unknown
measurement. Next needs owner ruling: re-card (exam/ontology or
different organ) vs deeper discrimination; residual scoring
alone did not earn cross-seed. Fresh seed 20261221 predeclared
and unburned; 0b unspent.
