# FIX2 stage 1 — confidence-signal probe (sweep only, seed 54)

Date: 2026-12-15. Owner manifest approval ("I approved") and seed
54 ("I pick 54") recorded before draw. **Stopped at owner stage-1
approval gate.** No product code edited, no tuning beyond this
offline probe, holdout slots never drawn/generated/scored/inspected.

## Hashes verified before draw

- Card `FIX2-TASK-CARD.md` amended v2:
  `8c14070b0d9458a834dcc4d2bfb9aacc19084aa5860efb54d50b997f34c0b852`
- `fix2/MANIFEST.json`:
  `8649a8fa4393fe8d892c97a40b1726612666c5459b85c8da8e0e7896f716443e`
- `fix2/GENERATOR-SPEC.md`:
  `638258c172883279b15c3ddf1987d84380b1c3c95765a8e39367232cd7e0b347`
- Drawn sweep parameters (48 slots, seed derivation
  sha256(manifest‖54‖family‖sweep‖slot‖draw_index), mechanism
  drawn first): `23d52eeee780e95d8c52676bc3ad2be43c22bf2cd5f55791418e307284e691f3`
- Probe tooling `fix2/stage1_probe.py`:
  `a5ac4479ea2eeb3c0400aee086bf9fc8033c4d9c0763a2506b66b0e2abf5c8a2`
- Machine-readable results `fix2/stage1-results.json`:
  `5f2d33fd02e58edfb3ddea1b0eda45b67eadc7f75e86c6a65eb28a3006029051`
- Uncommitted v2 implementation preserved: HEAD `fdf622f`,
  4 modified files (+1167/−443), 5 untracked, unchanged by stage 1.
- Exclusions: **none** (no peak/RMS/NaN technical failures);
  denominators 48 sweep intact.

## Verdict: GO (probe gate a)

Fresh sweep misses = 7 (≥3), so gate (a) applies; LOFO not used.

| Signal | Matches | Misses | Mean match | Mean miss | Gap | Max miss | High-conf misses | Matches ≥0.75 | Clamp share | Floor share |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Current v2 confidence | 41/48 | 7 | 0.932 | 0.856 | 0.077 | 0.95 | 7/7 | 40/41 | 90.2% | 0% |
| Candidate (offline) | 41/48 | 7 | 0.828 | 0.614 | **0.214** | **0.70** | **0/7** | 33/41 | **19.5%** | **7.3%** |

Gate (a) required: every miss ≤0.70 ✓, gap ≥0.15 ✓ (0.214),
mean match ≥0.70 ✓, ≥half matches ≥0.75 ✓ (33/41),
distribution bar 18 on sweep ✓ (clamp ≤50%, floor ≤25%).
Current v2 confidence fails the same gate on every term except
match floors — the de-saturation need is measured, not assumed.

Candidate evaluated offline only (no code edit):
`clamp(0.05 + 0.70·winner_score + 0.65·margin, 0.60, 0.95)`,
near-tie cap 0.60, existing caps C1–C6 retained, plus two new
counter-evidence terms inside the ≤8 budget:

- **N1** sparse winner + onset_regularity >0.60 +
  syllabic_share >0.40 → cap 0.70. Fired 0× on fresh sweep
  (slow claps already win percussive); retained for holdout
  failure zone, unproven by this sweep.
- **N2** percussive winner + pitch_presence >0.70 +
  partial_frac >0.80 → cap 0.70. Fired 2×: tonal chirp miss
  (capped) and one pitched-call match.

Coefficients grid-swept in 0.05 steps on sweep only,
feasible-first then max gap. Sensitivity: neighbouring
coefficients (0.05,0.65,0.65), (0.05,0.70,0.60),
(0.10,0.65,0.60), (0.15,0.60,0.50) also pass gate (a) —
feasible region, not a single fitted point. Miss confidences
under candidate: six at 0.60 floor, one at 0.70; separation is
earned mainly by pricing weak winner score/margin, not by caps.

## Sweep labels per family (current v2 naming, unchanged)

| Family | Sweep |
|---|---:|
| pitched_calls | 3/4 |
| drum_hits | **1/4** |
| motor_hum | 4/4 |
| sustained_voice | 4/4 |
| rumble | 4/4 |
| tonal_high | 3/4 |
| noise_pops | 4/4 |
| clap_trains | **2/4** |
| padded_noise | 4/4 |
| true_sparse | 4/4 |
| quiet_eventful_noise | 4/4 |
| true_mixed | 4/4 |
| **Total** | **41/48** |

Misses: drum pitched-decay ×3 → dense bass-heavy (bass
0.60–0.64 over percussive 0.51–0.57, fast rate 5.1–5.8/s
extrapolation); clap boom ×2 → noise-like (noise 0.65/0.67
over percussive 0.60/0.58); pitched bark/caw ×1 → tonal
layered (0.83, candidate conf 0.70); tonal chirp ×1 →
percussive (0.52, N2-capped).

## Clap sub-shapes

- Slow-regular 2/2 percussive (onset 2.56/2.84 drawn, regularity
  0.61/0.97, margin 0.33/0.32 over sparse). Sweep range does
  not test the 1.4–1.8/s failure zone; that is holdout-only by
  design, N1 unproven there.
- Boom/crackle 0/2, both noise-like over percussive runner-up.
  Measured env_cv 0.91/0.80 — **below** the generator-spec sweep
  target 1.0–1.3 (target miss reported, not excluded, per spec).
  Stage 2 clap stop bar is sweep ≥3/4 with ≥1/2 per sub-shape:
  currently 2/4, boom repair is the stage-2 work, inside
  sparse/percussive/noise terms only.

## Deviations / bounds named

- Burned-24/pilot candidate regression not rerun in stage 1
  (parent scope: sweep probe only); card regression bars remain
  stage-2 checks after each accepted change. Candidate is not
  yet checked against burned/pilot/Kun/Weight.
- Boom mechanism value logged is the drawn slow-regular onset
  value, not applied to boom shape (boom mechanism is env_cv
  target); env_cv target missed as above.
- Mechanism value applied as recipe override per generator spec
  (e.g. pitched call duration for all shapes incl. bark/caw;
  tonal carrier for all tonal shapes; true_mixed layered
  bass_f = pad_base/4). Secondary parameters keep v2 ranges.
- Label risk carried to stage 2: drum_hits 1/4 sweep — repair
  must come from percussive terms (bass weights frozen) or be
  reported as a bound; fresh family bar is ≥7/8 incl. holdout.

## What owner approval unlocks

Stage 2 only: clap contest + confidence formula edits swept on
fresh sweep variants, regression checked after each accepted
change, stage-2 stop bars as carded. Holdout remains sealed
until stage 4 scoring once. Proof state stays `tuned-on-known` /
`calibrated-on-fixtures`; fresh blind test and CORA still wait.
