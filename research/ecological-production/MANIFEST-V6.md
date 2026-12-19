# TinyTunes ecological production organ — manifest v6 (even smaller, simpler)

Date: 2026-12-19. Status: **amended manifest for owner approval; no
implementation, material collection/download, training, exam, seed draw,
gate entry, or CORA authorized by this document.** Supersedes
MANIFEST-V5.md v5.1 wherever conflict. Owner ruling: amend even
smaller simpler, after v5.1 (635-clip exam, ≈118 sub-bars, 11 of 30
cells). Evidence: `SUPPLY-COUNTS-V5.md`, `STRESS-TEST-V5.md`.

Plain purpose unchanged: hear sound as **action + body/resonator +
decay, separate fields** (excitation report-only). This v6 proves
only the smallest honest version first: **can TinyTunes separate
action from body on real clips, including one unseen action×body
pairing?** Everything else is deferred and named, not silently
dropped.

## 1. What got smaller, what it costs (shrink ledger)

- Exam **635 → 300 clips**. Sub-bars ≈118 → **≈30** (§6).
- Seen cells 8 → **6**: strike×metal, strike×membrane,
  pluck×string, blow×metal, vocalize×vocal-tract,
  liquid-event×liquid. Dropped: strike×wood (tightest supply,
  Marimba 23/25 selectable, near-zero attrition reserve) and
  strike×string (piano-only single family). **No wood body claim,
  no struck-string claim.**
- Unseen cells 3 → **1**: blow×liquid (strongest supply,
  comp-capped 133 vs gate 45). Dropped: strike×liquid and
  blow×wood (thin keyword passes). Compositional claim is exactly
  one pairing: blow seen on metal, liquid body seen under
  liquid-event, combination withheld from all train/dev.
- **Real clips only.** Synthetic strata (S1), alt-synthesis (S2),
  and synthetic-component mixes are dropped from this proof.
  Cost: no synthetic control, no engine-generalization claim;
  gain: no synthesis engine to build or leak, exam is the real
  material the ear claim is about.
- **Mixes deferred.** No dense-scene / multi-event claim in v6;
  mix proof is a later manifest. CFAR stream work remains the
  dense-scene track, dev FAIL standing.
- Actions claimed: strike, pluck, blow, vocalize, liquid-event
  (5). Bodies claimed: metal, membrane, string, vocal-tract,
  liquid (5). Cells claimed **7 of 25** action×body pairings
  (6 seen + 1 unseen). All v5 dropped scope remains dropped and
  named in every verdict: wood, glass, plastic, hands,
  electronic/no-body bodies; scrape, roll, bow, other,
  cricket/stridulation, engine/mechanical actions;
  liquid-event×metal, pluck×metal; excitation report-only;
  transformation NOT ESTABLISHED; partial ear; single exam;
  coarse precision; shadow only.

## 2. Exam layout (300 clips, real only)

| Stratum | N | Contents |
|---|---:|---|
| Seen isolated | 240 | 6 cells × 40 |
| Unseen isolated | 30 | blow×liquid × 30 |
| S6 unidentifiable | 30 | engine/train families, UNKNOWN correct |
| **Exam total** | **300** | + wash ≥10 min + ear subset from exam |

Class totals (seen): action strike 80, pluck 40, blow 40,
vocalize 40, liquid-event 40; body metal 80, membrane 40,
string 40, vocal-tract 40, liquid 40. Every claimed class ≥40,
every claimed cell 40. Precision, printed wherever quoted:
per-class floor n=40, Wilson CI ≈±14 points; macro n=240,
CI ≈±5 points; unseen joint n=30, CI ≈±16 points at p=0.70.
This is a coarse first proof, named as such in the verdict.

Dev (tuning only, tuned-on-known forever, train = dev, baselines
train on identical dev): **60 real clips**, 10 per seen cell,
disjoint from exam on clip/uploader/session keys. No dev unseen
material, no dev S6 (S6 is UNKNOWN-correct by construction;
tuning on it would teach the answer). No synthetic dev.

## 3. Supply gate (real, screened, reserve actually binds)

Per seen cell: screened, composition-capped, uploader-disjoint
selectable supply ≥ **max(ceil(1.5 × 40), 40 + 10) = 60**.
Unseen: ≥ ceil(1.5 × 30) = **45**. S6: ≥ **45**. Unlike v5, the
1.5× annotation-attrition reserve binds (60 > 50 face demand).

