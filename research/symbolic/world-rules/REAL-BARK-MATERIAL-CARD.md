# Real dog bark material — card (research only)

Status: CARD ONLY. No download, training, draw, seed, manifest, or
implementation authorized by this card. Twin: Modder v4 governs
safety/task-card/verification; Modder v5 alchemy crucible shadow
(sealed journal, kill criteria, conversion log, correction carry).
Owner ruling 2026-12-17: real dog bark material first, after
BEFORE-ear STOP incomplete/material fail (synthetic bark not heard
as dog barking; seed unspent; all bars must pass).

## 0. Crucible journal (v5 shadow, v4 governs)

- Raw material: owner ear rejected synthetic "bark" as music-
  software noise; bass positives 3/3 named bass in partial set.
- Driving belief to counter-argue: "a labelled bark family is bark
  material." Counterexample already observed: generator label +
  detector pointing passed while human heard no dog.
- Kill criteria for this card: (a) no licence-clear real bark pool
  with disjoint dog/session evidence; (b) ear-before agreement
  cannot be run burden-free; (c) rivals cannot be made real/
  ear-shown; (d) privacy/redistribution cannot be kept clean.
  Any kill criterion met = STOP, report bound, do not force.
- Conversion: failure energy -> material law. Symbol material must
  say its name to the ear before any machine gate uses the name.
- Correction carried: never again call synthetic burst family
  "bark" in a claim. Rename bound in §7.

## 1. Goal and non-goals

Goal: a licence-clear, burden-free pool of REAL dog bark recordings
(plus real/ear-shown rivals) sufficient to re-run BEFORE-ear and,
only if all bars pass, a fresh world-rules programme with ear
before+after every time.

Non-goals: training a classifier now; proving universality from one
pool; redistributing audio in the MIT repo; using owner recordings
as required labour; treating dataset labels as ear truth.

Claim ladder unchanged: this material can at most support L1
ear-verified programme. L2 needs >=3 independent programmes;
L3 real disjoint with label-source/disagreement rule; "universal"
reserved. One owner + one pool is not listener universality.

## 2. Source research (licence verified at source level, 2026-12-17)

No audio was downloaded for this card. Licence statements below are
from dataset/project pages found by web research; per-clip licence
must still be re-verified at acquisition time and recorded per clip.
A dataset-level licence never substitutes for the clip licence.

### 2.1 Primary: FSD50K, CC0/CC-BY clips only

- FSD50K: 51,197 Freesound clips, 200 classes incl. Bark, human-
  labelled, multi-label, 0.3-30 s, 44.1 kHz mono PCM.
- Dataset as entity CC-BY 4.0; EACH clip keeps its own Freesound
  licence: CC0, CC-BY, CC-BY-NC, or CC Sampling+. Per-clip licence
  + uploader mapping in dev/eval_clips_info_FSD50K.json.
  Dev licence counts include CC0 14,959 / CC-BY 20,017 /
  CC-BY-NC 4,616 / Sampling+ 1,374; eval CC0 4,914 / CC-BY 3,489 /
  CC-BY-NC 1,425 / Sampling+ 403.
- Rule: admit ONLY clips whose per-clip licence is CC0 or CC-BY.
  Exclude CC-BY-NC and Sampling+ entirely (no NC contamination of
  a pool that may later touch a public MIT project). CC-BY clips
  require attribution record (uploader, title, source URL, licence
  URL, changes made) kept with the pool manifest, even if audio is
  never redistributed.
- Strength: Bark label human-verified in curation; licence metadata
  machine-readable; uploader field gives session proxy.
- Weakness: multi-label clips may contain other animals/speech/
  music; "Bark" smeared ancestors (Dog, Animal) do not prove a
  clean single-dog bark; dog identity usually unknown; same
  uploader may upload same dog/session repeatedly.
- Acquisition shape (future, separately authorized): metadata-first
  selection from clips_info JSON, then fetch only selected clips
  (Freesound original/preview per licence + API terms), never the
  whole multi-GB archive by default. Record Freesound ID, uploader,
  licence URL, duration, tags, description hash.

