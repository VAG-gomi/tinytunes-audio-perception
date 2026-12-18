# T-d metadata probe — Design A texture pool (metadata stage only)

**Date:** 2026-12-17 · **Manifest (approved, unchanged):**
`f188ab5082aa33c0cfb68c1f142dac0a412f0a181f7b269fbb1fdd5e6ce809e5`
(T-I1–T-I10). Twin: Modder v4 governs, v5 crucible shadow. All bars
must pass, no rescue. Reproducible: `probe_td.py` → `counts.json`
(sha256 `a5658c5b…`, run twice byte-identical; counts reconciled
admitted + excluded-by-reason = Tier-A candidates, every stratum).

**No network, no audio download/acquisition, no seed/draw, no
prediction/ear, no training/tuning, no candidate run, no
commit/push/release, no claim upgrade.** Source: already-local
FSD50K metadata + ground truth (51,197 clips, 200 labels; zip
hashes in `counts.json`) + pre-seed burned registry. Proof stays
`tuned-on-known / calibrated-on-fixtures` (+U31 debt); v0.28.2.0
unchanged; CORA waits; grammar only after fresh real-bark
ear-before PASS.

## Verdict (metadata stage)

**8/8 strata meet 40 clips + 16 uploaders after all metadata
screens**, under both cross-strata orders tested (scarcest-first
primary and sorted-order sensitivity). A/B uploader-disjoint
20+20 at ≤5/uploader/set is constructively feasible in every
stratum at metadata level. **Pool freeze is still NOT
ESTABLISHED**: duration/session/fingerprint/privacy-content
screens need owner-authorized audio acquisition; every count here
is an upper bound. One stratum carries a named mapping-validity
stop-risk that counts alone do not clear:
`sustained_tonal_bed_pad` (below).

## Pinned Tier-A families (exact FSD50K label strings)

Tier-A mechanical: some pinned family has required ⊆ clip labels
⊆ allowed family set. Screens, first-match reason (pre-seed
precedent): per-clip licence exact strings (CC0/CC-BY only,
inherited string list) → burned-id (115) → burned-uploader
(70 real-bark + 6 ESC-known, 75 unique) → modifier keyword
(imitation/echo/reverb/layered/loop/ringtone/synth/cartoon in
title/tags/description) → privacy keyword + child-speech (voice
stratum) → cross-strata uploader exclusion.

| Stratum | Pinned families (required label) | Absent / not pinned — never substituted |
|---|---|---|
| sparse_events | Bark, Knock | woodpecker: **no FSD50K label** |
| high_frequency_above_core | Bird_vocalization…, Cricket (insect chirp), Alarm (solo-label only) | broader Insect/Buzz not pinned |
| noise_like_no_stable_pitch | Rain, Wind, Stream, Frying_(food), Mechanical_fan | Thunder/Thunderstorm/Ocean dropped from kind rain family (thunder = bass-rumble texture) |
| percussive_rhythmic_hits | Drum, Clapping, Typing | Applause/Cheering/Crowd excluded (crowd/voice texture) |
| sustained_pitched_voice_like | Speech only | singing excluded per manifest; Speech_synthesizer subset-excluded |
| sustained_tonal_bed_pad | **Organ only** | choir: **no label**; synth pad: **no label** (only Speech_synthesizer); **piano forbidden** |
| dense_bass_heavy | Engine only | "machinery": Mechanisms label too broad to pin |
| tonal_layered_rhythmic | Guitar only | "music ensemble": Music label alone too broad |

Full required/allowed label sets per family are in `counts.json`.

## Counts vs minima 40/16 (post all metadata screens)

Primary cross-strata order = scarcest-first (manifest pins no
order; this is a constructive feasibility proof). Sorted-order
(pre-seed precedent) sensitivity in the last column — minima hold
either way, so the verdict does not depend on order choice.

| Stratum | Tier-A | Admitted clips/uploaders | CC0/CC-BY | ≤5/up capped | A/B split cap. | Sorted-order | Minima |
|---|---:|---:|---|---:|---|---|---|
| sparse_events | 789 | **271 / 194** | 153/118 | 263 | 132+131 ✓ | 172/134 | PASS |
| high_frequency_above_core | 1074 | **423 / 266** | 235/188 | 385 | 193+192 ✓ | 568/334 | PASS |
| noise_like_no_stable_pitch | 971 | **560 / 350** | 330/230 | 511 | 256+255 ✓ | 495/324 | PASS |
| percussive_rhythmic_hits | 1972 | **1052 / 297** | 427/625 | 470 | 235+235 ✓ | 1238/332 | PASS |
| sustained_pitched_voice_like | 1428 | **347 / 113** | 172/175 | 213 | 107+106 ✓ | 332/107 | PASS |
| sustained_tonal_bed_pad | 332 | **186 / 36** | 125/61 | **77** | 39+38 ✓ | 91/23 | PASS* |
| dense_bass_heavy | 622 | **414 / 210** | 256/158 | 343 | 172+171 ✓ | 436/227 | PASS |
| tonal_layered_rhythmic | 1871 | **563 / 140** | 292/271 | 266 | 133+133 ✓ | 463/125 | PASS |

