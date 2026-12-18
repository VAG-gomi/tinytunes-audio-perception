# G0+G1 card — separate stress test

Date: 2026-12-17. Target: `G0-G1-INTEGRITY-POOL-CARD.md` +
`integrity/` library (22 tests passing at stress start, synthetic
fixture metadata only — synthetic evidence). Method: attempt
refutation before PASS (AGENTS.md); each attack gets a disposition:
REFUTED (card already answers), MUST-CHANGE (amend card/code), or
BOUND (named residual). Score is a summary of attack outcomes, not
evidence by itself.

## Attacks

1. **"Same operator runs all roles; blindness is theatre."**
   Partly true and already bounded (roadmap §2.1, card §0 kill
   criteria): blindness is procedural/mechanical, not cryptographic
   against a cheating operator. Residual trust named, custodian
   upgrade priced as burden, not assumed. **BOUND.**
2. **"Hash chain in a local file proves nothing; rewrite it whole."**
   True if only the prediction file hash is owner-shown: the ledger
   could be regenerated around it. Card §3 requires owner-shown
   hashes each step but does not explicitly require the *chain entry
   hash* at prediction step. **MUST-CHANGE M4.**
3. **"Near-duplicate screen is unvalidated; tokens undefined."**
   True. Card names Jaccard/duration thresholds [proposal] but not
   the fingerprint algorithm, nor any positive control proving the
   screen catches a known same-recording crop. An unvalidated screen
   is assertion-not-check (the H5 mistake in new clothes).
   **MUST-CHANGE M1.** Code also passed clips with empty
   fingerprint tokens through the screen unchecked — fixed during
   stress (missing fingerprint ⇒ `asserted-not-checked` exclusion +
   test; suite now 23 tests).
4. **"Tier-A is Muse's judgement wearing a label."** Card §4.1 says
   Tier-A only and audit-sample inspection burns clips, but does not
   say tier assignment itself must be mechanical. If Muse listens/
   reads to assign tier, every admitted clip is inspected.
   **MUST-CHANGE M5.**
5. **"Uploader rule in code is not in card."** True: library excludes
   same-uploader-across-strata; card §4.1 never states it, and
   within-stratum uploader concentration is uncapped (20 clips, one
   uploader = stratum is one source). Code/card divergence is
   exactly the drift class audited before. **MUST-CHANGE M2.**
6. **"`checked_by` is a string anyone can type."** True: library
   checks non-empty + evidence hash shape only. Without manifest-
   pinned checker identity and scorer re-verification from snapshot
   files, D-e recurs. **MUST-CHANGE M3.**
7. **"Licence set is arbitrary."** Partly: CC0/CC-BY-3.0/4.0 admitted,
   CC-BY-2.x excluded without stated reason; per-source licence
   string forms vary. Stage manifest must pin exact admitted strings
   per source; widening needs attribution-compatibility note.
   **MUST-CHANGE M3 (same amendment).**
8. **"Pool minima may be infeasible; G1 will burn effort then
   substitute easier material."** Substitution is forbidden by name
   (card §0/§4.1) and NOT ESTABLISHED is the honest output, but card
   lacks the cheap metadata-only probe first (real-bark precedent)
   to learn feasibility before any audio stage. **MUST-CHANGE M6.**
9. **"Ear subset leaks / protocol values invented."** Prediction hash
   precedes ear (chain order enforced in code), so ear cannot steer
   predictions. Bars 18/24, 15/24 are [proposal]-tagged, not
   smuggled as inherited. But loudness-verification artefact is not
   bound into the chain ear step. **MUST-CHANGE M7 (small).**
10. **"Which candidate faces G2?"** Undefined in card. If confidence/
    proof fix lands first, candidate identity changes; a manifest
    naming no candidate hash is void. Card must state candidate =
    manifest-pinned hash, dependency explicit, no assumed binary.
    **MUST-CHANGE M8.**
11. **"Burned registry consolidation assumed, not planned."** Existing
    burned sets are scattered across programmes; card §2.3 defines
    the target registry but no one-time inventory/migration with
    reconciled counts. Missing entries would silently admit burned
    material. **MUST-CHANGE M10.**
12. **"Library not wired = paper achievement."** Bounded honestly in
    card §7 (adoption gate; D-a…D-d remain open in old code). Tests
    are synthetic evidence for checker logic only, labelled so.
    Achievement claim must stay exactly that size. **BOUND.**
13. **"80% headline + 70% floors passes a weak kind."** Bounded by
    floor + no-zero-cause + per-kind intervals; floors are
    [proposal] for owner ruling before draw, priced in attempts.
    Headline ≥80% itself is [inherited] with source named.
    **REFUTED as card defect; owner may raise floors pre-draw.**
14. **"Zero owner decisions now vs gates needing rulings."** Card
    records diag-D1–D4/U09 and next gate as later, asks nothing now;
    no approval is implied or fabricated. **REFUTED.**
15. **"Grammar gate could be bypassed via G2 pass."** Card §6 order
    is dependency-true; G2 pass earns blind claim scope only, G3
    ear-before still gates grammar; bass needs re-ruling + own
    ear-before; synthetic bass 3/3 labelled synthetic, grounds
    nothing real. **REFUTED.**

## Score

**34/60 — CONFIRM WITH EXACT AMENDMENTS M1–M8, M10** (M9 folded
into M1). Attacks 1 and 12 stand as named bounds; no attack refutes
the G0+G1 direction, but M1/M4/M5/M10 are load-bearing: without
them the machinery repeats assertion-not-check.

## Must-changes (amended into card §9)

- **M1** Fingerprint algorithm+version named in stage manifest;
  screen validated on positive controls (known same-recording crops
  from burned material must fire; known distinct must not) before
  pool freeze, else screen = NOT ESTABLISHED and pool cannot freeze.
  Missing fingerprint tokens ⇒ exclusion (code fixed + test).
- **M2** Card adopts uploader-across-strata exclusion; within-stratum
  uploader cap is a manifest value [proposal ≤25% of stratum].
- **M3** Manifest pins checker identity (script+version, inside
  producer fingerprint) and exact admitted licence strings per
  source; scorer re-verifies licence evidence from snapshot files
  on a script-drawn sample at reveal.
- **M4** Chain *entry hash* (not only artefact hash) owner-shown at
  prediction step and every step; ledger rewrite then detectable.
- **M5** Tier assignment mechanical from metadata rules named in
  manifest (label set, modifier tags); any human-judged tier =
  inspected = burned, excluded from scored pool.
- **M6** G1 starts metadata-only probe (counts per stratum/licence/
  tier, no audio), NOT ESTABLISHED reported from probe before any
  acquisition stage is proposed.
- **M7** Ear-step chain artefact includes loudness-verification
  record hash (U53) + ear package hash.
- **M8** G2 candidate identity = hash pinned in manifest; if
  confidence/proof fix changes candidate, fresh manifest; card
  assumes no specific binary.
- **M10** G0 includes one-time burned-registry consolidation
  inventory across programmes, counts reconciled; uninventoried
  programme = UNKNOWN entries, pool admission blocked for strata
  that programme could contaminate until inventoried.