### 2.2 Primary supplement: Freesound direct, CC0/CC-BY only

- Freesound search/API can filter license:"Creative Commons 0" /
  "Attribution"; API fields include id, name, tags, username,
  license, duration, previews. Licence values are exactly
  "Creative Commons 0", "Attribution", "Attribution NonCommercial".
- Rule: CC0 preferred, CC-BY admitted with attribution; NC banned.
  Verify licence on the sound's own page/API record per clip, not
  from search snippets or aggregators.
- Caution from research: descriptions can reveal non-dog sources
  (e.g. human imitation of small dog bark under CC0). Description/
  tag screening is mandatory; imitation, synthesis, sound-effect
  library renders, and "dog-like" human vocalizations are rivals or
  exclusions, never positives. When description is silent, ear-
  before is the test, not the title.
- API terms bound: Freesound API use has non-commercial terms for
  the API itself; original download needs OAuth2, previews via
  token. Future acquisition must state route (preview vs original)
  and not claim original fidelity from preview audio. Preview
  codec becomes a named surface, not hidden.

### 2.3 Secondary, bounded: ESC-50 / ESC-10 dog

- ESC-50: 2,000 clips, 50 classes, 40 dog clips, 5 s, Freesound-
  sourced. Dataset CC-BY-NC; ESC-10 subset (incl. dog class clips
  flagged esc10) distributed CC-BY. Per-clip attributions in
  LICENSE file; original Freesound licences listed per clip.
- Rule: only esc10-flagged dog clips, only if per-clip original
  licence is CC0/CC-BY, attribution recorded. Any ESC-50 clip
  already drawn/burned in corpus-blind work is excluded by hash/
  filename registry; if registry cannot prove a clip unburned,
  exclude it. ESC-50 must not become a quiet reuse of burned exam
  material.
- Weakness: small pool (<=40), 5 s fixed windows may contain
  multiple events; dog/session identity unknown.

### 2.4 Private-research only, not primary: UrbanSound8K

- 8,732 excerpts <=4 s, 10 classes incl. dog_bark, Freesound field
  recordings, pre-sorted 10 folds, source_id in filename/metadata.
- Licence CC-BY-NC (3.0 on project terms; some mirrors state 4.0):
  non-commercial only. Therefore: usable at most for private,
  non-commercial diagnostic listening if owner rules it; never in
  redistributed pool, never in MIT repo, never as the sole material
  for a public claim. Card recommendation: do not build the pool on
  it; keep as named fallback with NC bound.
- Leakage warning: many slices share one source recording
  (source_id-take-slice). Split by source_id, never by slice.

### 2.5 Rejected: AudioSet audio

- AudioSet distributes YouTube IDs/segments + CC-BY labels/ontology,
  not audio rights. Source audio remains under each video's rights
  and YouTube terms. Rejected for material pool: no licence-clear
  audio, no redistribution, weak labels. Ontology definition of
  Bark may inform grammar wording only.

### 2.6 Small supplement: Wikimedia Commons

- Commons hosts individual dog-bark files under per-file free
  licences (e.g. "Barking of a dog 2.ogg", own work). Per-file
  licence/author/source must be read on the file page; mirrored
  files keep original licence. Useful for a few ear-shown exemplars,
  too small/uneven for the pool alone. CC-BY-SA files: admitted
  only if share-alike consequence is explicitly accepted for any
  derivative package; default exclude SA to keep pool simple.

### 2.7 Owner-recorded material (optional, never required)

- Owner may, only if he wishes, record a real dog he can hear
  safely/legaly. This is the strongest ear-grounding and the
  highest burden/privacy risk. Never required for the programme;
  burden-free pool must stand without it.
- If offered: consent of people present, no location metadata,
  no faces/names, strip EXIF/GPS, owner keeps original, Muse pool
  stores hash + licence statement from owner (e.g. CC0/CC-BY or
  private-only). Private-only owner clips can gate ear-before for
  him but cannot support redistributable claims.

