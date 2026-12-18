# TinyTunes proof-state table (single source)

Updated 2026-12-18. If prose elsewhere disagrees with this table,
this table wins. Labels are earned only by pre-barred tests;
honest UNKNOWN is never failure, false confidence is.

## Naming

| Claim | Label | Evidence |
|---|---|---|
| Texture naming on known/tuned material | `tuned-on-known` | FIX rounds on known ranges |
| Blind naming on unseen real audio | **FAIL-known, not proven** | pilot 2/6, corpus-blind seed7 5/24, FIX2/FIX3 failed; texture exam live, prediction hashed, ear pending |
| Exact instrument/voice identity | UNKNOWN | taught rendered music classes PASS on scored subset only (ear/bars incomplete) |
| Words/lyrics | UNKNOWN | synthetic sung vocab chance-level 12.5%; real not established |
| Kind naming (dog/piano/speech…) | NOT ESTABLISHED | candidate outputs 16 texture names, cannot create kind information |

## Confidence / proof_state

Producer/global `proof_state` remains **`uncalibrated`** even where
individual fields earned fixture calibration. Per-field disposition
(score-half, ±0.15 bar, coverage 1.0, absent failures 0):

| Field/kind | Label |
|---|---|
| loudness, tempo, melody, sections, separation, picture | `calibrated-on-fixtures` |
| naming overall; drum, rumble, sparse kinds | `calibrated-on-fixtures` |
| fan, frying, rain, scratch kinds | `uncalibrated` (parked; stated ~0.79 vs synthetic measured 1.00) |
| stereo lossless class | `calibrated-on-fixtures` (score stated 0.863 vs measured 1.00) |
| shared/AAC stereo | `uncalibrated` (no encoder ground truth) |
| absent evidence (silence/empty/no frames) | UNKNOWN = `null` + basis naming what is missing; never a floor number |
| heuristic fields (melody/formant/lattice/connections grades) | `estimated`, not `measured` |
| deterministic transforms only | `measured` |

Schema v2: main result + connections grades + ML format
(`confidence_unknown_mask` = 1 exactly where confidence was null).
Old v1 JSON/.ttml are historical, mask-unknown, never reinterpreted
as all-measured. Detail: `docs/confidence-calibration.md`,
`research/symbolic/confidence-proof/`.

## Ear / universality

Ear verification before **and** after every gated programme, owner
names first in own words. One programme ≠ universality. Current
ladder position: no ear-verified programme completed yet
(synthetic BEFORE-ear material fail; real-bark ear-before 4/12
FAIL; texture ear pending). "Universal ear" is endpoint language
only, never a current claim.

## Learning

CORA / final-boss learning: **not authorized** until answers are
earned (blind truth + known-answer dataset). Manifesto is direction,
not a build order: `research/final-boss-ai/files/MANIFESTO.md`.
