# Output-Fields Sub-Card — Adversarial Stress Test

Target: OUTPUT-FIELDS-SUBCARD.md v1. Method: refutation first —
each claim challenged with a counterexample before PASS.

## Scores /60

- Diagnosis/scope 8/10 — export-vs-measurement split named; but
  independence is new measurement wearing export clothing.
- Schema exactness 6/10 — variable-length and formula gaps below.
- Parity/compat 7/10 — rounding declared; float-order and strict
  consumers under-specified.
- Size/runtime 6/10 — estimates plausible; no per-field kill switch.
- UNKNOWN/coverage 8/10 — null discipline strong; span merging and
  partial-frame rules missing.
- Bars/gates 7/10 — release gate separate; partial-ship loophole.
Total **42/60 — CONFIRM WITH AMENDMENTS.**

## Must-changes

M1. **Independence algorithm is not frozen by naming it.** Cluster
grouping thresholds, decorrelation estimator, sync window, grade
cutoff all change verdicts. Card must require numeric algorithm
spec hashed in implementation manifest before code, with fixture
truths; "declared in manifest" without hash-before-code is tuning
room. Same for θ_formant, lattice f0 floor, lr_track_asymmetry.

M2. **Variable shapes invite consumer crashes.** peaks [T][3] fixed
good; cluster_energy_share [T][8] fixed good; but unknown_spans,
bin Hz header, and error-object shape need exact schema; error
object must still carry schema/coverage/frames keys.

M3. **Phase wrap + coherence gaming.** Coherence estimator
undefined; a loud bin can show high coherence while phase velocity
is meaningless. Define estimator, require magnitude floor, and
fixture: loud static tone + quiet chirp must not yield coherent
velocity on quiet bins.

M4. **Split spectra floor rows are fake data.** dB rows at floor
during silence will be read as measurement by any consumer missing
unknown_spans. Emit null rows instead; floor value only in header.

M5. **Size cap has no enforcement path.** 12 KB/s with split+phase
at 2dp: long files (470 s) = 4.6 MB JSON may break app/API payload
limits. Add per-field opt-in sub-flags and a declared max-duration
or field-subset rule; cap breach = field omitted with reason
`size_cap`, coverage 0, never truncated frames.

M6. **Parity exactness vs float order.** Python/Rust FFT and median
implementations diverge in last bits; rounding to 2dp dB can flip
at boundaries. Require boundary-tolerance rule: exact after rounding
except values within 0.5 ulp of rounding boundary, counted and
capped (≤0.1% of values), else FAIL. Independence tolerance alone
is not enough.

M7. **Baseline contamination.** Implementing on FIX3 tree mixes
uncommitted naming changes into producer identity; parent manifest
producer hash then ambiguous. Require clean-tree implementation or
snapshot hash of full tree (tracked+untracked) declared; default
recommendation clean `fdf622f` branch.

M8. **Opt-in flag input-production asymmetry.** Candidate run with
--connections vs comparators without is fair only if parent manifest
declares it; card must state flag state is part of producer identity
and stage-0 audit records it per producer.

M9. **Partial ship loophole.** Bar note allows individual fields by
owner ruling but acceptance bar 1 says all six; clarify partial =
new scope ruling + parent card amendment (connections bounded),
not implementer choice.

M10. **Runtime +25% aggregate hides per-field blowup.** Split/phase
reuse claim unverified; require per-field runtime table and kill
criterion: any field >+15% alone returns for re-card.

## Should-changes

S1. unknown_spans merging rule (adjacent same-reason spans merged,
sorted, non-overlapping) + validator test.
S2. Partial tail frame: emit frame with nulls + span, frames count
includes it; state explicitly.
S3. Formant peak sorting stability across frames (identity swaps
fake velocity): declare tracking/sorting rule, fixture crossing
formants.
S4. Stereo_fine at 0.25 s on quiet windows: balance noise; require
energy floor below which null (`low_energy` reason).
S5. Schema doc single-source + generated validator from same spec
to prevent doc/code drift.

## Survived refutation

Additive-key compat, null-never-zero, mono UNKNOWN, release gate
separation, connections-off byte-identical bar, no proof upgrade —
all sound as written.
