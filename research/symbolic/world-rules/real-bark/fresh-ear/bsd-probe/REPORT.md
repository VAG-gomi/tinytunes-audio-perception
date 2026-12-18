# BSD35k-CS metadata-only echo licence counts probe — STOP, CSV not obtained (Zenodo 504); licence/taxonomy verified, echo count NOT ESTABLISHED

- Date: 2026-12-17. Owner-authorized D-E2 parallel probe. Twin:
  Modder v4 governs / v5 crucible shadow.
- Scope executed: web research + attempted metadata-file fetch only.
  **No audio download/acquisition, no ear, no seal, no seed, no
  training, no push.** Freesound-direct (403) and Openverse (429)
  were not retried. Bars unchanged ≥9/12, positives ≥5/6,
  rivals ≥4/6; ear-before FAIL 4/12 stands, seed unspent,
  combined eligible echo 1/2 for one attempt (short 1; short 3
  for two attempts), after-ear untouched.
- **Verdict: STOP — counts probe incomplete.** The metadata CSV
  exists, is small (4.4 MB) and licence-clear, and needs no
  account, but Zenodo was unreachable from this session's egress
  (below). Echo/dog-bark counts inside the CSV are therefore
  **NOT ESTABLISHED** — not zero, not estimated. Licence,
  taxonomy, field structure, and class/licence distributions
  below are verified from the Zenodo record page (crawled
  2026-11-24) and the DCASE 2026 Task 1 page.

## Provider bound (exact)

Four Zenodo requests this session, then stopped that provider:
record-files content endpoint → HTTP 404 (40 B); record page
file-download URL → HTTP 504 after ~61 s; records API (both the
page id 19187099 and the DOI id 19187100) → HTTP 504 after
~61 s; Zenodo root HEAD → HTTP 504 after ~61 s. The uniform
~61 s 504 is a gateway timeout on this session's egress path,
not a 403/429 rate-limit stop and not proof the dataset is
absent: the record page itself is indexed/crawled and lists
`metadata.zip` (4.4 MB, md5 `9876254ce2ed845691a9a76efe13fe5a`).
No mirror of the metadata CSV was found (web search: Zenodo and
DCASE pages only; no HuggingFace/GitHub copy). A later session
re-running the single 4.4 MB fetch is the whole remaining step;
nothing else in this probe needs redoing.

## Licence verdict — admissible route, per-clip screen mandatory

Source: https://zenodo.org/records/19187099 (v1, published
2026-03-23; citation DOI 10.5281/zenodo.19187100 — page id and
DOI id differ by one; both recorded here so a later fetch does
not guess).

- Dataset as a whole: **CC BY 4.0**.
- Per clip: each audio file keeps **its own Freesound CC
  licence**; the metadata CSV `license` field links the deed
  per sound. Distribution over 33,829 sounds: **CC0 25,035 /
  CC BY 6,811 / CC BY-NC 1,983** (sums to 33,829). Page warns
  CC BY-NC sounds must be excluded in commercial settings.
- Admissibility under the existing pool rule (CC0/CC-BY per
  clip only): **31,846 / 33,829 = 94.1% licence-admissible in
  principle**; the 1,983 CC BY-NC (5.9%) are excluded, same as
  FSD50K NC/Sampling+ exclusion. No licence-rule amendment is
  needed for this route. Attribution per CC-BY clip + dataset
  citation (Anastasopoulou & Font Corbera 2026) required at
  acquisition; audio stays local/private, never in the MIT repo.
- Metadata itself: fetching/reading the CSV under the dataset
  CC BY 4.0 is licence-clear. No account, no API key, no large
  archive needed for the counts probe (`audio.zip` is 35.1 GB
  and is **not** to be fetched; single-file/range extraction
  only, if a later acquisition is ruled).

## Taxonomy — no Bark label; strict Tier-A echo = 0 by construction

- Labels are Broad Sound Taxonomy (BST) second-level classes
  only: 5 top-level / 23 second-level, **single label per
  clip**, assigned by the uploader at Freesound upload time
  (crowd-sourced, unverified, expected noisy; `confidence`
  column empty). There is **no Bark/Dog label** at any level.
- Nearest class: **Animals (fx-a) 730 clips** (3.29 h) under
  Sound effects. Dog-bark clips could also sit under other
  classes if uploaders mislabelled (e.g. soundscapes), so
  fx-a is the priced search space, not a guarantee of where
  every dog bark lives.
- Consequence for protocol §4: Tier-A echo requires
  "Bark/Dog label + explicit echo/reverb/hall in
  title/description". BSD35k-CS cannot supply the label line,
  so **strict Tier-A yield is 0 regardless of CSV contents**.
  Any BSD echo candidate needs a ruled Tier-A amendment, e.g.
  fx-a class + dog/bark word in title/description/tags +
  echo/reverb/hall word in title/description (three text/class
  lines, none contradicting), with the claim bound restated.
  This is the §3C amendment class already priced in
  ECHO-SUPPLY-RESEARCH.md; it is not taken silently here.
  Whether the amendment is worth ruling on depends on the CSV
  text-screen counts, which are NOT ESTABLISHED (above) — the
  exact question D-E2 was meant to answer remains open until
  the 4.4 MB fetch succeeds.

