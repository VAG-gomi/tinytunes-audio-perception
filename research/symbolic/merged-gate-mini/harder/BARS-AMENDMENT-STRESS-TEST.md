# Bars amendment stress test — lowered attainable first-stage

Scope: manifest only. No training/draw/download. Owner ruling:
"Lower bars attainable first" (2026-12-16).

## Attainability check
- Seed-22 easier admission: candidate 500/512 (97.7%), global mini
  508/512. Near ceiling there, but harder admission = seed-22
  holdout difficulty and holdout extrapolates beyond it; drop size
  UNKNOWN. Old story bars 216/256 admission (84.4%) and 384/512
  holdout (75%) left little room for extrapolation + mixtures +
  worse surfaces. Lowered stage-1: 192/256 (75%) admission,
  320/512 (62.5%) holdout — still far above chance (1/16) and
  above run-8 headline bar proportion on easier material.
- Music/words: new taught tracks, no measured baseline in this
  programme. Old real bars 75%/70% were guesses. Stage-1 65%/60%
  real, per-class/per-word floors 50%/45% (chance 12.5%/10%),
  still demanding, attainable-first.
- Admission locks sit below holdout bars where strata match
  (music 60<65, words 55<60) so a track near lock is not
  guaranteed holdout burn; story admission 75% > holdout 62.5%
  because admission ranges are easier than holdout extrapolation.

## False-confidence check (must-changes amended)
- M1: lowered accuracy must not be bought by abstention —
  UNKNOWN caps unchanged (story ≤64/512, music ≤30%, words ≤35%).
- M2: not by forced naming — OOV false-accept ≤10% holdout and
  untaught-claim zero tolerance unchanged.
- M3: not by majority collapse — per-family/per-class/per-word
  floors lowered but retained, labelled.
- M4: not by confident error — confidence gap/ECE/high-conf/
  cap-mass, truth-struck ≤8/512, conformal coverage/singleton
  bars unchanged.
- M5: not by decoration — trade-off/Brier/ensemble/floor/
  conformal keep rules and shadow/ASR margins unchanged.
- M6: stage-1 pass must be labelled stage-1 everywhere;
  pass_meaning amended; stage-2 old bars only via fresh
  manifest hash + fresh owner seed, never after scoring.
- M7: manifest bars supersede card bars explicitly (HE-I9),
  so no silent card/manifest conflict at implementation.

Verdict: CONFIRM WITH AMENDMENTS — M1–M7 amended into manifest
(bars_amendment_stage1). Remaining risk: stage-1 bars may still
be unattainable on extrapolation/real strata; that is a measured
FAIL/STOP outcome, not a reason to lower again after scoring.