## 3. Pool design (future acquisition, separately authorized)

### 3.1 Positive bark strata

Target pool before any seed: at least 72 candidate real-bark clips
so selection can be disjoint and still fill gates. Minimum viable
pool to proceed: 48 positives passing licence + description +
technical screens. Below 48 = STOP/NOT ESTABLISHED, do not shrink
bars to fit pool.

Stratify, do not pool-blind:
- single bark / repeated barks one dog / bark bout with silence gaps
- small vs large dog impression (ear-labelled, not claimed breed)
- indoor / outdoor / distant / close (description + ear, labelled
  as impression where uncertain)
- clean vs noisy bed; speech/music present = separate stratum or
  exclusion from positives
- duration: keep natural clip; analysis window rules frozen later,
  no trimming that removes decay/silence grammar without naming it

### 3.2 Rival strata (real or ear-shown, never synthetic-labelled)

Each rival must itself be ear-shown as what it is before gating:
- layered: two+ dogs together (real multi-dog recording)
- unison/echo: real echoing bark environment or declared transform
  of a real bark, labelled transform, never passed as natural
- clap / drum / bass-drum: real recordings, licence-clear
- human imitation bark: rival, explicitly not dog
- other animal vocalization (cat, bird) if grammar claims animal
  discrimination; otherwise diagnostic only
- speech shout / door knock / percussive household sounds

Synthetic rivals may remain only as named synthetic diagnostics;
they cannot fill rival denominators for a real-bark claim.

### 3.3 Disjointness: dog/session

Dog identity is usually UNKNOWN in public pools. Therefore claim
disjointness only at the level evidence supports:
- Level A (required): disjoint source recording (Freesound ID /
  ESC filename / UrbanSound source_id) across before-ear, train,
  calibration, admission, holdout, after-ear. No slices/windows of
  one recording in two splits.
- Level B (required where metadata allows): disjoint uploader
  across admission vs holdout and before vs after ear sets.
- Level C (claimed only if description/metadata proves it):
  disjoint dog/session. Same uploader + same described dog/location
  = same session proxy, keep in one split.
- Near-duplicate screen: audio fingerprint/hash + duration +
  uploader + title similarity; suspected duplicates quarantined,
  counted, not silently dropped from denominators after selection.
- Burned registry: ESC-50 corpus-blind draws, seed-11/62/22/19/8
  synthetic material, and any clip used in BEFORE-ear stopped set
  are excluded from proof splits. Before-ear clips are burned for
  training/proof after listening.

### 3.4 Metadata record per clip (no audio in repo)

id, source dataset, source URL, uploader/author, licence name +
licence URL, attribution text, duration, sample rate/channels,
tags, description hash, stratum, split, file SHA-256 (local only),
transform history (none/preview-codec/trim/gain), privacy screen
result, burned-registry check result. Audio stays local/private;
public artefacts carry metadata + hashes + attribution only, unless
licence + owner ruling explicitly allow redistribution.

Privacy screen: reject/flag clips with intelligible private speech,
names, addresses, children identifiable, or location-revealing
description. Speech presence is both privacy and label contamination.

## 4. Ear before+after (universality law, every time)

Before-ear (pre-seed, test only):
- 24 clips: 12 bark-symbol (6 positive real bark + 6 rival) and,
  if bass remains in programme, 12 bass-symbol as before. If scope
  shrinks to bark-only material proof, 12 bark clips minimum and
  claim shrinks with it; bars do not shrink.
- Owner names first in own words + confidence; both/neither/other/
  unknown first-class; acceptable name sets sealed+hashed before
  listening (English + Bangla names: bark/dog barking/কুকুরের ডাক
  and rival names predeclared).
- Bars per symbol: agreement >=9/12, positive >=5/6, rival >=4/6.
  All must pass. Fail = STOP, seed unspent, material correction =
  fresh pool/manifest/before-set, no tuning on listened clips.
- Burden: ~36 min for 24, split sessions <=45 min; calibration
  exemplars unscored and labelled. Owner may stop any time; stop =
  incomplete/material signal recorded honestly, not argued away.

