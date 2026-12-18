# Real bark material card — separate refutation stress test

Card tested: `REAL-BARK-MATERIAL-CARD.md`
sha256 `122e9ac31e3ad580ed5d7ce66e6abe8f5d87f7216b0f0ab8dc7666b00bd74c73`
(319 lines, read in full). This pass changed no card text, downloaded
nothing, and authorizes nothing. Context held fixed throughout:
owner ear rejected the synthetic bark material at BEFORE-ear STOP
(seed unspent), all bars must pass with no rescue, ear before AND
after every time, no download authorized.

## Verdict

**32/60 — DO NOT CONFIRM AS DRAFTED for acquisition or programme.
Confirmable only as D3 manifest-only research after the must-change
amendments below.** The card's licence hygiene and rename bound are
genuinely strong. Its central hole is an identity break it never
names: ear gates run on REAL clips while §5 carries programme bars
from a SYNTHETIC 2,240-case manifest — either the machine material
stays synthetic (ear pass grounds a different material than the
machine gates; the exact failure just observed, inverted) or it
becomes real (48+36 clips cannot fill train/calibration/admission/
holdout denominators, and every carried bar is denominator-less).
Until the card declares which, it can pass dishonestly in both
directions.

## Scores

| Category | Score | One-line reason |
|---|---|---|
| Diagnosis | 5/8 | Material failure named honestly; cause not isolated |
| Licence | 6/10 | Per-clip rule excellent; NC fallback contradicts own bar; Bark-subset licence counts absent |
| Pool | 4/10 | 48+36 underived, no per-stratum/rival minima, selection gameable |
| Disjointness | 4/8 | Levels honest; cross-source duplicates and train leakage open |
| Ear gates | 6/10 | Bars carried correctly; rival acceptable-sets undefined, presentation confounds |
| Bars (all-must-pass) | 4/8 | Material bars numeric; programme bars carried without denominators |
| Feasibility / burden | 3/6 | Runtime optimistic; account/API and metadata-access routes unverified |
| **Total** | **32/60** | |

## Refutation by category

### Diagnosis 5/8

Survives: synthetic family renamed, never again "bark" in a claim
(§7); detector-pointing-pass + ear-fail counterexample kept in the
crucible (§0); bass 3/3 kept partial, hum-named-bass rival miss kept
visible; claim ladder caps at L1, universality not claimed.

Refuted / incomplete:

1. The BEFORE-ear record is a STOP with bark positives 0/0 named and
   a global "no dog barking heard" — material failure signal, not a
   per-positive measurement. The card's diagnosis "synthetic bark
   not heard as dog barking" is the honest bound, but the card then
   prescribes real recordings as if source realism were the isolated
   cause. Presentation confounds were never separated: MP3 at
   101%+limiter, room/padded/lossy surfaces, clip order, calibration
   priming, short synthetic durations. A real pool can fail for the
   same presentation reasons and the card would misread it as
   "symbol not grounded in this pool" (§6).
2. Ear-grounding real bark does not validate the bark GRAMMAR
   (strike+resonance+decay+silence-gap, duration bands 0.15–1.4 s).
   Real barks vary far outside synthetic bands. Card never states
   whether grammar ranges are re-derived from real material or
   carried — carrying them makes machine failure pre-loaded;
   re-deriving them is a new card, not this one.

### Licence 6/10

Survives: per-clip licence over dataset licence, NC/Sampling+
excluded with reason, CC-BY attribution record contents named,
AudioSet rejected correctly, SA default-exclude, licence
re-verification at acquisition, metadata+hashes public / audio
local. Licence-count arithmetic checks: dev 40,966 + eval 10,231 =
51,197 exactly.

Refuted / incomplete:

1. **The numbers that decide feasibility are absent.** 51,197 is the
   whole dataset; the card gives no Bark-class clip count and no
   CC0/CC-BY count WITHIN Bark. The pool could be 30 eligible clips
   or 3,000 — the card cannot distinguish, so §3.1's 72/48 targets
   are ungrounded.
2. **UrbanSound8K NC fallback (§2.4, D1) contradicts §5 bar 1**
   (100% CC0/CC-BY, NC = 0 admitted). As a D1 route it lets the
   owner "choose" a pool that fails the card's own licence bar.
   Same shape, smaller: owner private-only clips (§2.7) "can gate
   ear-before" but cannot satisfy bar 1 or support the claim —
   gating material outside the licence bar is a hole.
