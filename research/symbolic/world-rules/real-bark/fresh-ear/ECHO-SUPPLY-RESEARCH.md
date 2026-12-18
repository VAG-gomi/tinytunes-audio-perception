# Echo supply research — licence Tier-A routes, no provider retry

- Date: 2026-12-17. Research only: **no download, no account, no API
  key, no sealed set, no owner listening, no seed/training/push.**
  Freesound-direct (403) and Openverse (429) were **not retried** in
  this task; both remain session-level provider stops, not proof of
  absence. Twin v4 governs / v5 crucible shadow.
- State priced: ear-before FAIL 4/12 (positives 4/6, rivals 0/6) vs
  bars ≥9/12, ≥5/6, ≥4/6 all must pass, seed unspent, set burned.
  Fresh protocol: calibration separate, one-by-one identity echo-back,
  Tier-A labels only, 1.0–8.0 s, achieved −16 LUFS ±1 gain-only
  no limiter/EQ, uploader/session-disjoint from calibration/scored/
  after-ear/burned. Top-up admitted 19; combined eligible positive
  12, imitation 5, knock 4, clap/drum 4, other 4, layered 2
  (one attempt only), **echo 0** (need 2 for one attempt, 4 for the
  two-attempt budget). Owner burden constraint: zero collection,
  zero account.

## Recommendation (one route first)

**R1 — Mechanical-excerpt probe of the four already-identified long
Tier-A echo sources, under a predeclared window rule.** This is the
only route found that can supply real echo bark inside every existing
bar (licence, Tier-A text, duration band, loudness, disjointness,
zero owner burden) without changing the claim's subject. It needs
one explicit ruling (D-E1 below) because trimming is an edit beyond
the protocol's gain-only presentation rule; it must not be taken
silently. Supply is **not proven** until the probe measures windows:
this card prices the route, it does not admit clips.

The four sources (already named in `topup/TOPUP-REPORT.md`; no new
candidate IDs are published here, so nothing future-selectable is
revealed beyond what that report already named):

| Source | Licence (per clip, verified in local metadata) | Tier-A evidence | Why currently out |
|---|---|---|---|
| FSD50K 54823 | CC BY 3.0 | Bark+Dog labels; title/description hall + "very fine reverb"; tags barking/dog/field-recording/hall | 24–29 s, out of band |
| FSD50K 183992 | CC0 | Bark+Dog labels; description dog "reacts to its own echo" (**hedged** "probably"; growl tags; owner-discipline speech risk in text) | 24–29 s, out of band |
| ARCA23K 450180 | CC0 | Bark class; title/description "sled dog bark whine distant echo" (**whine = second vocalisation in text**) | ~17.4 s, out of band |
| ARCA23K 66620 | CC BY 3.0 | Bark class; description balcony dog, "Echo caused by a labyrinth of tile-covered buildings" (**title names a cowbell — second-event text to screen**) | ~17.4 s, out of band |

Probe design (predeclared before any audio is fetched, in a later
authorized session):

1. One excerpt per source recording/uploader, ever. Multiple windows
   from one recording are **not** disjoint supply; calibration and
   scored excerpts must come from different sources/uploaders, and
   from uploaders disjoint from after-ear/burned (already true of
   these four by the top-up screen).
2. Window rule mechanical, no listening-selection: e.g. first
   onset-anchored window (energy/onset detector, fixed pre-roll and
   fixed length inside 1.0–8.0 s) meeting predeclared screens —
   bark-event energy present, no second-event label/text trigger in
   window metadata, loudness-feasible gain-only to −16±1 LUFS under
   −1 dBTP on the delivered MP3. Rule, detector, and screens hashed
   in the manifest before selection; rejection counts published.
3. Licence: CC0/CC-BY permit excerpting/adaptation; attribution
   records must indicate the excerpt (start/end) as a change for
   CC-BY clips. Audio stays local/private, never in the MIT repo.
