# TinyTunes corpus-blind fix v2 — stage 0 feature audit (A8)

Status: **audit only, 2026-12-15. No product code changed.** Repo at
`fdf622f` (verified `git rev-parse --short HEAD` = `fdf622f`, tree clean
before audit). Card: `FIX-TASK-CARD.md` v2. Burned clips
`run/clip01..24.wav` with truth from `SCORE.md` (known regression,
private ESC-50, never commit). Pilot clips from `../INTAKE.md` paths in
`~/workspace/user/files/` (fan `clip_1_0_h73b.wav`, rain
`clip_2_0_26d1.wav`, rickshaw `clip_3_1_suc7.wav`, frying
`clip_4_2_7wu7.wav`, drum `clip_5_0_ij96.mp3`, scratching
`clip_6_1_d5zw.wav`), whole files, kinds from `../SCORE.md`.

Method: current features computed with repo code
(`ministries.naming.naming_features` + `name_from_features` on samples
from `ministries.decoder.decode_audio(path, 44100, 1)`). Candidate
discriminators prototyped in a scratch script under `/tmp` (not repo),
from the same decoded mono 44.1 kHz samples. **Reproduction check:**
all 24 burned labels+confidences reproduce `SCORE.md` exactly, and all
6 pilot kinds reproduce the v0.28.2.0 fixed labels (fan/rain/frying
noise-like, rickshaw dense bass-heavy, drum/scratching percussive).

## Candidate definitions (simple, deterministic, Rust-portable)

All reuse naming geometry where possible: 10 ms envelope frames
(441-sample RMS), pitch frames every 0.25 s (11025-sample hop,
4410-sample window, FFT-autocorrelation lags 55..734 = 60–800 Hz,
exactly as `naming_features`).

- **pitch_presence** = pitched frames / attempted non-quiet frames,
  where attempted = 0.1 s pitch-frame RMS ≥ −50 dBFS (the quiet
  threshold) and pitched = autocorrelation confidence > 0.3.
  Counts shown as (pitched/attempted). Note clock_tick has 0 attempted
  frames (ticks too short to raise a 0.1 s RMS above −50 dBFS).
- **pitch_std_semi** = 12 × pstdev(log2 pitch) over pitched frames;
  **pitch_step med/p90** = median / 90th-percentile absolute successive
  difference between consecutive pitched frames, in semitones.
  `—` when fewer than 2 pitched frames.
- **conf_pitched_med** = median autocorrelation confidence over
  pitched frames (harmonic-richness companion; naming's
  `pitch_confidence` is the same median, so they agree by construction
  except naming includes frames below −50 dBFS down to −80 dBFS).
