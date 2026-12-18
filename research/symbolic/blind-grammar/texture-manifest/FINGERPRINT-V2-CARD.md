# Fingerprint v2 amendment card — texture blind exam

Twin: Modder v4 governs safety/task-card/verification; v5 crucible
shadow. Card+manifest only. No seed, draw, pool freeze, prediction,
ear, training, candidate run/tuning, commit, push, or release.
Candidate untouched (pins re-verified at manifest build).

## Failure being amended

v6 `fp-landmark-v1` threshold 0.10: fresh controls transforms
288/288 fire, noise/sparse distinct 0/120, cross 0/768, but pad
within-texture distinct false-fire **8/120**, max score 0.2165.
Pool diagnostic minima passed all 8 strata; pool NOT frozen, seed
blocked. Threshold was fitted on burned sparse controls
(48/48, distinct max 0.050) — sparse evidence never established pad
identity discrimination.

## Diagnosis: generic chord vs recording identity

Landmark tokens are quarter-semitone peak pairs `(q1,q2,dt=1..3)`
with no amplitude, phase, envelope, or rarity weight. A sustained
chord repeats the same pitch-pair tokens every frame, so distinct
pads sharing root/chord/preset accumulate offset-consistent votes
by construction. The score measures *pitch-content similarity*,
not *same recording*. Development diagnostics on the burned v6
controls (design input only, never fresh evidence): distinct pad
landmark median 0.024, 8/120 ≥0.10; IDF-weighted landmark distinct
pad max 0.191 vs transform-4 min 0.407; aligned waveform distinct
pad max 0.516; flat log-spectrogram correlation distinct pad max
0.925 and envelope max 0.985 (generic-chord shape — veto evidence
only, never positive identity); per-frequency-centred spectral
correlation distinct pad max 0.705. Synthetic counterexample:
distinct same-chord sine pads reach landmark 1.0 and waveform
0.892, but centred-spectral ≈0 — waveform alone also insufficient
for periodic material. Hence conjunction, below.

## Identity definition (leakage purpose)

Verified identity = same underlying recording content, including
excerpt/crop, gain, polarity, MP3-64k, 4 kHz lowpass, uint8
quantize, and combinations. Alternate take / re-render of same
musical material is NOT verified identity; uploader/session
disjointness governs that path. Cross-uploader re-upload of the
same recording is the target. Retrieval misses below landmark
0.10 are unrecoverable: v2 claims false-quarantine control, not
improved duplicate recall.

## Design: fp-identity-v2 (frozen_scripts/fingerprint_v2.py)

Stage 1 retrieval only: landmark ≥0.10 ⇒ SUSPECT, never identity,
never quarantine by itself. Stage 2 verification, exact math in
frozen script: IDF-weighted landmark votes (IDF corpus = frozen
pool + burned 115 only, never controls), alignment restricted to
top-20 landmark-implied offsets ±512 samples/16-step, absolute
waveform correlation, per-frequency-mean-centred log-spectral
correlation at best offset, coverage = overlap/min-length with
absolute overlap ≥1 s. Verified iff coverage ≥0.50 AND
(weighted ≥0.30 AND wave ≥0.60 AND centred-spec ≥0.35) OR
(weighted ≥0.50 AND centred-spec ≥0.60). Thresholds were chosen
after seeing burned-control diagnostics — disclosed; fresh
controls are the only unbiased evidence and are spent once.
Attainability is NOT ESTABLISHED: codec/lowpass noise and crop
alignment may fail; a STOP is a valid outcome, no refit.

## Fresh-controls gate (next, separate authorization)

New 16 clips/texture (pad/noise/sparse), clips+uploaders disjoint
from v6 controls, pool selectable, and burned; licence CC0/CC-BY;
hard-negative pad stratification by same-root/chord or
same-preset-family metadata where available. If <8
landmark-positive pad distinct pairs, gate is UNDERPOWERED STOP,
not pass. Transforms: v6 six + combined crop+MP3+gain = 7/clip,
112/texture. Bars all must pass: transform verified ≥107/112 per
texture AND ≥14/16 per variant; verified false-fire 0/120 within
each texture and 0/768 cross; pad suspect false ≤12/120;
conditional-on-landmark-positive and unconditional rates both
reported. One run; controls burned regardless; failure STOP, no
threshold refit on fresh set, no second fresh set without new
card/hash/owner ruling. Control supply counts must be proven
metadata-first before acquisition; <16/texture = STOP.

## Quarantine disposition

Verified within-drawn: both quarantined. Verified or suspect vs
burned: drawn excluded. Suspect within-drawn: both quarantined
(validity over pool cost; suspect rate is the measured cost).
Max 3 rounds same-seed redraw minus quarantined; hub degree >4
STOP; below 41 cap2/21 any stratum STOP; transitive closure via
quarantine graph logged with pair scores; no manual listening.
Pair scale: 91,348 comparisons/round as v6; stage-2 runs only on
landmark suspects, candidate volume logged, budget STOP if
suspect pairs exceed 5,000/round (compute/false-quarantine guard).

## What does not change

Candidate, strata, bars, ear, seed procedure, pool diagnostic
counts, burn-risk ruling already given. Diagnostic pool hash is
not a freeze. Seed only after: owner approves v7 hash → fresh
controls gate PASS → pool freeze under v2 quarantine → owner-shown
pool/anonymized hashes → CSPRNG seed.