After-ear (post-result, every programme):
- Ear16 narration + AFTER 24 symbol-context clips, selection
  predeclared/hashed before machine scoring, blind to outcome.
- Owner names then points before citation reveal; per-symbol
  agreement >=9/12 with sub-bars; pointing precision AND recall
  >=80% per symbol. Fail = overall NOT PASS even if machine passes.
- No tuning on after clips; remediation = fresh card/manifest/
  seed/clips.

Burden-free law: Muse collects, screens, packages playable MP3s
(volume 101% + limiter, no EQ), owner only listens/names. Owner
collection/recording is optional supplement, never the path.

## 5. Bars (all must pass, no rescue)

Material bars (before seed):
1. Licence: 100% admitted clips CC0/CC-BY per-clip verified;
   NC/Sampling+/SA(default)/unknown licence = 0 admitted.
2. Pool: >=48 positives + >=36 rivals passing screens, or STOP
   NOT ESTABLISHED. No denominator shrinking after selection.
3. Disjointness: Level A 100%, Level B admission/holdout +
   before/after 100% where uploader known; duplicates quarantined
   and counted.
4. Privacy: 0 admitted clips with flagged private speech/identity.
5. Ear-before bars in §4. Detector audit may accompany, never
   override ear.

Programme bars (future manifest, carried unless owner re-rules):
grammar-only beside bundle always; direction >= ensemble-only
+4/256 with Brier <= ensemble; cap-mass <=0.25 symptom alarm;
confidence decomposed ear-checkable; admission/holdout/ear bars
from world-rules manifest; after-ear bars in §4. Any bar missed =
overall NOT PASS. Synthetic material fills no real denominator.

## 6. Runtime / burden estimate (not promise)

- Research/card: done in this card, no download.
- Future acquisition+screening (separately authorized): metadata
  selection 30-60 min machine, selected-clip fetch + licence
  re-verification 30-90 min depending route/API limits, screening/
  fingerprint/privacy 30-60 min. Total machine ~1.5-3.5 h.
- Owner burden: before-ear ~36 min + after-ear/ear16 ~72 min,
  split sessions. Optional owner recording excluded from estimate.
- Programme runtime remains world-rules estimate 3.7-5.4 h/attempt
  incl. owner sessions unless fresh manifest re-estimates.
- Failure meaning: licence/pool fail = material NOT ESTABLISHED;
  ear-before fail = symbol not grounded in this pool; machine fail
  after ear pass = grammar/bundle falsified or bounded, not ear
  failure. Each failure stops at its gate, seed/holdout protected.

## 7. Synthetic rename bound

The synthetic family formerly called bark is renamed in all future
claims: "synthetic burst / one-body percussive family (formerly
labelled bark; not heard as dog barking by owner ear 2026-12-17)".
It may be used as synthetic story material under that honest name.
It must not fill bark positives, bark rivals, identity, or animal
claims. Bass synthetic positives named bass 3/3 partial; bass
claim still requires completed ear bars, rival discrimination
(hum named bass once), and after-ear.

## 8. Decisions for owner

D1 Source route: FSD50K CC0/CC-BY primary + Freesound direct
supplement (recommended) / ESC-10 only small / UrbanSound NC
private diagnostic / stop.
D2 Scope: bark material proof first (12-clip before-ear, claim
shrinks) / bark+bass programme as manifested (24-clip before-ear).
D3 Confirm card -> build acquisition manifest only (metadata
selection rules + licence registry, stop at hash, still no
download) / amend / stop.

Proof stays tuned-on-known / calibrated-on-fixtures. Repo
v0.28.2.0 unchanged. CORA waits.

## 9. Stress amendments M1-M13 (supersede earlier text where conflict)

Stress 32/60 DO NOT CONFIRM AS DRAFTED; amendments below required
before owner confirmation. Old-vs-new: pool bar gains strata/uploader
minima; licence bar becomes binary with exceptions removed from
admitted pool; ear gates gain presentation + acceptable-set rules;
machine identity declared; seed role declared.

