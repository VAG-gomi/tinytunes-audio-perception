# CFAR Stream/Event Ledger — STATUS (2026-12-19)

## Verdict

**Stage 0a FAIL — freeze REFUSED — stage 0b NOT spent. No rescue.**

Owner confirmed card v2: implement stage 0a/0b shadow incl. two new
measurement ministries, stop at 0b verdict, all bars must pass.
The card's power rule binds before 0b: joint all-pass probability at
0a targets must be ≥50% before freezing. Measured joint = 0.000, so
the runner refused the freeze and 0b was not spent. Spending 0b on a
design already failing 0a bars would burn the confirmation seed for a
predetermined FAIL. No stage-1, no gate entry, no claim upgrade.

An earlier freeze by a previous agent (joint 0.0, seed partially
exposed in a log) was aborted and archived in `aborted-freeze-1/`;
its numbers are not a verdict and must not be rerun or reported.

## What was built (shadow only, INFERRED)

- Ministry 1: per-band slice energies (31.25 ms × 8 log bands
  50–8000 Hz, power domain) — CFAR detection plane.
- Ministry 2: formant-track + syllable-nucleus per stream
  (F1/F2 trajectory, nucleus detector).
- OS-CFAR per band (time reference 16/side, guard 2/side, rank
  24/32; CA comparator; ROC variant selection in 0a).
- Harmonic stream tracker (matching pursuit + coherence), percussive
  period-grid track, soft event assignment with RESIDUAL, lifecycle
  tentative/confirmed/coasted, energy accounting with double-claim
  measure, crossing identity with identity-UNKNOWN.
- Posterior arbiter head (count + label presence) fitted on 0a mix
  only, frozen design; stream list adjusted to posterior count.
  Labels remain stream-derived.
- No whole-clip texture name is emitted. Shadow follows body;
  gate/UNKNOWN wins; Ledger enters no gate.

## Stage 0a measured (1,348 clips, seed 20261218, generator A)

Bars: 44/57 pass. Failures (all must pass — FAIL stands):

| bar | value | threshold |
|---|---|---|
| count_exact_stratum_3 | 0.734 | ≥0.75 |
| count_exact_stratum_4 | 0.734 | ≥0.75 |
| detection_overall | 0.796 | ≥0.90 |
| detection_snr_10db | 0.888 | ≥0.90 |
| detection_snr_15db | 0.947 | ≥0.95 |
| false_confirmed_per_min_pad_bg | 5.16 | ≤1.0 |
| buried_second_-6db | 0.660 | ≥0.85 |
| buried_second_-12db | 0.580 | ≥0.70 |
| brier_improvement_vs_base | 0.079 | ≥0.20, CI excl. 0 |
| count_interval_coverage_upper | 0.972 | ≤0.95 |
| representation_synthetic | 0.875 | ≥0.90 |
| representation_mismatch_alt_synthesis | 0.625 | ≥0.80 |
| sham_codec_mp3 | 0.750 | ≥0.80 |
| sham_time_reverse | 0.688 | ≥0.80 |

Passing highlights (bounded, in-sample 0a): count_exact_mix 0.850,
count strata 0/1/2 = 1.000/0.938/0.844, error>1 0.013, SNR 6 dB
detection 0.884, ledger macro-F1 0.900, compute 0.031× real-time.
Arbiter/label/confidence fits are in-sample on 0a; 0a numbers are
development evidence, never proof.

## Validity bounds (not established)

- Real-stem mismatch family absent: card verdict for that
  denominator is NOT ESTABLISHED; alt-synthesis is not a substitute.
- CFAR alarms feed residual/hit events; streams come mainly from the
  harmonic tracker + arbiter. JPDA, STA/LTA+AIC phase/coda, and a
  separate continuity detector are incomplete.
- Energy identity is a partition; double-claim is measured but
  per-band identity is not independently barred.
- Baselines are asymmetric in places; sensitivity inventory covers
  named params only, not every hardcoded threshold.
- Linguistics: generator-matched centroids, no Bangla material,
  transform bars pooled. Synthetic fills no real denominator.
- Proof labels unchanged: tuned-on-known / calibrated-on-fixtures
  where calibration ran; producer confidence uncalibrated.
  Published TinyTunes v0.28.2.0 unchanged. Texture FAIL 28/160 and
  ear-incomplete stand. CORA waits.

## Next (needs owner ruling, not authorized here)

1. Detection/buried-second redesign (event emission without
   pad-background false alarms) + representation/linguistics repair,
   then fresh 0a; freeze only at joint ≥50%, then one fresh 0b.
2. Or re-card: real stems, CFAR role, baselines, sensitivity scope.
3. Stage 1 (burned-real diagnosis) only after a 0b verdict and
   separate owner confirm.
