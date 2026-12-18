# Merged B+ + E + F — manifest stage report (2026-12-16)

Manifest only, owner confirmed card v2 build manifest only. No training,
draw, admission, or holdout. Stop at hash for owner approval + seed.

**MANIFEST.json SHA-256:**
`6cdba11f9ed8928719e27379786f4fe90ff3cce3e85abd0970584c8248025944`
(reproducible rebuild verified, same hash twice)

Card v2 `24166c66…`, stress v2 `4d308795…` (38/60, V2-M1–M8 amended).
Historical run9 `66a83b08…` / mini `baa2b185…`; mini run9_dependency
explicitly amended by card+owner confirm — one merged programme.

Frozen: families/surfaces/ranges verbatim run9=mini (asserted in builder);
train 2048 / combiner-calibration 1024 (predicate A256+B256+combiner256+
conformal256 disjoint) / law pairs 384 / admission 512 / holdout 512 /
ear 16, total 4480; 8 pair specialists A/B/neither; teacher distillation
predicate admission split-half AUC≥0.70 + per-surface guard + common ban;
laws A–F cap≤4; conformal alpha grid {0.05,0.10,0.15} frozen rule STOP
if infeasible, exchangeability bound named; bars/locks carried + NEW
conformal coverage ≥436/512, singleton error ≤12%, pair false-claim ≤10%;
ablation margins pair/global/laws-floor +16, no-distill +8, no-conformal
keep rule, YAMNet/rules +32 (rules weak-evidence bound); burned registry
incl. seed-19 sweep + seed-8 holdout; identity forced UNKNOWN, echo
ineligible; ear owner-names-first; runtime ≤4h; failure/rollback frozen.

Smoke: `programme.py --smoke` PASS — arithmetic 4480, subpartitions 1024,
specialists 8, real-bundle regression cases 512 present/hashed sample.
No-draw verified: `programme.py` exits STOP (2) without approved hash+seed.
Skeleton bound (MG-I6): even hash+seed stops implementation-not-authorized;
building programme inside manifest needs separate owner authorization.

Interpretations MG-I1–MG-I8 in manifest for owner approval with hash.
MG-I1 is the arithmetic repair: card predicate halves 512/512 cannot fit
disjoint combiner+conformal inside 1024, so predicate halves are 256/256.

Next owner gate: approve hash + MG-I1–MG-I8, then give ONE seed —
owner-given recommended (restores independence; seed19/91 Muse-picked
deviation stands for those runs). Plain why: your number after the hash
so the draw cannot suit the method; no seed is luckier than another.
Proof stays `tuned-on-known`; repo v0.28.2.0 unchanged; CORA waits.
