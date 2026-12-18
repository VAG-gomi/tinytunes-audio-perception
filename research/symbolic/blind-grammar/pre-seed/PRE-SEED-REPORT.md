# Blind naming pre-seed gates — report (STOP before seed)

**Date:** 2026-12-17 · Owner approved manifest
`abfee5de74f0e8a1abeb662e8181ad0f22b6dea41670963043f31917092288d6`
+ I1–I10. Twin: Modder v4 governs, v5 crucible shadow. Bars
unchanged, all must pass, no rescue: 8×20=160 + 20/stratum reserve,
ear 24, calibration 8 separate; headline ≥128/160, per-stratum
≥14/20, identity 0, UNKNOWN ≤24/160 and ≤6/20, ear ≥18/24 and
≥15/24. Hash chain manifest→pool→seed→sealed labels→prediction
hash owner-shown before ear/reveal→ear→score. Grammar only after
fresh ear-before PASS; ear before+after every gated symbol.

**No seed, no draw, no pool audio download, no prediction, no ear
package, no training, no commit/push/release, no claim upgrade in
this stage.** Proof stays `tuned-on-known / calibrated-on-fixtures`
(+U31 debt); published v0.28.2.0 unchanged; CORA waits. Blind
naming remains FAIL-known (pilot 2/6, corpus seed7 5/24, FIX2/FIX3
failed bars). Reproducible: `build_pre_seed_gates.py` run twice,
byte-identical JSON outputs. Programme smoke PASS, every
operational stage refuses exit 2; integrity library 23/23
(synthetic fixtures, checker only).

## Gate verdicts

| Gate | Verdict | Evidence |
|---|---|---|
| G-a candidate + adapter | **FAIL** (identity pinned; vocabulary mismatch) | below |
| G-b burned registry | PASS-BOUNDED | 115 Freesound IDs, 70 uploaders, 12 programmes |
| G-c fingerprint + controls | PASS-BOUNDED | 48/48 transforms fire, 0/120 distinct false-fire |
| G-d pool build/reconcile | **NOT ESTABLISHED** (freeze level) | metadata 8/8 minima; audio screens pending |
| G-e CORA ruling + amended hash | OWNER OWED | proposal below, not decided |

Seed is therefore **not** the next step alone.

## G-a — candidate pinned, adapter cannot express kinds (FAIL)

Candidate identity pinned exactly in `candidate-pin.json`
(sha256 `9e8053ec…`): tree `tinytunes-connections-clean` local
uncommitted (39 dirty files) on base commit
`fdf622f2e932dc28dabbce9f97eae14b2b4645d7` (v0.28.2.0 +
confidence/proof local work; confidence bars partial, producer
proof uncalibrated — confidence-proof STATUS checkpoint 4).
Entry `ministries.naming.naming_audio_file`; pinned file hashes
incl. `ministries/naming.py` `a5c37f96…`. Confidence field =
`content_confidence`, null stays null. No training/tuning on pool;
candidate not run on any pool clip.

Raw vocabulary extracted mechanically: **16 texture names**
(sparse events, percussive hits, noise-like, voice-like,
voice-like range, tonal bed/pad, tonal layered, dense bass-heavy,
HF tonal/noise above core bound, mixed, silence, too-short, DC,
ultrasonic, antiphase UNKNOWN). Zero identity claims in raw names.
Semantic adapter table pinned (vocabulary-only derivation):
sparse→dog_bark, HF-tonal→bird_vocal, voice-like(+range)→
human_speech, pad→piano_tonal, layered→guitar_plucked,
percussive→drum_percussion, noise→rain_water, bass→vehicle_engine,
rest→UNKNOWN. Routes per kind: 1 each, speech 2. Unmapped raw: 0.

**Structural finding:** the roadmap intended strata = texture
kinds the candidate may output; the approved manifest strata are
real-world kinds. The adapter cannot create kind information the
candidate does not emit — piano/guitar/bird/speech are all pitched
textures, bark/drum both sparse-or-percussive. Prior corpus-blind
rubric acceptable-texture sets are many-to-many per real class,
confirming the loss. All-8 floors ≥14/20 via this adapter are not
credibly attainable; spending seed + ear + pool burn on it would
measure texture→kind coincidence, not naming. This is a design
mismatch for owner ruling, not a bar to lower:

- **A. Texture-strata exam** (roadmap original): strata = texture
  kinds, source-label→expected-texture mapping sealed, new
  manifest hash. Inherited headline ≥80% texture agreement fits.
- **B. Kind candidate first:** build a kind namer (grammar only
  after fresh real-bark ear-before PASS ≥9/12, ≥5/6, ≥4/6;
  diag-D1–D4+U09 owed), then run this kind exam.
- **C. Accept adapter exam as-is** knowing the bound — not
  recommended.

## G-b — burned registry consolidated (PASS-BOUNDED)

