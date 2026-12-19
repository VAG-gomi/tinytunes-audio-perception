# CFAR Stream/Event Ledger — STATUS (2026-12-19, redesign v4 dev verdict)

## Verdict

**Dev FAIL 45/59 — fresh 0a NOT run (seed 20261221 NOT burned,
runner refused) — freeze REFUSED — stage 0b NOT spent. No rescue.**
Owner authorized further dense-mix discrimination + sham
invariance, dev seeds only (20261218 burned + 777001 tuning),
fresh only if joint plausibly >=0.50. Dev joint bootstrap
**0.000**. No stage 1, gate entry, merge, release, CORA.
Backup staging updated at `~/workspace/cfar-backup-src/`;
**push requires owner approval on the approval card — not pushed.**
Remote `backup-clean-2026-12-18` unchanged by this work.

v3 dev verdict (48/59) and v2 fresh verdict (seed 20261220,
43/59, burned) stand; v3 code/params/results archived in
`archive-v3/`, v1 in `archive-v1/`.

## Dev v4 results (seed 777001 tuning-validation, 2,046 clips)

Improved vs v3: count mix **0.793** (v3 0.770, bar >=0.85),
stratum 4 **0.688** (0.588, bar >=0.75), sham clipping **0.781**
(0.719), sham octave_pair PASS (0.781 FAIL), wash/babble/rain/
silence false events **0.00/min PASS**, exact label synthetic
PASS, buried -12 dB PASS, tests **13/13**.

Remaining failures (14, all bars must pass):
| bar | value | threshold |
|---|---|---|
| count_exact_mix | 0.793 | >=0.85 |
| count_exact_stratum_3 / _4 | 0.525 / 0.688 | >=0.75 |
| buried_second_-6db | 0.813 | >=0.85 |
| crossing distinct / unknown-unidentifiable | 0.833 / 0.767 | >=0.85 / >=0.90 |
| abstention_gap | 0.241 | >=0.25 |
| nucleus mismatch alt-synthesis | 0.763 | >=0.80 |
| exact label mismatch alt-synthesis | 0.763 | >=0.80 |
| transform_f0_up | 0.800 | >=0.90 |
| sham clipping / codec / reverb / time_reverse | 0.781/0.781/0.594/0.719 | >=0.80 |

Cross-seed falsifiers (fit one dev seed, eval other, offline):
mix 0.805 / 0.768, sham paired agreement 0.688 / 0.727,
wash selected 0 both. Pooled offline mix 0.808, strata
0.60/0.713, sham paired 0.719 — in-sample, not proof.

## What v4 changed

- Conditional/trajectory existence features (37 total): tonal
  trajectory (jumps/glide/formant movement, hand label scores),
  unique-vs-shared harmonic excess vs other pool candidates,
  envelope derivative/level + profile correlation vs stronger
  candidates, nearest-stronger distance. Diagnosis: dense
  failure is tonal-vs-ghost swap (true tonal logit AUC 0.80 vs
  voice 0.98/pad 0.99; pool recall 0.99 dense), not pool recall.
- Sham symmetrization: attack/release min/max, symmetric onset
  position, lead+trail percussive-dimension windows, quieter-side
  hit isolation; augmentation = all kinds (reverse/reverb/
  clipping-jitter) per mix+linguistics clip + 80 generic
  synthetic octave-pair clips/seed; sham agreement term in
  calibration objective (was sham-blind; paired-key seed
  collision bug found and fixed).
- Octave pair penalty continuous (no score cliff) — octave sham
  now PASS. Wash guard: percussive logit penalty for strongly
  negative isolation. Count interval mass 0.72 -> 0.62
  (coverage-upper bar repaired).
- Count prior trained mix+notarget, reg 0.15 (see variants).

## Variants tried and rejected on dev evidence

- `formant_fit` formant sequence: transform f0 0.04/0.08
  catastrophic vs LPC 0.92/0.80 — reverted, LPC kept.
- Count prior mix-only (cpw2): mix 0.845, strata 0.613/0.700,
  46/59 — but wash 5.39/min + babble 27.19/min FAIL
  (prior never sees no-target). Rejected.
- Count prior all-family: 49/59, sham clipping/codec PASS,
  wash 0 — but stratum 3 collapses 0.338. Rejected: bar count
  misleading, dense discrimination worse.
- Count prior off (cpw0): 47/59, mix 0.773, wash 0.
- Contextual pool features alone, interaction heads,
  ignore-fragment training: cross-seed ceiling ~0.80 mix,
  strata ~0.6 — measured, not adopted standalone.

## Bounds / next

Real-stem mismatch NOT ESTABLISHED (alt-synthesis labelled);
proof tuned-on-known/calibrated-on-fixtures; producer confidence
uncalibrated; texture FAIL 28/160 and ear-incomplete stand;
published v0.28.2.0 unchanged; CORA waits; shadow only.
Binding: dense stratum-3 tonal-vs-ghost discrimination, reverb
sham (0.594), crossing identity-unknown measurement, nucleus
alt-synthesis overcount. Next needs owner ruling: deeper
conditional-residual subset scoring (spectral explanation, not
logit sum) + reverb-robust features, or re-card. Fresh seed
20261221 predeclared and unburned; 0b unspent.
