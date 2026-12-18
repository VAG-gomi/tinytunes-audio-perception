# Fresh real-bark ear-before protocol — one-by-one, calibration separate

- Date: 2026-12-17. **Card/evidence only.** No fresh set production, no
  download, no seed, no training, no push authorized or done by this card.
- Twin: Modder v4 governs (safety, bars, verification); v5 crucible shadow
  (conversion log §10, kill criteria §8).
- Prior verdict stands untouched: ear-before FAIL 4/12, positives 4/6,
  rivals 0/6 vs bars 9/12, 5/6, 4/6; seed unspent; set burned. Strict
  hypothetical shifted score 8/12, 6/6, 2/6 still FAILs — diagnosis
  evidence only, never a rescore (`EAR-BEFORE-DIAGNOSIS-CARD.md` §1/§5).
- **Owner burden by design: zero decisions.** Every design choice below is
  already made inside existing rulings (status-quo strata and bars kept;
  changing them would need a ruling, so they are not changed). Later the
  owner only listens and names. The single future gate is one
  authorization to produce the set under this protocol (§9) — not a menu.

## 1. Claim this protocol can earn (and no more)

Calibrated discrimination, by this one listener, of **plain single-dog
real bark** from echo bark, layered/two-dog bark, human imitation,
clap/drum, knock, and other animal — in 1.0–8.0 s clips, loudness-
normalized presentation (§5), against Tier-A metadata labels (§4),
after calibration that ear-shows every demanded distinction (§3).

Not claimed: naive/unprimed hearing, other listeners, unnormalized or
out-of-band material, machine naming, CORA readiness. Echo/layered/
imitation stay **rivals requiring modifier/source naming** (existing
sealed design): plain "dog barking" on echo/layered is recorded as
bark-presence-correct for diagnosis but counts as a rival miss; naming
imitation as dog barking is a miss (source, not presence, is tested).
No partial credit toward bars.

## 2. Composition and bars — unchanged

- Scored: 12 clips = 6 positives + 6 rivals (1 each echo, layered,
  imitation, clap/drum, knock, other animal), same composition as the
  burned set for comparability.
- Delivered: 14 clips = 12 scored + 2 pre-sealed unscored fillers from
  abundant strata only (positive/clap/knock, never scarce echo/imitation).
  Owner is told upfront "14 clips, 12 scored, 2 fillers, you will not
  know which" — honest tally-breaking so counting the 6/6 split cannot
  name the last clips. Fillers are heard, therefore burned for retest.
- **Bars, all must pass: agreement ≥9/12, positives ≥5/6, rivals ≥4/6.**
  Fail = STOP, seed unspent. No bar moves for supply, difficulty, or
  sympathy.
- Attainability, stated plainly: rivals are 3 easier (clap, knock,
  other) + 3 hard (echo, layered, imitation). Passing needs ≥1 hard
  stratum converting if all easier pass, 2 of 3 if any easier slips.
  Zero slack. Calibration (§3) is the conversion mechanism; whether it
  works is NOT ESTABLISHED until run.
- Order: predeclared hash-rank randomization within the sealed manifest;
  acceptable sets (English + Bangla, incl. pre-sealed family rules, e.g.
  slap/hand-clap for clap-drum, door-knock/tap for knock; firing/gunshot
  acceptable for nothing) sealed and SHA-256 hashed **before** any
  listening. No post-hoc family widening, ever.

## 3. Session A — calibration, separate session, every distinction shown

Separate sitting and separate delivery from scored clips; never numbered
in the scored sequence (the numbering-collision defect is designed out,
whatever its exact share of the FAIL). 8 clips, IDs `CAL-1…CAL-8`:

plain bark ×2 (one short/single, one repeated), echo, layered/two dogs,
human imitation, clap/drum, knock, other animal.

Per calibration clip: owner listens and names it first in own words
(unscored) → Muse reveals the label + one-line distinguishing cue in
English/Bangla vocabulary (echo = bark + room tail; layered = two
overlapping dogs; imitation = human voice making bark) → one replay
after reveal. Calibration clips are quarantine: burned on hearing,
never scored, recording- and uploader/session-disjoint from scored and
after-ear sets. The two already-heard anchors (CalA bark, CalB clap)
may be reused as the plain/clap exemplars — teaching reuse is safe and
saves scarce pool; the other six must be fresh disjoint clips.
Playback device/headphones and volume are set here and kept for
Session B; Muse records device/volume in one line. Owner decides
nothing; ~12–18 min.

## 4. Label evidence tiers — Tier A only reaches the ear

