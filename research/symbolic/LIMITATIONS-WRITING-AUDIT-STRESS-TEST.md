# Stress test — limitations/writing audit (self-review, refutation attempted)

Score: 31/60. Audit usable with bounds; not independent validation.

Refutations attempted:
- Count 65 grouped: overlaps exist (STATUS staleness in symbolic+memory;
  ear protocol in symbolic+memory). Grouped count is not 65 distinct defects.
  Audit states grouped/overlap; do not quote as exact defect count.
- Severity High 19 approximate primary-label; some High are latent (H2) or
  labelling (registry) not outcome-changing. Outcome-changing High subset:
  harder PASS label, confidence floors, proof_state, ear protocol, cache mixing.
- Repo findings on uncommitted connections code: not published; visitor-risk
  lower than README/version/APK findings which are published-facing.
- Generated case trees, app/android full surface, GitHub live state not audited;
  "whole code based" is scope-bounded, not exhaustive line audit.
- Several code findings verified by counterexample execution by audit arms
  (confidence empty result, connections size cap, ML tensor shape, API unknown
  option); others are code-reading inference, labelled file:line.
- Positive checks prevent audit reading as total failure: verdict discipline,
  hashes, licence, seed, burned handling verified.

Must-changes before quoting: use top-findings wording, keep bounds, D1-D6
owner decisions before fixes. No fix authorized by audit or stress.