## Metadata fields, duration, uploaders

CSV fields (record page): `sound_id` (Freesound ID, also the
audio filename), `class`, `class_idx`, `class_top`,
`confidence` (empty), `uploader`, `license` (deed link),
`title`, `tags`, `description`.

- **No duration field.** Audio is cropped to ≤30 s (range
  7 ms–30 s, mono 44.1 kHz WAV in the dataset; 152 h total).
  In-band (1.0–8.0 s) status of any candidate is unknown until
  a later authorized audio/range probe — same bound FSD50K
  metadata carried. The owner-approved D-E1 mechanical-excerpt
  rule is the priced route if a candidate is long, under its
  own predeclared hash; not assumed here.
- **Uploaders present** in metadata, so uploader-disjointness
  screening against calibration/scored/after-ear/burned is
  mechanically possible once the CSV is in hand. Upload window
  2025-04-01–2026-01-27 (BST category required at upload since
  April 2025).
- **Overlap/burned-ID risk: real, screenable, not negligible.**
  Canonical-ID law applies (same Freesound recording reappears
  across datasets). The recent upload window makes overlap
  with the mostly older FSD50K/ARCA pool unlikely for most
  clips, but the local pool/topup already contains high
  Freesound IDs from the same era, and the same uploaders can
  be active in both. Disjointness must be checked by
  `sound_id` + `uploader` against registry + top-up registry +
  burned/after-ear sets before any candidate counts. Counts
  below are pre-screen upper bounds for that reason too.

## Counts (verified page-level; CSV-level echo counts NOT ESTABLISHED)

| Quantity | Count | Source |
|---|---:|---|
| Sounds total | 33,829 | Zenodo page |
| CC0 / CC BY / CC BY-NC | 25,035 / 6,811 / 1,983 | Zenodo page |
| Licence-admissible (CC0+CC BY) | 31,846 (94.1%) | derived |
| Animals (fx-a) | 730 (2.16% of dataset) | Zenodo page |
| Echo+dog/bark text candidates | **NOT ESTABLISHED** | CSV not obtained |
| …of which CC0/CC-BY, disjoint, in-band | **NOT ESTABLISHED** | CSV + duration unknown |

Upper bound logic only: any echo candidate must come from the
730 fx-a clips (priced search space) or a mislabelled clip
elsewhere; licence screen removes ~5.9% dataset-wide (fx-a
licence mix unknown). For scale, strict echo text rate in the
FSD50K Bark+Dog pool was 2/152 — if a similar rate held over
an unknown dog subset of fx-a, yield could be single-digit,
but that is an analogy, **not a count**, and must not be quoted
as supply.

## Feasibility vs need (≥1 more echo = one attempt; ≥3 = two attempts)

- **NOT ESTABLISHED for either.** The route is licence-clean
  and the search space (730 fx-a) is large enough that ≥1
  text candidate is plausible, but plausibility is not supply:
  text-screen yield, licence mix within fx-a, disjointness,
  duration/loudness joint eligibility, and the Tier-A
  amendment ruling all stand between the CSV and one eligible
  echo clip. Joint eligibility in top-up ran far below
  candidate estimates (knock 248 screened → 4 admitted); the
  same discount must be expected here.
- Even a successful CSV screen does not seal anything: it
  prices whether the Tier-A amendment (D-B1) is worth ruling
  on, then acquisition + mechanical screens under a fresh
  predeclared rule, then M2 seal.

## Decisions for parent/owner (zero listening burden)

- **D-B1 (deferred, not yet ripe):** Tier-A amendment for
  BSD-sourced echo (fx-a + dog/bark text + echo text). Do not
  rule until CSV counts exist; ruling blind repeats the
  estimate-as-supply defect.
- **Next mechanical step (no ruling needed beyond existing
  D-E2 authorization):** re-run the single `metadata.zip`
  fetch (4.4 MB, md5 above) in a later session when Zenodo
  egress works, then text-screen fx-a (and, as a variant,
  all classes) for echo-family + dog/bark text, CC0/CC-BY,
  ID/uploader-disjoint; publish aggregate counts + rejection
  counts, no candidate IDs in the report. If Zenodo 504s
  again, that is a second session bound, still not absence.
- Parallel alternatives already priced remain: fixture-
  validated v2 contamination screen re-probe of the four
  excerpt sources; echo stratum ruling (last resort). This
  probe neither advances nor blocks them.

## What was NOT done

No audio downloaded, no clips admitted/sealed/presented, no
acceptable sets, no owner listening, no seed/training/push/
release, no Freesound/Openverse retry, no large archive
fetched. Proof stays `tuned-on-known / calibrated-on-fixtures`;
repo v0.28.2.0 unchanged; CORA waits. Failed-download
artifacts were deleted; `counts.json` beside this report
carries the page-level counts with CSV-level fields null.

v5 shadow: conversion — "BSD route unknown" converted to
licence/taxonomy/field-structure verified + one named missing
artifact (4.4 MB CSV, md5 pinned) + strict-Tier-A-zero named
as a construction fact, not a supply finding; kill criteria
unchanged; correction carry — 504 recorded as session egress
bound, never as dataset absence, and analogy rate explicitly
refused as a count.
