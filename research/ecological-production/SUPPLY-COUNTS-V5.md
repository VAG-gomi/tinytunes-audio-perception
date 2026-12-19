# Ecological production v5 — screened supply recheck (metadata/local only)

Date: 2026-12-19. Manifest v5 sha256
`c24c8aed8858bd94c76bf9c3392ba177685d17fa0216722d5713e634f71c71bc` (v5.1, §8 stress amendments).
Owner ruling: shrink claim liquid-event×metal + pluck×metal.
No download, audio acquisition, implementation, seed/draw/training.
Script `supply_counts_v5.py`, data `supply-counts-v5.json`
(sha256 `4a5f956e73c2b54e4bea3e9ecab2912bd9592ef9cac0e42353ff38a84e797938`,
reproducible; v4 `supply-counts.json` restored unchanged).

## Verdict: metadata gate PASS* (upper bound only) — all 8 seen + 3 unseen + S6

Screens as v4.1 (Tier-A/keyword, CC0/CC-BY exact, burned/seen ID
1,152 + burned uploader 75 exclusion, modifier/privacy/child,
cap ≤3/uploader/tranche, exam/mix/dev tranche uploader sets
pairwise disjoint within cell, uploader-disjoint across
cells/strata scarcest-ratio-first) plus v5/v5.1 pins: dev real
10/seen cell + 20 S6, mix real events per manifest §3, composition
cap ceil(frac × N_tranche) per tranche (0.50; blow×metal 0.60;
single-family/keyword exempt, named) with per-tranche family
floors (exam min/family 8/5/4/3 by family count, mix 3/2, dev 1;
floors allocated across tranches before fill). Gate demand =
max(ceil(1.5 × exam S3), exam + mix + dev) — guarantees face
demand pre-attrition only, zero beyond (manifest §8.2; sacrifice
priority exam > mix > dev). Constructive disjoint allocation of
actual demand succeeded every cell under these rules. Allocation
is an existence proof, not quotas/draw. Seen-pool uploaders used:
strike×wood 12/25, pluck×string 16/33, vocalize 16/43,
strike×membrane 20/43 (full table in JSON); composition+
disjointness under full seen-pool exclusion NOT ESTABLISHED.

| Cell | Exam/Mix/Dev | Gate | Screened/up | Comp-capped | Alloc | Result |
|---|---|---:|---|---:|---:|---|
| strike×wood | 25/10/10 | 45 | 207/64 | 51 | 45 | pass*, tight |
| strike×metal | 25/25/10 | 60 | 735/182 | 304 | 60 | pass* |
| strike×membrane | 25/25/10 | 60 | 878/91 | 170 | 60 | pass* |
| strike×string | 12/10/10 | 32 | 536/83 | 147 | 32 | pass* |
| pluck×string | 25/20/10 | 55 | 874/123 | 81 | 55 | pass* |
| blow×metal | 25/20/10 | 55 | 1068/57 | 89 | 55 | pass* |
| vocalize×vocal tract | 25/20/10 | 55 | 1350/270 | 473 | 55 | pass* |
| liquid-event×liquid | 25/20/10 | 55 | 873/403 | 615 | 55 | pass* |
| blow×liquid (S5) | 15/0/0 | 23 | 192/106 | 133 | 15 | pass* |
| strike×liquid (S5, keyword) | 15/0/0 | 23 | 42/24 | 33 | 15 | pass*, thin |
| blow×wood (S5, keyword) | 15/0/0 | 23 | 1321/25 | 37 | 15 | pass*, thin |
| S6 unidentifiable | 50/0/20 | 75 | 480/224 | 297 | 70 | pass* |
| S7 fan wash | — | — | 53/38 | 45 | — | duration NOT ESTABLISHED |

\* metadata upper bound only, before isolation/annotation attrition.

Attrition tolerance (comp-capped slack over gate): strike×wood
+6 (tightest; Marimba cap-3 = 25, demand 23 across tranches —
almost no annotation-attrition room in that family),
strike×liquid +10, blow×wood +14, pluck×string +26, blow×metal
+34, all other cells ≥+110. Thin keyword
passes strike×liquid (33 vs 23) and blow×wood (37 vs 23, 25
uploaders) as v4.1. Sensitivity excluding seen-pool uploaders
(984) still cap-3 passes every cell; it does not prove composition
under that exclusion.

NOT ESTABLISHED metadata-only: isolation/single-event, duration
(incl. S7 wash ≥10 min), two-annotator action/body truth +
agreement (S5 especially), fingerprint/session, privacy content.
Acquisition/annotation gate before freeze can still cap or shrink
(v5 §5 mapping); a metadata pass does not prove exam supply.

Stress test v5: 47/60 AMEND, all 8 must-changes folded as
manifest §8 v5.1. Next: owner ruling on implementation
authorization (shadow/dev only at accepted cap risk;
acquisition/annotation gate before freeze, seed/ear separate). Bounds unchanged: partial ear, S2 absent, dropped
liquid×metal/pluck×metal named, texture FAIL 28/160, CFAR dev
FAIL, published v0.28.2.0 unchanged, CORA waits.
