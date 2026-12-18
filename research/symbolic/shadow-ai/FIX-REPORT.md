# Shadow fix order — report (hunt #2 must-fix items)

Date: 2026-12-16. Owner command: fix ALL must-fix items, shadow
workspace only. Body untouched: repo HEAD `fdf622f`, git-status hash
`57f1588a…` identical before/after (pre-existing FIX3 dirty state),
run9 manifest v5 `66a83b08…` unchanged. No seed/draw/holdout, no
training, no promotion, no identity/proof claim. Regression on same 24
known/burned reconstructions = seam evidence, not proof.

## Deviations / bounds first

1. **Echo detector unvalidated, bound not fixed.** Synthetic probes:
   clean pad echo-prominence 1.0 > planted echo 0.75; burst+echo 0.554
   ≈ burst alone 0.548. Periodicity confounds envelope autocorr. Echo
   is reported as a channel only, excluded from demotion. Mini must
   not train on echo channel until a validated detector exists.
2. **Loudness normalisation created 2 new identity hallucinations**
   (ear7 Vehicle horn 0.354, mice4 Vehicle 0.303; both abstained in v0)
   while artefact demotion removed ear13 Ratchet + ear8 Engine.
   Identity hallucinations: v0 4/24 → v1 2/24 (ear7, mice4). Net
   improvement, mechanism trade named: quiet sparse B amplified to
   reference crosses threshold. Not hidden, not threshold-refitted.
3. **No NPC wav for the 24 cases** (ear-package MP3 only): input
   contract declares NPC wav preferred; MP3-vs-wav probe is transcode
   format agreement 24/24, not NPC-wav evidence. Bound stands until
   fresh cases supply NPC wav.
4. **Calibration not fitted.** Temperature machinery + curve reporting
   implemented and toy-validated; T=1.0 placeholder, confidence=None
   in every output. Fitting on regression cases would manufacture
   calibration; real T waits calibration split (H2-12 bound).
5. **Voice still missed 3/3.** Shadow voice is supporting-only now;
   body formant/independence evidence was not supplied for these cases
   (recorded UNKNOWN, not zero), so no voice proposal can form. Root
   of voice miss remains UNKNOWN (hunt H2-11).
6. Interpretations for owner ruling: artefact demotion anchors
   (HF fraction ≥0.40 or tick rate ≥3/s), RMS reference −20 dBFS,
   gain cap ±24 dB, padding floor −60 dB rel. peak, generic/resemblance
   label lists. None fitted to case outcomes; detector anchors
   validated on synthetic probes (`artefact_probe.py`).

## Before / after (same 24 known cases)

| Accounting | v0 | v1 |
|---|---|---|
| Identity proposal | 4/24 (all hallucination) | 2/24 (ear7, mice4; both hallucination) |
| Resemblance proposal | 2/24 (Sine, Alarm) | 2/24 (Synthesizer ear16, Alarm mice3) |
| Generic proposal | 8/24 Music counted as proposal | 0 — 10/24 generic-abstain |
| Abstain UNKNOWN | 11/24 | 8/24 + 10 generic + 2 artefact-demoted = 20/24 UNKNOWN |
| Artefact-demoted identity | — | 2/24 (ear13 Ratchet, ear8 Engine) |
| Voice identity | missed 3/3 | missed 3/3 (supporting-only bound) |
| Hard pairs bark/layered/bass | Music, unseparated | generic-abstain, still unseparated |
| Gain ±6 dB stability | top-1 changed 4/16, 6/16 | proposals stable 48/48 |
| Silence-append 2 s | created 2 proposals | 0 proposal changes |
| Determinism | 24/24 | 24/24 |

Full per-case: `shadow-results-v1.json` (v0 preserved
`shadow-results-v0.json`, code `shadow_v0.py`).

## Per-finding disposition

- **H2-01 artefact channel: FIXED with echo bound.** Tick (5 ms peak
  envelope isolated transients; synthetic 2 Hz train detected 1.75/s,
  clean sine/pad 0/s) + zizz (HF>6 kHz fraction; planted HF 0.178,
  white noise 0.244, clean 0) channels in every output; identity
  demoted at declared extreme anchors (ear13 HF 0.471 demoted).
  Augmentation design for future training (declared, not run):
  artefact-augmented known cases — planted tick trains/echo/HF-zizz at
  graded levels on calibration-split reconstructions, artefact channels
  as negative-evidence inputs, identity target unchanged, so mini
  learns artefact≠identity. Echo excluded until validated.
- **H2-02/13 label mapping + three-way: FIXED.** `label-mapping.json`
  frozen (generic 20, resemblance 31, voice-supporting 22, identity
  448 of 521); Music-only = generic-abstain, never story vote.
- **H2-03/04 aggregation + churn: FIXED.** Mean+max+patch-fraction per
  top-5 label; churn (distinct patch top-1) beside every proposal
  (range 1–9 in v1); per-patch labels never targets (no training).
- **H2-05 calibration: MACHINERY FIXED, FITTING BOUND.** Raw score
  renamed ranking_score, confidence=None; NLL temperature fitter +
  calibration curve implemented, synthetic toy recovers T=3.25 for
  planted T=3. Real fit waits calibration split.
- **H2-06 gain: FIXED.** RMS-normalised −20 dBFS, cap ±24 dB, original
  RMS separate channel; ±6 dB proposals stable 48/48 (v0: 10/32
  top-1 changes). Side effect named in deviation 2.
- **H2-07 padding: FIXED.** Relative-peak trim + padded fraction
  surface feature; incomplete tail patch dropped with coverage
  reported (~0.96–1.00); silence-append changes 0/24 proposals.
- **H2-08 input contract: FIXED with bound.** Declared in code/output:
  NPC wav preferred, ffmpeg 8.1.2, mono downmix, soxr resample to
  16 kHz (recorded per run), patch/tail/loudness/padding rules.
  MP3-vs-wav transcode agreement 24/24; true NPC-wav bound remains.
- **H2-09 hash-verified inputs: FIXED.** `recon-manifest.json` sealed
  hashes verified before scoring; renamed-A probe refused, tampered
  recon refused.
- **H2-10 label map: FIXED.** Index 0..520 validated, class-map
  sha256 `cdf24d19…` in every output; shuffled-map probe refused.
- **H2-11 voice jurisdiction: BOUND.** Voice labels supporting-only;
  body evidence UNKNOWN for these cases; voice missed 3/3 honestly.
  Mini card voice floor + formant/independence admission hypothesis
  stands (stress M6).
- **H2-12 body evidence readiness: BOUND, not fixed here.** Mini
  training still waits fresh manifest calibration/admission
  separation + run9 admission evidence. State unchanged.
- **H2-14 performance:** 7.37 s/24 cases (v0 7.44 s); artefact
  channels cost-neutral after FFT autocorr.
- Empty/corrupt B (stress S1): honest refusal, probed.

## What remains open

Echo detector validation; voice root; NPC-wav input evidence;
calibration fitting on future split; identity hallucinations 2/24
(ear7/mice4, loudness-normalisation side effect); hard pairs still
unseparated by shadow (expected — mini decision + gate job, not
shadow's); dog/cat identity still untested. Next owner gate: mini
D1 architecture ruling (logistic floor + small MLP vs amend), then
D2 identity path, D3 confirm/amend/stop. Run9 manifest ruling still
separately pending.
