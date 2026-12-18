# Pad stratum (`sustained_tonal_bed_pad`) — new-source research

**Date:** 2026-12-17 · **Scope:** research only. No audio downloaded,
no seed, no draw, no training, no manifest file edited. Web
search/fetch text + already-local FSD50K metadata only.
**Owner rulings taken as fixed:** pad is sustained-only; stop if
below minima; grouped-8 strata; CORA option 1 (texture PASS =
texture evidence only). Bars unchanged. No synthetic filling,
no piano substitution, no organ-any broadening (186 clips /
36 uploaders rejected as fake risk; organ sustained-keyword
subset 31/10, capped-selectable 21, is below the amended
minima of **≥41 selectable clips / ≥16 uploaders**).

## Verdict

**One credible route exists, and its counts are NOT ESTABLISHED
yet: Freesound-direct** (the full Freesound catalogue, of which
FSD50K is only a 51,197-clip curated subset), probed
metadata-only under pinned tag families. Every other route
researched is blocked honestly below — licence, single-session,
single-note, or synthetic-render reasons, not count reasons.
If the Freesound-direct probe also lands below 41/16, the
owner's stop rule applies: pad stops NOT ESTABLISHED. There is
no honest fallback broadening.

## Route 1 — Freesound-direct (recommended probe, counts pending)

Why it is the only route that can satisfy all constraints at
once:

- **Licence-clear per clip.** Each sound carries its own licence
  (CC0 / CC BY / CC BY-NC, plus retired Sampling+ on old
  uploads); search/API filters by licence, so admission can pin
  exact CC0/CC-BY only, excluding NC, SA and Sampling+.
- **The missing families exist as tags.** FSD50K has no choir or
  synth-pad label; Freesound folksonomy has `pad`, `synth-pad`,
  `choir`, `choral`, `organ`, `chord`, `drone`, `sustained`
  tags in combinations FSD50K never curated.
- **Duration is metadata.** Unlike FSD50K `clips_info` (no
  duration field), Freesound search/API exposes duration, so
  the 2–30 s screen can run *before* any audio acquisition.
- **Burned/disjoint continuity.** Freesound IDs and usernames
  are the same namespace as the burned registry (115 IDs,
  70 real-bark + ESC-known = 75 uploaders) and the other seven
  strata's FSD50K pools. Burned exclusion and cross-strata
  uploader disjointness are therefore mechanically checkable,
  not a fresh start that resets the burn.
- **Metadata access without audio.** APIv2 text search filters
  on tag / licence / duration / username and returns
  id/name/username/licence/duration/tags/pack. It needs a free
  API token (account) for search; original-file download needs
  OAuth2 and is *not* part of a metadata probe. Openverse's
  keyless audio API indexes Freesound with licence filters
  (`license=cc0,by`) and duration, but does not verify licences
  itself — usable for a first count, with per-clip licence
  re-verified at Freesound before admission. Freesound also
  exposes uploader Gen-AI preference (added 2026); whether to
  screen on it is an owner decision to pin, not assume.

### Indicative counts seen (NOT Tier-A evidence)

These are unfiltered or partly-filtered search-page counts from
web fetch; none has licence + duration + burned + uploader-cap
screens applied, so none may be quoted as pool size:

| Query (Freesound browse) | Count | Caveat |
|---|---:|---|
| tag `synth-pad` + licence CC0 | 31 | Below 41 alone, before duration/burned/cap screens; CC-BY not included, broader `pad` tag not included |
| tags `analogue`+`synth`+`pad` | 226 | All licences; crawl dated 2026-04, stale |
| tags `experimental`+`pad`+`electronic` | 136 | All licences |
| tags `pad`+`atmosphere` | 31 | All licences, narrow combo |
| aggregator mirror tag counts: pad ≈1,222, choir ≈438, organ ≈149 | — | Third-party mirror, licence-unfiltered, demonstrably incomplete (FSD50K alone has 332 Tier-A organ candidates); indicative of tag existence only, never a source |

Reading: the narrowest canonical family (synth-pad, CC0 only)
is already 31, so a union of pinned families across CC0+CC-BY
*may* clear 41/16 — or may not, once duration, burned,
single-note/melody exclusions and the ≤5/uploader cap bite.
That is exactly what the metadata probe must measure. No
count in this report establishes feasibility.

### Tier-A families to pin for the probe (proposal, owner rules)