M1 Identity declaration: this card is MATERIAL + EAR-GROUNDING only.
Real bark pool grounds the symbol and ear gates. It does NOT by
itself authorize or fill the synthetic 2,240-case machine programme,
and ear-real + machine-synthetic must never be reported as one
verified symbol. A future machine programme must declare in its own
manifest either (a) real-material machine splits with denominators
the pool can actually fill, or (b) synthetic story programme under
renamed synthetic family (§7) with no bark claim. Carried bars
+4/256/cap-mass apply only inside such a future declared manifest.

M2 Pool existence unproven: Bark-subset CC0/CC-BY counts are UNKNOWN
until metadata probe (separately authorized, metadata only). Card
claim is route plausibility, not pool existence. Acquisition
manifest must first probe counts by licence/uploader/stratum and
STOP if minima below cannot be met.

M3 Per-stratum minima (admitted pool): positives >=48 with >=12
single, >=12 repeated/bout, >=8 distant/noisy-bed, >=8 indoor or
enclosed impression; rivals >=36 with >=6 layered multi-dog, >=4
echo/unison, >=6 clap/drum/bass-drum, >=4 human imitation, >=4
knock/household percussive, >=4 other-animal or speech-shout.
Stratum labels from description+screening, impression labelled.

M4 Selection rule: metadata-first deterministic selection (hash-rank
within stratum after licence/disjoint screens), rejection log with
reason counts published in stage report; screener instrument named
(description rules + fingerprint + privacy listen sample rate).
Cherry-picking by ear before ear-gate is forbidden; calibration
exemplars drawn from quarantined surplus, never proof splits.

M5 Distinct uploaders: >=24 distinct uploaders in admitted pool,
>=8 per ear set symbol side where feasible; if infeasible STOP/
NOT ESTABLISHED rather than weaken Level B.

M6 Canonical registry: Freesound ID is canonical across FSD50K,
ESC-50, Freesound direct; same ID = same recording everywhere.
Fingerprint near-duplicate screen method+threshold frozen in
acquisition manifest; suspected duplicates quarantined+counted.

M7 Disjointness all splits: uploader-disjoint across before/train/
calibration/admission/holdout/after where uploader known; after-ear
clips disjoint from holdout scoring clips unless manifest explicitly
labels reuse and downgrades claim. Calibration exemplars assigned
to quarantine split.

M8 Kill criterion corrected: disjoint dog/session evidence is
claimed only at evidenced level (§3.3); absence of dog identity is
a claim bound, not automatic STOP, provided Level A+B and uploader
minima pass. If Level A+B cannot pass, STOP.

M9 Rival acceptable sets predeclared: layered two-dogs acceptable
names = two dogs/layered/both barking; plain "dog barking" on
layered = boundary response scored NOT agreement for rival bar but
reported separately as boundary-unknown count; echo acceptable =
echo/distant bark with echo named; imitation acceptable = human/
imitation/not dog. Sets sealed before listening, English+Bangla.

M10 Licence binary: admitted pool 100% CC0/CC-BY only. UrbanSound
NC and owner private clips are outside admitted pool; if used at
all, separate diagnostic label, never denominators, never claim.

M11 Licence evidence snapshot per clip: licence URL + page/API
record hash + retrieval date stored; FSD50K segment-to-Freesound
original correspondence checked (duration/ID) before admission;
CC-BY-SA excluded binary, no default.

M12 Ear presentation frozen: loudness-normalized presentation gain
named, preview-codec surface named, one replay allowed per clip
counted, randomized order by predeclared hash, strata counts not
disclosed before naming, stop = incomplete recorded. Attainability
named: true 85% agreement gives four ear gates joint ~0.30, 90%
~0.58, before machine bars; expected attempts priced, bars unchanged.

M13 Seed role: seed (future, after manifest hash + ear-before pass)
draws split assignment/transform/order only from admitted pool;
seed never selects licence pool, never searches for passing pool.
Pool selection hash-rank frozen before seed.
