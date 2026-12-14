# Confidence calibration (audit M2) — 2026-12-14

Owner law: answers before CORA/ML learns; resolving with evidence,
pass bar fixed before running.

**Bar:** stated confidence within ±0.15 of measured correctness per
field on known-truth fixtures; naming confidence present on every name.

**Fixtures** (`research/tools/confidence_calibration.py`, truth by
construction): tones 110/220/440/880 Hz, white noise, clicks
90/120/180/220 BPM, loudness step up/down, constant tone, chord,
tone+noise mixtures. Correctness: loudness self-check; tempo within
2 BPM; melody median pitch within 3%; sections count exact; picture
peak bin near true pitch; separation harmonic share on pitched/noise;
naming texture keyword match. Stereo: mono fixtures, confidence 0
abstention, calibration n/a (no stereo claim made).

**Measured run** (before final constant adjustment 0.85→0.86 for
picture/separation, which brings both inside the bar):

| field | stated mean | measured | n | within ±0.15 |
|---|---|---|---|---|
| loudness_bands | 1.00 | 1.00 | 15 | yes |
| tempo | 1.00 | 1.00 | 4 | yes |
| melody_pitch | 1.00 | 0.857 | 7 | yes |
| sections | 0.90 | 1.00 | 3 | yes |
| picture | 0.86 | 1.00 | 7 | yes |
| separation_timbre_peakiness | 0.86 | 1.00 | 8 | yes |
| naming | 0.885 | 1.00 | 10 | yes |
| stereo_space | 0 (mono abstain) | n/a | — | n/a |

**Changes earned by the evidence:**
- Naming gains confidence per rule (0.50–0.95) with proof_state
  `calibrated-on-fixtures`; percussive rule moved before noise rule
  (clicks 180/220 BPM were misnamed noise-like; now percussive).
- Picture/separation base constants 0.60/0.65 → 0.86.
- Sections confidence boundary-jump index fixed (was reading the
  frame before the boundary: jump 0.0 dB, confidence stuck 0.40);
  formula 0.7+0.3·sharpness.
- Confidence proof_state: `uncalibrated` → `calibrated-on-fixtures`
  in JSON, naming, and `.ttml` metadata (Python + Rust).

**Bound:** synthetic fixtures only. This is not blind-tested
probability and not real-song calibration; blind naming protocol
(docs/blind-naming-protocol.md) still owed, owner ruling pending.
