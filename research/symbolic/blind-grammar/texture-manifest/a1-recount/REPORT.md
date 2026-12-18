# A1 recount — texture blind exam metadata under amended screens

**Date:** 2026-12-17 · **Manifest (approved design-only, unchanged):**
`b5f7a8b251d6433143d77a0116d84043c107d7b430be9455a4e13ddf73f18b99`
· Amended stress 40/60 (`AMENDED-STRESS-TEST.md`) must-change **A1
only**. Twin: Modder v4 governs, v5 crucible shadow. Bars unchanged,
all must pass, no rescue/shrink/synthetic filling.
Reproducible: `recount_a1.py` → `counts.json` (sha256
`77716bc67e482e85d4ba01a8fba4d43299325a2d894650c2a952f5f93cd4f6f7`,
run twice byte-identical; admitted + excluded-by-reason = Tier-A
candidates asserted pre- and post-cross, every stratum).

**No network, no audio download/acquisition, no seed/draw, no
prediction/ear, no training/tuning, no candidate run, no
commit/push/release, no claim upgrade.** Source: already-local
FSD50K metadata + ground truth (51,197 clips, 200 labels; zip hashes
in `counts.json`) + pre-seed burned registry. Proof stays
`tuned-on-known / calibrated-on-fixtures` (+U31 debt); v0.28.2.0
unchanged; CORA waits (option 1, texture evidence only); grammar
only after fresh real-bark ear-before PASS.

## Verdict (metadata stage, upper bound)

**7/8 strata meet the amended minima post-cross** — 41 selectable
(A20+B20+calibration1, exact uploader-disjoint partition
certificate, ≤5/uploader/set) **and** ≥16 uploaders **and**
capped-selectable ≥41. **`sustained_tonal_bed_pad` STOP NOT
ESTABLISHED** on current FSD50K source (below). This replaces every
pre-amendment count cited in the manifest/`td-probe/` as current
evidence: the old "8/8 meet 40/16" and pad "31/10/capped 21" were
measured under the old global modifier screen, old minima, and
(for HF) with Alarm included. **Pool freeze is still NOT
ESTABLISHED for any stratum**: duration/session/fingerprint/
privacy-content screens need owner-authorized audio acquisition;
every count here is an upper bound.

## Screens applied exactly as the amended manifest pins them

- Families (Tier-A: required ⊆ labels ⊆ allowed; allowed sets
  inherited from `td-probe`, exact strings pinned at T-d):
  sparse = Bark, Knock (woodpecker: no label, removed);
  HF = Bird_vocalization_and_bird_call_and_bird_song, Cricket
  (**Alarm removed**, M4); noise = Rain, Wind, Stream,
  Frying_(food), Mechanical_fan; percussive = Drum, Clapping,
  Typing; voice = Speech; pad = **Organ sustained-only**
  (sustained keyword `sustain*/drone/pad/held/chord*/ambient/
  atmospher*` required in title/tags/description, single-note
  tagged/text excluded; organ-any forbidden, piano forbidden);
  bass = Engine; layered = Guitar.
- Licence exact strings CC0/CC-BY only → burned-ID (115) →
  burned-uploader (75 = 70 real-bark + 6 ESC-known) → pad
  sustained/single-note → **modifier per-family (M2)**: global
  exclude imitation/echo/reverb/cartoon/ringtone all strata;
  pad synth/pad/drone/held/chord/ambient allowed; layered
  layered/loop allowed, synth excluded for Guitar; all other
  strata synth/layered/loop excluded → privacy keyword +
  child-speech (voice) → cross-strata uploader exclusion in the
  manifest's **fixed scarcest-first order** [pad, sparse, bass,
  noise, HF, layered, voice, percussive].
- Partition certificate: exact DP subset-sum over ≤5/uploader
  capped capacities for every calibration-uploader choice
  (A/B/calibration uploader-disjoint), not the td-probe greedy
  split. Certificate is an existence proof only — not a draw, not
  clip selection; assignment hashes are in `counts.json`.
