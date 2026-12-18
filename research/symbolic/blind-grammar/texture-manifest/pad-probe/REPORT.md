# Pad metadata probe — sustained tonal bed / pad new-source feasibility

**Date:** 2026-12-17 · **Amended manifest (design-only):**
`b5f7a8b251d6433143d77a0116d84043c107d7b430be9455a4e13ddf73f18b99`
· Twin: Modder v4 governs, v5 crucible shadow. All bars must pass,
no rescue, no synthetic filling, piano forbidden as pad.
Reproducible: `probe_pad.py` → `counts.json`
(sha256 `05bccbea3085d50db61eacb153c0d6e523617aef4059e061a5d927c58b83d9fd`,
run twice byte-identical; counts reconciled
eligible + excluded-by-reason = candidates in every cell).

**Metadata only.** No audio download (BSD `audio.zip` files were not
fetched), no seed/draw/training/candidate run, no account creation,
no commit/push/release/claim upgrade. Proof stays
`tuned-on-known / calibrated-on-fixtures`; blind naming stays
FAIL-known/unproven; CORA waits; grammar gate unchanged.

## Verdict

**The pad stratum is not dead, but pool minima are NOT ESTABLISHED
yet.** The synth-pad tag family clears ≥41 selectable / ≥16
uploaders at metadata upper bound — in the deduped union and under
every strict sensitivity except one named definition variant — while
organ and choir remain below minima in every source probed (STOP for
those families). Per-clip duration ≥2 s, session/pack disjointness,
fingerprint and privacy-content screens cannot run metadata-only, so
no count here establishes the pool; it establishes that a credible
route exists conditional on the owner pinning the exact family
definition in the next amended hash and authorizing acquisition for
the audio-stage screens. Seed/draw/acquisition are not authorized by
this probe.

| Family (primary tag definition) | Union eligible clips/uploaders | Capped selectable (≤5/up) | A20/B20/cal1 partition | Minima 41/16 |
|---|---:|---:|---|---|
| synth-pad sustained chord | **92 / 34** | **72** | feasible (exact DP) | **PASS at metadata upper bound** |
| organ sustained chord | 15 / 11 | 15 | infeasible | **STOP below minima** |
| choir sustained | 12 / 4 | 9 | infeasible | **STOP below minima** |
| combined 3 families (dedupe by ID) | 111 / 47 | 90 | feasible | PASS at metadata upper bound |

Licences in synth union: CC0 68, CC-BY 24. Max uploader share
0.207. Text-wide evidence sensitivity (family + sustained tokens
anywhere in title/tags/description instead of tags only): synth
125/44 capped 92, organ 27/17 capped 27, choir 15/6 capped 12 —
organ/choir still STOP even under the looser evidence rule.

## Sources probed (provider bounds)

- **FSD50K local metadata** (51,197 clips, already held; no
  network). No per-clip duration field; dataset range 0.3–30 s, so
  the 2 s lower bound is NOT ESTABLISHED per clip.
- **BSD35k-CS** (Zenodo record 19187100; 33,829 Freesound clips
  uploaded 2025-04-01…2026-01-27, crowd-sourced BST class, cropped
  ≤30 s). Only `metadata.zip` (4.4 MB) fetched once; md5
  `9876254ce2ed845691a9a76efe13fe5a` matches the record page;
  kept in `raw/` so no re-fetch is needed. Per-clip licence
  (CC0 25,035 / CC-BY 6,811 / CC BY-NC 1,983), uploader, title,
  tags, description present; **no per-clip duration field**.
  This is the source that changes the pad picture: it is a recent
  Freesound slice FSD50K never curated, in the same ID/uploader
  namespace as the burned registry.
- **BSD10k** (Zenodo record 17233905; 10,309 expert-labelled
  Freesound clips, cropped ≤30 s). Only `metadata.zip` (1.8 MB)
  fetched once; md5 `7569ecaae70e0ec5eb05c1b59196eef3` matches the
  record page. Title/tags only (no description field), no duration
  field. Overlaps FSD50K by ID (dedupe executed).
- **Wikimedia Commons Action API**: 15 sequential search queries
  (descriptive User-Agent, `gsrlimit=100`, all HTTP 200; responses
  saved in `raw/commons/`). Duration/licence/uploader are known per
  returned page. Returned unique pages: synth-pad 44, organ 0,
  choir 6; eligible after text-evidence + licence + duration
  screens: **0 in all three families among returned pages**.
  Commons-wide totals are **NOT ESTABLISHED, not zero**: Commons
  full-text search recall here is query-bound (strict AND/phrase
  semantics returned mostly full-length performances, CC BY-SA or
  public-domain, >30 s). Commons usernames are a different
  namespace from Freesound burned uploaders; identity equivalence
  is UNKNOWN, so burned-uploader exclusion was not applied by name
  coincidence.
