# Run-9 fix — stage report to manifest gate (2026-12-16)

## Deviations / skipped / not doable (lead first)
1. Gate numeric thresholds cannot be frozen pre-seed from calibration
   (calibration is drawn after seed). Gate structure + derivation rule
   frozen in manifest; numerics frozen+hashed in GATE-FREEZE.json after
   calibration, before admission/holdout. Interpretation I9 for owner.
2. Planted inversion production = full bundle (core-only form not built;
   run8 fallback declared). Interpretation I12; cost inside 4 h cap.
3. Filter story/UNKNOWN sub-bars (story ≥candidate−4) not computed in
   filter arm: corrected balance/bed metric implemented; story-under-filter
   requires re-running gates on filtered channels — channel recomputation
   from filtered picture is partial (balance/bed/flux only in run8 too).
   Reported honestly: bars 12/13 in code judge balance+bed; story/UNKNOWN
   filter sub-checks remain to wire before holdout scoring or owner bounds
   them. NOT silently claimed.
4. No real-bundle smoke run pre-seed (would need a draw/seed); smoke is
   synthetic-fixture unit tests only, labelled smoke not proof.
5. Surface estimator is a simple heuristic; abstain-with-surface-named
   correctness will be measured, not assumed.

## Built
See STATUS.md. Files: programme.py `bdf37104…`, fixlib.py `51b0e31f…`,
base.py `9e4dc629…`, test_fix.py `79ec2ea7…`, build_manifest.py
`0ad446ef…`, MANIFEST-v5.json
`66a83b08e5ea828bc3ba10a0da88aaf1ed921f7964e090f7cfe4421fbdb5f064`.
Hash coverage: all run9 source files above (untracked/generated included
by explicit list; __pycache__ excluded as regenerable bytecode).

## Verification evidence
- test_fix.py 27/27 pass: gate exemplars 16/16 own family (synthetic),
  bark/layered + bass vetoes, NaN=>UNKNOWN, conf cap, NLL temperature,
  balance direction/sentinel/coverage split, onset interpolation,
  padding spans/IoU, filter gain floor + corrected metric, cross-surface
  kept 2/5 tightened, ablation donors cross-family, ear UNKNOWN cap,
  128 unique invented variants + flow flag, confusion cells, inseparable.
- Manifest arithmetic mechanically checked in build_manifest.py:
  floors slack 80; surface/forbidden-legal zero slack; UNKNOWN total binds.
- Seed gate verified: `python3 programme.py` exits STOP, no draw.
- Repos untouched: git-status hashes `57f1588a…` (main) and `fc990a7a…`
  (connections-clean), identical to stress-test baseline.

## Interpretations needing owner approval (in manifest)
I9 threshold derivation timing; I10 confidence cap 0.89; I11 balance
coverage reading; I12 planted full-bundle form; I13 invented movement
in trace picture; I14 ear protocol owner-names-first repair.

## Exact next gate
Owner approves manifest hash `66a83b08…`, then gives seed (plain why in
STATUS.md). Then probe with admission locks; holdout unspent on probe fail.
