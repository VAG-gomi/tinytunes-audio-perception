# Symbolic v2 stage 1 report — sweep probe NO-GO, holdout unspent

**Date:** 2026-12-15. **Owner approval:** manifest + interpretations
I1–I4 approved, seed **21** locked, no redraw. Manifest SHA-256
`8c174acb5e14d6a8e95829ab1c60d7795890ae69dae3196d7906d484ed2553ca`;
design `3471e0c3…`. Sweep 64 generated from manifest+21; **holdout
never generated or scored** (no holdout files exist). Repo untouched:
HEAD `fdf622f…`, weighted comparator diff `c3793154…` preserved;
FIX3 manifest `f29caa1b…` unchanged. No tuning on holdout; no
rule/anchor/cost change after sweep scoring.

## Verdict first

**Probe FAIL / NO-GO for stage 2 as written.** Symbolic texture
**13/64**, weighted **21/64** on identical sweep material. Spending
the sealed holdout on this implementation would burn it to confirm a
sweep failure. Per design §7.3, any rule/anchor/cost change now is a
new bible version + new manifest + new owner seed; this sweep is
burned and must not be silently reused for tuning-then-retest.

## Calibration audit (before sweep, disjoint material)

NEW measurements built in `measurements.py`: formant-track excursion
(L4) and independence — energy-weighted band-envelope decorrelation +
separate band onsets (L8). Disjoint synthetic calibration
(`calibration-results.json` `9d443910…`): moving-formant voice
formant atom 0.64 vs static hum 0.00; voice+independent bed
independence 1.00 vs single bark-like 0.00; two independent trains
1.00 vs single bass repeater 0.07. All three pre-stated separation
checks pass. SPACE = UNKNOWN throughout (mono suite, L9 bounded,
never spent). Deviation named: trajectory atom was tightened after
calibration (continuous-moving-step fraction, mechanism: harmonic
switching is not a sweep) before any sweep fixture existed;
calibration checks do not cover trajectory.

## Sweep numbers vs holdout bars (probe reference, same denominators)

| Bar (design §7.4) | Sweep result | Probe |
|---|---:|---|
| 1 texture ≥48/64 and ≥weighted−6 | symbolic 13/64, weighted 21/64 (13 ≥ 15 false) | FAIL |
| 2 forbidden targets ≥24/28, legal kept | 15/28 | FAIL |
| 3 legal neighbours ≥20/24 | 16/24 | FAIL |
| 4 residue symbolic < weighted | 0.4396 < 0.7786 | PASS |
| 5 confidence gap ≥0.10; hi-conf misses ≤2; zero ≥0.90; ECE ≤0.15 | gap 0.0174; 0; 0; ECE 0.0119 (in-sample) | FAIL (gap) |
| 6 zero identity; mixed ≤16/64 | 0 identity; mixed 0, tied sets 8 | PASS |
| 7 no per-case exceptions | none used | PASS |

Confidence calibration mapping fitted on sweep only, frozen and
hashed (`calibration-mapping.json` `4bc01bdf…`, Platt a=2.135,
b=−2.782, strain cap ≤0.74 after calibration). Mean match confidence
0.217 vs miss 0.200 — calibrated probabilities are honest about being
mostly wrong; they do not separate right from wrong.

Sealed artefacts: truth `sweep-truth.json` `7befcec1…` hashed before
predictions; predictions `sweep-predictions.json` `35c4783a…` sealed
before truth comparison; results `sweep-results.json` `32f5e534…`;
fixtures `sweep/` 64 float WAVs. Code: `generator.py`,
`measurements.py`, `symbolic_v2.py`, `calibration.py`,
`run_stage1.py`, `test_symbolic_v2.py` (3 law/grammar tests pass).

## Per-family texture (symbolic / weighted, of 4)

bark 2/0 · true-layered 0/3 · machine-hum 1/0 · true-voice 3/0 ·
padded-sparse 3/0 · sparse-room 0/3 · event-bed 1/1 · chirp 0/0 ·
percussive 0/0 · stepped 0/2 · motor-jitter 0/4 (weighted bass-body
acceptable) · pad 1/0 · bass-repeater 1/4 · two-bodies 1/1 ·
noise-bed 0/3 · hf-pair 0/0.

## Diagnosis (mechanisms, not patches)

1. **Voice still absorbs.** Voice-like won 31/64. Specificity credit
   did not stop it: breath/pitch-variability/syllabic/coherence
   permitted atoms each earn 0.5-specificity credit, while required
   formant/phrase absence is strained only at 0.25/0.5 specificity —
   permission still pays more than requirement costs. M1 as
   implemented is too weak; this is a grammar/accounting defect.
2. **Atoms overfire on generated scenes.** Mean strengths:
   pitched_body 0.80, sustain 0.83, continuous_bed 0.80, event_train
   0.64 across all families — the generator's harmonic bodies and
   room tones make most scenes look pitched/sustained/bedded, and
   several atoms (phrase 0.15, discrete_decay 0.16, event_bed 0.02,
   trajectory 0.09, hf_body 0.05) barely fire where required.
   Measurement–generator mismatch is itself a finding; which side is
   wrong is UNKNOWN without fresh material.
3. **Weighted comparator also weak (21/64)** under pre-stated
   acceptable sets — these synthetic scenes are not the weighted
   namer's fixture world. Neither system earns a claim here.
4. Residue bar passing while texture fails repeats the v1 warning in
   weaker form: lower residue ≠ right cause.

## Gate

Stopped at owner stage-1 gate. Options: (a) stop symbolic v2 as
written, holdout unspent and discarded with the version; (b) new
bible version (v3 accounting/measurement redesign) + new manifest +
new seed, sweep burned; (c) override and spend holdout anyway —
not recommended, it can only confirm failure and burns the material.
FIX3 and CORA unchanged; no naming claim earned.