Tier-A must be re-derived for folksonomy tags, not copied from
FSD50K label-subset logic. Proposed mechanical families —
required tags AND licence ∈ {CC0, CC-BY} AND duration 2–30 s,
minus exclusion keywords in title/tags/description
(single-note, multisample, melody, lead, bass, drum, piano,
practice, shout, clap, children, speech, imitation, cartoon):

1. **Synth-pad sustained chord:** (`pad` OR `synth-pad`) AND
   (`chord` OR `drone` OR `sustained` OR `ambient`).
   *Requires owner ruling:* a synth pad is a real uploaded
   recording of a synthesizer, not synthetic filling by us —
   but if "real" in the owner's ruling means acoustic-only,
   this family is out and the route likely stops. The old
   modifier screen's `synth*`/`loop*`/`layered` exclusions
   kill this stratum's canonical material (stress M2) and must
   be re-derived per family in the amended manifest, not
   waived silently.
2. **Organ sustained chord:** `organ` AND (`chord` OR
   `sustained` OR `drone`), excluding melody/single-note.
   This is the same family that failed inside FSD50K (31/10);
   Freesound-direct is a larger catalogue, so it is retested,
   not assumed.
3. **Choir sustained:** (`choir` OR `choral`) AND (`chord` OR
   `drone` OR `sustained` OR `humming`). Synthetic-choir pads
   must be disclosed as their own subfamily or excluded by
   keyword, per the same ruling as family 1 — never silently
   counted as real choir.

Screens after family admission, same as T-d plus pack/session
proxy: burned-id (115) → burned-uploader (75) → cross-strata
uploader exclusion vs the other seven strata → ≤5 clips per
uploader per set, A/B uploader-disjoint, same-pack clips not
split across A/B (pack = session proxy), calibration clip
separate → ≥41 selectable / ≥16 uploaders or STOP.
Overlap disclosure: clips already in the FSD50K organ-any pool
can re-enter via tags; the probe must report that overlap and
exclude any ID admitted to another stratum. Fingerprint
(fp-landmark-v1 ≥0.10) and privacy-content screens still need
owner-authorized audio acquisition later; metadata counts
remain an upper bound.

## Route 2 — Other FSD50K sustained families (blocked)

Computed locally from already-held FSD50K metadata with the
exact T-d screens (licence, burned, modifier), for families
never pinned. Sustained-keyword subset uses the same
`sustain*/drone/pad/held/chord*/ambient` proxy as the organ
sensitivity:

| Family | Admitted clips/uploaders | Sustained-kw clips/uploaders (capped ≤5) |
|---|---:|---:|
| Bowed string | 1602/45 | 52/5 (19) |
| Accordion | 50/13 | 8/2 (6) |
| Harmonica | 124/24 | 1/1 (1) |
| Brass | 943/32 | 149/7 (17) |
| Wind instrument | 2317/40 | 96/4 (8) |
| Singing | 303/104 | 9/6 (9) |

Every sustained subset fails the 16-uploader minima by a wide
margin (multisample-pack concentration), and admitting any of
these families "any" is the same fake-risk broadening the
owner rejected for organ — plus strings/accordion/brass were
never in the manifest's pad proposals. Blocked; not a rescue.

## Route 3 — Choir/organ research datasets (blocked: session)

Licence-clear on paper, structurally unusable for a blind
pool needing ≥16 uploaders and A/B session disjointness:

- **Choral Singing Dataset** (CC BY): 16 singers, one choir,
  3 pieces. Slicing takes = same session/ensemble in A and B.
- **Dagstuhl ChoirSet**: 13 singers, 2 pieces + exercises.
  Licence conflict: Zenodo/mirdata say CC BY 4.0, the project
  website says CC BY-NC-SA 4.0 — unresolved, so not
  licence-clear even before the session problem.
- **ESMUC Choir Dataset**: 12 singers, 3 pieces, one session;
  licence not stated on the fetched Zenodo page (not verified).
- **Cantoría Dataset** (CC BY): one professional quartet,
  11 songs. One ensemble = one "uploader" honestly counted.
- **ORgAN dataset**: 30 organists, same repertoire, 2 organs;
  licence not stated on the fetched page, and the material is
  melodic performance, not sustained bed — excerpt-slicing it
  into "pad" would be manufacturing the stratum.

Counting singers/organists as "uploaders" to reach 16 would be
exactly the fake the minima exist to prevent. Blocked.

## Route 4 — Sample libraries / single-note datasets (blocked: synthetic)

- **NSynth** (CC BY 4.0): 305,979 monophonic single notes;
  organ family 36,577 notes. Single pitch is the texture
  opposite of pad; rendering chords from notes is synthetic
  filling. Blocked.
