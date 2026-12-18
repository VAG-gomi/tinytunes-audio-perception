# Stress test v2 — gate card B+ + E + F (2026-12-16)

Adversarial review, attempt refutation before PASS. Score: 38/60
CONFIRM WITH AMENDMENTS. All must-changes amended into card §11.
Card only; no implementation authorized.

## Attacks
1. **Pair routing undefined.** 8 specialists each deciding a pair does
   not name a story unless jurisdiction/abstention and combination are
   defined; specialists could all claim or none claim. Must-change
   V2-M1: 3-way A/B/neither specialists, frozen claim threshold
   procedure, false-claim bar ≤10%, combiner over specialist outputs.
   Amended §3.1/§7.
2. **Split leakage.** Teacher, specialists, combiner, predicate
   admission, conformal calibration sharing cases would inflate every
   layer. Must-change V2-M2: train / combiner-calibration / admission /
   holdout disjoint, sub-partition frozen in manifest, arithmetic
   checked. Amended §5.
3. **Conformal guarantee false under extrapolation.** Holdout ranges
   shift beyond sweep; exchangeability fails, coverage guarantee void.
   Must-change V2-M3: bound named in card, coverage demoted to measured
   bar ≥85%, never claimed guaranteed. Amended §3.3/§7.
4. **Alpha vs UNKNOWN cap tension.** Strict alpha ⇒ UNKNOWN >64/512 cap
   fail; loose alpha ⇒ F decoration. Tuning alpha on holdout would
   rescue dishonestly. Must-change V2-M4: frozen alpha grid, selection
   rule on admission half2, STOP if no feasible alpha, no post-hoc
   loosening. Amended §3.3.
5. **Distillation learns generator tricks.** Teacher coefficients may
   encode surface/generator artefacts (clusters saturation, harm
   ceiling were exactly such). Must-change V2-M5: split-half sign/AUC
   admission + per-surface AUC guard (padded/lossy <0.60 excluded) +
   common-channel ban. Amended §3.2.
6. **Conformal unfalsifiable.** Any outcome could be spun as honesty.
   Must-change V2-M6: no-conformal arm with frozen keep rule; arm
   domination ⇒ F leaves. Amended §6.5.
7. **Rules margin trivial.** Beating failed run9 gate (48/256) by +32
   proves almost nothing. Must-change V2-M7: bound named beside arm.
   Amended §6.7.
8. **Distillation circularity.** Teacher and candidate read same
   channels; E adds no information, only re-expression. Must-change
   V2-M8: bound stated, no-distill arm +8 margin prices complexity.
   Amended §6.4/§8.
9. **Arm count / runtime.** 7 arms + candidate on 4480 cases could
   exceed caps or tempt arm-dropping. Bounded: arms are inference over
   shared produced cases, caps carried, exceedance stop-and-report,
   never drop arms (§9). Residual risk: generation time dominates;
   estimate labelled estimate.
10. **Selection multiplicity.** Architecture (logistic/MLP), alpha,
    channel selection all on admission half2 — selection could overfit
    admission. Bounded: frozen grids/rules, selections counted/reported,
    holdout scored once, admission direction vs arms required (§7).
    Residual risk named; holdout is the proof.
11. **Pair specialist data thin.** Each specialist sees 256 in-pair
    train cases vs 1792 neither; class imbalance could collapse to
    neither. Bounded: frozen class weights in manifest, false-claim and
    claim-rate reported, admission locks bark/bass catch collapse.
12. **Floor truth-struck.** Distilled floor could strike true story
    before mini, unrecoverable. Bounded: truth-struck bars carried
    (≤25/512, ≤3/32 family), struck-rate per family reported,
    laws/floor-only arm exposes it.

## Verdict
Architecture answers each diagnosed failure with a working part and
each part is priced by an ablation arm that can kill it. Weakest points
remain conformal-under-shift (bounded, measured) and distillation
circularity (bounded, priced). Confirm with amendments V2-M1–M8, all
amended. Next gate owner D1 seed provenance, D2 confirm manifest-build
only. No training/draw/holdout authorized.
