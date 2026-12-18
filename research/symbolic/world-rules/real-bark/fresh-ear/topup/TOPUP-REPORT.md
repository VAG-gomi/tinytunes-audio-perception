# M1 top-up acquisition — STOP, echo shortage; no sealed set

- Date: 2026-12-17. Task B under owner hold-everything delegation.
  Twin: Modder v4 governs / v5 crucible shadow.
- Prior verdict untouched: ear-before FAIL 4/12, positives 4/6,
  rivals 0/6 vs bars ≥9/12, ≥5/6, ≥4/6; seed unspent; set burned;
  after-ear reserved untouched. No owner listening presented, no
  seed/training/push/release/claim. No synthetic filling.
- **Verdict: STOP — minima not met, M2 sealing not done.** Sealing
  would require violating Tier-A, duration, loudness, licence, or
  disjointness rules. Bars unchanged.

## Achieved (new admitted, Tier-A + 1–8 s + gain-only loud-feasible
## to −16±1 LUFS under −1 dBTP + CC0/CC-BY per clip + uploader
## disjoint from after-ear and burned sets)

| Stratum | New admitted / minima | Combined eligible* | One-attempt need |
|---|---:|---:|---:|
| echo | **0 / 4** | **0** | 2 → **short 2** |
| layered | 2 / 4 | 2 | 2 → met for one attempt only |
| imitation | 4 / 4 | 5 | 2 |
| knock | 4 / 4 | 4 | 2 |
| clap/drum | 3 / 3 | 4 | 2 |
| other animal | 4 / 4 | 4 | 2 |
| positive | 2 / 2 | 12 | 7–9 |

\* Existing strict eligible (disjoint after+burned, supply audit)
plus new admitted. Two-attempt supply (protocol §8) additionally
short layered 2 and echo 4.

19 clips admitted, licence 100% CC0/CC-BY, attribution in
`ATTRIBUTION.md`, evidence text (title/description/tags/labels)
stored per clip in `topup-registry.json` (registry fix from
TOPUP-PLAN applied). File SHA-256 verified at merge.

Sources (declared routes, audio local/private, preview surface not
used except none): FSD50K per-file via HF mirror of Zenodo FSD50K
(other/positive/knock/clap); Vocal Imitation Set v1.1.3 Zenodo
1340763 CC-BY-4.0, included rater-passed Bark imitations,
range-extracted single files, participant IDs hashed (imitation);
ARCA23K Zenodo 5117901 split-zip range-extracted single files,
per-clip Freesound licence from ARCA metadata (layered).

## Why echo is zero (exact failure chain)

- FSD50K Tier-A echo candidates: 2 (54823 hall/reverb, 183992 own
  echo), both duration 24–29 s, out of 1–8 s band.
- ARCA23K Bark-class echo candidates: 450180 CC0 and 66620 CC-BY,
  both ~17.4 s, out of band; 260777 is self-made/edited reverb
  SFX (manipulated, rejected); 99185 burned; 545440/545441 splash
  second-event remainder pair.
- BSD10k echo-text dog candidates: 3, all contaminated
  (crickets/insects/traffic foreground, Tier C).
- Freesound-direct search (licence+duration filtered) identified
  9 echo / 4 imitation candidates by title, then provider returned
  HTTP 403; stopped that provider for this task, candidates
  unverified and not admitted. Openverse API returned HTTP 429 on
  first queries; stopped, no retries. Wikimedia Commons and
  Internet Archive searches returned no usable CC0/CC-BY echo or
  imitation supply.
- Layered FSD50K strict candidates 4, all 13–28 s; ARCA plural-dogs
  descriptions supplied the 2 admitted; 499491 missed loudness by
  0.15 LU (achieved −17.15 at peak cap).

Screening scale: knock 248 candidates screened for 4 admitted
(59 duration, 173 loudness-infeasible, 12 further screened in
round 1 overlap), clap 160 for 3 (38 duration, 50 loudness).
Joint eligibility is far below TOPUP-PLAN candidate estimates;
that estimate is falsified, bars were not moved.

## What was NOT done

- No sealed calibration/scored set, no acceptable sets written or
  hashed, no clips presented to owner, no listening asked.
- No seed, training, push, release, or claim. Proof stays
  `tuned-on-known / calibrated-on-fixtures`; repo v0.28.2.0
  unchanged; CORA waits.

## Next gate (owner/parent decision, zero listening burden until sealed)

Echo supply needs one of: (a) Freesound-direct acquisition in a
later session via API token/account route (provider blocks above
were session-level, not proof of absence — 9 title candidates
already listed in `freesound-candidates.json`); (b) owner ruling
amending echo Tier-A/duration definition with claim bound restated;
or (c) owner ruling dropping/replacing echo stratum (claim and
difficulty change, after-ear rebuild). None taken silently here.
Once echo ≥2 eligible (one attempt) or ≥4 (two attempts) and
layered +2 for two-attempt cover: M2 seal (hash-rank selection,
calibration 8 separate, scored 12 + 2 fillers, acceptable sets
English+Bangla sealed + SHA-256, achieved loudness on delivered
MP3), then owner ear ~35–45 min split sittings, listen + name only,
one-by-one identity echo-back, ear before+after every time.

v5 shadow: conversion — scarcity converted from priced estimate to
measured joint-eligibility law per stratum; kill criteria §8
unchanged; correction carry — reverb clap admission withdrawn on
plainness symmetry, provider blocks recorded as session bounds not
absence proof.