- **Freesound-direct: NOT retried** (403 in a prior session;
  provider block = hard stop). **Openverse: NOT retried** (429 in
  prior sessions; hard stop). No retry through another route was
  attempted for either.

## Family definitions and screens (pinned in `probe_pad.py`)

Primary definitions are the `PAD-SOURCE-RESEARCH.md` proposal made
mechanical — tag-token evidence for Freesound-namespace sources:

- synth-pad: tag `pad|synth-pad|synthpad` AND tag
  `chord|chords|drone|drones|sustained|sustain|ambient`
- organ: tag `organ` AND tag `chord|chords|drone|drones|sustained|sustain`
- choir: tag `choir|choral` AND tag
  `chord|chords|drone|drones|sustained|sustain|humming`

Screens, first-match reason: licence CC0/CC-BY exact URL families
only (NC and Sampling+ excluded) → burned-id (115) →
burned-uploader (75 = 70 real-bark + 6 ESC-known) → exclusion
keywords in title/tags/description (single-note, multisample,
melody/melodic, lead, bass, drum(s), piano, practice, shout,
clap, children/child, speech, imitation/impersonation, cartoon,
echo, reverb, ringtone, privacy patterns) → duration 2–30 s where
known (Commons only). Cross-strata uploader allocation is
scarcest-first with pad first (amended manifest M1), so it does not
reduce pad; it will reduce later strata and must be recounted there
(A1). Union dedupes by Freesound ID across FSD50K/BSD35k-CS/BSD10k.

Per-source eligible (clips/uploaders, capped selectable):

| Family | FSD50K | BSD35k-CS | BSD10k | Commons returned |
|---|---|---|---|---|
| synth-pad | 16/4, cap 12 | **75/29, cap 59** | 4/3, cap 4 | 0 eligible / 44 pages |
| organ | 10/7, cap 10 | 3/3, cap 3 | 2/2, cap 2 | 0 / 0 pages |
| choir | 9/2, cap 6 | 2/1, cap 2 | 3/2, cap 3 | 0 / 6 pages |

Exclusion pressure is real and named: BSD35k-CS synth candidates
152 → 75 eligible (71 exclusion-keyword, 6 licence; top keywords
bass 42, reverb 24, melodic 17, piano 11 — keyword hits in long
descriptions, some may be negations, bound stated). BSD10k synth
94 → 4 (81 exclusion, of which multisample 77 — the old
multisample-pack concentration). FSD50K organ tag candidates
41 → 10 (29 exclusion: drums/reverb/multisample in descriptions).

## Refutation attempts (sensitivities on the synth union)

The primary definition was attacked before any PASS wording:

| Sensitivity | Clips/uploaders | Capped | 41/16 + partition |
|---|---:|---:|---|
| No ambient-only evidence (chord/drone/sustained required) | 56/26 | 53 | PASS |
| Exclude one-shot + ai-generated | 73/33 | 67 | PASS |
| Exclude strict mapping keywords (burst/sweep/pluck/percussive/groove/progression/arp/rain/screeching/bleep/note/one-shot/ai) | 59/25 | 55 | PASS |
| Combined strict (both above) | 44/20 | **41 exactly** | PASS, zero margin |
| BSD class restricted to music/synthetic-soundscape (no is-e instrument-sample class) | 45/22 | **41 exactly** | PASS, zero margin |
| Requires synth/electronic text evidence | 41/14 | 30 | **FAIL** |

Bounds this exposes, honestly:

1. **Definition decides.** If "synth-pad" is ruled to require
   explicit synth/electronic evidence in metadata text, the family
   fails uploader minima (41/14, capped 30) on current sources.
   The proposal definition (pad tag + sustained tag, no synth
   token required) passes because `pad` folksonomy also covers
   string/choir pads — which are canonical pad *texture* (FSD50K
   synth-eligible labels: 8 Singing, 6 Music, 1 Piano-labelled,
   1 Engine/fan — the last two are mapping-risk examples, not
   proof of texture). Owner must pin which reading binds in the
   next amended hash; neither is assumed here.