3. FSD50K clip ≠ Freesound original. If acquisition fetches the
   Freesound original/preview (§2.1), duration and content may
   differ from the labelled FSD50K segment; the Bark label may
   cover 2 s of a 30 s original. Label-to-audio correspondence is
   assumed, never checked.
4. No licence-evidence snapshot rule (date + licence-page hash per
   clip). "Re-verify at acquisition" with no recorded evidence
   cannot be audited later; a changed licence page becomes
   unresolvable. CC licence also does not clear voice/privacy
   rights — §3.4 screen exists but has no method or bar (below).

### Pool 4/10

Survives: minimum-viable floor with STOP instead of bar-shrinking;
stratify-don't-pool-blind intent; rivals real/ear-shown, synthetic
rivals barred from denominators; speech/music as separate stratum
or exclusion; imitation explicitly a rival, never a positive.

Refuted — worked dishonest pass: screen 600 candidate clips by
description, keep the 48 cleanest close single barks and 36 claps.
Every §5 material bar passes (≥48, ≥36, licence 100%, privacy 0).
Layered/echo/imitation rivals: zero. Distant/noisy/indoor strata:
zero. Ear-before then tests the easiest slice of "bark" and the
result is reported as material grounding. Nothing in the card
forbids this, because:

1. No per-stratum minima (positives) and no per-rival-type minima.
   §3.1 lists strata dimensions whose cross-product (single/
   repeated/bout × small/large × indoor/outdoor/distant/close ×
   clean/noisy) far exceeds 48 cells; 48 is underived.
2. No selection rule. Who screens, by what instrument — description
   text (label trust, the thing that just failed), Muse listening
   (undeclared, unbarred), detector (the audit that passed while
   the ear failed)? No rejection log, no rejection-rate denominator,
   no hash-rank/random draw from the eligible set. Cherry-picking
   is undetectable after the fact.
3. No distinct-uploader/dog minimum. 48 positives from 3 uploaders
   pass §5 bar 2 while making Level-B disjoint splits (§3.3)
   arithmetically impossible. Pool bar and disjointness bar can
   each "pass" in sequence and jointly fail.
4. Consumption arithmetic unstated: before-ear burns 6+6, after-ear
   needs 6+6 more, leaving 36 positives / 24 rivals for
   train+calibration+admission+holdout if material is real —
   against a carried layout of 768+640+256+256. The card never
   reconciles pool size with programme denominators (see Bars).

### Disjointness 4/8

Survives: claim only the level evidence supports; Level C dog/
session claimed only if proven; no slices of one recording across
splits; burned registry incl. ESC-50 corpus-blind draws and
before-ear clips; duplicates quarantined and counted, not silently
dropped.

Refuted / incomplete:

1. **Cross-source duplicates.** FSD50K, ESC-50, and Freesound-direct
   are all Freesound-sourced. The same recording can enter via two
   routes under different dataset IDs and land in admission AND
   holdout. No canonical Freesound-ID registry across sources is
   required; "fingerprint/hash + duration + uploader + title" has
   no method, no threshold, no numeric bar — a report-only check.
2. Level B disjointness covers admission-vs-holdout and
   before-vs-after, but train/calibration may share uploaders (and
   plausibly dogs) with holdout — training leakage untouched.
3. §3.3 requires after-ear disjoint from holdout; the carried
   manifest's after-ear REUSES scored holdout/specimens. Card and
   manifest contradict; neither is amended. Calibration exemplars'
   disjointness is never stated at all.
4. Kill criterion §0(a) demands "disjoint dog/session evidence"
   while §3.3 admits dog identity is usually UNKNOWN and Level C is
   optional. As written, kill (a) is already met and the card
   should STOP itself — or the criterion is wrong. Either way it
   cannot stand beside §3.3.

### Ear gates 6/10

Survives: owner-names-first in own words, both/neither/other/
unknown first-class, sealed+hashed acceptable sets incl. Bangla
names, per-symbol bars with no pooling, fail = STOP seed unspent,
no tuning on listened clips, after-ear fail = overall NOT PASS,
burden-free packaging, stop-any-time.

Refuted / incomplete:

1. **Rival acceptable-sets undefined where it matters most.**
   Layered (two dogs) and echo bark ARE dog barking to an honest
   ear. If the owner names them "dog barking," is that a rival-bar
   fail (material misread: correct hearing scored as failure) or a
   pass (grammar falsifier boundary untested)? The card predeclares
   "rival names" but never decides this. The synthetic programme
   had the same strata; the card had the chance to fix it and
   didn't.