- Keyword mechanics are unpinned in the manifest (amended-stress
  B4). Primary reading, disclosed: word-boundary regex on
  title+tags+description, td-probe mechanics; stems
  `imitat/synth/loop/sustain/chord/atmospher`, exact words
  echo/reverb/cartoon/ringtone/layered/drone/pad/held/ambient;
  td-probe's `impersonat*` dropped (manifest lists imitation
  only); pad layered/loop is silent in the manifest, so the
  literal reading does not exclude it. All three ambiguities are
  sensitivity variants below — none changes any verdict.

## Counts vs amended minima 41 selectable / 16 uploaders (post-cross)

| Stratum | Tier-A | Pre-cross clips/up (capped) | **Post-cross clips/up** | CC0/CC-BY | Capped ≤5/up | Partition A/B cap. (+cal 1) | Minima | Δ vs td-probe post |
|---|---:|---|---:|---|---:|---|---|---|
| sparse_events | 789 | 272/195 (264) | **271/194** | 153/118 | 263 | 131/131 ✓ | PASS | 0/0 |
| high_frequency_above_core | 705 | 494/257 (397) | **259/172** | 150/109 | 251 | 125/125 ✓ | PASS | −164/−94 |
| noise_like_no_stable_pitch | 971 | 665/405 (612) | **563/352** | 332/231 | 514 | 256/257 ✓ | PASS | +3/+2 |
| percussive_rhythmic_hits | 1972 | 1349/395 (639) | **681/301** | 477/204 | 475 | 237/237 ✓ | PASS | −371/+4 |
| sustained_pitched_voice_like | 1428 | 856/150 (314) | **349/114** | 174/175 | 215 | 107/107 ✓ | PASS | +2/+1 |
| sustained_tonal_bed_pad | 332 | 40/14 (30) | **40/14** | 18/22 | **30** | infeasible, max 30 | **STOP** | −146/−22 |
| dense_bass_heavy | 622 | 436/227 (365) | **417/212** | 256/161 | 346 | 172/173 ✓ | PASS | +3/+2 |
| tonal_layered_rhythmic | 1871 | 1223/212 (454) | **954/181** | 362/592 | 377 | 188/188 ✓ | PASS | +391/+41 |

Family composition (admitted pre-cross, clips/uploaders; per-family
counts in `counts.json`): sparse = Bark 86/72 + Knock 186/123;
HF = Bird 388/189 + Cricket 106/75 (Alarm gone; HF recount owed by
the manifest is now done and still passes with 6× capped margin);
noise = Rain 187/132 + Wind 189/109 + Stream 148/106 + Frying
70/58 + Fan 71/53; percussive = Drum 890/110 + Typing 282/210 +
Clapping 177/87. Exclusion reasons per stratum (licence/burned/
pad/modifier/privacy/cross) are reconciled in `counts.json`.

Why the big deltas, mechanically: layered/loop keywords are now
allowed for the layered stratum (Guitar pre-cross 1223 admitted);
Alarm removal cuts HF; pad sustained-only cuts pad; percussive
is last in the fixed cross order and loses 668 candidates to
cross-strata uploader claiming because earlier strata's admitted
uploader sets changed under the amended screens (pre-cross
percussive actually rose to 1349). Cross-claiming manufactured no
false STOP: the seven passing strata clear capped-selectable by
more than 5× each, so allocation-order sensitivity (B3) does
not bind at metadata level — it can still bind after audio-stage
attrition, which is unmeasured.

## Pad verdict — STOP NOT ESTABLISHED, numbers updated

