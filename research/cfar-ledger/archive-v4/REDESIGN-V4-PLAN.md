# CFAR Ledger v4 — dense-mix discrimination + sham invariance (2026-12-19)

Owner ruling: further dense-mix discrimination. Dev seeds only
(20261218 burned + 777001 tuning). Fresh seed 20261221 remains
predeclared/unburned; run ONE fresh 0a only if dev all bars pass
with margin AND dev joint bootstrap >=0.50 plausible; freeze only
if fresh all bars pass AND joint>=0.50; 0b only if freeze earned.
Bars/thresholds unchanged, no rescue, no tuning on burned fresh
20261220. Backup staging prepared; push only with owner approval
on the approval card (not assumed).

## Binding v3 dev failures (48/59, joint 0.000)
count mix 0.770>=0.85; strata 3/4 0.513/0.588>=0.75; crossing
distinct 0.833>=0.85, unknown-unidentifiable 0.767>=0.90; nucleus
mismatch 0.763>=0.80; transform f0_up 0.800>=0.90; sham clipping
0.719, octave 0.781, reverb 0.656, time_reverse 0.688 (all >=0.80).

## Approach
1. Diagnose from dev cache: count confusion direction by stratum,
   matched vs ghost existence-logit overlap in count 3/4, oracle
   pool/subset ceilings, missing/extra stream types.
2. Dense discrimination: contextual candidate features (relative
   rank, nearest-neighbour f0 distance, overlap/envelope sharing
   with stronger candidates, unique-energy share) and/or subset
   scoring changes, fitted dev-only, cross-seed checked both ways.
   Revert on tuning evidence if wash/coda/buried/exact-label regress.
3. Sham invariance: remove direction-sensitive features
   (absolute onset, attack vs release asymmetry), stronger matched
   augmentation (all kinds, multiple strengths), canonicalization
   where mechanism-justified. Paired sham flip decomposition is
   the dev measurand; no sham-specific threshold hacks.
4. Crossing/nucleus/f0_up: bounded mechanism fixes only if they
   do not trade against count/sham bars.
5. Full dev eval (seed 777001, 59 bars + joint) only after offline
   dev proxies improve; tests must pass; STATUS updated with
   verdict either way. Fresh seed refused unless gate above met.

Bounds: real-stem mismatch NOT ESTABLISHED; proof
tuned-on-known/calibrated-on-fixtures; producer confidence
uncalibrated; texture FAIL 28/160, ear incomplete; published
v0.28.2.0 unchanged; CORA waits; shadow only, no gate entry.