2. Arithmetic: sub-bars 5/6 + 4/6 sum exactly to the 9/12 total —
   zero slack beyond sub-bars (by design in the manifest, but the
   card should state it). Attainability recomputed: at true 85%
   per-clip agreement, one symbol passes with p≈0.74, both symbols
   ≈0.55, before+after both symbols ≈0.30 — before any machine
   bar. At 90%: ≈0.58 for the four ear gates. The card carries
   none of this; owner confirms bars without seeing the lottery.
3. Presentation: real clips span huge dynamic range; 101%+limiter
   with no loudness rule makes distant barks inaudible and close
   barks clip. Preview-MP3 → MP3 re-encode is double-lossy and
   undeclared as a surface in the ear package. Replay rules,
   clip-order randomization, and whether the owner is told the
   6/6 split are all unstated — each moves agreement.
4. Stop semantics weakened vs manifest: "incomplete/material signal
   recorded honestly" vs manifest "incomplete after start = NOT
   PASS incomplete; decline before start = NOT ESTABLISHED." Under
   all-bars-must-pass the distinction decides the verdict label;
   the card blurs it. Bark-only 12-clip scope (§4) also keeps the
   24-clip burden figure (~36 min) with no halved estimate, and
   after-ear for bark-only scope is undefined (12 or 24?).

### Bars 4/8

Survives: material bars 1–5 numeric, 100%/0 formulations where
binary, no denominator shrinking, detector audit subordinate to
ear, synthetic fills no real denominator, failure meaning per gate
(§6).

Refuted / incomplete:

1. **Programme bars carried without denominators** (§5): direction
   ≥ ensemble+4/256, cap-mass ≤0.25, admission/holdout/ear bars
   "from world-rules manifest." Those denominators belong to the
   synthetic layout. On real material they are unexecutable; on
   synthetic material the ear gates test different material than
   the machine (identity break, verdict above). This is the
   card's largest dishonest-pass path: ear pass (real) + machine
   pass (synthetic burst) reported as one symbol verified.
2. No numeric bars for: per-stratum/per-rival minima, distinct
   uploaders, duplicate-screen performance, privacy-screen method,
   selection rejection rate, licence-evidence completeness beyond
   the 100% headline. Every promise without a number is
   report-only.
3. Seed undefined for real material: what would a seed draw —
   clip selection, split assignment, order? If selection happens
   before the seed by hand-screening, the seed protects nothing.

### Feasibility / burden 3/6

Survives: no-download stance explicit, D3 manifest-only next step,
owner recording optional never required, sessions ≤45 min,
failure meanings separated by gate.

Refuted / incomplete:

1. Runtime 1.5–3.5 h machine is optimistic against its own scope:
   per-clip licence verification + attribution records + privacy
   listening + fingerprinting for ≥84 admitted clips plus every
   rejected candidate. Privacy screening alone means listening to
   every candidate clip in full; at up to 30 s each plus rivals,
   screening time is unbudgeted as listening time.
2. Access routes unverified: whether FSD50K clips_info metadata is
   obtainable without the multi-GB archive; Freesound original
   download needs an account/OAuth2 — whose account, created by
   whom, is owner burden the "burden-free" law never mentions.
   API non-commercial terms vs a public MIT project's research use
   is named but not resolved.
3. Attrition unknown: 72 candidates → 48 passing assumes ≤33%
   rejection with no evidence (multi-label contamination, NC
   licences, imitation, privacy). If Bark CC0/CC-BY clean pool is
   small, the honest outcome is STOP — card says so — but owner
   should confirm knowing the pool's existence is unproven, not
   merely unacquired.

## Must-change amendments (exact)

M1. **Declare material identity.** State in §1/§5 which material
    the machine gates run on. (a) Real: carried synthetic bars
    (4/256, cap-mass, admission/holdout layout) are struck and
    replaced by real-pool denominators in a fresh manifest, or
    (b) synthetic: claim is capped at "ear grounds real bark;
    machine symbol remains synthetic burst," and no combined
    symbol-verified claim is permitted. No third reading.
M2. **Ground the pool in Bark-subset counts.** Before confirmation,
    add FSD50K Bark-class clip count and CC0/CC-BY count within
    Bark (metadata research, no download), or label pool existence
    NOT ESTABLISHED in §3.1 and D1.
M3. **Per-stratum and per-rival minima.** Numeric minima per
    positive stratum actually claimed and per rival type
    (layered, echo/unison, clap/drum, imitation, other-animal if
    claimed, household percussive), summing within 48/36 or
    raising the floors with derivation. A rival type with minimum
    0 must be struck from the claim.
