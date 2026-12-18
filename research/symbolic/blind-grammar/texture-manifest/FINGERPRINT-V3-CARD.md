# Fingerprint v8 waveform-primary amendment card — texture blind exam

Twin: Modder v4 governs safety/task-card/verification; v5 crucible
shadow. Card+manifest only. No controls, seed, draw, pool freeze,
prediction, ear, training, candidate run/tuning, commit, push, or
release. Candidate untouched.

## Failure being amended

v7 fp-identity-v2 fresh controls FAIL, burned, no refit: transform
verified pad 97/112, noise 90/112, sparse 95/112 (bar 107/112);
crop/combined 7–10/16 per texture, quantize 12–15/16, gain/codec/
lowpass 16/16. Crop weighted medians sat at the 0.30 gate (noise
0.296, sparse 0.312, pad 0.400) while wave/spec medians were high:
excerpt identity is waveform-evident, landmark frame phase does not
survive crop, and alignment restricted to landmark-implied offsets
missed true offsets (sparse crop wave min 0.267 at wrong offset).
Pad within verified-false 1/120 was waveform-near-identical
(wave 0.978, spec 0.756, weighted 0.724) — likely metadata-distinct
same recording; pad landmark-positive pairs 3/120 UNDERPOWERED.

## Design: fp-waveform-v3 (frozen_scripts/fingerprint_v3.py)

Waveform-primary, no landmark retrieval gate: every compared pair
is alignment-searched. Exact math frozen in script: mono 16 kHz,
global mean removed, box-average decimate ×8 to 2 kHz, FFT
normalized cross-correlation at every offset with overlap ≥1 s,
top-20 separated peaks (suppress ±0.25 s, offset 0 always included,
rank correlation then coverage), full-rate refine ±16 samples,
absolute waveform correlation (polarity = same recording).
Centred-spec: per-frequency-mean-centred log-spectral correlation,
1024 FFT/512 hop/Hann at refined frame lag. Envelope: centred
log-RMS correlation, 4096 window/512 hop, variance floor
std ≥0.005 else 0 (flat periodic beating is not modulation).
IDF-weighted landmark score computed supporting-only, corpus =
frozen pool + burned 115, never controls.

Verified iff coverage ≥0.90, overlap ≥1 s, and any path, where
micro = envelope ≥0.35 or centred-spec ≥0.65:
  A wave ≥0.60 and spec ≥0.35 and micro
  B wave ≥0.95 and weighted ≥0.10 and micro
  C weighted ≥0.50 and spec ≥0.60 and envelope ≥0.35
Suspect iff not verified, coverage ≥0.50, and
(wave ≥0.50 and spec ≥0.20) or weighted ≥0.30.
Thresholds chosen after burned v6/v7 diagnostics — disclosed;
attainability NOT ESTABLISHED, STOP valid, no refit.

Synthetic checks executed at card stage (not controls): exact crop
verified wave 1.0; polarity crop verified; identical sine pad
verified; distinct same-chord sine pad suspect not verified
(wave 0.996 phase-aligned, spec 0.598, envelope 0 by variance
floor, coverage 1.0 — micro gate is load-bearing). Offset-sign and
periodic-peak defects were caught by these synthetics and fixed
before hashing.

## Distinct same-preset and adjudication

Alternate take/re-render is NOT verified identity by definition.
No reclassification: a waveform-near-identical metadata-distinct
pair counts verified-false in controls; the corpus-contamination
lottery is explicitly accepted, bounded by metadata source/session
screening at selection (outcome-blind, never verifier score).
Same-preset phase-aligned renders with real envelope modulation
may be indistinguishable from excerpts; quarantine cost, not
discrimination, is the honest claim there.

## Retrieval ceiling and compute

No landmark ceiling: all 91,348 comparisons/round waveform-searched
(drawn-vs-burned + within-drawn + same-uploader pool). Remaining
ceiling: overlap <1 s or coverage <0.90 verified (suspect-only),
pitch/time/EQ/reverb transforms outside identity definition,
coarse decimation aliasing. Compute: coarse stage benchmarked
synthetic 30 s pair 0.121 s → worst-case projection ~3.1 h/round
single-core before refine; refine only coarse/weighted candidates
(coarse ≥0.35 or weighted ≥0.30), suspect budget 5,000/round STOP,
projected >4 h/round STOP, compute logged. Equivalence vs brute
force on burned pairs required at gate execution.

## Fresh-controls gate (next, separate authorization)

New 16/texture pad/noise/sparse, clips+uploaders disjoint from
v6+v7 controls, pool selectable+reserve, burned; licence CC0/CC-BY;
supply counted metadata-first (<16 STOP; sparse/pad supply after
v7 consumption NOT ESTABLISHED). Pad hard negatives metadata
same-root/chord/preset; <8 wave≥0.40 pad distinct pairs =
UNDERPOWERED STOP. Transforms 7/clip incl combined, bars all must
pass: verified ≥107/112/texture and ≥14/16/variant; verified
false 0/120 within each, 0/768 cross; suspect false ≤3/120 each
texture, ≤12/768 cross (graph-derived: 10% pair rate collapses
drawn stratum via hub/transitive quarantine). One run, burned
regardless, failure STOP, no refit, no second set without new
card/hash/owner ruling. Redesign-cycle cap: v8 is third fingerprint
design; further cycle needs explicit owner ruling naming it.

## Quarantine disposition

Verified/suspect within-drawn: both quarantined. Verified/suspect
vs burned: drawn excluded. Max 3 rounds same-seed redraw minus
quarantined; hub degree >4 STOP; below 41cap2/21 STOP; graph +
scores logged; no manual listening.

Seed only after: owner approves v8 hash → fresh-controls PASS →
pool freeze under v3 quarantine → owner-shown hashes → CSPRNG seed.
