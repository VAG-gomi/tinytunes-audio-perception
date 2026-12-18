# Surfaces amendment stress test — cleaner attainable stage1

Scope: manifest only. No training/draw/download. Owner ruling:
"Keep difficulty, amend surfaces" -> "Cleaner surfaces attainable"
(2026-12-16). Story mechanism ranges unchanged.

## Old -> new surfaces
- Room: train rt60 0.25-0.65/wet -20..-12, admission 0.7-1.1/-13..-8,
  holdout 1.2-1.6/-7..-4 -> train 0.25-0.55/-20..-15 (seed22 sweep),
  admission 0.60-0.68/-14.5..-13.5 (intermediate gap band),
  holdout 0.7-1.1/-13..-8 (seed22 holdout cap).
- Padded-codec: train 96-192kbps/pad0.10-0.28, admission
  64-96/0.32-0.50, holdout 48-64/0.52-0.65 -> train 128-192/0.10-0.25
  (seed22 sweep), admission 100-124/0.27-0.31, holdout 64-96/0.32-0.50
  (seed22 holdout cap).
- Lossy: train 80-128kbps/lp12-16kHz, admission 48-80/9-12,
  holdout 32-48/7-9 -> train 96-128/14-16 (seed22 sweep),
  admission 84-92/12.5-13.5, holdout 48-80/9-12 (seed22 holdout cap).
- Clean: gain-only control, unchanged all splits.

## Attainability check
- Seed-22 candidate 500/512 admission, padded-codec 62-64/64 per
  half, on surfaces up to seed22 holdout bands. Stage1 holdout
  surfaces now capped exactly there: measured-attainable surface
  axis. Remaining harder axes: mechanism extrapolation beyond
  seed22 holdout ranges + 25% mixtures + music/words new tracks.
  Drop from those is UNKNOWN; lowered stage1 bars (story 320/512,
  per-surface 72/128, padded lock 40/64) unchanged, not lowered
  again. Admission surfaces intermediate, easier than holdout,
  so admission lock is not a harder gate than holdout on surfaces.
- Ordering/disjointness: every surface parameter band is disjoint
  train<admission<holdout difficulty (builder asserts); no surface
  value leaks across splits; hard-family augmentation confined to
  train surface bands (amended wording).

## False-confidence check (must-changes amended)
- M1: cleaner surfaces must not become a worse-surface or real
  claim — pass_meaning labelled cleaner-surfaces stage1, NOT
  worse-surface; stage2 worse surfaces = superseded old holdout
  bands, fresh manifest hash + fresh owner seed only.
- M2: no double easing — bars lowered earlier stay as-is; this
  amendment lowers no bar further, honesty bars (OOV, UNKNOWN caps,
  confidence, truth-struck, conformal, trade-off, ear) unchanged.
- M3: mechanism difficulty kept — family train/admission/holdout
  ranges byte-identical to previous manifest (verified by hash);
  only surfaces changed.
- M4: manifest surfaces supersede card worse-surfaces explicitly
  (HE-I10), no silent card/manifest conflict at implementation.
- M5: per-surface floor retained (>=72/128) and padded-codec lock
  retained, so a weak surface cannot hide inside headline.

Verdict: CONFIRM WITH AMENDMENTS — M1-M5 amended into manifest
(surfaces_amendment_stage1, HE-I10). Remaining risk: mechanism
extrapolation + mixtures may still make stage1 unattainable;
that is a measured FAIL/STOP, not grounds to clean surfaces or
lower bars again after scoring.
