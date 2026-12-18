# Weaker-floor amendment stress test (separate adversarial pass)

Proposal tested: threshold 10th -> 5th percentile of evidence(fam)
over ALL train cases; B budget truth-struck <=1/128, empty <=1/128;
holdout truth-struck <=2/256, empty <=4/256; floor-keep candidate
>= no-floor-2 OR loss<=4 with high-confidence-miss reduction>=loss;
activity wrong strikes >=64 and >=truth+32; other bars unchanged;
floor fail = overall NOT PASS unchanged. Owner ruling 2026-12-17:
weaker floor, safer truth.

Verdict as proposed: DO NOT CONFIRM. Score 28/60 (truth safety 7/10,
budget arithmetic 5/10, inert/keep 3/10, gaming 4/10, percentile
stability 5/10, label honesty 4/10). Mechanism direction sound:
for fixed evidence/predicates/active set, 5th-percentile strikes are
a subset of 10th-percentile strikes, so truth is pointwise safer.
Surrounding bars failed review; must-changes M1-M8 below amended
into the manifest before rehash.

## Must-changes and disposition

- M1 Freeze quantile estimator, strict </<=, tie/saturation handling,
  subset-guarantee scope. AMENDED: order statistic rank
  ceil(0.05*n) ascending, strike iff evidence < threshold strict,
  ties at threshold never struck, saturation atom named (removal may
  collapse toward 0, activity floor catches), subset guarantee only
  for same evidence/predicates/active set.
- M2 Define budget stages; per-family trigger vs bar; empty/truth
  floor-only vs jurisdiction-inclusive; empty implied by truth bar
  is diagnostic, not independent safety. AMENDED: per-family >1/8
  is pre-disable disable trigger only; B budget floor-only; empty
  reported diagnostic implied by truth count; holdout truth/empty
  jointly jurisdiction+floor, empty diagnostic beside truth bar.
- M3 Deterministic disable rule, no discretionary disabling to meet
  total, pre-disable headline. AMENDED: only per-family >1/8 or
  zero-predicate families disable-eligible, cap <=2, post-disable
  truth >1/128 = floor FAIL, pre-disable truth/empty/per-family
  headline beside post-disable.
- M4 Inert clause truth+32 vacuous under truth<=2; rename 64-strike
  test activity floor or count value-bearing strikes. AMENDED:
  truth+32 removed; >=64 wrong strikes renamed activity floor
  (not switched off, benefit NOT ESTABLISHED by activity alone);
  struck comparator top-3 count and struck posterior mass reported.
- M5 Keep rule tolerance not benefit; UNKNOWN conversion launders
  high-conf reduction; report discordant/truth-struck-comparator-
  correct/struck-argmax/UNKNOWN delta. AMENDED: high-conf reduction
  net of UNKNOWN increase must cover loss; reports named; pass with
  candidate <= no-floor labelled floor tolerated, benefit NOT
  ESTABLISHED; benefit label only if candidate > no-floor.
- M6 Numeric very-weak label everywhere; update all duplicate
  fields; grep-verify no old numbers survive. AMENDED: expected
  removal ~4% UNKNOWN extrapolated, mean allowed ~15.4/16, active
  14-16/16 in SF-I1/SF-I3/pass_meaning/verdict; all copies updated.
- M7 Record researcher degrees; state burned B recomputed or not at
  5th percentile. AMENDED: degrees added; burned B NOT recomputed
  at 5th percentile, removal exact UNKNOWN.
- M8 Predeclare attainability paradox: safer floor may fail halved
  budget where stronger floor passed old (deep-tail strikes); that
  is floor FAIL = overall NOT PASS, no post-hoc percentile/bar
  change. AMENDED verbatim in manifest.

## Named bounds kept

- Halving threshold does not halve truth strikes; deep-tail truth
  evidence may sit below both percentiles. Budget is a sample
  count, not a rate guarantee (burned 0/128 rule-of-three ~2.3%
  upper on B-like data; holdout extrapolation voids transfer).
- Train truth 64/family (128 hard families 2,4,7,12); threshold is
  5% of all train case-family evaluations, not 5% of truths;
  in-sample evidence bias direction: fewer fresh strikes, removal
  below ~4% guess possible. Stem correlation lowers effective n.
- Winner's curse: B-selected active families overstate holdout
  safety; zero-predicate families consume disable cap (attainability
  cost named, unchanged this amendment).
- Activity guaranteed by construction on train-like data; random
  strikes count as activity. Keep pass can certify tolerance only.
