# Pad combined sustained-chord recount — metadata only

**Date:** 2026-12-17 · Owner ruling: pad combined sustained-chord
family, exclude AI-generated / one-shot / single-note; ambient
alone is not sustained-chord evidence. Reproducible:
`recount_pad_combined.py` → `counts.json` sha256
`2a4424bc3098ee0b0cc3a0127f74218acc2bce9e01c35e388e3fa9ea073562fb`
(run twice byte-identical; admitted + excluded-by-reason =
candidates asserted per family/source).

**Metadata only.** No audio download, seed, draw, training,
candidate run, account, commit/push/release/claim. Sources:
already-local FSD50K metadata + BSD35k-CS/BSD10k `metadata.zip`
in `../pad-probe/raw` (md5-verified). Freesound-direct/Openverse
not retried (provider blocks). Wikimedia Commons excluded from
pool sources (0 eligible among returned pages, namespace differs).

## Definition pinned

Union, dedupe by Freesound ID, of tag-token families:
synth-pad (`pad|synth-pad|synthpad` + `chord|chords|drone|drones|
sustained|sustain`), organ (`organ` + same sustained tags), choir
(`choir|choral` + sustained tags or `humming`). Screens:
CC0/CC-BY only → burned 115 IDs / 75 uploaders → exclusion
keywords (single-note, multisample, melody/lead/bass/drum/piano/
practice/shout/clap/child/speech/imitation/cartoon/echo/reverb/
ringtone/privacy) → AI-generated → one-shot.

## Counts vs minima 41 selectable / 16 uploaders

| Family | Clips/uploaders | Capped ≤5/up | Partition | Verdict |
|---|---:|---:|---|---|
| synth-pad | 51/24 | 48 | feasible | PASS upper bound |
| organ | 15/11 | 15 | infeasible | STOP alone |
| choir | 12/4 | 9 | infeasible | STOP alone |
| **combined union** | **70/37** | **66** | **feasible** | **PASS metadata upper bound** |

Combined licences CC0 42 / CC-BY 28; sources FSD50K 20,
BSD35k-CS 46, BSD10k 4; max uploader share 0.114.
Comparison: probe primary combined (ambient allowed, AI/one-shot
counted) was 111/47/cap90; owner exclusions + no-ambient rule
cost 41 clips and still clear minima with capped margin 25.
A1 organ-label route 40/14/cap30 STOP is superseded as the family
definition, not erased.

## Bounds — NOT ESTABLISHED

Per-clip duration 2–30 s (no duration field), session/pack
disjointness, fingerprint, privacy-content, actual texture.
Pad is first in cross-strata order (not reduced by claiming);
later strata recount at pool freeze under combined-pad claiming.
Pool freeze NOT ESTABLISHED until owner-authorized audio screens.
Texture tests sound shape, not synth-source proof; BSD crowd
classes are noisy (mapping proxy bound).

Rollback: delete `pad-combined/`; prior manifest hash remains
in STATUS history.
