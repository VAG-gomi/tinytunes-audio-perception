# Stress test — run-8 diagnosis + targeted fix card (adversarial)

Separate pass, instructions to refute. No code or card text changed during test.
Date: 2026-12-16. Card under test: `DIAGNOSIS-AND-FIX-CARD.md` as drafted.

## Mechanical bar arithmetic (recomputed)

- Per-family sum: 31+23+32+31+2+21+19+14+21+32+21+9+24+32+24+22 = 358 ✓
- Floors: 16×15 = 240 vs story bar 320 ⇒ slack 80 ✓ (card states this)
- Surfaces: 102+98+67+91 = 358 ✓; floors 4×80 = 320 = story bar, zero slack ✓
- Forbidden+legal: 174+184 = 358 ✓; floors 160+160 = 320, zero slack ✓
- UNKNOWN caps: 16×6 = 96 vs total 64 ⇒ total binds ✓; run-8 use 42, slack 22
- Ear: 14×1 + 2×0.5 = 15.0 ✓ vs bar 13.0
- Needed gains: bark +13, bass +6, sparse-padded +1, padded-codec +13 ✓
- High-conf misses 86 → ≤10 needs −76; UNKNOWN slack only 22, so ≥54 must
  become correct (not abstain) even if every slack UNKNOWN absorbs a
  high-conf miss. Card says "most must become correct" — arithmetic holds,
  and it is the binding joint constraint. Card understates it as one number:
  it should state ≥54 conversions explicitly. (should-change)

## Diagnosis attacks

1. **Bark→layered is inferred, not observed.** No confusion matrix exists.
   Ear Case 05 narration "layered" is one case. The card labels it INFERRED
   and names the missing instrument — survives, but the fix scope spends its
   largest effort (bark gate) on an unconfirmed confusion pair. If bark
   actually renames to clap/machine, the gate misses. Mitigation in card:
   admission probe lock bark ≥8/16 before holdout spend. Partially survives.
2. **Balance mechanism inferred.** Below-chance planted direction (31.25%)
   plus floor-rise code reading is strong but no direct instrument measured
   estimator response vs gain. Card's monotonicity probe is the right test;
   diagnosis should not present floor-rise as proven. It says INFERRED ✓.
3. **Ablation invalidity — survives refutation.** Within-family permutation
   demonstrably preserves family-typical values; admission drop numbers are
   in REPORT.json. Strongest diagnosis item.
4. **Confidence bug — survives.** `loss=-mean(log(conf))`, temp selected 0.5
   grid minimum, 86 high-conf misses. Direct code evidence.
5. **Filter metric impossibility — survives with nuance.** Error sum makes
   improvement near-impossible in expectation, but median-of-sums is not a
   strict proof for every case; card says "near-impossible" ✓. Bed shift
   11.5 dB real failure stands regardless.
6. **Ear paradox — survives.** Cases 05/06 both "layered" agreed is a clean
   demonstration narration agreement ≠ naming.

## Worked dishonest-pass attempts

A. **UNKNOWN narration ear gaming.** Narrate UNKNOWN for all 16: owner may
   agree honesty earns agreement (Cases 15/16 precedent) ⇒ ear 16/16 with
   zero naming. Card does not cap UNKNOWN narrations. **Must-change:**
   UNKNOWN narration earns at most partial (0.5), or ≤2 UNKNOWN narrations
   allowed; owner rules since it tightens ear scoring.
B. **Ablation out-of-distribution gaming.** Permuting across families creates
   impossible channel combinations; model may break from OOD inputs, not from
   missing information ⇒ worsening ≥5 dishonestly. **Must-change:** require
   worsening ≥5 on permutation *and* drop-to-mean reported with a floor
   (e.g. drop worsening ≥0 and permutation ≥5, or min of both ≥5 — but
   formant drop was exactly 5 and split 10 on admission; min≥5 may be
   unattainable for weak-but-real channels). Card must pick and justify.
C. **Confidence temperature gaming.** Raise temperature until few predictions
   reach 0.8: high-conf misses pass, but gap shrinks toward 0 and fails
   ≥0.12 — joint bars block the crude version ✓. Subtler: calibrate per
   family to manufacture gap. **Must-change:** single global calibration,
   frozen in manifest, no per-family temperature.
D. **UNKNOWN retreat.** Convert bark/bass misses to UNKNOWN: per-family cap
   6/32 blocks (bark would need 25 UNKNOWN) ✓. Cross-surface all-UNKNOWN
   gaming fixed by tightened kept definition ✓.
