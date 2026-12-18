# Attempt engine v4 design: Monte Carlo + active shield (2026-12-12)

Owner architecture direction (2026-12-11): the attempt engine is
missing Monte Carlo and an active shield defence, from
PROTOCOL_SINGULARITY (Active Shielding design manifest; MC-v0.3
paired Monte Carlo harness). This design maps both onto
TinyTunes. Status: design for owner ruling, not built.

## Why v1–v3 are not enough (evidence)

- v1: score under-weighted onsets; winner traded onsets away.
- v2: equal parts let the engine sacrifice picture (37.5%).
- v3: picture-weighted score fixed the trade, but breeding
  winners explores only near known recipes; 60 attempts found
  no improvement and answered nothing about channels.
- Common flaw: one scalar score silently converts every domain
  of error into every other. Nothing accounts for where error
  went. That is exactly what the shield forbids.

## Active shield mapping

Incoming threat = reconstruction error, multidimensional:
picture, bands, tonality (flatness/YIN), onsets, loudness,
sections. Each domain owns a capacity = the ruled D8 bar.
Every attempt is processed through the pipeline, no shortcuts:

  attempt -> analyze (tool re-measures) -> domain decomposition
  -> absorption (error within capacity) -> conversion (error
  changed form, e.g. picture error bought tonality) -> waste
  (acceptable residue) -> bleed (bar broken) -> recovery
  (next attempt routed away from the bleeding domain)

Conservation invariant, checked per attempt:
  total error = harvested (information recovered)
              + waste (residue within capacity)
              + bleed (capacity exceeded)
An attempt whose accounting does not close is invalid evidence,
reported, never silently dropped (MC failure philosophy).

Defence rules:
1. No domain may bleed to pay another domain without the
   conversion being named in the attempt record.
2. Picture capacity is the D8 held bar; bleed there is
   structural damage, weighted above all waste.
3. Absorption never equals protection: passing bars by
   conversion is recorded as conversion, not as recovery.
4. Overheated domain (repeated bleed across attempts) routes
   sampling away until it cools: the sampler respects the
   shield, the shield does not obey the sampler.

## Monte Carlo mapping

Paired OFF/ON, same controlled sequence (MC-v0.3): for each
sampled recipe and seed, run channel OFF and channel ON
(melody, separation, envelope, picture) on identical segments.
Delta = ON - OFF per domain, shield-accounted. This answers
the owner's original question with paired evidence: which
stored information carries the replication, domain by domain.

- Observer separation: the gate/shield account never enters
  the decoder; decoder theory and measuring instrument stay
  separate programs.
- Raw evidence preserved: every attempt record kept (genes,
  seed, per-domain harvest/waste/bleed), invalid pairs visible.
- Distribution, not single run: N paired replicates, report
  median and spread of deltas, not one winner.
- No hidden optimization: sampling distribution declared in
  advance; the harness does not tune toward a desired result.

## Prototype scope (first build, workspace only)

1. Shield account function: given original + reconstruction
   analyses, produce per-domain harvest/waste/bleed with
   conservation check. Unit-checked against v1–v3 winners
   (their known trades must appear as named conversions).
2. Paired sampler: N=20 random recipes x 4 channels OFF/ON
   x 1 segment (Kun quiet) = 160 decodes, about 30 minutes.
   Report per-channel delta distributions.
3. No evolution in v4 prototype: sampling + shield first,
   breeding only after the accounting is trusted.

## What this does not claim

Monte Carlo sampling does not create information the tool did
not store. The shield does not fix phase. Together they make
the search honest and wide: what the stored measurements can
and cannot rebuild becomes measured fact, domain by domain,
which is the evidence the phase decision needs.