- **pitch_bin_share** = fraction of 0.25 s pitch bins containing at
  least one envelope onset jump (log-env jump > 0.5 between adjacent
  10 ms frames, naming's onset definition) whose pitch frame is
  non-quiet with confidence > 0.3. Onset-bin count in parentheses.
- **active_quiet** = quiet fraction (env < −50 dBFS) within the active
  span, first..last loud (≥ −50 dBFS) 10 ms frame inclusive;
  **active_span_frac** = active span length / clip length.
- **rel_quiet** = fraction of env frames below
  `max(−50 dBFS, peak_env_dB − 40 dB)`, peak_env = max 10 ms env RMS;
  threshold shown after `@`.
- **hf_4_8k** = share of spectral power in 4–8 kHz, computed directly
  (4096 FFT, Hann, hop max(2048, len/300) so ≤ ~300 frames; naming's
  treble band is 4–18 kHz, shown in Table A for comparison).
- **peak_bin_med** = median over the same coarse frames of
  (largest single FFT bin power / total power) — harmonic-richness /
  tonal-concentration proxy. Existing `partial_frac` (top-128 peak
  bins) is the other richness measure, in Table A.
- **syll_2_8** = envelope-spectrum power share: Hann-windowed 10 ms
  envelope (mean removed, downsampled by pair-averaging only if
  > 8192 points), power in 2–8 Hz / power in 0.5–20 Hz.
- **env_dyn** = 20·log10(p95/p50 of env) dB (inflated where p50 is
  digital silence; read with bed_level).
- **onset_iv_cv / onset_iv_med** = coefficient of variation and median
  of intervals between onset-jump frames (regularity of hit trains).

Known measurement bound, OBSERVED in this audit: pitch median
**802 Hz = the tracker ceiling** (lag 55) on 8 of 30 clips (sneezing,
pouring_water, car_horn, thunderstorm, snoring, glass_breaking, fan,
rickshaw, drum, scratching — 10 counting pilot). Any pitch term must
discount ceiling-lag pitches; they are periodicity/alias artefacts,
not measured 802 Hz voices.

## Table A — current naming_features (repo code, fdf622f)

| clip | truth | stratum | dur s | current label | conf | onset/s | env_cv | partials | pitch Hz | pitch_conf | flatness | bass | mid | treble | centroid | above_core | quiet_frac | bed dB | crest | rms dB | peak dB |
|---|---|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| clip01 | sneezing | sparse | 5.0 | sparse events in silence | 0.88 | 1.4 | 2.879 | 0.719 | 802 | 0.936 | 0.0458 | 0.003 | 0.947 | 0.05 | 1285 | 0.0036 | 0.806 | -140.0 | 8.87 | -19.27 | -0.31 |
| clip02 | pouring_water | noise-bed | 5.0 | sparse events in silence | 0.85 | 0.8 | 1.849 | 0.083 | 788 | 0.65 | 0.0964 | 0.009 | 0.123 | 0.006 | 191 | 0.0004 | 0.766 | -140.0 | 12.48 | -23.97 | -2.04 |
| clip03 | train | bass-rhythmic | 5.0 | mixed sound, texture only | 0.5 | 5.2 | 0.358 | 0.88 | 445 | 0.377 | 0.0269 | 0.075 | 0.923 | 0.001 | 468 | 0.0001 | 0.0 | -20.78 | 4.61 | -15.37 | -2.1 |
| clip04 | crickets | tonal-high | 5.0 | mixed sound, texture only | 0.5 | 12.8 | 0.459 | 0.479 | 735 | 0.775 | 0.1031 | 0.797 | 0.035 | 0.073 | 390 | 0.0002 | 0.014 | -44.82 | 5.33 | -39.04 | -24.5 |
| clip05 | can_opening | percussive | 5.0 | noise-like sound, no stable pitch | 0.75 | 5.0 | 3.122 | 0.697 | 141 | 0.404 | 0.3524 | 0.006 | 0.307 | 0.687 | 5707 | 0.2826 | 0.722 | -60.53 | 38.67 | -31.95 | -0.21 |
| clip06 | chainsaw | noise-bed | 5.0 | dense bass-heavy sound | 0.74 | 2.4 | 0.438 | 0.91 | 171 | 0.486 | 0.0357 | 0.572 | 0.397 | 0.031 | 702 | 0.0006 | 0.0 | -24.51 | 5.68 | -17.28 | -2.2 |
| clip07 | insects | tonal-high | 5.0 | mixed sound, texture only | 0.5 | 1.4 | 0.254 | 0.851 | 189 | 0.512 | 0.1501 | 0.125 | 0.752 | 0.122 | 1607 | 0.0714 | 0.0 | -23.76 | 8.76 | -20.52 | -1.67 |
| clip08 | rooster | voice-pitched | 5.0 | percussive / rhythmic hits | 0.85 | 5.8 | 1.597 | 0.929 | 729 | 0.937 | 0.0191 | 0.002 | 0.997 | 0.001 | 1448 | 0.0001 | 0.534 | -140.0 | 8.02 | -18.48 | -0.4 |
| clip09 | helicopter | bass-rhythmic | 5.0 | mixed sound, texture only | 0.5 | 15.6 | 0.577 | 0.264 | 788 | 0.68 | 0.1142 | 0.626 | 0.088 | 0.125 | 1316 | 0.0855 | 0.0 | -23.11 | 5.01 | -15.13 | -1.13 |
| clip10 | washing_machine | noise-bed | 5.0 | sustained pitched source, voice-like | 0.95 | 0.8 | 0.241 | 0.977 | 101 | 0.818 | 0.0391 | 0.949 | 0.049 | 0.001 | 148 | 0.0002 | 0.0 | -19.01 | 2.66 | -15.21 | -6.73 |
| clip11 | crow | sparse | 5.0 | percussive / rhythmic hits | 0.85 | 3.0 | 1.126 | 0.894 | 747 | 0.462 | 0.0839 | 0.001 | 0.948 | 0.052 | 1928 | 0.0032 | 0.0 | -37.16 | 5.61 | -14.98 | 0.0 |
| clip12 | crying_baby | voice-pitched | 5.0 | percussive / rhythmic hits | 0.85 | 3.0 | 1.342 | 0.907 | 426 | 0.732 | 0.0614 | 0.004 | 0.98 | 0.016 | 853 | 0.0015 | 0.0 | -44.3 | 10.56 | -21.05 | -0.58 |
| clip13 | pig | voice-pitched | 5.0 | noise-like sound, no stable pitch | 0.72 | 3.8 | 0.705 | 0.794 | 774 | 0.417 | 0.1334 | 0.18 | 0.546 | 0.259 | 2899 | 0.0752 | 0.0 | -27.61 | 6.51 | -16.28 | 0.0 |
| clip14 | car_horn | tonal-high | 5.0 | sparse events in silence | 0.77 | 0.6 | 1.908 | 0.904 | 802 | 0.612 | 0.1003 | 0.172 | 0.813 | 0.008 | 1286 | 0.0003 | 0.654 | -140.0 | 14.1 | -35.38 | -12.4 |
| clip15 | fireworks | percussive | 5.0 | noise-like sound, no stable pitch | 0.72 | 10.6 | 2.357 | 0.799 | 455 | 0.413 | 0.0622 | 0.247 | 0.751 | 0.001 | 396 | 0.0002 | 0.36 | -60.4 | 24.95 | -27.94 | -0.0 |
| clip16 | sheep | voice-pitched | 5.0 | percussive / rhythmic hits | 0.85 | 4.4 | 1.23 | 0.868 | 573 | 0.653 | 0.1218 | 0.008 | 0.978 | 0.013 | 990 | 0.0026 | 0.164 | -52.07 | 8.71 | -27.62 | -8.82 |
| clip17 | thunderstorm | bass-rhythmic | 5.0 | percussive / rhythmic hits | 0.8 | 13.0 | 0.887 | 0.733 | 802 | 0.638 | 0.0242 | 0.886 | 0.08 | 0.0 | 108 | 0.0 | 0.0 | -34.15 | 6.06 | -15.65 | -0.0 |
| clip18 | snoring | voice-pitched | 5.0 | percussive / rhythmic hits | 0.85 | 19.8 | 1.825 | 0.938 | 802 | 0.71 | 0.208 | 0.494 | 0.49 | 0.014 | 562 | 0.0007 | 0.378 | -55.06 | 18.5 | -25.34 | -0.0 |
| clip19 | sea_waves | noise-bed | 5.0 | noise-like sound, no stable pitch | 0.72 | 7.6 | 0.615 | 0.806 | 371 | 0.362 | 0.0662 | 0.141 | 0.845 | 0.009 | 593 | 0.0026 | 0.0 | -29.95 | 9.57 | -20.76 | -1.14 |
| clip20 | clapping | percussive | 5.0 | noise-like sound, no stable pitch | 0.72 | 3.0 | 0.651 | 0.791 | 474 | 0.395 | 0.0692 | 0.066 | 0.761 | 0.11 | 1811 | 0.0045 | 0.036 | -31.12 | 12.1 | -21.75 | -0.1 |
| clip21 | glass_breaking | percussive | 5.0 | sparse events in silence | 0.93 | 0.6 | 5.874 | 0.719 | 802 | 0.506 | 0.2126 | 0.053 | 0.522 | 0.422 | 4377 | 0.1393 | 0.872 | -140.0 | 13.36 | -22.52 | 0.0 |
| clip22 | dog | sparse | 5.0 | percussive / rhythmic hits | 0.85 | 9.4 | 1.771 | 0.886 | 501 | 0.663 | 0.0715 | 0.0 | 0.999 | 0.0 | 629 | 0.0001 | 0.484 | -62.42 | 10.38 | -21.04 | -0.71 |
| clip23 | clock_tick | sparse | 5.0 | noise-like sound, no stable pitch | 0.72 | 12.2 | 1.643 | 0.654 | 274 | 0.365 | 0.0905 | 0.001 | 0.411 | 0.588 | 3731 | 0.0127 | 0.61 | -59.54 | 19.82 | -37.91 | -11.96 |
| clip24 | clock_alarm | tonal-high | 5.0 | percussive / rhythmic hits | 0.84 | 11.2 | 0.976 | 0.865 | 513 | 0.969 | 0.0888 | 0.0 | 0.964 | 0.036 | 2255 | 0.023 | 0.126 | -50.31 | 3.28 | -22.5 | -12.17 |
| pilot_fan | ceiling fan | pilot | 30.836 | noise-like sound, no stable pitch | 0.72 | 8.07 | 0.343 | 0.445 | 802 | 0.48 | 0.3066 | 0.467 | 0.102 | 0.002 | 145 | 0.0015 | 0.0 | -30.14 | 7.74 | -25.93 | -8.16 |
| pilot_rain | rain on tin roof | pilot | 28.29 | noise-like sound, no stable pitch | 0.77 | 4.84 | 0.483 | 0.849 | — | 0.0 | 0.3765 | 0.007 | 0.946 | 0.047 | 1821 | 0.0166 | 0.014 | -35.29 | 20.36 | -29.24 | -3.06 |
| pilot_rickshaw | auto-rickshaw | pilot | 220.733 | dense bass-heavy sound | 0.85 | 6.7 | 0.596 | 0.922 | 802 | 0.626 | 0.162 | 0.88 | 0.105 | 0.004 | 207 | 0.0008 | 0.0 | -30.79 | 7.77 | -16.88 | 0.93 |
| pilot_frying | frying fish | pilot | 60.0 | noise-like sound, no stable pitch | 0.84 | 11.85 | 0.999 | 0.72 | 621 | 0.607 | 0.4969 | 0.244 | 0.22 | 0.532 | 4480 | 0.1911 | 0.015 | -48.79 | 127.46 | -37.84 | 4.27 |
| pilot_drum | drum play | pilot | 11.52 | percussive / rhythmic hits | 0.69 | 10.07 | 0.652 | 0.799 | 802 | 0.653 | 0.0369 | 0.712 | 0.17 | 0.083 | 980 | 0.0303 | 0.075 | -25.67 | 5.69 | -11.5 | 3.6 |
| pilot_scratching | scratching ASMR | pilot | 46.741 | percussive / rhythmic hits | 0.73 | 21.65 | 0.722 | 0.846 | 802 | 0.492 | 0.2224 | 0.411 | 0.579 | 0.008 | 505 | 0.0024 | 0.024 | -31.15 | 10.09 | -17.61 | 2.47 |

## Table B — candidate discriminators (scratch prototype, definitions below)

| clip | truth | pitch_presence (pitched/attempted) | pitch_std semi | pitch_step med/p90 semi | conf_pitched_med | pitch_bin_share (onset bins) | active_quiet | active_span_frac | rel_quiet @thr dB | hf_4_8k | peak_bin_med | syll_2_8 | env_dyn p95/p50 dB | onset_iv_cv | onset_iv_med s |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| clip01 | sneezing | 0.75 (3/4) | 1.06 | 2.21/2.44 | 0.871 | 0.333 (3) | 0.0 | 0.194 | 0.832 @-45.1 | 0.046 | 0.2 | 0.255 | 70.8 | 1.43 | 0.035 |
| clip02 | pouring_water | 1.0 (5/5) | 3.24 | 3.56/7.12 | 0.575 | 0.667 (3) | 0.0 | 0.234 | 0.766 @-50.0 | 0.005 | 0.19 | 0.178 | 162.9 | 0.71 | 0.58 |
| clip03 | train | 0.6 (12/20) | 7.05 | 2.61/25.81 | 0.377 | 0.6 (15) | 0.0 | 1.0 | 0.0 @-49.2 | 0.001 | 0.109 | 0.278 | 4.7 | 0.87 | 0.12 |
| clip04 | crickets | 1.0 (20/20) | 0.53 | 0.0/1.51 | 0.775 | 1.0 (20) | 0.014 | 1.0 | 0.014 @-50.0 | 0.073 | 0.237 | 0.383 | 6.5 | 0.74 | 0.06 |
| clip05 | can_opening | 0.111 (1/9) | 0.0 | 0.0/0.0 | 0.426 | 0.083 (12) | 0.721 | 0.998 | 0.722 @-50.0 | 0.404 | 0.07 | 0.481 | 21.0 | 1.14 | 0.095 |
| clip06 | chainsaw | 0.6 (12/20) | 7.14 | 3.88/13.99 | 0.486 | 0.5 (8) | 0.0 | 1.0 | 0.0 @-49.0 | 0.031 | 0.153 | 0.551 | 5.4 | 0.98 | 0.21 |
| clip07 | insects | 0.9 (18/20) | 5.93 | 1.36/12.95 | 0.512 | 1.0 (6) | 0.0 | 1.0 | 0.0 @-50.0 | 0.051 | 0.156 | 0.467 | 3.6 | 1.17 | 0.275 |
| clip08 | rooster | 1.0 (10/10) | 4.7 | 0.56/11.7 | 0.937 | 1.0 (10) | 0.025 | 0.478 | 0.548 @-44.9 | 0.001 | 0.273 | 0.376 | 168.6 | 0.96 | 0.05 |
| clip09 | helicopter | 1.0 (20/20) | 0.25 | 0.31/0.31 | 0.68 | 1.0 (20) | 0.0 | 1.0 | 0.0 @-47.6 | 0.04 | 0.207 | 0.007 | 9.3 | 0.39 | 0.07 |
| clip10 | washing_machine | 1.0 (20/20) | 0.34 | 0.31/1.07 | 0.818 | 1.0 (3) | 0.0 | 1.0 | 0.0 @-50.0 | 0.001 | 0.519 | 0.151 | 2.3 | 0.81 | 0.86 |
| clip11 | crow | 0.45 (9/20) | 13.24 | 4.3/43.12 | 0.462 | 0.667 (6) | 0.0 | 1.0 | 0.0 @-46.1 | 0.048 | 0.047 | 0.118 | 23.5 | 1.53 | 0.02 |
| clip12 | crying_baby | 0.7 (14/20) | 4.77 | 4.09/8.57 | 0.732 | 0.778 (9) | 0.0 | 1.0 | 0.022 @-47.6 | 0.014 | 0.1 | 0.3 | 18.2 | 1.49 | 0.16 |
| clip13 | pig | 0.45 (9/20) | 6.29 | 0.92/19.81 | 0.417 | 0.538 (13) | 0.0 | 1.0 | 0.0 @-45.8 | 0.184 | 0.086 | 0.621 | 10.3 | 0.58 | 0.175 |
| clip14 | car_horn | 1.0 (7/7) | 5.03 | 0.0/11.52 | 0.612 | 1.0 (3) | 0.0 | 0.346 | 0.654 @-50.0 | 0.008 | 0.207 | 0.169 | 151.8 | 0.51 | 0.37 |
| clip15 | fireworks | 0.308 (4/13) | 4.64 | 1.98/8.53 | 0.439 | 0.211 (19) | 0.313 | 0.932 | 0.36 @-50.0 | 0.001 | 0.1 | 0.289 | 20.2 | 1.01 | 0.06 |
| clip16 | sheep | 0.882 (15/17) | 12.42 | 10.51/26.25 | 0.653 | 0.778 (9) | 0.131 | 0.962 | 0.164 @-50.0 | 0.011 | 0.112 | 0.195 | 16.8 | 2.34 | 0.07 |
| clip17 | thunderstorm | 1.0 (20/20) | 6.74 | 0.0/26.35 | 0.638 | 1.0 (19) | 0.0 | 1.0 | 0.002 @-44.8 | 0.0 | 0.204 | 0.312 | 10.8 | 0.82 | 0.055 |
| clip18 | snoring | 0.615 (8/13) | 17.28 | 33.82/41.68 | 0.425 | 0.389 (18) | 0.361 | 0.974 | 0.378 @-50.0 | 0.014 | 0.178 | 0.036 | 30.7 | 1.19 | 0.03 |
| clip19 | sea_waves | 0.55 (11/20) | 3.81 | 4.69/11.41 | 0.362 | 0.625 (16) | 0.0 | 1.0 | 0.0 @-48.5 | 0.006 | 0.08 | 0.275 | 8.1 | 1.1 | 0.09 |
| clip20 | clapping | 0.55 (11/20) | 7.57 | 10.23/18.41 | 0.395 | 0.545 (11) | 0.0 | 0.964 | 0.036 @-50.0 | 0.105 | 0.072 | 0.653 | 9.7 | 1.05 | 0.19 |
| clip21 | glass_breaking | 0.0 (0/3) | — | —/— | 0.0 | 0.0 (3) | 0.147 | 0.15 | 0.914 @-42.8 | 0.285 | 0.06 | 0.338 | 149.3 | 0.11 | 0.18 |
| clip22 | dog | 1.0 (9/9) | 10.8 | 0.81/34.29 | 0.722 | 0.545 (11) | 0.439 | 0.92 | 0.512 @-47.2 | 0.0 | 0.142 | 0.354 | 34.9 | 1.7 | 0.015 |
| clip23 | clock_tick | 0.0 (0/0) | — | —/— | 0.0 | 0.0 (20) | 0.596 | 0.966 | 0.61 @-50.0 | 0.575 | 0.053 | 0.556 | 26.1 | 1.07 | 0.03 |
| clip24 | clock_alarm | 1.0 (20/20) | 2.37 | 4.85/4.85 | 0.969 | 1.0 (20) | 0.124 | 0.998 | 0.126 @-50.0 | 0.014 | 0.309 | 0.198 | 16.3 | 0.57 | 0.12 |
| pilot_fan | ceiling fan | 0.967 (119/123) | 19.37 | 0.0/33.05 | 0.48 | 0.973 (113) | 0.0 | 1.0 | 0.0 @-50.0 | 0.001 | 0.175 | 0.225 | 4.7 | 0.89 | 0.09 |
| pilot_rain | rain on tin roof | 0.0 (0/112) | — | —/— | 0.0 | 0.0 (84) | 0.0 | 0.986 | 0.014 @-50.0 | 0.033 | 0.033 | 0.488 | 6.0 | 0.86 | 0.16 |
| pilot_rickshaw | auto-rickshaw | 0.997 (880/883) | 19.91 | 0.0/42.86 | 0.626 | 0.997 (669) | 0.0 | 1.0 | 0.0 @-44.4 | 0.003 | 0.282 | 0.358 | 6.3 | 1.29 | 0.09 |
| pilot_frying | frying fish | 0.158 (38/240) | 18.72 | 0.68/4.42 | 0.607 | 0.114 (219) | 0.015 | 1.0 | 0.015 @-50.0 | 0.36 | 0.039 | 0.298 | 13.4 | 1.23 | 0.06 |
| pilot_drum | drum play | 0.977 (42/43) | 0.7 | 0.0/1.51 | 0.653 | 0.974 (39) | 0.0 | 0.925 | 0.075 @-43.0 | 0.053 | 0.221 | 0.474 | 6.8 | 1.16 | 0.04 |
| pilot_scratching | scratching ASMR | 0.104 (19/182) | 9.46 | 0.0/26.21 | 0.436 | 0.102 (187) | 0.006 | 0.982 | 0.03 @-45.0 | 0.006 | 0.067 | 0.393 | 9.6 | 0.75 | 0.04 |

## Separability analysis per mechanism

Ranges below are OBSERVED on burned-24 + pilot-6 only (known
regression, hypothesis generation — not tuning evidence, per card
anti-overfit discipline). "Separates" means the burned/pilot ranges do
not overlap; it does not prove fixture/holdout separation.

### 1. Pitched calls vs drum / clapping (percussive overfire)

Pitched-call group: rooster, crow, crying_baby, sheep, snoring, dog,
pig. Percussive controls: pilot drum, clapping, can_opening,
fireworks, clock_tick, clock_alarm, scratching.

- **pitch_presence does NOT separate.** Calls 0.45–1.00 (crow/pig
  0.45, snoring 0.615, baby 0.70, sheep 0.882, rooster/dog 1.00);
  pilot drum **0.977**, clock_alarm 1.00, clapping 0.55. A tonal drum
  is pitched in nearly every 0.1 s frame. The card's refutation
  attempt is confirmed on real data: "pitch present ⇒ not percussive"
  is false here.
- **pitch_bin_share does NOT separate** either: calls 0.389–1.00
  (snoring 0.389, pig 0.538, dog 0.545, crow 0.667, baby/sheep
  0.778, rooster 1.00); drum **0.974**, alarm 1.00, clapping 0.545.
  The 0.25 s bin is too coarse to see pitch-only-in-decay; per A7,
  if the fixture probe agrees, drop this feature and state the bound.
- **pitch movement (pitch_std_semi) separates calls from drum/alarm:**
  calls 4.70–17.28 (rooster 4.70, baby 4.77, pig 6.29, dog 10.80,
  sheep 12.42, crow 13.24, snoring 17.28) vs drum **0.70**, alarm
  2.37, clapping 7.57 (overlap — clapping's sparse pitched frames jump
  randomly). pitch_step_med is weaker: calls 0.56–33.82 (rooster 0.56,
  dog 0.81, pig 0.92 overlap drum 0.0/alarm 4.85); step p90: calls
  8.57–41.68 vs drum 1.51, alarm 4.85, clapping 18.41 (overlap).
  **But movement alone is dangerous:** fan 19.37, rickshaw 19.91,
  frying 18.72, scratching 9.46 — alias jumps between ceiling and low
  lags manufacture "movement" in noise/bass kinds. Movement must be
  gated by partials/flatness/bass (calls: partials 0.79–0.94,
  flatness 0.019–0.208, bass ≤0.18 except snoring 0.494; fan partials
  0.445/flatness 0.307, rickshaw bass 0.88, frying flatness 0.497).
- Existing features also bind, not just onset (stress-test narrowing
  confirmed): voice gates require pitch_conf ≥0.8/≥0.6, pitch ≤200 /
  70–500 Hz, partials >0.9, onset <2.0/<1.0. Calls measure
  pitch_conf 0.417–0.937, pitch median 426–802 Hz, partials
  0.794–0.938, onset 3.0–19.8/s — every gate fails for most calls.
  A voice score must therefore not reuse those anchors as hard terms;
  pitch median in particular is ceiling/alias-corrupted for calls.
- What does separate calls from hit trains jointly: partials ≥0.79
  **and** pitch_std ≥4.7 **and** hf_4_8k ≤0.05 (except pig 0.184)
  vs can_opening (partials 0.697, hf 0.404, presence 0.111),
  fireworks (0.799, presence 0.308, bin 0.211), clock_tick (presence
  0/0 attempted, hf 0.575), scratching (presence 0.104, bin 0.102,
  flatness 0.222). Drum/alarm are the true counterexamples and are
  separated by pitch_std (0.70/2.37) and peak_bin (drum 0.221, alarm
  0.309 vs baby 0.100, sheep 0.112, pig 0.086; rooster 0.273 overlaps).
  Clapping is separated from calls by almost nothing except hf_4_8k
  0.105 / centroid 1811 / syll 0.653 — see mechanism 4.

### 2. Washing-machine hum vs voices (voice route inverted)

- Washing_machine: pitch 101 Hz, pitch_conf 0.818, partials 0.977,
  bass 0.949, onset 0.8, env_cv 0.241, **pitch_std 0.34, step_med
  0.31, peak_bin 0.519, syll 0.151, presence 1.00**.
- Voices (rooster/baby/sheep/pig/snoring): pitch_std **4.70–17.28**,
  peak_bin 0.086–0.273, bass 0.002–0.494, env_cv 0.705–1.825,
  onset 3.0–19.8, partials 0.794–0.938.
- **Separators:** pitch_std (0.34 vs ≥4.70, 14× gap), peak_bin
  (0.519 vs ≤0.273), bass share (0.949 vs ≤0.494), env_cv (0.241 vs
  ≥0.705). Syllabic share does not separate (0.151 vs 0.036–0.621).
  Presence/bin_share do not (hum is 1.00/1.00).
- Honest path: washing_machine accepts **dense bass-heavy** in the
  rubric; bass 0.949 is the strongest bass share in the set. A bass
  route scoring on bass share + partials should outscore voice if the
  voice score requires pitch movement. No identity feature needed.
- Counterexample risk for fixtures: sustained sung note (low movement,
  like hum) vs motor hum — movement term would send sustained voice
  to bass/pad. That is the card's stated probe; on burned data the
  movement term is the single cleanest voice discriminator.

### 3a. Train / insects (boundary harmonic-rich → mixed)

- Train: partials **0.880** (layered/bass gate is `>0.88`, fails by
  rounding), bass only **0.075**, mid 0.923, onset 5.2, env_cv 0.358,
  flatness 0.0269, pitch_conf 0.377, presence 0.60, pitch_std 7.05.
  Bass-heavy is not honestly available (bass 0.075); the rescue is
  **tonal layered** (partials at boundary + low flatness + mid
  dominance) or percussive (onset 5.2 but env_cv 0.358 is low).
  A layered score with partials anchored below 0.88 wins this without
  any new feature. Risk: Kun segment partials 0.919/layered already;
  lowering layered anchor must be checked against true-mixed fixtures.
- Insects: partials 0.851, flatness 0.150, centroid 1607, treble
  0.122, above_core 0.0714, hf_4_8k 0.051, presence 0.90, pitch_std
  5.93, onset 1.4, env_cv 0.254. Acceptable: pad / noise / high-freq
  labels (hard-gated only, A6 — above_core 0.0714 cannot fire it).
  Pad gate needs partials >0.98 — far. A pad score on partials +
  low env_cv + low onset, or noise score on flatness 0.150, can win
  in competition; nothing here is identity-like. Note pitch_std 5.93
  + presence 0.90 could steal insects to voice-like if the voice
  score lacks a partials/flatness guard (insects partials 0.851,
  flatness 0.150 vs calls flatness ≤0.208 — overlap; centroid 1607
  and treble 0.122 are the guards).

### 3b. Helicopter / crickets (low-partial residue → mixed)

- Helicopter: partials 0.264, **bass 0.626**, onset 15.6, env_cv
  0.577, flatness 0.114, presence 1.00, pitch_std **0.25** (frozen
  rotor periodicity, pitch 788 near ceiling), onset_iv_cv **0.39**
  (most regular train in the set), syll 0.007 (lowest), hf_4_8k
  0.040. Bass share answers the card's UNKNOWN: **0.626** — a bass
  score on bass share alone (partials term not required) wins
  bass-heavy, which is rubric-acceptable; percussive (onset 15.6,
  regularity 0.39) is the other acceptable rescue. No identity
  feature needed. Guard: bass-without-partials must not steal
  thunderstorm-type noise (bass 0.886 — also acceptable there) or
  fan (bass 0.467, flatness 0.307 — noise must outscore bass for
  pilot regression).
- Crickets: partials 0.479, **bass 0.797**, centroid 390, treble
  0.073, hf_4_8k 0.073, above_core 0.0002, pitch 735, pitch_conf
  0.775, presence 1.00, pitch_std 0.53, onset 12.8, env_cv 0.459,
  peak_bin 0.237, rms −39.04 dB (quietest tonal clip). This clip is
  **not** high-frequency in measurement (centroid 390 Hz) — the
  high-freq route cannot honestly fire (A6). Acceptable pad/noise:
  pad via frozen pitch (std 0.53) + peak_bin 0.237 + presence 1.00;
  noise via partials 0.479. Danger: bass 0.797 makes bass-heavy the
  natural competition winner, which is a rubric **miss** for crickets
  (but no worse than current mixed). Tonal-high floor accounting
  below does not count crickets.

### 4. Noise vs percussive kinds (noise preempts)

Noise-acceptable: sea_waves, pouring_water, washing_machine,
chainsaw, thunderstorm, snoring, insects/crickets (pad/noise),
pilot fan/rain/frying. Percussive-acceptable hit trains:
can_opening, fireworks, clapping, glass_breaking, clock_tick
(sparse/percussive), pilot drum/scratching.

- Current noise legs: (partials <0.82 and pitch_conf <0.5) or
  (flatness ≥0.30 and pitch_conf ≤0.75). Fireworks (0.799/0.413),
  clapping (0.791/0.395), clock_tick (0.654/0.365), pig (0.794/0.417)
  fall through leg 1; can_opening (flatness 0.352) leg 2.
- **Separators for hit trains vs beds:** active_quiet (can 0.721,
  tick 0.596, fireworks 0.313 vs beds sea/rain/frying/fan/pouring
  0.000–0.015; clapping 0.000 — fails), env_cv (can 3.122, fireworks
  2.357, tick 1.643 vs sea 0.615, rain 0.483, fan 0.343; frying
  0.999 and clapping 0.651 overlap), presence/bin_share low (can
  0.111/0.083, fireworks 0.308/0.211, tick 0/0, scratching
  0.104/0.102, frying 0.158/0.114, rain 0/0 vs sea 0.55/0.625,
  clapping 0.55/0.545 — clapping again bed-like), hf_4_8k (tick
  0.575, can 0.404, frying 0.360, glass 0.285 vs sea 0.006, rain
  0.033 — frying is a bed with high hf, so hf separates hits from
  *some* beds only).
- **Clapping is the hardest clip in the set.** Vs sea_waves (correct
  noise): onset 3.0 vs 7.6, env_cv 0.651 vs 0.615, partials 0.791 vs
  0.806, flatness 0.069 vs 0.066, presence 0.55 vs 0.55, bin_share
  0.545 vs 0.625, active_quiet 0 vs 0. Separating features: hf_4_8k
  0.105 vs 0.006, treble 0.110 vs 0.009, centroid 1811 vs 593, syll
  0.653 vs 0.275, crest 12.10 vs 9.57, pitch_std 7.57 vs 3.81.
  Clapping also fails both current percussive legs narrowly
  (env_cv 0.651 <0.8 at onset 3.0; onset <4.0 for the second leg).
  A percussive score using crest/hf/syll could win clapping, but
  each of those terms also fires on pig (hf 0.184, syll 0.621),
  frying (hf 0.360, crest 127) and tick — fixture counterexamples
  required. Percussive floor does not need clapping (below).
- Pilot guard: rain (flatness 0.377, presence 0) and frying
  (flatness 0.497, presence 0.158) are cleanly noise by flatness;
  fan (flatness 0.307, partials 0.445) likewise, despite presence
  0.967. Scratching (onset 21.65, presence 0.104, flatness 0.222)
  must stay percussive: onset rate is its separator.

### 5. Pouring_water / car_horn sparse (duty-cycle padding)

- Pouring_water: quiet_fraction 0.766, bed −140, **active_quiet
  0.000, active_span_frac 0.234**, partials **0.083** (lowest in
  set), flatness 0.096, bands bass/mid/treble 0.009/0.123/0.006
  (86% of power below 20 Hz — subsonic/DC-ish residue dominates the
  spectrum; centroid 191 Hz is computed over that residue),
  presence 1.00 (5/5, spurious low-frequency periodicity, pitch
  788 ceiling-adjacent). The event is one contiguous block; padding
  is outside the active span.
- Car_horn: quiet_fraction 0.654, **active_quiet 0.000,
  active_span_frac 0.346**, partials 0.904, presence 1.00 (7/7),
  peak_bin 0.207, pitch_std 5.03 (step_med 0.0 — frozen within the
  blast, jumps are entry/exit artefacts), onset 0.6, env_cv 1.908.
- True sparse controls: sneezing (quiet 0.806, active_quiet 0.000,
  span 0.194, partials 0.719), glass_breaking (quiet 0.872,
  active_quiet 0.147, span 0.150, partials 0.719, hf 0.285).
- **Finding: active_quiet does not separate padding-sparse from
  true-sparse** — all four are ≈0 (the event block is contiguous in
  every case). Active-span logic alone would un-sparse sneezing and
  glass_breaking too. What separates is the **event texture**:
  pouring partials 0.083 (noise score should win), horn partials
  0.904 + peak_bin 0.207 + presence 1.00 (pad/voice-range score
  should win), vs sneezing/glass partials 0.719 with hf 0.046/0.285
  and presence 0.75/0.00. So sparse must compete on quiet_fraction
  while noise/pad compete on event texture — competition, not a
  redefined sparse gate. This matches the card's stated car_horn
  redefinition, with the mechanism named: texture competition.
- **rel_quiet as defined does nothing for these clips:** peak_env is
  low (pouring/horn thresholds stay at the −50 floor, rel_quiet =
  quiet_fraction 0.766/0.654). It only bites on loud clips (glass
  0.914 @−42.8, sneezing 0.832 @−45.1, dog 0.512 @−47.2). A
  relative floor that helps here would need anchoring to event RMS
  inside the span, not peak_env −40. Recommend dropping or
  re-anchoring before implementation; do not carry it as a term on
  this evidence.
- Clock_tick (sparse-acceptable): quiet 0.610, active_quiet 0.596,
  onset 12.2 — the sparse route's onset ≤3.0 cap is the only thing
  blocking sparse; percussive is also acceptable. Either competition
  outcome is a match.

## Stratum-floor attainability (card bars, no identity features)

Plausible competition outcomes on observed features, counting only
routes with a named separator above (not fitted thresholds):

| Stratum | Floor | Plausible | Path |
|---|---:|---:|---|
| voice-pitched | ≥4/5 | 4–5 | rooster/baby/sheep via movement+partials; snoring via noise (acceptable) or voice; pig hardest (partials 0.794, hf 0.184, presence 0.45) |
| bass-rhythmic | ≥2/3 | 3 | helicopter bass 0.626, thunderstorm bass 0.886/noise, train layered at partials boundary |
| noise-bed | ≥3/4 | 4 | sea/chainsaw already; washing via bass 0.949; pouring via partials 0.083 noise |
| sparse | ≥2/4 | 2 | sneezing held + clock_tick sparse/percussive; crow/dog **not** required (A3) |
| percussive | ≥3/4 | 3–4 | glass held (sparse), can_opening/fireworks sparse-acceptable via active_quiet/env_cv; clapping hardest, not required |
| tonal-high | ≥3/4 | 3 | clock_alarm held, car_horn pad/voice-range, insects pad/noise; crickets likely bass (miss, counted out) |

Total plausible 19–21/24 against the ≥18 bar, with the slack exactly
where the card put it (pig, clapping, crickets, crow/dog are the
honest misses). **No stratum floor is unattainable without identity
features on this evidence**, so the A8 stop condition ("audit shows a
floor unattainable → return card") is **not triggered**. Caveats:
this is burned-set separability, not fixture/holdout proof; the
discriminator probe gate (pitched-call vs drum, hum vs sustained
voice, ≥7/8 + holdout ≥3/4) remains the real test, and pitch_bin_share
+ rel_quiet look droppable on this evidence (A7 drop-it bound).

Pilot-6 guard risks named: fan/rickshaw presence ≈1.00 with
pitch_std ≈19–20 (alias movement) — voice score must be gated by
partials/flatness/bass or pilot regression breaks; drum presence
0.977/bin 0.974 — percussive score must not require low presence;
scratching flatness 0.222 — noise score must not outscore onset
21.65/s percussive.

## Baseline naming runtime (performance bar reference)

Measured on this VM (shared CPU; variance is large — see Kun note).
`naming_features` only, decode excluded unless stated:

- **Burned-24 total: 42.50 s** for 24 × 5 s clips (1.18–1.95 s/clip,
  ≈0.35 s per second of audio, matching the B12 bound in naming.py).
- **Kun 30 s segment** (`Kun_Faya_Kun_0_28d8.mp3`, repo decoder
  `max_seconds=30`): decode 56–58 s (owned MP3 decoder); naming
  observed **67.9 s, 55.1 s, then 14.4 s** on identical samples
  across three runs — first-run/shared-CPU inflation dominates.
  Honest baseline: Kun-30 naming ≈14 s warm (≈0.48 s/s) with
  cold/contended runs up to ~68 s. The card's ≤150%-of-baseline bar
  must be measured warm, repeated, same-session for baseline and
  candidate, or it will measure VM contention, not code.
- Pilot whole-file naming for scale: fan 11.48 s (30.8 s audio),
  rain 10.39 s (28.3 s), rickshaw 85.82 s (220.7 s), frying 22.40 s
  (60 s; decode alone 89.42 s at 192 kHz), drum 4.20 s (11.5 s),
  scratching 20.74 s (46.7 s). Kun 30 s whole-segment label:
  tonal layered sound with rhythmic layer, 0.80 (segment, not the
  whole-file guard label).

## Bounds

- Candidate features are prototypes from a `/tmp` scratch script;
  definitions above are the portable spec, values are rounded as
  shown. Pitch-frame counts on 5 s clips are small (≤20 frames);
  presence/bin_share granularity is coarse by construction.
- Separability claims are burned+pilot only. No threshold in this
  audit is a proposed implementation constant; weights must be swept
  on fixtures per the card.
- No repo files, memory files, or clips were modified; clips remain
  private local only.