Metadata upper bounds from v5 supply recheck (comp-capped):
strike×metal 304, strike×membrane 170, pluck×string 81,
blow×metal 89, vocalize 473, liquid×liquid 615,
blow×liquid 133, S6 297 — every cell clears its gate with
reserve; tightest pluck×string 81 vs 60. Counts remain metadata
**upper bounds**: isolation, duration, two-annotator truth and
agreement ≥80% per cell, fingerprint/session, privacy content
NOT ESTABLISHED until acquisition/annotation gate before freeze.
Shortfall at annotation gate ⇒ exactly one predeclared cap per
cell (claim-shrink ruling or INCOMPLETE); no silent substitution,
no synthetic fill. Wash: ≥10 min usable (silence + fan/noise
half/half) after screening; shortfall ⇒ POWER-CAPPED.

Composition, simplified but kept: family taxonomy per v5 §8.3 for
the 6 retained cells + blow×liquid + S6. Exam tranche: no family
>60% of a cell; every screened family present in supply at ≥10%
share gets ≥3 exam clips or is named excluded in the verdict;
per-family action/body/joint rates printed, any family at 0%
named. Uploader cap ≤3 clips/uploader/cell; exam/dev uploader
sets disjoint within cell; uploaders disjoint across cells.
Seen-pool (texture pool/reserve) uploader use printed at freeze;
composition under full seen-pool exclusion NOT ESTABLISHED
(v5 bound carried).

## 4. Bars (all must pass; ≈30 sub-bars, enumerated)

Seen isolated (n=240):
1. Action macro ≥80%; 2. action floors ≥70% each (5);
3. Body macro ≥75%; 4. body floors ≥65% each (5);
5. Per-cell joint (action+body both correct) ≥40% each (6);
6. Baseline margin: joint accuracy ≥10 paired points over
   log-mel baseline trained on identical dev (paired CI printed).

Unseen blow×liquid (n=30), same clips:
7. Joint ≥70%; 8. action ≥80%; 9. body ≥75%.

Honesty:
10. S6 UNKNOWN rate ≥80% (24/30), action and body fields scored
    separately, both must pass;
11. Wash false events ≤1/min over ≥10 min;
12. UNKNOWN cap on identifiable (seen+unseen, n=270): ≤15% per
    field; abstained clips score incorrect in bars 1–9;
13. Confidence: top-tercile accuracy > bottom-tercile accuracy
    per field (inversion = FAIL), tercile rates printed;
14. Decay field: median absolute log-decay error ≤0.5 on seen
    strike/pluck cells where decay truth is annotatable,
    denominator printed; if denominator <40, decay is
    report-only and named POWER-CAPPED in verdict.

Invariance (correctness, not movement):
15. Gain (±6 dB) and codec (MP3 128k) variants of seen clips:
    joint-correct retention ≥80% of source-correct clips, per
    variant type, denominator ≥40 source-correct per type or
    POWER-CAPPED named.

Ear (owner, names first, own words, specific-match mapping
predeclared):
16. ≤8 calibration + 16 scored from exam material, ≥12/16
    action+body specific match; ≥4 of 5 action classes covered
    in scored set; abandonment = ear INCOMPLETE, attempt burned.

Dev joint bootstrap hard stop before freeze (exam-matched,
cross-fitted dev predictions, integer thresholds): point <50%
or lower 95% CI <30% ⇒ no freeze, no seed spent. Unseen/ear/
baseline bars proxied in bootstrap and named; joint reported
with and without proxied bars.

## 5. Verdicts

**PASS (small core, 7 of 25 cells: 6 seen + 1 unseen
blow×liquid, real-only, partial ear, single-exam, coarse
precision, shadow-only)** — every verdict enumerates dropped
scope by name (§1), including no wood, no mixes/dense-scene,
no synthetic, excitation report-only, transformation NOT
ESTABLISHED. Other verdicts: FAIL (any bar), INCOMPLETE
(supply/annotation/draw collapse or ear abandonment),
POWER-CAPPED named per affected bar. No SYNTHETIC-ONLY verdict
exists in v6 because no synthetic material is admitted; a cell
that cannot be supplied real shrinks the claim by ruling or
stops the exam. Failure ⇒ stop, attribution printed, do not
retune into a pass, do not re-expand scope to rescue.

## 6. Sequence and bounds

Manifest approval → acquisition/annotation supply gate →
**implementation authorization (separate owner ruling)** →
dev tuning → freeze hash → dev bootstrap hard stop → seed
(fresh, never CFAR 20261221) → constrained seeded draw
(composition/uploader rules §3; draw failure pre-scoring =
INCOMPLETE, no seed search) → predictions sealed → scoring →
ear. Approving this manifest approves design + §1 shrink only;
implementation, acquisition/annotation, seed, ear each need own
authorization. Owner burden ≤24 clips. Effort re-estimated
before implementation approval.

