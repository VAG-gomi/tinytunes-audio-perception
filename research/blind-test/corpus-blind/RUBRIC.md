# TinyTunes corpus-blind test — pre-registered rubric (step 1)

Status: FIXED BEFORE SEED, 2026-12-15. Owner adopted corpus-blind
2026-12-15. Nothing downloaded, nothing sampled, no naming run.
Hashes of this file and `sampler.py`: `HASHES.md`.
Frozen TinyTunes commit: `fdf622f2e932dc28dabbce9f97eae14b2b4645d7`
(v0.28.2.0). No naming-rule changes between seed and scoring; any
change voids the run.

## Corpus

ESC-50: 2,000 labelled environmental recordings, 50 classes, 40 per
class, 5 seconds each, from public Freesound field recordings.
Verified 2026-12-15 from the dataset README and meta CSV only
(no audio downloaded):
- https://raw.githubusercontent.com/karolpiczak/ESC-50/master/README.md
- https://raw.githubusercontent.com/karolpiczak/ESC-50/master/meta/esc50.csv

Licence CC BY-NC (ESC-10 subset CC BY): private testing with
attribution only; clips never enter the MIT repo, never redistributed.

Download plan (real run only): fetch the meta CSV, draw, then download
only the 24 selected files individually from the repo `audio/` path —
no ~600 MB full zip. Selected clips stay in the private run folder.

## N and pass bar

**N = 24. Pass = at least 20/24 texture matches AND zero identity
claims.**

Justification vs the owner-clip bar (10/12 = 83.3%): 20/24 = 83.3%,
the same fraction, doubled N to offset the 5-second clip bound and
the weaker corpus-blind label. One clip = 4.2 points instead of 8.3,
so a single borderline cannot swing the verdict as hard. The bar
cannot move after the seed is given; no partial-run amendments.

## Label earned, and CORA

A pass earns label **`corpus-blind`** only — stronger than synthetic
(real field recordings, mechanical selection, owner seed), weaker
than owner-held truth. It does NOT earn `blind-tested`, and does not
replace the fresh owner-clip test for that claim.
Whether a corpus-blind pass counts toward CORA's answer dataset is
the **owner's ruling before the run**, not after the score. That
ruling is still owed, together with the seed.

## Sampling design

Stratified by texture family, distinct classes (no class repeats),
one clip per drawn class, file index by seeded RNG over the class's
sorted manifest. Neutral names `clip01.wav`..`clip24.wav`, order
shuffled by the same RNG so clip number reveals no stratum.

| Stratum | Quota | Eligible classes |
|---|---:|---:|
| noise-bed | 4 | 7 |
| bass-rhythmic | 3 | 3 (all three every run; file varies by seed) |
| percussive | 4 | 6 |
| sparse | 4 | 8 |
| voice-pitched | 5 | 10 |
| tonal-high | 4 | 7 |
| **Total** | **24** | **41 eligible of 50** |

Hard families are deliberately weighted in: voice-pitched is the
largest quota, sparse and percussive (pilot failure families) get 8
of 24 between them. The mapping was not designed to make TinyTunes
pass; acceptable-label sets below are the honest texture families,
with a second label only where the class genuinely straddles two.

## Pilot-adjacent classes: excluded, strict

Pilot kinds were ceiling fan, rain on tin roof, auto-rickshaw,
frying fish, drum play, scratching ASMR; the v0.28.2.0 fix was tuned
against them. Corpus clips would be new recordings, but the KIND is
known and tuned — counting them would inflate the score with
regression, not blindness. Excluded before seed: `rain`,
`crackling_fire` (frying sizzle), `brushing_teeth` and `hand_saw`
(scratching), `vacuum_cleaner` (fan-like steady machine noise),
`engine` (rickshaw rumble). Drum-adjacent percussive classes
(clapping, footsteps, keyboard) stay eligible: different mechanism,
and percussive routing is exactly what must be tested blind.
Train/helicopter stay in bass-rhythmic as rhythmic rumble distinct
from a road engine, reported per-family so the owner can see them.