M4. **Selection rule + rejection log.** Predeclared selection from
    the eligible set (hash-rank or seeded draw), named screener and
    instrument per screen, rejection counts by reason published
    with the pool manifest. Hand-picked easiest-48 must be
    impossible or detectable.
M5. **Distinct-source minima.** Minimum distinct uploaders in
    positives and rivals such that Level-B disjoint splits are
    arithmetically fillable; pool bar fails if unmet.
M6. **Canonical cross-source registry.** Every clip keyed by
    Freesound ID (or proven non-Freesound origin) across FSD50K /
    ESC-50 / direct / Commons; same ID = same recording in all
    splits. Duplicate screen gets a named method + threshold +
    quarantine count bar.
M7. **Close train leakage + after-ear contradiction.** Level B
    extended to train/calibration vs admission/holdout, or leakage
    bound stated as claim cap. Resolve §3.3-vs-manifest after-ear
    reuse: disjoint fresh clips (pool arithmetic updated) or
    declared reuse with recognition bound. Calibration exemplars
    assigned a split/burn rule.
M8. **Fix kill criterion §0(a)** to match §3.3: kill = no pool at
    Level A+B disjointness; Level C absence caps the claim wording,
    not the programme. Or keep dog/session requirement and accept
    STOP now. Not both.
M9. **Rival acceptable-sets decided per type before any listening,**
    especially layered/echo: state whether "dog barking" on a
    two-dog clip passes, fails, or scores as boundary-unknown, and
    what each does to the rival bar. Sealed sets must encode the
    decision, not discover it.
M10. **Remove licence-bar contradictions.** UrbanSound NC and
     owner private-only clips either struck from D1/gating roles
     or explicitly labelled non-gating diagnostics that fill no
     denominator and cannot rescue a licence/pool STOP.
M11. **Licence evidence + label correspondence.** Per clip: licence
     snapshot date + page/record hash; FSD50K-segment vs fetched-
     audio correspondence check (duration/content) with mismatch =
     exclusion. SA handling made binary (admitted-with-consequence
     or excluded), not "default."
M12. **Ear presentation + stop semantics.** Loudness rule for real
     clips, preview-codec surface declared in ear package, replay
     rule, order randomization, 6/6-split disclosure decision;
     restore manifest stop labels (decline-before = NOT
     ESTABLISHED, incomplete-after = NOT PASS incomplete);
     bark-only scope gets its own burden + after-ear size.
     Attainability arithmetic (85%→≈0.30 four-gate joint) shown
     beside the bars.
M13. **Seed role for real material** stated in one plain sentence:
     what it draws (selection/splits/order), given after manifest
     hash; or seed explicitly not used in material phase and
     selection protected by M4 hash-rank instead.

## Should-change amendments

S1. Privacy screen method named (who listens, what counts as
    intelligible speech, second-check rule) with a false-admit
    bound; speech-present stratum vs privacy rejection boundary
    drawn once, not twice (§3.1 vs §3.4).
S2. Runtime re-estimated bottom-up per clip (licence, attribution,
    privacy listen, fingerprint) × candidates incl. rejects;
    account/API-key creation burden named and assigned.
S3. Metadata-access probe as first D3 manifest step: prove
    clips_info obtainable without full archive, else re-cost.
S4. Bass scope interaction: if D2 = bark-only, state bass claim
    frozen at partial (3/3 positives, hum rival miss) and that
    bark material pass does not advance bass.
S5. Duration/window rule for real clips (natural length vs analysis
    window) frozen before ear package, since 0.3–30 s range makes
    burden and grammar windows incomparable across clips.
S6. Detector audit, if kept, named (which detector, trained on
    what) with the bound that it already passed once while the ear
    failed; or struck from §5 bar 5.

## What survived refutation

Per-clip licence discipline and NC/Sampling+ exclusion; AudioSet
rejection; imitation-as-rival; synthetic rename bound §7; ear
before+after with per-symbol bars and seed protection; burned
registry; disjointness claimed only at evidenced level; STOP
instead of bar-shrinking below 48; owner burden-free packaging and
optional-only owner recording; claim ladder cap L1; no download
authorized by the card itself.

## Disposition

Amend M1–M13 into the card, re-show with old-vs-new bars, then ask
owner D1–D3. Until M1 is decided the card's scope is not
executable as written. No download, training, draw, seed, or
implementation is authorized by this stress test. Proof stays
`tuned-on-known` / `calibrated-on-fixtures`; repo v0.28.2.0
unchanged; CORA waits.