Audit is pool-wide, metadata-only, blind to assignment
(calibration/scored/after-ear), before selection; rejection counts are
published in the manifest. Muse does not listen to select clips
(listening-selection would bias toward the easy).

- **Tier A (calibration + scored eligible):** ≥2 independent evidence
  lines agreeing and none contradicting. Positive: Bark/Dog label +
  single-dog context, no echo/layered/distortion/speech/music cues
  (plainness audit symmetric with rivals). Echo: Bark/Dog label +
  explicit echo/reverb/hall in title/description — title alone, or a
  label set with no Bark (the burned Clip01 pattern), is not Tier A.
  Layered: Bark/Dog + explicit multiple-dogs description — "Dogs
  barking 2" ambiguity is not Tier A. Imitation: explicit
  human/voice/imitation in title/description; a plain Bark/Dog label
  without explicit human-source text is not Tier A.
- **Tier B:** one evidence line, ambiguous title, or comment-only
  evidence. Pool/training candidate only; never ear calibration/scored.
- **Tier C:** contradictory labels/text, distortion-declared, speech/
  music contamination. Excluded from the ear set, quarantined, counted.
- Selection within Tier A by predeclared hash-rank; no hand-picking.
  Bound named: a pass grounds discrimination against Tier-A metadata
  labels, not metaphysical label truth (U39).

## 5. Presentation — achieved loudness verified, not targeted-and-hoped

- Target −16 LUFS integrated (BS.1770), true peak ≤ −1 dBTP, **gain
  only, no EQ, no limiter** (limiter alters the transients under test;
  a clip that cannot reach tolerance under the peak cap is excluded
  and replaced by next hash-rank before sealing, never shipped quiet).
- **Measured on the delivered MP3 as decoded**, per clip: achieved
  LUFS, true peak, gain applied, duration. Tolerance ±1.0 LU of
  target; required gain within ±18 dB (beyond that, noise-floor lift
  changes the material — exclude pre-seal). The burned set's silent
  shortfall (to −12.4 dB, cat rival) is the defect this closes (U53).
- Duration band 1.0–8.0 s, both sides symmetric; the claim in §1 is
  bounded to this band and the pool carries the same flag so later
  training claims inherit the bound instead of silently widening.
- Before listening, only pass/fail counts of the loudness table are
  public; the per-clip table is sealed with the manifest (it could
  leak stratum) and published at scoring.

## 6. Session B — one-by-one, identity echo-back, no "rest" default

- Muse sends **one clip at a time**, ID token in filename and message
  (`S01`, `S02`, …). Owner replies with: name in own words (English or
  Bangla, any words), confidence low/medium/high, replay used or not.
  "Unknown/neither" is an allowed honest answer — recorded verbatim,
  counts as a miss, never forced into a guess.
- Muse **echoes back verbatim** — "S07 recorded: <owner's exact words>,
  confidence medium, replay yes" — and only then sends the next clip.
  Echo-back is verbatim only: no paraphrase, no category suggestion,
  no correctness feedback, no running tally. Answer locks when the
  next clip is sent; no edits after.
- **No summary counts, no "rest are dog barking" default.** Every clip
  gets its own name or the session pauses on that clip. If a summary
  reply arrives, Muse re-asks only the current clip; locked answers
  stand. Neutral framing ("name what you hear"); the category menu
  lives in calibration, not repeated as a scored prompt (priming cut).
- Replay: max 1 per clip before answering, counted, same rule for all.
  Confidence/replay are diagnosis data, not scored, no confidence bar.
- Burden split: B1 = first 7 delivered, B2 = remaining 7, break or
  separate day between; pause between clips anytime, resume within
  7 days with locked answers standing and unheard clips still sealed.
  Abandonment or >7 days = attempt INCOMPLETE (not pass, not fail):
  heard clips burned, consumption counted (§8), no partial scoring.
- Total owner time, honest: A 12–18 min + B 20–30 min split =
  **~35–45 min across sittings**, listening and naming only.

## 7. Pool supply problem — echo/imitation priced

Registry remainder after burned before-ear + reserved after-ear
(OBSERVED, `acquisition/registry.json`): positives 36, layered 5,
clap/drum 6, knock 5, other 4, **echo 2 (one uploader, same-session
pair), imitation 2**. One fresh attempt consumes calibration + scored
(+fillers): echo 2, imitation 2, layered 2, other 2, knock 2–4,
clap 1–3 (+anchor reuse), positives 7–9 (scored 6 + fresh plain
calibration exemplar + fillers).

- Remaining-pool-only is **not viable**: echo calibration + scored
  would be the same-session pair (teaches the scored session, breaks
  disjointness); imitation lands on exactly zero reserve before the
  Tier-A audit rejects anything; a repeat attempt (§8) has nothing.