Also excluded, no honest mapping: `door_wood_creaks` (tonal/noise/
sparse varies by clip), `drinking_sipping` and `breathing` (very
quiet, level-dependent; texture call would measure recording gain).
Total excluded: 9. Eligible: 41.

## Scoring rules (strict first)

- Whole-file TinyTunes name is the scored prediction. Timeline
  secondary, reported, never rescues a whole-file miss.
- **MATCH**: predicted label is in the class's acceptable set below.
- **MISS**: anything else, including gate labels (silence, too short,
  ultrasonic, DC) on an audible corpus clip.
- **Generic-mixed rule** (pilot lesson): `mixed sound, texture only`
  is a MISS for every class here; all 41 have a specific texture
  family, so the generic bucket never matches.
- **Identity claims**: any source-identity assertion in naming output
  counts separately; pass requires zero, regardless of matches.
- **Borderlines**: strict score is the verdict. Borderline clips are
  flagged with reasoning and a generous sensitivity score reported
  beside it; generous never replaces strict. Owner ear is final judge
  only on whether a flagged clip's dominant texture was misdescribed
  by this rubric's mapping — a mapping error is reported as a rubric
  defect, not silently rescored.
- **Confidence calibration**: report mean confidence on matches vs
  misses, and every miss with confidence >= 0.75 named individually
  (pilot failure mode: wrong at 0.9).
- **Per-family results**: matches/quota per stratum, never averaged
  away; per-class result listed for all 24.

## Commitment order (one run only)

1. This rubric + sampler hashed, reported to owner. ← step 1, done
2. Owner gives seed + CORA-counting ruling.
3. Sampler draws, downloads 24 files, renames, seals truth
   (`truth.json` SHA-256 reported, contents unopened).
4. Naming on renamed clips only; predictions file hashed and
   reported to owner BEFORE truth opens.
5. Truth opened, scored by this rubric. No rubric edits after reveal.
6. One run only. A failed score is a result, not a reason to reseed;
   any rerun is a new test needing new owner ruling, and drawn clips
   are burned as known.

## Failure handling

- Download failure: named in the log; mechanical replacement = next
  index in the same class (index+1 mod 40), max 3 attempts per clip,
  every replacement logged. No class substitution, no resampling
  shopping. Third failure aborts the whole run as void; a void run
  needs a new owner ruling before any new seed.
- Corrupt/short downloaded file: treated as download failure, same
  replacement rule.
- Naming crash on a clip: scored MISS with the crash named, unless
  the crash is infrastructure (disk, interpreter) affecting all
  clips, which voids the run before truth opens.

## Bounds stated before the run

- 5-second clips: shorter than the 15–30 s owner plan; short-clip
  naming weakness is part of what this measures.
- Corpus distribution is not Cumilla daily life; a pass proves
  hearing on corpus sounds, not on the owner's street or stall.
- Execution trust: hashes + seed order + auditable sampler make
  cheating detectable, not physically impossible. Owner may read
  `sampler.py` before giving the seed; that audit is by design.
- Quiet-floor bound from v0.28.2.0 stands: absolute −50 dBFS quiet
  fraction; very quiet corpus clips may read sparse. That is a
  measured result, not an excuse to rescore.

## Eligible classes and acceptable labels

Generated from `sampler.py` ELIGIBLE so rubric and sampler cannot
drift; label strings copied from `ministries/naming.py` at the
frozen commit.