`burned-registry.json` (sha256 `52f9fe30…`, registry self-hash
inside): 12 programmes inventoried (pilot 6, corpus-blind seed7
24, FIX2 96, FIX3 96, seed-11 256, seed-62 harder, merged seed-22,
displacement run8/9, shadow/mini 24, synthetic before-ear 12,
real-bark acquisition+ear-before 88, confidence fixtures).
Freesound-ID material: **115 burned IDs** (real-bark 88 + 3
near-duplicate quarantined + ESC-50 corpus 24) and **70 burned
uploaders** (real-bark). Pilot 6 audio SHA-256 listed. Synthetic/
rendered programmes inventoried at programme level with existing
burned-registry reference hashes — no FSD50K contamination path.
Bounds: ESC uploaders known only for 6/24 IDs present in FSD50K
metadata (ID exclusion executed for all 24; those 6 uploaders also
excluded); candidate fixtures are synthetic designer fixtures, no
FSD50K training material found; YAMNet shadow is not the candidate
— if it ever becomes candidate, this registry is void.

## G-c — fingerprint pinned + positive controls (PASS-BOUNDED)

`fingerprint-controls.json` (sha256 `8fc48b4c…`). Algorithm
**fp-landmark-v1**: 16 kHz mono, STFT 1024/512 Hann, top-4 peaks
>4× median, quarter-semitone quantization, landmark pairs
dt=1–3 frames; score = offset-consistent landmark votes / min
landmark count. Threshold proposed **≥0.10** (fitted on burned
controls only, disclosed; re-verify on fresh controls at pool
freeze). This replaces the manifest Jaccard≥0.8 + duration ±10%
proposal, which same-recording crops fail by construction.

Controls on burned real-bark audio (16 clips, 8 transformed):
48/48 same-recording transforms fire (crop 20–90%, crop 30–70%,
gain 0.3, 8-bit quantize, 8 kHz lowpass, MP3 64k roundtrip;
min score 0.136); 0/120 distinct pairs false-fire (max 0.050).
Bound: extreme crops removing the main event remain the weakest
case (min transform is a crop); screen is not yet run on pool
audio (none downloaded).

## G-d — pool metadata build/reconcile (NOT ESTABLISHED at freeze)

`pool-metadata.json` (sha256 `5d06d412…`). Source: already-local
FSD50K metadata, 51,197 clips, no network/audio. Executed screens:
Tier-A mechanical, licence exact manifest strings (per-clip
CC0/CC-BY only), burned ID + uploader exclusion (G-b registry),
modifier keyword screen (imitation/echo/reverb/layered/loop/
ringtone/synth/cartoon in title/tags/description), privacy keyword
+ child-speech exclusion, cross-strata uploader exclusion
(sorted order as probe). Counts reconciled exactly per stratum
(admitted + excluded-by-reason = Tier-A candidates).

| Stratum | Admitted | Uploaders | CC0/CC-BY | ≤5/uploader selectable | Minima 40/16 |
|---|---:|---:|---|---:|---|
| dog_bark | 64 | 58 | 41/23 | 64 | PASS (thinnest) |
| bird_vocal | 388 | 189 | 170/218 | 299 | PASS |
| human_speech | 576 | 129 | 237/339 | 261 | PASS |
| piano_tonal | 369 | 63 | 143/226 | 143 | PASS |
| guitar_plucked | 542 | 146 | 288/254 | 272 | PASS |
| drum_percussion | 885 | 107 | 256/629 | 235 | PASS |
| rain_water | 259 | 177 | 150/109 | 250 | PASS |
| vehicle_engine | 367 | 187 | 241/126 | 298 | PASS |

Metadata minima **8/8**. But pool freeze is NOT ESTABLISHED:
duration 2–30 s (no duration field in clips_info),
recording/session disjointness (no session field; uploader proxy
only), near-duplicate fingerprint vs burned/pool, and privacy
beyond keywords all need pool audio acquisition, which was not
authorized or performed here. Counts remain an upper bound; no
shrink, no synthetic substitution. Dog_bark margin (64 vs 40)
absorbs some duration attrition, not unlimited.

## G-e — CORA-counting ruling: PROPOSAL only (owner rules)

Not decided here. Options:

1. **PASS = naming evidence for these 8 kinds only** (I6 wording);
   CORA dataset still needs confidence bars + known-answer dataset
   bars (≥100 known-answer items, U47); PASS alone authorizes no
   CORA learning.
2. PASS items enter the CORA known-answer pool directly for these
   kinds.
3. PASS counts for nothing CORA until reserve-B re-test / grammar
   programme passes.

**Recommendation: option 1.** Confidence is still parked for
fan/frying/rain/scratch kinds and producer proof uncalibrated;
dataset admission (option 2) would let uncalibrated confidence
into CORA-bound data, which the manifest confidence bar forbids.
If owner chooses design option A (texture exam), CORA counting
must be re-ruled for texture tokens — this proposal is for the
kind exam as approved.

## Amended manifest proposal

`AMENDED-MANIFEST-PROPOSAL.json` sha256
`f9756313f2e6ff06d491d34291c6702fa77cfa4aa2f3ca308892c3838b61922f`
— bars/counts/strata unchanged, candidate/burned/pool/fingerprint
hashes pinned, gate verdicts + design options recorded, status
STOPPED, seed not authorized. It is a proposal for owner approval,
not a replacement of the approved manifest.

## Exact next owner gate

1. Rule design option **A / B / C** for the G-a vocabulary mismatch.
2. Rule CORA-counting (options 1–3 above).
3. Approve amended hash (or new manifest under A/B).
4. Authorize pool audio acquisition for duration/session/
   fingerprint screens (G-d completion), pool entry hash shown.
Only after all gates pass: owner seed. Grammar still only after
fresh ear-before PASS.

Rollback: delete `pre-seed/`; nothing else references it.
