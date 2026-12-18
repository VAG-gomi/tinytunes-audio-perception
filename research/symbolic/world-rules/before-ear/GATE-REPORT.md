# BEFORE-ear gate — package ready, awaiting owner verdicts

Manifest `9b806fd14d7bb084ca48ba9ff077f4d9c6f6a64bba4e69bd56deba742eba9e01`
approved WR-I1–WR-I15, all bars must pass. Twin v4 governs /
v5 crucible shadow. **No seed, draw, training, or implementation
beyond gate package/audit.**

## Package

- 24 scored clips `clips/Clip01.mp3` … `Clip24.mp3` + 2 unscored
  calibration `CalA-bark-example.mp3`, `CalB-bass-example.mp3`.
- Strata exact: bark positive 6 (clean2 room2 padded1 lossy1) +
  rival 6 (layered2 echo1 unison1 clap1 drum1); bass positive 6
  (clean2 room2 padded1 lossy1) + rival 6 (hum/drone2 bass-drum1
  machine1 clap-drum1 solo-bass-no-grid1).
- Material: burned seed-11 admission-band non-mixture cases,
  hash-rank selected per stratum; echo/unison/solo are transforms
  of burned cases (recipes sealed). Recognition bound stated:
  agreement may partly measure memory; regression only, excluded
  training/selection/proof.
- Order randomized by predeclared order hash distinct from exam
  seed. Acceptable sets (English + Bangla synonyms) sealed in
  `SEALED-BEFORE-EAR.json` SHA-256
  `91b862108f442a040ee41084e70573140190fa405619b06eccc7692d58d163ce`
  before owner listening; owner must not open it before answering.
- Audio MP3 volume 101% + limiter, no EQ. MP3 hashes verified
  against `PUBLIC-CLIP-LIST.json`.

Bounds named: clap-vs-drum and bass-drum-vs-clap-drum are both
generator family 11 (not generator-labelled separately);
acceptable set identical (clap/drum/strike-no-body), strata names
are presentation labels only.

## Detector audit (burned material) — PASS

Unit pointing vs generator onsets, 32 positive + 32 rival cases
per symbol, surfaces stratified, hop 10 ms.

| symbol | TP | FP | FN | precision | recall | bar |
|---|---|---|---|---|---|---|
| bark (tol 60 ms) | 219 | 39 | 29 | 0.8488 | 0.8831 | ≥0.70 both PASS |
| bass (tol 40 ms) | 548 | 16 | 54 | 0.9716 | 0.9103 | ≥0.70 both PASS |

Deviation disclosed: v1 bark detector failed precision 0.6047
(recall 0.9315; layered FP121, clap FP24) because decay-OR-
silence violated the grammar's required silence-gap unit.
Corrected to silence-gap required, re-audited once, both results
in `DETECTOR-AUDIT.json`. Thresholds designed after burned
outcomes known: feasibility/regression, not proof. No further
tuning loop in this gate.

## Owner gate

Listen per `LISTENING-INSTRUCTIONS.md`: calibration first, then
Clip01–24 in order, name own words (English/Bangla) primary
first + confidence low/medium/high, both/neither/other/unknown
first-class. ~36 min, sessions ≤45 min split allowed.

Bars: per symbol agreement ≥9/12 AND positive ≥5/6 AND
rival/falsifier ≥4/6. Fail = STOP seed unspent, fresh manifest +
fresh before-set remediation. Pass + detector audit pass → owner
gives ONE fresh seed → separate implement-and-run authorization.

Proof stays `tuned-on-known / calibrated-on-fixtures`; repo
v0.28.2.0 unchanged; CORA waits.