4. Claim bound restated: discrimination of plain bark from
   **excerpted windows of real echo/reverb recordings**, 1–8 s,
   loudness-normalized. Duration band and composition unchanged, so
   no duration cue leaks stratum (the defect a duration-widening
   amendment would create, §3D).
5. Yield arithmetic, honest: 4 sources → at most 4 excerpts.
   ≥2 passing = one attempt supplied; 4 passing = two-attempt echo
   supply. Quality is uneven (hedged echo, whine, cowbell text
   above): a strict second-event screen could leave as few as 1
   clean source (54823). **Attainability NOT ESTABLISHED** until
   measured. Layered remains short 2 for two attempts regardless;
   one-attempt sealing does not wait on layered top-up.

## 1. FSD50K metadata variants — exhausted (measured locally)

Licence verified: FSD50K as a whole CC-BY, each clip its own
Freesound licence (CC0/CC-BY/CC-BY-NC/CC Sampling+), per-clip licence
in `dev/eval_clips_info_FSD50K.json`
(https://zenodo.org/record/4060432). Only CC0/CC-BY admitted here;
NC/Sampling+ excluded as before.

Variant audit run this task on local FSD50K metadata + ground truth
(no download), same disjointness as top-up (registry IDs and
after-ear/burned uploaders excluded), Bark+Dog labels, no
speech/music/voice/shout labels, CC0/CC-BY: base 152 clips /
114 uploaders. Echo-family text yields:

- Strict current Tier-A (echo/reverb/reverberation in title/
  description + bark/dog word): **2 clips / 2 uploaders** — exactly
  54823 + 183992, both long. Widening the term list to
  hall/echoing/echoes/reverberant: still 2. Tags-only echo/reverb
  evidence: 0. Dog-label-without-Bark + echo text: 0. Echo text
  without bark/dog word: 0. Tunnel/stairwell/canyon/indoor/room
  text: 0 each.
- "Distant" text: 4 clips / 3 uploaders (duration unknown — FSD50K
  metadata carries no duration field). Distant ≠ echo (attenuation/
  low-pass, no necessary reflection tail): using these renames the
  stratum and the claim (§3C), it is not a Tier-A widening for free.

Conclusion: no metadata-variant reading of FSD50K supplies in-band
echo. The two strict candidates are the excerpt-probe sources above.

## 2. Other dataset routes — licence-verified, priced

| Route | Licence (verified) | Echo Tier-A prospect | Verdict |
|---|---|---|---|
| ARCA23K | Release CC BY 4.0; each clip own Freesound CC licence + attribution in `train.json` (https://explore.openaire.eu/search/result?pid=10.5281/zenodo.5117901) | Local audit: Bark class 340, echo-family text + CC0/CC-BY + disjoint = 3 (450180, 66620, + 260777 self-made edited reverb SFX, rejected manipulated) | Exhausted except excerpt probe R1. Single-label only: no second-event label screen, weaker than FSD50K |
| BSD10k | Dataset CC BY 4.0; per-clip own CC licence in metadata CSV (https://zenodo.org/records/19868804) | Local audit: echo-family + dog text + CC0/CC-BY + disjoint = 3, all contaminated foreground (crickets/birdsong/city, Tier C per top-up) | Exhausted as screened |
| **BSD35k-CS** (new) | Dataset CC BY 4.0; per-clip own CC licence; CC0 25,035 / CC BY 6,811 / CC BY-NC 1,983; Freesound uploads 2025-04–2026-01, metadata CSV with title/tags/description/uploader/licence (https://zenodo.org/records/19187099) | **Unscreened.** Recent uploads → canonical Freesound IDs likely disjoint from pool (must verify by ID + uploader). Weakness: labels are Broad Sound Taxonomy second-level classes, not Bark — label granularity for dog is UNKNOWN from sources read; Tier-A second line may rest on title/description/tags only, which is an amendment (§3C), not current Tier-A | **R2: metadata-first probe** (CSV only, no audio until text screen passes). Zero owner burden. Yield unknown; do not promise supply |
| Wikimedia Commons | Per-file licence on description page; Commons accepts CC0/CC BY/CC BY-SA/public domain, rejects NC-only (https://commons.wikimedia.org/wiki/Licensing). CC BY-SA is outside the current CC0/CC-BY admission rule | Category "Dogs barking" 124 files, mostly video/image; few audio files; search found no echo/reverb-described dog bark audio. Per-file manual audit, Muse-side | Low yield; sweep only if R1/R2 fail. Admitting BY-SA = licence-rule amendment, priced §3E |
| ESC-50 / ESC-10 | ESC-50 whole CC BY-NC 3.0; ESC-10 subset (incl. Dog, 40 clips × 5 s) CC BY 3.0, per-clip attribution in LICENSE (https://raw.githubusercontent.com/inthirties/ESC-50/master/LICENSE) | No echo labels/text in ESC metadata; clips are Freesound excerpts, source IDs overlap pool (canonical-ID disjointness check mandatory); echo evidence would need source-page text not distributed with ESC | Bounded, low yield; not Tier-A as distributed |
| UrbanSound8K | CC BY-NC 3.0, non-commercial only (https://urbansounddataset.weebly.com/) | dog_bark ≤4 s excerpts from Freesound, no echo metadata, ID overlap | NC bound: private diagnostic only, never admitted pool (existing ruling stands) |
| AudioSet | Labels CC BY 4.0, ontology CC BY-SA 4.0; **audio is YouTube content under uploaders' rights, not distributed** (https://www.datasetfinder.co/blog/audio-event-detection-datasets) | No licence-clear audio route | Rejected (existing ruling stands) |
| iNaturalist sounds | Per-sound licence; default CC BY-NC, some CC0/CC BY; filterable by sound licence (https://help.inaturalist.org/en/support/solutions/articles/151000170738-how-to-use-inaturalist-search-urls) | Domestic-dog sound observations rare; echo description unlikely; species ID + description is a weak Tier-A pair | Low yield, not recommended before R1/R2 |
| Internet Archive | Per-item licence varies, much NC/unknown | Already searched in top-up: no usable CC0/CC-BY echo supply | Exhausted as screened |
| Freesound-direct | Per-sound CC0/CC-BY/CC-BY-NC; API needs account token | 9 title candidates already listed in `topup/freesound-candidates.json`, unverified; provider 403 stopped that session | **Not retried here.** Later-session route only; account burden conflicts with zero-account constraint unless Muse-side account is explicitly ruled acceptable. Deferred behind R1/R2 |

Canonical-ID law for every Freesound-derived route (ARCA/BSD/ESC/
UrbanSound/FSD50K): disjointness is by Freesound sound ID +
uploader, never by dataset filename — the same recording reappears
across datasets.

## 3. Amendments and substitutes — claim/burden/disjointness priced

### A. Synthetic echo transform of admitted real bark
Convolve/delay a plain real bark to manufacture an echo rival.
Supply unlimited, duration/loudness controllable, sources disjoint
if each source bark is used once and never as a positive/calibration
clip. **Claim change is fundamental:** discrimination of manufactured
reverb tail, not real echo recording — the same category error the
owner already ruled on when synthetic burst was renamed and refused
as bark material. As scored rival: not recommended. As calibration
exemplar only (scored echo stays real): teaches the cue, but
calibration clips are Tier-A real by protocol; mismatch between
taught cue and scored material is a new confound. Either use needs
an explicit ruling + claim bound; IR licence must also be recorded.

### B. Owner recording
Rejected under current constraints: collection burden on owner
(explicitly zero), single dog/room/session cannot supply
calibration + scored disjointly, owner knows the source (priming),
privacy of home audio. Optional bound only if owner volunteers
unasked; never a planned route.

### C. Amend Tier-A definition
- Tags as evidence line / Dog-label-only / synonym widening:
  measured yield in FSD50K = **0 new** (§1). No reason to amend.
- "Distant/hall/indoor" as echo proxy: distant yields 4/3 uploaders
  in FSD50K (duration/loudness unknown). Renames stratum to
  echo-or-distant, calibration cue changes, after-ear reserved echo
  clip no longer matches stratum → after-ear rebuild forced.
  Difficulty at same bars changes (distant bark may be easier or
  harder — NOT ESTABLISHED). Ruling + claim restatement required.
- BSD35k-CS text-only Tier-A (no Bark label): same class of
  amendment; only worth ruling on if R2 metadata probe shows
  candidates exist.

### D. Amend duration band
Widen echo only (e.g. ≤30 s): admits 54823/183992 whole, but long
clip becomes a stratum cue (duration leak), integrated loudness
over sparse long material may fail −16±1 gain-only, owner listening
time rises, claim bound splits by stratum. Widen all strata:
full pool re-audit + after-ear rebuild. Both worse than excerpt
rule R1, which preserves the band. Not recommended.

### E. Amend licence rule (admit CC BY-SA and/or NC)
BY-SA (Wikimedia): private local ear use with attribution is
licence-compatible in principle, but sharing adapted material
(excerpts/MP3 package beyond private use) triggers ShareAlike;
pool rule CC0/CC-BY was owner-ruled, amendment needs ruling, and
no echo-described Commons supply was found anyway. NC
(UrbanSound/ESC-50 whole): conflicts with MIT-repo/commercial
bound; private-diagnostic-only ruling stands. Neither amendment
buys demonstrated echo supply. Not recommended.

### F. Drop/replace echo stratum
Replace echo rival with e.g. a second layered/imitation/other, or
move echo to positive-context. Bars keep their numbers but
difficulty drops (one of three hard rivals removed → rival pass
needs fewer hard conversions), claim loses echo discrimination
entirely, comparability with burned set composition lost, and the
after-ear reserved set (built with echo rival) must be rebuilt
disjointly before any machine run. This is a claim change, not a
supply fix. Priced as last resort if R1+R2 both fail; needs owner
ruling (diagnosis D2, still open).

## 4. Decisions for parent/owner (zero listening burden until sealed)

- **D-E1 (recommended):** approve excerpt rule R1 as written
  (one excerpt/source, mechanical predeclared window, screens +
  rejection counts, excerpt indicated in attribution, claim bound
  "excerpted windows of real echo recordings"), then authorize a
  probe session fetching only the four named sources. Pass ≥2 →
  one-attempt M2 sealing can proceed; pass 4 → two-attempt echo
  supply (layered +2 still owed for two attempts).
- **D-E2 (parallel, cheap):** authorize BSD35k-CS metadata-CSV
  probe R2 (no audio) to test whether text-screen candidates exist
  and what BST label granularity actually is, before any Tier-A
  amendment is debated.
- If both fail: D2 stratum ruling (§3F drop/replace, or §3C
  distant rename) with after-ear rebuild priced in — not silent
  bar/definition movement.
- Not recommended: synthetic scored echo (§3A), owner recording
  (§3B), duration widening (§3D), licence widening (§3E),
  Freesound account route before R1/R2 (§2).

## 5. What was not done

No download/account/API key; Freesound/Openverse not retried; no
clips admitted, sealed, or presented; no acceptable sets written;
after-ear untouched; bars ≥9/12 ≥5/6 ≥4/6 unchanged; FAIL 4/12
stands, seed unspent; proof `tuned-on-known /
calibrated-on-fixtures`; repo v0.28.2.0 unchanged; CORA waits.

v5 shadow: conversion — "echo shortage" converted from absence
claim to measured exhaustion per route (FSD50K variants 2 long,
ARCA 3 incl. manipulated, BSD10k 3 contaminated) plus one
unprobed route (BSD35k-CS) and one rule-gated route (excerpt);
kill criteria unchanged; correction carry — excerpting named as
edit requiring ruling, not absorbed into gain-only presentation.
