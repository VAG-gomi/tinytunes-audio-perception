# Runtime amendment stress test — smaller/faster stage1

Verdict: CONFIRM WITH AMENDMENTS (all amended into manifest HE-I11).
No training/draw/download. Old 12416 cases -> new 6440 (-48.1%).

## Refutation attempts
1. **Halving eval destroys power.** Partly true, bounded: story
   holdout256 at 62.5% SE 3.0pp, 95% CI half-width 5.9pp (512: 4.2pp);
   admission half128 at 75% CI half-width 7.5pp. Macro bars remain
   meaningful; per-family16 (CI half-width 24.5pp), per-class8 and
   per-word8 (34.6pp) floors are coarse diagnostics, labelled so in
   manifest; macro story/music/words are primary verdict bars.
2. **OOV honesty denominator too small.** Refuted by design: OOV
   PRESERVED uncut — music 64 admission + 64 holdout, words
   80/language admission + 80 holdout. Zero false-accept upper bound
   rule-of-three ~4.7% (n=64) / ~3.8% (n=80), inside <=10% bar.
   UNKNOWN caps, gap, truth-struck rates unchanged percentages.
3. **Scaled margins are noise.** True for +4 ensemble / >=2 conformal
   alone; amended: direction evidence only, discordant sign-test +
   Brier required beside, never standalone proof (manifest
   statistical_power_bound + tradeoff_lock labels).
4. **ECE infeasible.** 10 bins min20 needs >=200 named; holdout256
   with UNKNOWN cap32 leaves ~224 named, bins unequal/fragile.
   Amended: 5 equal-mass bins min20, labelled coarser; gap/high-conf
   bars unchanged beside it.
5. **Integer rounding eases bars.** Refuted: ceil rule — music real
   solo 65% of64 -> >=42/64 (65.6% effective), words per-word 45%
   of8 -> >=4/8 (50% effective). No percentage lowered by scaling.
6. **Train halving starves mini.** Bounded: story train1280
   (64/family + hard extra), music solo100/class, words50/word/lang;
   seed22 global mini 508/512 suggests data not binding on synthetic
   story; music/words no baseline — measured FAIL/STOP possible,
   not grounds to enlarge after scoring. Stage2 larger fresh seed.
7. **Runtime estimate false confidence.** Producer 1.47h is measured
   rate (seed22 0.82s/case); overhead unmeasured, total 2-3h labelled
   estimate not promise; 4h/track cap retained stop-and-report;
   cache/bundle/code reuse + shadow/ASR/NPC on eval subsets only.
8. **Coverage holes.** Asserted in layout.coverage: story holdout
   4/family-surface cell, admission 2/cell; every class/word present
   every split; ear unchanged 16+24.

Must-changes amended: OOV preserved, ceil bars, ECE 5-bin label,
coarse-floor labels, margin direction-only labels, honest estimate
split producer vs overhead, stage1 smaller-runtime pass label.
