# Ecological production v6.1 — dev proof report (shadow)

Date: 2026-12-19. Owner ruling: stop amending, implement dev proof.
Scope executed: v6 supply allocation recheck, dev material acquisition
(licence-clean), dev-only train/eval. **No sealed exam, no seed, no ear,
no freeze, no gate entry, no CORA.** Manifest `MANIFEST-V6.md` sha256
`3479adff3edb3c2bf35f64a5482dca85bb8bc0776f030ba56808465b5e5829bf`.

## Plain verdict

**Dev proof runs end-to-end on real clips; dev numbers are BELOW exam
bars. Freeze would be refused today.** Action/body separation is partly
real (metal body 0.90, strike 0.85, blow 0.80) and partly absent
(pluck 0.30, string body 0.30, vocal-tract 0.40). This is development
evidence, tuned-on-known, never proof.

## Supply recheck (metadata upper bound)

All 8 cells pass gate with constructive uploader-disjoint allocation
(exam + dev + dev-reserve tranches; exam clip IDs not written out):
seen comp-capped strike×metal 304, strike×membrane 170, pluck×string 81,
blow×metal 89, vocalize 473, liquid×liquid 615 (gate 60 each);
unseen blow×liquid 133 (gate 45); S6 297 (gate 45).
Isolation/duration/two-annotator truth/fingerprint NOT ESTABLISHED.
`supply-counts-v6.json`, `supply_counts_v6.py`.

## Dev material

108 clips acquired (60 dev + 48 reserve), 0 failures, 84,514,758 B,
FSD50K HF mirror per-file HEAD-then-GET, per-clip CC0/CC-BY exact,
burned/seen ID + burned-uploader excluded, uploader-disjoint from the
allocated exam tranche. Audio local only (`dev-audio/`, never backed
up); attribution local (`DEV-ATTRIBUTION.md`). Screen: duration
0.3–30.5 s, RMS ≥ −55 dBFS, clipping ≤5% — 1 rejected (liquid, too
quiet), replaced from reserve. Final dev 60 = 10/cell × 6 seen cells.
Truth = Tier-A metadata labels; two-annotator truth NOT ESTABLISHED.
Family mix is uneven (e.g. vocalize: Bark 5, Speech 3, Singing 1,
Bird 1; blow×metal: Harmonica 6) — dev only, exam composition rules
not claimed here.

## Model (shadow, own features, no pretrained/rented anything)

Production features: band energies, centroid/flatness/rolloff, envelope
attack/decay-slope/tau, onset rate, crest, harmonicity + f0, modulation
bands, cross-band envelope correlation, ZCR. Separate logistic heads
action (5) / body (5), UNKNOWN abstain at max-prob < 0.40 (predeclared
in code before first run). Eval: 5-fold cross-fit stratified by cell
(train 48 / test 12 per fold). Baseline: log-mel DCT + same head.
Comparator: 6-way cell classifier + lookup.

Dev tuning disclosed (all variants run on same cross-fit):
production L2 0.3/1/3/10 → joint 0.467/0.483/0.550/**0.583** (L2=10
adopted); log-mel best joint 0.500 (L2=0.3); production+log-mel best
0.517. Margin vs best baseline +8.3 points, below the 10-point exam bar.

## Dev metrics (cross-fitted, n=60, coarse ±~12 points)

| Field | Macro | Exam bar | Per-class |
|---|---:|---:|---|
| Action | **0.65** | 0.80 | strike .85, blow .80, liquid-event .70, vocalize .60, pluck .30 |
| Body | **0.58** | 0.75 | metal .90, liquid .70, membrane .60, vocal-tract .40, string .30 |
| Joint pooled | **0.583** | 0.60 | per-cell: blow×metal .80, strike×metal .80, liquid .70, membrane .60, vocalize .40, pluck×string .20 |

- Cell-lookup comparator joint 0.600 — production heads do **not** beat
  lookup on seen cells (separation evidence remains the unseen pairing,
  untested in dev by design).
- UNKNOWN rate action 0.217 / body 0.183 — above 0.15 exam cap.
- Confidence direction correct: top-tercile action 0.80 vs bottom 0.50;
  body 0.70 vs 0.50. No inversion.
- Decay tau medians plausible ordering (membrane 0.24 s < pluck 1.14 <
  metal 3.36 < vocalize 6.99; blow/liquid saturate 10 s cap) —
  report-only, no decay truth, POWER-CAPPED if exam ran today.
- Main confusions: pluck→strike 5/10; string body→vocal-tract 3,
  membrane 2, metal 2. Pluck/string is the binding failure: harp/guitar
  attacks read as strikes, string body has no distinct signature in
  current features at n=10/cell.

## Bounds / next

Proof labels unchanged: tuned-on-known/calibrated-on-fixtures, producer
confidence uncalibrated, texture FAIL 28/160, CFAR dev FAIL, ear
incomplete, published v0.28.2.0 unchanged, CORA waits. Dropped scope
named: wood, glass, plastic, hands, electronic bodies; scrape, roll,
bow, cricket, engine actions; liquid×metal, pluck×metal; mixes;
synthetic; excitation report-only; transformation NOT ESTABLISHED.

Next ruling needed: (a) dev iteration on pluck/string + vocal-tract
features (more dev material per cell is supply-feasible; manifest dev
is 10/cell — enlarging dev is a manifest change), or (b) accept dev
ceiling and re-card. Exam/seed/ear remain separate rulings; bootstrap
hard stop (point ≥70%) is not met by dev joint 0.583.