- **VCSL / VSCO 2 CE** (CC0): real pipe-organ and string-section
  *single-note* multisamples from one or two recordists; no
  choir in either. Same rendering problem, plus uploader
  count ≈1. Blocked.
- **FreePats organ banks** (CC0): rendered emulations
  (setBfree/Aeolus), not recordings. Blocked.

## Route 5 — Music catalogues and archives (blocked: Tier-A/licence)

- **AudioSet**: labels CC BY, audio is YouTube under uploaders'
  terms — not licence-clear. Blocked.
- **Jamendo**: per-track CC licences exist (CC-BY subset is
  real), but material is full songs with genre/mood tags, not
  a sustained-bed label family; excerpting tracks manufactures
  clips and melody/rhythm leakage is uncontrolled. Not Tier-A.
- **Wikimedia Commons / Musopen / Internet Archive**:
  per-item licences mixed (CC BY-SA, PD, CC0, unclear),
  mostly melodic performances, uploader/session metadata too
  messy to pin mechanically. Not a Tier-A source; at most a
  hand-curated supplement, which the blind design forbids.
- **Aggregators** (SFX mirrors, stem-separation catalogues):
  derivative copies, licence not source-verified, some
  AI-separated. Never a source of record. Blocked.

## Decisions owed (owner)

1. **D-pad1 — synth admissibility:** is a real uploaded
   synth-pad / synth-choir recording admissible pad material,
   or is pad acoustic-only (organ + real choir)? This decides
   whether family 1 exists. No silent assumption either way.
2. **D-pad2 — probe authorization:** authorize a
   Freesound-direct **metadata-only** probe (API token account
   or Openverse keyless first count; no audio download) with
   the pinned families/screens above, folded into the amended
   manifest with M1–M3/M5. Result is a count vs 41/16, nothing
   more.
3. **D-pad3 — stop confirmation:** if the probe lands below
   41 selectable / 16 uploaders, pad stops NOT ESTABLISHED
   under the existing ruling — no fallback to organ-any,
   strings-any, dataset slicing, or rendered chords.

Nothing here changes bars, grouped-8, or CORA option 1.
Proof stays `tuned-on-known / calibrated-on-fixtures`;
blind naming stays unproven; no seed until pad is resolved
and the amended hash is approved at T-e.

## Sources (fetched 2026-12-17)

- Local: `td-probe/TD-PROBE-REPORT.md`, `td-probe/counts.json`,
  `STATUS.md`, `STRESS-TEST.md`; FSD50K metadata recomputation
  for Route 2 (same screens as `td-probe/probe_td.py`).
- Freesound FAQ/licences: https://freesound.org/help/faq/
- Freesound browse counts:
  https://freesound.org/browse/tags/?f=tag%3A%22synth-pad%22+license%3A%22Creative+Commons+0%22 (31),
  https://freesound.org/browse/tags/?f=tag%3A%22analogue%22+tag%3A%22synth%22+tag%3A%22pad%22 (226, stale crawl),
  https://freesound.org/browse/tags/?f=tag%3A%22synth-pad%22+tag%3A%22synthesizer%22 (16)
- Freesound APIv2 search filters (tag/licence/duration/username):
  https://github.com/strezlessmusick/freesound/blob/HEAD/_docs/api/source/resources.rst
- Openverse audio API (keyless, licence filter, unverified
  licences): https://github.com/chrissgon/openhora/issues/1170
- Choral Singing Dataset: https://zenodo.org/records/2649950
- Dagstuhl ChoirSet (licence conflict):
  https://www.audiolabs-erlangen.de/resources/MIR/2020-DagstuhlChoirSet ,
  https://mirdata.readthedocs.io/en/0.3.3/_modules/mirdata/datasets/dagstuhl_choirset.html
- ESMUC Choir Dataset: https://zenodo.org/records/5848990
- Cantoría Dataset: https://explore.openaire.eu/search/result?id=doi_dedup___::5fb440af1464e048b39ec212fbf0cb2a
- ORgAN dataset: https://cms.mus.cam.ac.uk/explore/organ-dataset/
- NSynth: https://magenta.withgoogle.com/datasets/nsynth
- VCSL/VSCO (CC0, no choir):
  https://git.united-humanity.us/shaostoul/Humanity/src/branch/main/docs/reference/findings/2026-11-06-music-sources.md
- AudioSet licence: https://www.datatrain.ai/datasets/audioset/
- FSD50K licence structure: https://huggingface.co/datasets/Fhrozen/FSD50k