2. **Strict margins are exactly 41 capped.** Duration ≥2 s,
   fingerprint both-quarantine, session/pack and privacy-content
   screens will remove clips at acquisition. Primary capped 72
   has attrition room; strict capped 41 has none. Which screen
   set is pinned therefore decides whether attrition can be
   absorbed — a further reason the pin must precede acquisition.
3. **Class contamination:** BSD35k-CS synth-eligible classes are
   is-e (synth instrument samples) 29, ss-s (synthetic soundscape)
   14, fx-el 8, m-m/m-other 12, fx-ex/fx-other 7, m-si 3, plus
   fx-n/ss-other in the tail. Instrument-sample class definition
   is single notes/scales, yet titles show pad chords/one-shots;
   crowd-sourced class is noisy (dataset's own warning). Metadata
   cannot resolve actual texture (mapping proxy bound T-I3);
   ear subset grounds material later, cannot relabel.
4. **AI-generated material exists in the eligible set** (tagged
   `ai-generated` clips from the largest uploader; excluded in
   sensitivity, PASS survives). Gen-AI uploader preference is not
   in BSD metadata. Whether AI-generated pads are admissible is
   an owner ruling to pin, never silently counted as real synth.
5. **Concentration:** largest synth uploader contributes 19/92
   union clips (share 0.207); ≤5/uploader/set cap and exact-DP
   partition certificate already account for this at metadata
   level. Same-pack/session splitting is NOT ESTABLISHED (no pack
   field in BSD/FSD metadata; uploader proxy + fingerprint at
   audio stage).

## Organ-label route recount (amended screens)

The manifest's pinned FSD50K organ route was recounted under the
amended definition (Tier-A Organ label subset + sustained keyword
in text + not single-note + manifest global exclusions +
licence/burned): candidates 81, eligible **40 clips / 14 uploaders,
capped selectable 30** (excluded: licence 20, global
imitation/echo/reverb/cartoon/ringtone 21). This supersedes the
pre-amendment 31/10/capped21 as the current organ evidence — and
it is still **STOP below 41/16**, now on capped-selectable and
uploaders rather than raw clips. Removing the reverb/echo global
exclusion would raise the clip count but is a broadening the owner
has not ruled; it is named here, not applied (and per the parallel
A1 recount even the pre-modifier superset, 61/14 capped 34, stays
below minima, so organ STOP does not hinge on that screen).

## What is NOT ESTABLISHED (not zero, not pass)

- Per-clip duration 2–30 s for every Freesound-namespace count
  (≤30 s crop known; ≥2 s unknown). All union counts are upper
  bounds.
- Commons-wide eligible totals (query-bound search; 0 eligible
  among returned pages only).
- Freesound-direct and Openverse totals (provider blocks; not
  retried).
- Session/pack disjointness, near-duplicate fingerprint
  (fp-landmark-v1 ≥0.10, T-c fresh controls still owed),
  privacy beyond keywords, actual texture of any eligible clip.
- Pool freeze, A1 recount of the other seven strata under amended
  screens, HF recount without Alarm — unchanged, still owed.

## Decisions owed (owner; nothing runs without ruling)

1. **D-pad-pin:** pin the exact synth-pad family definition for
   the next amended hash — pad-tag reading vs synth-evidence
   reading (decides PASS/FAIL above), ambient-only evidence,
   one-shot/ai-generated admissibility, BSD class restriction,
   exclusion-keyword mechanics (A4/B4 token rules). Organ/choir
   families stay STOP unless a further source is authorized;
   combined-family pool (synth+organ+choir union 111/47) is an
   option to pin explicitly, not assumed.
2. **D-pad-acquire:** only after the pin + next amended hash
   (A2–A5, frozen scripts M9): authorize pool audio acquisition
   for duration/session/fingerprint/privacy screens. Attainability
   burn-risk ruling after the pad family is pinned (pad routing
   risk depends on source; amended stress gate order).
3. Bars unchanged: headline ≥128/160, per-stratum ≥14/20,
   UNKNOWN ≤24/160 + ≤6/20, identity 0, ear ≥18/24 + ≥15/24,
   prediction hash owner-shown before ear/reveal. Grouped-8 and
   CORA option 1 unchanged.

Rollback: delete `pad-probe/` + the STATUS pad-probe bullet;
manifest and hash untouched. Raw metadata zips in `pad-probe/raw/`
are licence-clear dataset metadata (BSD compilation CC BY 4.0;
per-clip licences as counted), retained to avoid re-fetching.