\* Pad PASS is count-only under an "organ (any)" reading; see pad
verdict — mapping validity is not established by this count.
Every stratum also has ≥41 admitted clips, so a separate
calibration clip per stratum is available at metadata level.
Exclusion reasons per stratum (licence/burned/modifier/privacy/
cross) are reconciled in `counts.json`. Cross-check: bird family
admitted pre-cross 388/189 exactly matches pre-seed related-kind
evidence; drum 890 vs 885 (cross-order difference only).

Family composition (admitted pre-cross, clips/uploaders):
sparse = Bark 86/72 + Knock 186/123; HF = Bird 388/189 +
Alarm 222/134 + Cricket 106/75; noise = Rain 187/132 + Wind
189/109 + Stream 148/106 + Frying 70/58 + Fan 71/53;
percussive = Drum 890/110 + Typing 282/210 + Clapping 177/87.

## Pad risk verdict — HIGHEST, NOT cleared by counts

- Choir and synthesizer-pad families **do not exist** as FSD50K
  labels. The stratum rests entirely on Organ: 186 clips /
  36 uploaders admitted, but only **77 capped-selectable**
  (≤5/uploader), max-uploader share 0.328, A/B capacity 39+38 —
  the thinnest selectable margin of any stratum, before duration/
  session/fingerprint attrition.
- Manifest proposal wording is "**organ sustained**". The
  mechanical sustained-keyword subset (sustain*/drone/pad/held/
  chord*/ambient in title/tags/description) is only **31 clips /
  10 uploaders — below minima**. The keyword proxy is imperfect
  both ways (a sustained organ clip may not say so; "chord
  progression" moves), so this does not prove sustained organ is
  infeasible — it proves minima are met only under the broader
  organ-any reading.
- **64 admitted organ clips are single-note tagged, from only
  2 uploaders** (multisample packs): sustained *single pitch* is
  the texture opposite of "pad, no single pitch", and same-session
  packs are exactly what session/fingerprint screens may remove.
  Melodic organ playing likewise risks voice-like/layered texture.
- Piano was **not** substituted (forbidden; its 536/83 admitted
  count is recorded in `counts.json` as reference only).
- **Verdict: pad metadata minima PASS (organ-any), pad texture
  truth NOT ESTABLISHED.** Before pool freeze the owner must rule:
  (a) organ-any family accepted, mapping risk measured by the exam
  (T-I3 bound), or (b) sustained-only enforced by a pinned
  mechanical rule — on current evidence that stops the exam
  NOT ESTABLISHED — or (c) another real Tier-A CC0/CC-BY pad
  source under amended manifest. No silent broadening, no shrink.

## Sparse risk verdict — cleared at metadata level

Broader families work: Bark alone 86/72 and Knock alone 186/123
(pre-cross) each meet minima; combined post-cross 271/194 with
max-uploader share 0.026. Burned exclusion bit hardest here
(63 burned-id + 144 burned-uploader exclusions, the real-bark
overlap) and minima still hold with 6.8× clip margin. Residual
risk is mapping only (continuous barking/knocking may read
percussive), measured by the exam, not assumed away.

## Screens unmeasured (metadata cannot run them)

- **Duration 2–30 s:** `clips_info` fields are only
  title/description/tags/license/uploader — no duration field.
- **Recording/session disjoint:** no session field; uploader
  proxy executed, fingerprint at audio stage. Pad multisample
  packs and drum concentration (max share 0.402) are the exposed
  strata.
- **Near-duplicate fingerprint** fp-landmark-v1 ≥0.10 vs burned
  (115 IDs) and within pool: needs pool audio (T-c fresh controls
  also owed at freeze).
- **Privacy beyond keywords:** names/words inside speech content
  cannot be screened metadata-only (voice stratum).
- **Actual texture / mapping validity (T-I3):** labels only; HF
  bird clips below the 8 kHz core bound, fan hum, engine harmonics,
  solo guitar, melodic organ may honestly be another texture.
  Ear subset grounds material later; it cannot relabel clips.

## Next gate (owner, nothing runs without ruling)

1. Rule pad family reading (a)/(b)/(c) above — this decides
   whether T-d can proceed to pool freeze at all.
2. T-a candidate re-pin + T-b burned re-verify + T-c fresh
   fingerprint controls (pre-seed gates, unchanged).
3. Authorize (or not) pool **audio acquisition** for duration/
   session/fingerprint/privacy-content screens; pool entry hash
   owner-shown. Counts above are the acquisition upper bound,
   not admission.
4. T-e: amended hash pinning T-a…T-d artefacts + CORA-counting
   ruling; only then owner seed. Bars unchanged: headline
   ≥128/160, per-stratum ≥14/20, UNKNOWN ≤24/160 + ≤6/20,
   identity 0, ear ≥18/24 + ≥15/24, prediction hash owner-shown
   before ear/reveal.

Rollback: delete `td-probe/` + the STATUS T-d bullet; manifest
and hash untouched.
