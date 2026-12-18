# Story-fix manifest stage report (B+D very weak floor, weaker amendment)

Manifest only. No training, draw, download, or implementation beyond
skeleton. Stopped at owner hash approval + seed.

**Manifest SHA-256:** `1f68f6def9dcc7905cf83faf6f2075af5e1cca2ae27b92568a4bc652a40c819e`
(supersedes `4af19ac9…`; reproducible rebuild verified twice,
byte-identical; smoke PASS; programme skeleton STOP exit 2 without
approved hash + seed + implement authorization, and skeleton-only
STOP even with all three)

Owner ruling 2026-12-17: weaker floor, safer truth. Amendment
stress separate pass 28/60 DO NOT CONFIRM AS PROPOSED
(`WEAKER-FLOOR-STRESS-TEST.md`); must-changes M1–M8 amended into
manifest before rehash.

## Old → new floor rules

- Threshold: 10th → **5th percentile** of evidence(fam) over ALL
  train cases; estimator frozen order statistic rank ceil(0.05·n)
  n=1280, strike iff evidence < threshold strict, ties never
  struck, saturation atom named. Expected wrong-option removal
  ~8% → **~4% UNKNOWN extrapolated**, mean allowed ~15.4/16,
  active 14–16/16, labelled **very weak**. Burned B not recomputed
  at 5th; subset guarantee same evidence/predicates/active set.
- B budget floor-only: truth-struck ≤2/128 → **≤1/128**; empty
  ≤1/128 diagnostic implied by truth count, not independent
  safety; per-family >1/8 is pre-disable trigger only.
- Disable deterministic: only trigger (>1/8) or zero-predicate
  families, cap ≤2, no discretionary disabling to meet total,
  pre-disable headline, post-disable truth ≤1/128.
- Holdout floor bars: truth-struck ≤4/256 → **≤2/256** (≤1/16 per
  family, jointly jurisdiction+floor); empty ≤8/256 → **≤4/256**
  diagnostic implied.
- Keep/inert reconciled: candidate ≥ no-floor−4 → **−2**, or
  loss ≤8 → **≤4** with high-confidence-miss reduction **net of
  UNKNOWN increase** ≥ loss; inert wrong ≥8/truth+4 →
  **activity floor wrong strikes ≥64** (not switched off; benefit
  NOT ESTABLISHED by activity). Keep pass candidate ≤ no-floor
  labelled floor tolerated, benefit NOT ESTABLISHED; benefit only
  candidate > no-floor. Discordant, truth-struck-comparator-correct,
  struck-argmax/top-3/posterior-mass, UNKNOWN delta reported.
- Floor fail = overall NOT PASS unchanged. Attainability paradox
  predeclared: safer floor may fail halved budget where stronger
  passed old (deep-tail strikes); no post-hoc percentile/bar change.
- All non-floor bars/families/surfaces/mixtures/layout verbatim
  seed-62 lowered stage-1, asserted in builder. Cases 2,448,
  ear 16 owner-names-first MP3 101% + limiter no EQ.

## Runtime

Unchanged: implementation 30–60 min separate authorization;
producer ~33 min; total run estimate 1–1.5 h, not promise; 4 h
cap stop-and-report.

## Interpretations SF-I1–SF-I11

In MANIFEST.json: SF-I1 very-weak exact rule, SF-I3 deterministic
PARTIAL, SF-I8 floor-bars-only tightening, SF-I11 paradox/labels
amended/new; SF-I2, I4–I7, I9–I10 unchanged in substance.

## Next gate

Owner approves hash `1f68f6de…` + SF-I1–SF-I11, gives ONE fresh
seed (after hash so draw cannot suit method; draws fresh
train/calibration/admission/holdout/ear), then separate
implement-and-run authorization. Proof `tuned-on-known`; repo
v0.28.2.0 unchanged; music/words/real/CORA wait.