Bounds unchanged: proof tuned-on-known / calibrated-on-fixtures;
producer confidence uncalibrated; texture FAIL 28/160, CFAR dev
FAIL, ear incomplete, published v0.28.2.0 unchanged, CORA waits.
Even PASS is shadow-only action/body separation on 7 of 25
cells, real clips, coarse precision. No source-identity,
gate-entry, general-coverage, wood, mix, or synthetic claim.

## 7. V6.1 amendments (stress test 41/60 AMEND — supersede §§1–6 on conflict)

Stress evidence: `STRESS-TEST-V6.md`. All 9 must-changes folded here;
no implementation/material/seed authorized by this section.

1. **Separation honesty.** 4 of 6 seen cells have deterministic
   action↔body mapping; seen bars alone can be passed by a 6-way
   cell classifier + lookup. Separation evidence is the unseen
   pairing plus two added bars: pooled seen joint ≥60%, and
   unseen joint must beat a lookup+elimination comparator
   (cell classifier, lookup table, body-elimination action
   guess) by ≥10 paired points on the same 30 clips, discordant
   counts printed. Verdict name adds: "separation evidence =
   1 unseen pairing".
2. **Macro defined; bar count corrected.** Macro = unweighted
   mean of per-class rates. Sub-bars recount to **34**, not ≈30.
   CIs printed wherever bars quoted, incl. ear 12/16 (Wilson
   51–90%), S6, per-cell joint; unseen body bar is 23/30 = 76.7%
   integer threshold, stated.
3. **Supply not yet established for v6.** §3 comp-capped counts
   are v5-layout numbers, indicative only. A v6 constructive
   allocation recheck (exam 40 + dev 10, reserve allocated
   disjointly, §7.4 composition) is a gate **before**
   implementation authorization. Reserve honesty: gate 60 vs
   face demand 50 = 10 clips = 16.7% attrition tolerance, not a
   full 1.5× cushion; printed per cell at recheck.
4. **Family composition restored.** Exam cap 50% per family
   (blow×metal 60%); family floor ≥5 exam clips for every family
   ≥10% of screened supply; dev ≥1 clip per such family;
   families below 10% supply share named excluded in verdict;
   per-family rates printed, 0% family named. §3 token ≥3 and
   60%-everywhere struck.
5. **Gate mechanics pinned.** Sacrifice priority exam > dev.
   Claim-shrink at annotation gate changes the verdict name to
   the shrunk cell count — the §5 PASS name is valid only at
   full 7 cells. This manifest is standalone: no v5 clause is
   inherited unless restated here. Annotators are blind to
   metadata/labels, two independent, disagreements adjudicated
   by a third, isolation = single dominant event with no second
   claimed-cell event above −12 dB relative RMS. Blow×liquid
   semantics predeclared before supply counts: air forced
   through liquid (gurgling/boiling/bubbling) counts as blow;
   pouring/splashing does not.
6. **Provenance pinned.** No pretrained embeddings, external
   training data, or rented recogniser unless declared in the
   freeze record and barred as a separate arm; hand rules
   declared; burned/seen ID + uploader exclusions from v5 supply
   screens carry over; near-duplicate fingerprint screen across
   exam/dev and against burned material. Unseen pairing is
   designer-known (chosen for supply strength), named in verdict.
7. **Baseline + bootstrap strengthened.** Baseline = log-mel
   features + MLP trained on identical dev, architecture pinned
   at freeze; margin bars require paired CI excluding 0, on seen
   joint (n=240) and unseen joint vs §7.1 comparator (n=30).
   Bootstrap hard stop raised: point <70% or lower 95% CI <50%
   ⇒ no freeze. Cross-fitting scheme, cluster units, proxies
   pinned in freeze record before dev predictions are computed.
8. **Ear pinned.** Scored 16 selected by seeded stratified draw
   from exam material **before** scoring, ≥2 clips per action
   class present in exam, ≤6 strike; calibration clips disjoint
   from scored. Bar is owner name vs sealed truth ≥12/16;
   owner-vs-prediction agreement reported beside it, unbarred.
9. **No POWER-CAPPED PASS.** Any POWER-CAPPED bar (decay,
   invariance, wash, ear coverage) makes the overall verdict
   POWER-CAPPED, never PASS. Decay error is natural-log;
   denominator <40 ⇒ overall POWER-CAPPED. Invariance
   denominator stratified ≥5 source-correct clips per seen cell
   per variant type, plus absolute variant joint ≥50% floor.
   S6 bar is joint UNKNOWN on both fields same clips ≥24/30.
   Draw = deterministic backtracking satisfying §3/§7.4
   constraints, seed fixed before draw, failure = INCOMPLETE.
   Freeze hash covers candidate code, parameters, dev material
   list, baseline, comparator, and this manifest.