- Reduced calibration (skip echo/imitation exemplars) repeats the
  exact R2 defect — demanding a distinction never ear-shown — and
  would need an owner ruling to accept the bound. Excluded by the
  zero-decision design.
- Dropping echo/imitation from rivals changes the claim and the
  difficulty at the same bar numbers; needs a ruling. Excluded.
- **Default priced path: targeted top-up acquisition before any set
  production** — admit ≥4 new echo and ≥4 new imitation Tier-A clips
  from ≥3 uploaders/sessions each, +2 other-animal, all CC0/CC-BY
  per clip, Freesound-direct supplement expected (FSD50K carries no
  echo/imitation labels); acquire ~1.5× candidates against Tier-A
  rejection. This covers two attempts (§8) with audit reserve.
  Cost: one Muse acquisition session, zero owner burden, audio stays
  local/private, attribution recorded. Not done or authorized here.

## 8. Attempt budget, burning, kill criteria

- Max **2 fresh attempts** under this protocol. Each attempt: fresh
  manifest + hash, fresh hash-rank selection, fresh sealed acceptable
  sets, burned-registry updated (incl. fillers, calibration,
  near-duplicates, same-session kin). No tuning of bars, acceptable
  sets, or strata between attempts.
- FAIL or INCOMPLETE burns every heard clip; seed stays unspent.
  Second FAIL/INCOMPLETE = protocol kill criterion: STOP, re-diagnosis
  card and owner ruling required before any third attempt. No attempt
  shopping, no seed search.
- After-ear reserved set stays disjoint and untouched by this protocol;
  it is rebuilt only if a future ruling changes strata (not here).

## 9. Achievement milestones and next gate

| Milestone | Evidence artifact | Owner does |
|---|---|---|
| M0 protocol designed (this card) | this file | nothing |
| M1 supply admitted | top-up registry, Tier-A audit counts, licence/attribution | nothing |
| M2 set sealed | manifest hash, loudness table sealed, acceptable sets hashed | nothing |
| M3 calibration complete | Session A record (names, reveals, device/volume) | listen + name, 12–18 min |
| M4 scored complete | locked per-clip record, scoring vs sealed sets | listen + name, 2 sittings |
| M5 **ear-grounded plain-bark symbol** (pass only) | all bars pass; U08/U39/U40/U53 close PASS-bounded | nothing |

M5 unlocks exactly one thing: asking authorization for a fresh seed
gate for the grammar programme. It does not authorize training, CORA,
or any machine claim; proof stays `tuned-on-known /
calibrated-on-fixtures`, repo v0.28.2.0 unchanged, after-ear still
owed after any machine run.

**Next gate (single, later):** owner authorization to run M1+M2
(top-up acquisition + set production under this protocol). Until then:
no download, no set, no seed, no training.

## 10. Stress-check (brief) + v5 shadow

| Attack | Mitigation / residual |
|---|---|
| Numbering collision repeats | Separate calibration session, per-clip ID token, verbatim echo-back before next clip; summary replies pause the session |
| Tally/composition deduction | 2 disclosed fillers, no feedback, no tally; residual: partial deduction late in B2, bounded by confidence record |
| Calibration teaches to the test | Disjoint recording/uploader/session; claim worded calibrated discrimination, not naive hearing |
| Scarce-stratum session leak | Echo same-session pair barred from cal+scored split; top-up priced in §7 instead of pretending supply |
| Tier-A still metadata, not truth | Two-line rule, blind pool-wide audit, rejection counts; bound named in §4 |
| Loudness normalization removes distance cue / lifts noise | Claim bounded to normalized presentation; ±18 dB gain cap; achieved table sealed then published |
| Duration band makes ear set easier than pool | Symmetric band, claim bounded, pool flagged with same bound |
| Echo-back leads the owner | Verbatim only, no paraphrase or category words from Muse |
| Post-hoc acceptable-set widening | Family rules sealed + hashed pre-listening; strict scoring as burned set |
| Attempt shopping after FAIL | Budget 2, burned registry, kill criterion §8, bars frozen |
| Fatigue / split-session drift | B1/B2 split, 7-day resume window, same device/volume, locked answers |

v5 crucible shadow: conversion — FAIL converted to three protocol laws
(identity echo-back, ear-show every demanded distinction, achieved-not-
target loudness); pattern registry — numbering collision, modifier
granularity, silent peak-cap override; kill criteria §8; correction
carry — no rescore, no bar movement, supply admitted as priced problem
rather than absorbed silently.
