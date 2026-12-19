# CFAR Ledger v5 — conditional-residual subset scoring + reverb robust (2026-12-19)

Owner ruling: conditional-residual subset scoring. Dev seeds only
(20261218 burned + 777001 tuning). Fresh seed 20261221 remains
predeclared/unburned; run ONE fresh 0a only if dev all bars pass
AND dev joint bootstrap >=0.50; freeze only if fresh all bars pass
AND joint>=0.50; 0b only if freeze earned. Bars/thresholds
unchanged, no rescue, no tuning on burned fresh 20261220.
Backup staging prepared; push only with owner approval on the
approval card (not assumed). v4 archived in `archive-v4/`.

## Binding v4 dev failures (45/59, joint 0.000)
count mix 0.793>=0.85; strata 3/4 0.525/0.688>=0.75; buried -6dB
0.813>=0.85; crossing distinct 0.833>=0.85, unknown 0.767>=0.90;
abstention gap 0.241>=0.25; nucleus mismatch 0.763>=0.80; exact
label mismatch 0.763>=0.80; transform f0_up 0.800>=0.90; sham
clipping/codec/reverb/time_reverse 0.781/0.781/0.594/0.719>=0.80.
Diagnosis: tonal-vs-ghost swap; subset score is logit sum + hand
pair penalties — a ghost sharing parent harmonics is not charged
for explaining nothing new, a true tonal stream is not credited
for the spectral energy only it explains.

## Approach
1. Spectral-explanation residual plane (harmonic candidates):
   each candidate claims cells (harmonic frame x log-frequency
   quantized harmonic bin, h=1..8) weighted by clipped
   excess-over-floor dB x harmonic weight. Subset score gains
   `resid_weight * explained_share - overclaim_weight *
   overclaim_share`, explained = union weight of selected cells,
   overclaim = sum claimed - union, shares vs pool-union total.
   Ghost (harmonics subset of parent) adds ~0 explained and full
   overclaim; true stream adds unique explained energy.
   Percussive candidate claims no harmonic cells (neutral here;
   its head/pair penalties unchanged).
2. Existence features += claimed_share, unique_frac (fraction of
   claimed weight no other pool candidate claims).
3. Reverb robustness: second, stronger reverb augmentation
   (channel applied twice) added to dev-fit augmentation;
   residual shares are normalized, so reverb level loss alone
   does not change subset ranking. No sham-specific thresholds.
4. Calibration (dev only): grid over resid/overclaim weights
   jointly with prior/penalty/count-prior weight, same offline
   proxy objective as v4 (mix + exact + sham paired - coda/wash
   penalties); cross-seed falsifier both directions; ablation
   resid_weight=overclaim_weight=0 must be reported (mechanism
   must earn its place, not ride along).
5. Full dev eval (seed 777001, 59 bars + joint) only after
   offline proxies improve; tests must pass; STATUS updated with
   verdict either way. Fresh seed refused unless gate above met.

Bounds: real-stem mismatch NOT ESTABLISHED; proof
tuned-on-known/calibrated-on-fixtures; producer confidence
uncalibrated; texture FAIL 28/160, ear incomplete; published
v0.28.2.0 unchanged; CORA waits; shadow only, no gate entry.

## Independent audit amendments (folded before cache/fit)
- Absolute-evidence floor: shares use denominator
  max(pool_total, resid_total_floor); wash tiny-claim cannot earn
  full bonus. Floor set from dev resid_total distribution.
- Cell weight claimant-independent (observed excess^2 x
  frequency-only rolloff); claims h=1..16 so ghost high harmonics
  are shared with parent, not falsely unique. Frame rule = track
  points only; log-freq bin 36/octave (~1.9%, near existing 1.5%
  coincidence tolerance).
- Missing-harmonic cost feature (odd/fundamental double weight,
  excess<2dB, h<=8): absent expected harmonics are not free.
- claimed_share dropped from existence head (shortcut/double
  count); unique_frac + missing_frac only.
- Offline scorer is the identical subset function (exact union
  from exported resid_cells, same floor); cache schema-versioned
  (.dev_cache_v5.json) with feature-length assertions.
- Calibration objective adds stratum-3/4, buried, and reverb
  bar-shortfall terms; factorial ablation (neither/resid-only/
  over-only/both) reported; cross-seed both directions with
  grid selected inside fit seed.
- Single-reverb augmentation kept; double-reverb is an added
  capped extra, not a replacement.
- Floor value: resid_total_floor=150 from dev distribution
  (seed 777001 sample: wash/babble/rain/silence total 0; mix
  count2 median 580 p10 123; count3 median 572; count4 median
  836; buried median 992). Floor binds only small-pool clips.
