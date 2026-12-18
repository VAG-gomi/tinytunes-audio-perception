# Mini-AI card — adversarial stress test (before owner confirmation)

Date: 2026-12-16. Method: attempt refutation per section; checklist
PASS only after counterexample attempt. Card + hunt unchanged by test;
must-changes amended into card after scoring, disposition logged there.

## Scores /60

- Diagnosis grounding 8/10: hunt evidence numbers real (probes rerun,
  denominators stated); artefact→hallucination link correctly INFERRED
  partial. Counterexample survived: mice2 matched-yet-hallucinated
  named. Deduction: voice-miss root UNKNOWN, card must not imply fix.
- Scope narrowness 7/10: one decision, forbidden inputs explicit.
  Refutation: shadow embedding is waveform-derived — mini could learn
  artefact identity through embedding despite channel bans. Must-change.
- Bars attainability 6/10: carried bars + margins; bark +13, bass +6,
  high-conf 86→≤10 with UNKNOWN slack 22 remains hardest joint
  constraint; mini does not magically relax it. Admission locks help.
  Deduction: margin +32 vs both comparators asserted without attainability
  evidence; label estimate.
- Anti-overfit / holdout 7/10: fresh manifest, seed after hash, burned
  regression-only, denominators fixed. Refutation: architecture choice
  at admission could still overfit admission half; owner verdicts as
  training answers risk ear-protocol bias (narration-agree led owner).
- Feasibility / parity 7/10: small models, CPU budget, run9 precedent.
  Refutation: embedding extraction + artefact detectors not yet built;
  effort estimate optimistic if H2-01 detectors are hard.
- Stop conditions 7/10: probe stops, failure meaning bounded.
  Refutation: no stop if hunt-fix regressions fail; no cap on
  hunt-fix scope creep into body changes.

**Total 42/60 — CONFIRM WITH AMENDMENTS.**

## Must-changes (amended into card)

M1 Embedding artefact leak: ablation bar — mini without shadow
embedding reported beside mini with; if embedding carries story gain
but artefact probes fail, embedding excluded.
M2 Owner-verdict training answers: only A/B difference verdicts and
owner-names-first labels; narration-agree taps never training answers.
M3 Architecture selection rule numeric at admission (admission story +
high-conf misses), frozen in manifest; admission overfit bound stated.
M4 Hunt-fix stop: if H2 regression checks fail, stop and report;
hunt-fix scope cannot change body/run9 behaviour without new ruling.
M5 Margin attainability labelled estimate; admission must show
direction vs both comparators or stop unspent.
M6 Voice root UNKNOWN stated; formant/independence jurisdiction is
hypothesis to test at admission, not assumed fix.

## Should-changes (amended)

S1 Empty/corrupt B probe added to hunt-fix regressions (named gap).
S2 Determinism double-run check for mini inference in bars.