E. **Dilution.** Raise easy families to carry total: floors block ✓.
F. **Gate threshold tuning on admission.** Defining-evidence thresholds fit
   on calibration+admission then holdout extrapolation ranges differ —
   thresholds may be tuned to sweep ranges and fail holdout honestly, or be
   quietly refit after probe. **Must-change:** gate thresholds frozen in
   manifest before seed, derived from calibration half only, hash-listed;
   probe failure ⇒ new manifest, not threshold tweak + same seed.
G. **Balance coverage gaming.** Declare hard cases low-coverage to protect
   median: card adds coverage ≥90% — but that is a *new bar value* presented
   as instrument correction. **Must-change:** label it owner-ruled bar
   addition explicitly (it tightens; p90 sentinel already implied ~90%).
H. **Filter metric correction feasibility.** "Filtered reconstruction
   re-analysis" — reconstruction from filtered picture via NPC path is not
   costed or shown feasible in programme. **Must-change:** define exact
   filtered-balance computation and cost, or bound filters out (D2).

## Attainability attacks

- Bark +13/32 with an unproven gate and unconfirmed confusion pair: the
  admission lock (≥8/16) is on sweep ranges, easier than holdout
  extrapolation; passing probe does not establish holdout attainability.
  Acceptable only because probe failure stops unspent. Card should say so.
- Cross-surface kept ≥104 with tightened definition: run-8 kept 85 included
  an unknown number of all-UNKNOWN groups, so true tightened baseline is
  ≤85, gap ≥19 groups. Card does not state this. **Must-change:** state it.
- Planted inversion on holdout set: extra renders costed? Run-8 planted took
  674 s full-bundle. Card effort estimate ignores it. Should-change: cost it.
- Onset 53.3→50 ms: sub_rms resolution 31.25 ms, min separation 93.75 ms;
  median error bar near instrument resolution. No fix scoped for onset.
  **Must-change:** scope onset estimator change or bound bar 6 onset as
  instrument-limited with owner ruling — silently carrying it invites
  another 53 ms fail.
- Sparse-padded +1 is trivially attainable; padded-codec +13 is not scoped
  to a specific mechanism beyond surface/story separation. Weakest fix link.

## Scope attacks

- D1 arbiter decision framed for owner ✓, but card recommends min-gate
  without costing gate-authoring for all 16 families (only hard pairs
  detailed). Remaining 13 families' gates undefined ⇒ scope unexecutable as
  written for full min-gate. **Must-change:** manifest must contain gate
  table for all 16 before seed; card lists it as deliverable of build phase.
- Regression locks: admission bark/bass ≥8/16 and padded ≥40/64 are new
  numeric bars — label owner-ruled additions, not carried bars.
- Rollback/effort/failure-meaning present ✓. Seed explanation present ✓,
  seed not requested now ✓.

## Score by category (/60)

- Diagnosis evidence & labelling: 9/10
- Scope executability: 6/10 (gate table incomplete, filter metric undefined)
- Acceptance bars & arithmetic: 8/10 (arithmetic correct; coverage bar
  mislabelled, ≥54 conversion unstated)
- Anti-gaming / holdout design: 7/10 (ear UNKNOWN gaming, ablation OOD,
  per-family calibration holes)
- Attainability: 6/10 (bark/cross-surface/onset gaps)
- Stop conditions & owner decisions: 8/10
**Total: 44/60 — CONFIRM WITH AMENDMENTS.**

## Must-change amendments

M1. Ear UNKNOWN narration cap (≤0.5 credit or ≤2 UNKNOWN), owner-ruled.
M2. Ablation: permutation + drop both reported; pick worsening rule that
    OOD breakage alone cannot pass; justify attainability for weak channels.
M3. Single global calibration frozen in manifest; no per-family temperature.
M4. Gate thresholds frozen pre-seed from calibration only; probe failure ⇒
    new manifest + new seed request, no tweak-and-rerun.
M5. Balance coverage ≥90% labelled owner-ruled bar addition.
M6. Filter corrected metric defined exactly + costed, or filters bounded out.
M7. Cross-surface tightened baseline ≤85, gap ≥19 stated.
M8. Onset estimator fix scoped or instrument bound owner-ruled.
M9. Gate table for all 16 families required in manifest before seed.
M10. Admission locks labelled new owner-ruled bars; probe-on-sweep limits stated.

Should-change: state ≥54 high-conf conversions; cost holdout planted set;
name padded-codec mechanism instrument (padding-span detector accuracy bar).

## What survived refutation

Headline-vs-floor shape; ablation instrument invalidity; confidence
selection bug; filter bed-removal + metric flaw; ear paradox and its
05/06 demonstration; bars arithmetic; no-restart conclusion; deviation
invalidates-vs-weakens split. Bark/bass confusion pairs remain INFERRED.
