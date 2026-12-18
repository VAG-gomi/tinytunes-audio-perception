# TinyTunes government architecture (design, 2026-12-12)

Owner direction: TinyTunes should not do everything in one
place. Many parts, each one job, like a government: separation
of powers, so the system behaves well as code grows.

## The problem today

One file measures everything. Each new channel (peakiness
today) slows the whole pass and risks settled parts. Decoder,
shield, and namer live in workspace scripts, not in the
architecture. Failure in one part can corrupt all.

## The parts

1. **Core (the constitution).** Holds contracts only: window
   size, sample rate, the measurement schema, version. No
   measuring, no naming. Changes rarely, by ruling.
2. **Measurement ministries.** One module each: loudness,
   bands, onsets/tempo, picture, peakiness, melody,
   separation, timbre, sections/arc, unknowns. Each receives
   samples, returns its field, knows nothing of other fields.
   Each testable alone against synthetic ground truth.
3. **Decoder ministry.** Rebuilds audio from measurements
   only. Never reads original audio. Its contract is the
   schema; if a field is absent, it says so.
4. **Shield ministry.** Accounts reconstruction error per
   domain against the D8 capacities: harvest, waste, bleed,
   conversions. Pure observer; builds no theory in.
5. **Monte Carlo ministry.** Paired channel on/off sampling,
   identical seeds. Evidence producer for new channels.
6. **Namer ministry.** Reads measurements, names content
   with evidence labels. Separate from the tool; the tool
   measures, the namer judges.
7. **Gate ministry.** The D8 bars as ruled, plus the owner's
   ear as final bar. Reports pass/fail per bar, never blends.

## Contracts between parts

- Schema versioned; a part declares which schema it reads.
- A measurement field is added only after paired evidence
  (Monte Carlo + shield) and owner ruling, as peakiness was.
- No part imports another part's internals; only schema data
  crosses borders.
- Every part has its own tests; the exam tests the whole
  government, unit tests test each ministry.

## Migration, safely

Refactor one ministry at a time out of the single file,
verifying byte-identical output on Kun and Weight of Reason
after each extraction. No behaviour change during migration;
new channels (peak position next) are added as new
ministries after the borders exist. Rollback is one commit
per ministry.

## What this buys

Growth without collapse: a new sense is a new ministry, not
surgery on the whole body. Failure stays inside its border.
Speed work targets one ministry. The verification paper can
describe each part's contract and evidence separately.
