# Fresh ear set — top-up acquisition plan (M1, not yet executed)

- Date: 2026-12-17. Companion to `SUPPLY-AUDIT.md` (STOP:
  existing pool short). This file prices M1 only; **no download
  done or claimed here.** Twin v4 governs / v5 shadow; bars
  ≥9/12, ≥5/6, ≥4/6 unchanged; max 2 attempts (§8); ear
  before+after every time; no seed/training/push/release.

## Admission minima (new, Tier-A + loud-feasible + in-band)

Sized for two attempts (calibration + scored per attempt,
fillers carried by topped-up clap/knock/positive), audit
reserve included. Supersedes protocol §7 quantities, which
underpriced layered/knock/clap/other (see audit).

| Stratum | Eligible now | Admit new ≥ | Notes |
|---|---:|---:|---|
| echo | 0 | 4 | ≥3 uploaders/sessions; no second-event contamination |
| imitation | 1 | 4 | ≥3 uploaders; explicit human-source text required |
| layered | 1 | 4 | explicit multiple-dogs text; no speech labels |
| knock | 0 | 4 | denser/repeated knock only passes loudness screen |
| clap/drum | 1 | 3 | fresh calibration needed (anchor fails §5) |
| other animal | 0 | 4 | animal-labelled; human shout/yell is not this stratum |
| positive | 12 | 2 | two-attempt cover if fillers draw positives |

All CC0/CC-BY per clip, licence URL + attribution recorded per
clip; NC/SA/Sampling+/unknown admitted 0. Freesound-direct
supplement expected for echo/imitation (FSD50K has no such
labels); preview-codec surface declared if used, original
fidelity not claimed. Audio stays local/private, never in the
MIT repo.

## Screening funnel (candidate targets are estimates)

Observed joint-eligibility rates in remainder are low
(knock 0/5 loud-feasible, clap 1/6, other 0/4), so protocol
§7's ~1.5× candidate multiplier is insufficient. Screen
candidates metadata-first, measure loudness/duration before
admission, admit only feasible Tier-A; hash-rank selection
within admitted Tier-A at sealing, no hand-picking, no
listening-selection.

Candidate screening targets (estimate, stop when admission
minima + reserve met): echo ~12, imitation ~8, layered ~10,
knock ~16, clap/drum ~12, other ~10, positive ~6.

Eligibility gates, predeclared, applied pool-wide blind to
assignment: licence CC0/CC-BY; duration 1.0–8.0 s; Tier-A
two independent evidence lines, none contradicting (§4,
plainness audit symmetric on positives); loudness-feasible
gain-only to −16 ±1 LUFS under −1 dBTP, gain within ±18 dB;
privacy text screen; near-duplicate quarantine; recording-
and uploader/session-disjoint across calibration / scored /
after-ear reserved / burned sets.

## Registry fixes required at M1

- Store description + tags evidence text (or a source snapshot
  reference) per clip, not only `description_sha256` — §4
  Tier-A audit must be re-runnable from the registry.
- Route/preview/burned/licence-evidence fields must be
  produced by checks, not hardcoded assertions (acquisition-
  report correction, 2026-12-17).
- Publish rejection counts by reason/stratum in the manifest;
  candidate files never fill denominators.

## Then M2 sealing (only after M1 minima pass)

Fresh manifest + hash; hash-rank selection; calibration 8
(CAL-1…CAL-8, separate session, every distinction ear-shown,
CalA bark anchor reuse §5-valid, clap anchor not reused);
scored 12 + 2 disclosed fillers, one-by-one identity echo-back,
no rest default, no summary counts; acceptable sets
English+Bangla incl. family rules sealed + SHA-256 before any
listening; achieved LUFS/true-peak measured on delivered MP3
per clip, table sealed until scoring, pass/fail counts public
before listening. Owner burden ~35–45 min split sittings,
listen + name only. FAIL/INCOMPLETE burns heard clips, seed
unspent; second FAIL/INCOMPLETE = kill criterion, re-diagnosis
+ owner ruling before any third attempt.

v5 shadow: conversion — §7 remainder counting converted to
joint-eligibility law (a clip counts only if duration ×
loudness × Tier-A × disjointness all pass); kill criteria §8
unchanged; correction carry — clap anchor reuse withdrawn on
measurement, not absorbed silently.
