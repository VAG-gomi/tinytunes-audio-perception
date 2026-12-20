# Ecological production — enlarge family-balance dev (shadow)

Date: 2026-12-20. Owner ruling: enlarge family-balance dev.
Dev only: no sealed exam, no seed, no ear, no freeze, no gate entry, no CORA.
Plan predeclared in `DEV-ENLARGE-PLAN.md` before selection/acquisition.

## Plain verdict

**Enlarged dev material is real and family-balanced, and it makes the
honest numbers worse, not better. Freeze still refused.** At
179 clips with grouped-by-uploader folds, base+all physics features
reach action 0.594 / body 0.557 / joint 0.517 repeated — below exam
bars 0.80 / 0.75 / 0.60. Leave-one-family-out joint is 0.263 pooled.
The model still learns family signatures more than action×body
production. More dev material exposed that; it did not fix it.

## Material

- Selection: 216 clips (180 dev = 30/cell + 36 reserve = 6/cell),
  exact family quotas per plan (21 families, 6–15 clips each).
  Screens: Tier-A family labels, per-clip CC0/CC-BY exact
  (115 CC0 / 101 CC-BY selected), burned/seen ID exclusion,
  burned-uploader exclusion, modifier/privacy/child keywords.
  Uploader cap ≤3/cell, dev-pool uploaders disjoint across cells
  and from a constructive exam allocation (seen 40/cell, unseen
  blow×liquid 30, S6 30 — allocation existence only, exam IDs
  not written out). Existing dev material reused 88/216.
- Acquisition: 216/216, 0 failures, 152.6 MB total, 47.7 MB new,
  audio local only. Attribution local
  (`DEV-ENLARGED-ATTRIBUTION.md`, not backed up).
- Audio screen (duration/RMS/clipping, unchanged): 8 rejected
  too quiet, 6 same-family reserve replacements, Cymbal reserve
  exhausted → final dev **179 clips** (strike×metal 29, others 30;
  Cymbal 9, all other families at quota), 157 uploaders,
  93 CC0 / 86 CC-BY. Truth = Tier-A metadata labels;
  isolation/two-annotator truth NOT ESTABLISHED.
- Cost named: scarce-family exam reserve largely spent
  (Tabla demand 13 = capped supply 13; Harp 38/40; Brass 24/27).
  Exam allocation exists at metadata level; annotation attrition
  reserve for scarce families is thin to zero.

## Metrics (repeated grouped-by-uploader folds, 20 repeats; L2=10)

| Variant | action | body | joint | pluck | string | vocal-tract | LOFO joint pooled |
|---|---|---|---|---|---|---|---|
| base (44) | .543±.021 | .510±.024 | .459±.021 | .45 | .40 | .42 | .235 |
| base+all (81) | .594±.032 | .557±.021 | .517±.023 | .45 | .43 | .48 | .263 |
| log-mel baseline | .485±.024 | .429±.020 | .330±.026 | .53 | .48 | .31 | .184 |

Exam bars for reference: action .80 / body .75 / joint .60.
Base+all beats log-mel joint by +18.7 points repeated, confidence
direction correct (fold0 terciles action .37→.82, body .22→.78,
no inversion), UNKNOWN .095/.095 repeated, label-shuffle joint
.050 (chance, no leak). Tests 5/5 OK.

Per-cell joint (base+all fold0): liquid .70, blow×metal .63,
strike×metal .55, strike×membrane .47, pluck×string .30,
vocalize .30. Pluck confusion: strike 7/30, blow 6/30.
String body confusion: metal 10/30. Vocal-tract body: metal 10/30.

## Leave-one-family-out (base+all)

Pooled action .369 / body .335 / joint .263; family-macro joint .299.
Strong families: Stream 1.00 (6), Rain .83 (6), Trumpet .70 (10),
Bass_drum .50 (8), Splash .50 (6), Harmonica .40 (10).
Collapsed: Guitar 0/15, Singing 0/7, Gong 0/10, Harp body 0/15,
Snare body 0/8, Bird .12 (8), Tabla .14 (7), Bell .20 (10),
Brass .20 (10), Bark .25 (8), Speech .29 (7).

Reading: liquid and some metal/blow production partly generalizes;
pluck/string and vocal families do not. Enlarging dev from 60 to
179 with family balance and grouped folds removed the small-dev
optimism (pooled dev+reserve joint was .573 ungrouped). Binding
failure is representation/family generalization, not dev size alone
anymore. Next honest step is not more of the same material and not
another feature group on this representation: it needs a different
production representation or family-held-out training design,
owner-ruled. No exam/seed/ear yet; bootstrap hard stop not met
(joint point .517 < .70).

Bounds unchanged: tuned-on-known/calibrated-on-fixtures, producer
confidence uncalibrated, texture FAIL 28/160, ear incomplete,
published v0.28.2.0 unchanged, CORA waits. Dropped scope as in
DEV-PROOF-REPORT.md.

Files: `DEV-ENLARGE-PLAN.md`, `select_enlarged_dev.py`,
`acquire_enlarged_dev.py`, `dev_enlarged.py`,
`dev-enlarged-supply.json`, `dev-enlarged-results.json`.
Selection/acquisition/attribution/audio/feature cache local only,
not backed up.