Sustained-only Organ under amended screens: **40 clips / 14
uploaders / capped-selectable 30 / max partition-selectable 30**
— short by 1 clip, 2 uploaders, and 11 selectable against
41/16. (Supersedes the manifest's 31/10/21, which was measured
with synth still excluded; allowing synth/pad keywords as M2
pins recovers 9 clips, not enough.) Reconciliation: 332 Organ
Tier-A = 40 admitted + 224 not-sustained-keyword + 42 licence +
21 modifier + 5 burned-uploader; single-note exclusions **0**
(no sustained clip carries single-note/single note/single_note/
singlenote text — the single-note packs are not sustained-tagged).
Max-uploader share 0.375.

Refutation checks: all 21 modifier-excluded sustained clips are
`reverb`-tagged, from **1 uploader**; even the pre-modifier
superset (61 clips / 14 uploaders / capped 34) is below 41/16,
so pad STOP does not hinge on the global echo/reverb screen, and
no waiver is proposed. Under the pad-layered/loop-excluded
variant pad falls to 34/11/capped 24. Organ-any (186/36) remains
rejected and piano remains forbidden — neither was counted.
**Exam cannot proceed to acquisition/seed until a new
licence-clear sustained source fills 41/16 under a further
amended hash (pad source route, `PAD-SOURCE-RESEARCH.md`:
Freesound-direct metadata probe is the only credible route
found, counts NOT ESTABLISHED) or the owner re-rules.** No
smaller exam, no dropped stratum, no synthetic filling.

## Sensitivity variants (post-cross; verdicts unchanged in all)

| Variant | Effect |
|---|---|
| pad layered/loop excluded | pad 34/11 capped 24 STOP; voice 350/115 (cross-claim shift); other 6 unchanged; 7/8 |
| `impersonat*` retained (td mechanics) | voice 348/114 capped 214; rest unchanged; 7/8, pad STOP |
| stemmed global keywords (`echo*`, `reverb*`, …) | sparse 268/193, noise 561/351, voice 335/113, bass 416/212, layered 955/182 (cross-claim shift); HF/percussive/pad unchanged; 7/8, pad STOP |

Keyword-mechanics ambiguity (B4) therefore moves counts by
≤14 clips in any stratum and no minima verdict; it must still be
pinned in the next amended hash before pool freeze, because
freeze counts — not feasibility margins — are what bind then.

## Screens unmeasured (metadata cannot run them)

Duration 2–30 s (no duration field), recording/session disjoint
(no session field; uploader proxy executed), near-duplicate
fingerprint vs burned/within pool, privacy beyond keywords
(speech content), actual texture/mapping validity (T-I3: bird/
cricket below the 8 kHz core bound, fan hum, engine captured by
voice-like-range, solo guitar, sustained organ pitch confidence
— attainability risks stand as the manifest states). Counts are
upper bounds; audio-stage attrition is NOT ESTABLISHED.

## What remains for the next amended hash

A1 is done; this recount's numbers must replace the stale
citations in the next amended hash. Still owed (amended stress
A2–A5 + gates, none authorized by this recount): **A2** pin
pool-freeze size and every selection rule (frozen pool vs exact
N, ear-subset/calibration drawn by seed, audio-stage privacy
screen mechanics); **A3** fingerprint algorithm pinned by hash +
fresh-control pair-scale arithmetic fix; **A4** ear scoring
mechanics completed (normalization, transcription, mixed/gate
mapping, calibration answer format, list completeness);
**A5** verdict semantics (naming vs confidence) + material
"changed candidate" definition; plus B1–B6 should-changes
(residual counterexamples named, build fail-closed, allocation
feasibility check, keyword mechanics pinned, CORA option-2
hygiene, headline wording), the pad new-source metadata probe
and exact pad family if a source fills minima, frozen
draw/predict/score/ear script hashes (M9), T-a/T-b/T-c
execution, and only then attainability burn-risk ruling and any
acquisition/seed decision. Sequence per amended stress: pad
source + A1 (done) → next amended hash (A2–A5) → acquisition
ruling → pool freeze → burn-risk ruling → seed.

Rollback: delete `a1-recount/` + the STATUS A1 entry; manifest
and hash untouched.
