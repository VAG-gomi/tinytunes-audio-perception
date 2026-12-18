# Synthetic hard-negative supplement — v9 power-gate amendment

Predeclared in `synthetic_hard_negative.py` before running
(2026-12-18): 8 same-chord distinct re-render pairs (same
root/chord frequencies; different phase, harmonic weights, detune,
slow envelope rate/depth) + 8 excerpt positives (middle-70% crop,
−12 dB). Frozen fp-waveform-v3 `verify()`, no landmark/IDF input,
no threshold refit whatever the outcome. Bars stated in advance:
distinct verified 0/8; excerpt verified 8/8.

## Result (one run, no iteration)

- Distinct same-chord re-renders: **verified 0/8, suspect 0/8,
  wave ≥0.40 in 8/8** (wave 0.541–0.637). Hard-negative power
  evidence: waveform-hard distinct pairs exist synthetically and
  none verified or suspected.
- Excerpt positives: **verified 0/8** (suspect 4/8, wave
  0.871–1.0, envelope up to 0.998) — bar NOT met. Cause named:
  supplement omitted landmark/IDF, so verifier paths B/C were
  disabled, and pure-tone chord frames give centred-spec
  0.099–0.397, below path-A spec ≥0.35 mostly. Deployed verifier
  includes landmark/IDF; real v8 controls crop verified 16/16
  pad, 16/16 noise, 16/16 sparse. Synthetic excerpt failure is a
  supplement-form bound, not a refit trigger and not real-control
  evidence either way.
- Overall supplement verdict: **distinct-power PASS, excerpt bar
  FAIL as written** — recorded, not rescued, not re-run in altered
  form.

## Bound carried into v9

Real pad hard-negative power remains NOT ESTABLISHED (v8 controls
wave≥0.40 distinct pad pairs 0/120, bar ≥8). Synthetic same-chord
re-renders bound the mechanism only: wave-hard distinct chords do
not verify under path A. Same-preset real re-renders could still
verify/suspect at unknown rate; disposition quarantines both
clips, so the cost is pool size/minima, not scored validity.
Synthetic material fills no real denominator.