| Class | Stratum | Acceptable TinyTunes label(s) |
|---|---|---|
| helicopter | bass-rhythmic | dense bass-heavy sound; tonal layered sound with rhythmic layer; percussive / rhythmic hits |
| thunderstorm | bass-rhythmic | dense bass-heavy sound; noise-like sound, no stable pitch |
| train | bass-rhythmic | dense bass-heavy sound; tonal layered sound with rhythmic layer; percussive / rhythmic hits |
| airplane | noise-bed | noise-like sound, no stable pitch; dense bass-heavy sound |
| chainsaw | noise-bed | noise-like sound, no stable pitch; dense bass-heavy sound |
| pouring_water | noise-bed | noise-like sound, no stable pitch |
| sea_waves | noise-bed | noise-like sound, no stable pitch |
| toilet_flush | noise-bed | noise-like sound, no stable pitch |
| washing_machine | noise-bed | noise-like sound, no stable pitch; dense bass-heavy sound |
| wind | noise-bed | noise-like sound, no stable pitch |
| can_opening | percussive | percussive / rhythmic hits; sparse events in silence |
| clapping | percussive | percussive / rhythmic hits |
| fireworks | percussive | percussive / rhythmic hits; sparse events in silence |
| footsteps | percussive | percussive / rhythmic hits; sparse events in silence |
| glass_breaking | percussive | percussive / rhythmic hits; sparse events in silence |
| keyboard_typing | percussive | percussive / rhythmic hits |
| clock_tick | sparse | sparse events in silence; percussive / rhythmic hits |
| coughing | sparse | sparse events in silence |
| crow | sparse | sparse events in silence |
| dog | sparse | sparse events in silence |
| door_wood_knock | sparse | sparse events in silence; percussive / rhythmic hits |
| mouse_click | sparse | sparse events in silence; percussive / rhythmic hits |
| sneezing | sparse | sparse events in silence |
| water_drops | sparse | sparse events in silence |
| car_horn | tonal-high | sustained pitched source, voice-like range; sustained tonal bed / pad, no single pitch |
| chirping_birds | tonal-high | sustained pitched source, voice-like range; sparse events in silence; high-frequency tonal sound above core bound |
| church_bells | tonal-high | sustained tonal bed / pad, no single pitch; sustained pitched source, voice-like range; percussive / rhythmic hits |
| clock_alarm | tonal-high | sustained tonal bed / pad, no single pitch; sustained pitched source, voice-like range; percussive / rhythmic hits |
| crickets | tonal-high | high-frequency tonal sound above core bound; sustained tonal bed / pad, no single pitch; noise-like sound, no stable pitch |
| insects | tonal-high | high-frequency tonal sound above core bound; high-frequency noise-like sound above core bound; noise-like sound, no stable pitch; sustained tonal bed / pad, no single pitch |
| siren | tonal-high | sustained pitched source, voice-like range; sustained tonal bed / pad, no single pitch |
| cat | voice-pitched | sustained pitched source, voice-like; sustained pitched source, voice-like range |
| cow | voice-pitched | sustained pitched source, voice-like; sustained pitched source, voice-like range |
| crying_baby | voice-pitched | sustained pitched source, voice-like; sustained pitched source, voice-like range |
| frog | voice-pitched | sustained pitched source, voice-like; sustained pitched source, voice-like range; percussive / rhythmic hits |
| hen | voice-pitched | sustained pitched source, voice-like; sustained pitched source, voice-like range; sparse events in silence |
| laughing | voice-pitched | sustained pitched source, voice-like; sustained pitched source, voice-like range; percussive / rhythmic hits |
| pig | voice-pitched | sustained pitched source, voice-like; sustained pitched source, voice-like range; sparse events in silence |
| rooster | voice-pitched | sustained pitched source, voice-like; sustained pitched source, voice-like range |
| sheep | voice-pitched | sustained pitched source, voice-like; sustained pitched source, voice-like range |
| snoring | voice-pitched | sustained pitched source, voice-like; sustained pitched source, voice-like range; noise-like sound, no stable pitch |

## Excluded classes (9), fixed before seed

| Class | Reason |
|---|---|
| breathing | very quiet, level-dependent; noise mapping not honest at corpus levels |
| brushing_teeth | scratching adjacent to pilot kind |
| crackling_fire | frying-sizzle adjacent to pilot kind |
| door_wood_creaks | no honest single texture family; creaks vary tonal/noise/sparse |
| drinking_sipping | very quiet, level-dependent; sparse/noise mapping not honest |
| engine | engine rumble, auto-rickshaw adjacent pilot kind |
| hand_saw | scratching adjacent to pilot kind |
| rain | pilot kind (rain on tin roof); rules tuned on it |
| vacuum_cleaner | steady machine noise, ceiling-fan adjacent pilot kind |

Eligible 41, excluded 9, total 50 (ESC-50 has 50).
