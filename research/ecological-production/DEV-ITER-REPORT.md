# Ecological production — dev iteration pluck/string + vocal-tract (shadow)

Date: 2026-12-19. Owner ruling: dev iteration pluck/string vocal.
Dev only: no sealed exam, no seed, no ear, no freeze, no gate entry, no CORA.

## Plain verdict

**New physics features help inside dev folds and pooled dev, but do NOT
fix pluck/string, and they hurt on held-out reserve material. Freeze
still refused.** Vocal-tract improves; pluck/string binding does not.
Binding failure is now named more precisely: **family generalization**
(leave-one-family-out guitar 0/5, harp 0/5, bark 0/5, speech 0/3 action)
at n=10/cell, not only missing features.

## What was added (`dev_iter.py`, 37 features, own code, no pretrained)

- G1 harmonic/string (13): harmonic partial decay slope, odd/even ratio,
  harmonic-to-noise, fundamental share, inharmonicity proxy (peak offset
  cents), voiced fraction, f0 glide/jump/stable fractions, semitone-grid
  error, f0 range.
- G2 vocal-tract (10): smoothed-envelope formant-peak movement (2 peaks),
  syllabic modulation share 3–8 Hz / 8–16 Hz, envelope dip rate, pause
  fraction, breath HF share, spectral tilt.
- G3 decay/attack (11): per-band decay tau (4 bands), HF/LF tau ratios,
  tau spread, attack time, attack HF share, centroid-fall slope,
  exponential-decay fit R².

L2=10 fixed as adopted in dev proof. UNKNOWN threshold unchanged 0.40.

## Metrics (dev-60, original fold / 20 repeated shuffled folds / reserve-44 held out)

Reserve = screened dev-reserve clips never in dev-60 (train dev-60, test
reserve). Exam bars action 0.80 / body 0.75 / joint 0.60 for reference;
dev numbers are development evidence, tuned-on-known, never proof.

| Variant | fold0 act/body/joint | repeated joint | pluck rep | string rep | v-tract rep | reserve act/body/joint |
|---|---|---|---|---|---|---|
| base | .650/.580/.583 | .577±.040 | .26 | .32 | .45 | .606/.613/.523 |
| base+G1 harmonic | .660/.630/.650 | .616±.031 | .20 | .22 | .57 | .500/.525/.455 |
| base+G2 vocal | .650/.670/.617 | .624±.037 | .27 | .29 | .45 | .504/.496/.432 |
| base+G3 decay | .670/.620/.600 | .582±.040 | .30 | .37 | .57 | .500/.465/.409 |
| base+all | .680/.650/.617 | .638±.029 | .28 | .32 | .56 | .456/.477/.432 |
| new only | .700/.560/.550 | .598±.022 | .31 | .19 | .53 | .468/.514/.477 |
| base+sel6 (6 core) | .640/.610/.617 | .594±.033 | — | — | — | .620/.638/.523 |

- Pooled dev+reserve (104 clips, 20 repeated folds, reserve then no
  longer held out — disclosed): base act/body/joint .566/.579/.530,
  pluck .358, string .347, v-tract .558 → base+all .613/.608/.573,
  pluck .314, string .303, v-tract .611. Gain is real pooled, carried
  by vocal-tract and other cells, **not** pluck/string.
- Reserve pluck base 0.75 vs dev pluck 0.30: dev pluck clips are the
  hard ones / family-mix effect; a single fold number misleads.
- Label-shuffle falsifier: action .20, body .18, joint .083 — chance,
  pipeline not leaking labels.
- Leave-one-family-out (base+all): guitar action/body 0/5, harp 0/5,
  bark 0/5, speech 0/3, gong 0/5; harmonica body .83, brass body 1.0.
  Model learns family signatures, not yet action×body production.
- L2 sensitivity fold0 base+all: L2=3 joint .600, L2=10 .617, L2=30
  .650 but reserve joint falls to .409 — stronger fit, worse transfer.
  L2≥100 collapses (optimizer underfits at fixed lr/iters; named, not used).

## Reading

1. Vocal-tract: G1/G3 + formant movement genuinely help (rep .45→.56,
   pooled .558→.611). Keep.
2. Pluck/string: no feature group moves repeated pluck (.26→.28) or
   string (.32→.32); reserve transfer worsens with dimension. More
   features at n=10/cell = overfit, the weaseling pattern.
3. Next honest step is **more dev material per cell / family-balanced
   dev** (supply-feasible; enlarging dev is a manifest change needing
   owner ruling) or family-held-out training design — not another
   feature group, not exam/seed/ear yet.
4. sel6 core set preserves reserve joint (.523) with small dev gain;
   if a candidate must be named today it is base+sel6, still below bars.

Bounds unchanged: tuned-on-known/calibrated-on-fixtures, producer
confidence uncalibrated, texture FAIL 28/160, ear incomplete,
published v0.28.2.0 unchanged, CORA waits. Dropped scope as in
DEV-PROOF-REPORT.md.

Files: `dev_iter.py`, `dev-iter-results.json` (main variants),
feature cache `dev-iter-features.npz` local only (derived from licensed
audio, not backed up).
