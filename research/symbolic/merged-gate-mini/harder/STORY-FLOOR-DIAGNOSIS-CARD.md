# Story floor collapse — diagnosis + fix card (seed 62)

Status: CARD ONLY. No implementation, training, draw, admission, or holdout
authorized by this card. Owner confirm required before manifest build.
Proof stays `tuned-on-known / calibrated-on-fixtures`.

## 1. Plain verdict

Story naming did not collapse. The **extreme floor veto** collapsed and
stopped the programme before the ensemble was judged.

Seed 62: calibration self-check **36/128**, lock ≥72, admission and
holdout unspent. Seed 22: floor self-check 183/256, candidate 500/512,
global mini 508/512.

Mechanical recomputation on burned seed-62 cache (regression/diagnosis
only, never tuning proof):

| Quantity on predicate_B (128) | Actual |
|---|---:|
| Teacher (train-fit logistic) argmax | **124/128** |
| Evidence-winner, no floor | 69/128, UNKNOWN 10 |
| Evidence-winner, seed-22-strength old floor | 69/128, truth-struck 0, empty 0 |
| Evidence-winner, extreme floor (ran) | **36/128**, UNKNOWN 62 |
| Extreme floor truth-struck | **77/128 (60.2%)** |
| Extreme floor empty allowed set | **62/128 (48.4%)** |
| Extreme floor mean allowed families | **0.66 / 16** |
| Admitted predicates | 60 total, every family ≥1 (family 4: 1) |
| Admitted-predicate AUC on B | median 0.882; only 4/60 below 0.70 |

Per-family self-check zeros: families 1,2,3,6,9,11,12 scored 0/8.
Truth-struck 8/8 in families 2,3,6,9,11. Family 4 (only one admitted
predicate, hardest to strike) became default winner repeatedly
(e.g. family 12 → 4 in 8/8, family 1 → 4 in 6/8). Surfaces did not
explain it: clean 8/32, room 7/32, padded-codec 11/32, lossy 10/32.

## 2. Root causes (mechanical)

### R1. Extreme quantiles estimated from effectively 2 stems/family
Predicate_A is 128 cases = 8/family, but only **2 unique stems/family**
(shape 0/1, each replicated across 4 surfaces). Seed 22 predicate half
was 256 = 16/family, 4 shapes. Runtime halving cut unique-stem
diversity, not just count.

ExtremeFloor derives q05 and q0.5% per family/predicate from those
8 values (2 stems). q0.5% is effectively the sample minimum. Strike
rule: **one** predicate below q0.5%, or ≥2 channel-groups below q05.
With up to 4 predicates/family, a fresh truth case needs only one
channel below the A-sample minimum to be struck. Even on A itself:
truth-struck 36/128, empty 26/128. On B: 77/128 and 62/128. On train:
854/1280 truth-struck, 666/1280 empty. The rule is incompatible with
the manifest's own per-family truth-strike budget ≤1% on predicate
calibration — and that budget was never checked as a lock.

### R2. Self-check measured the wrong thing and gated the ensemble
Self-check = floor-only evidence winner (min-sigmoid evidence, ≥0.5)
inside extreme-floor allowed set. That winner scores only 69/128 even
with no floor, while teacher scores 124/128. The lock (≥72/128)
therefore tested a weak floor-only namer that is not the candidate,
then stopped the actual ensemble (global+pair+conformal) from ever
reaching admission. Seed 22's 183/256 (71.5%) passed the same style
of check; seed 62 evidence-winner is 53.9% before the extreme veto
removes another 33 cases.

### R3. Predicate admission was not the failure
60 predicates admitted, all families covered, B AUC median 0.882.
Teacher candidates/signs were largely right. Failure is quantile
estimation + strike accounting, not distillation direction (contrast
run9 hand directions 16/57 wrong).

### R4. Train-band calibration, harder admission never reached
Calibration used train mechanism ranges + train surfaces. Admission
ranges are harder (seed-22 holdout difficulty) and holdout extrapolates.
Because self-check stopped at train-band calibration, nothing is known
about ensemble admission/holdout under seed 62. Admission/holdout
material remains unspent but cannot be reused under changed code
without fresh manifest + fresh seed ruling.

## 3. Refuted alternatives

- **Channels useless:** refuted. Teacher 124/128 on B; music rendered
  identity passed; seed-22 global mini 508/512.
- **Cleaner surfaces caused collapse:** refuted. All surfaces collapsed
  similarly; calibration surfaces are train band in both seeds.
- **Seed 62 unlucky / restart corruption:** refuted as main cause.
  Self-check reproduced exactly 36/128 after restart; A-self and train
  strike rates show rule failure independent of B draw.
- **Predicate signs wrong:** refuted. B AUC median 0.882.
- **Ensemble failed:** not tested. It never reached admission.
- **Mechanism ranges too hard:** not tested at admission; calibration
  is train band. Range difficulty remains an open admission question.

## 4. Fix options

### A. Remove floor veto; ensemble + conformal candidate
Floor becomes diagnostic/shadow only. Fastest, uses strongest measured
namer (global mini). Loses defining-evidence jurisdiction claim;
floor must re-earn veto in a later card.

### B. Repair floor derivation + strike budget (recommended with D)
- Derive predicate quantiles/thresholds on train split (≥64 unique
  stems/family target) plus predicate halves for admission AUC;
  never q0.5% from ≤8 values / 2 stems.
- No single-predicate strike. Strike only on ≥3 independent
  channel-groups below frozen quantile, or evidence below a threshold
  calibrated to a **truth-strike budget lock**: truth-struck ≤2/128
  and empty ≤2/128 on disjoint predicate_B, per-family truth-struck
  ≤1/8, checked before admission. Family failing budget is
  floor-disabled (never struck), named in report.
- Floor keep rule on admission: candidate with floor must not lose
  more than 4/256 vs no-floor ensemble unless it reduces
  high-confidence misses by at least the loss (trade-off priced);
  inert floor (strikes <8 wrong-family cases) leaves.

### C. Enlarge predicate calibration, keep extreme rule
Predicate halves ≥512 each with ≥16 unique stems/family. Honest but
runtime-heavy, and single-q0.5% strike remains mathematically fragile:
union over 4 predicates inflates truth-strike far above 0.5%.

### D. Seed-22-strength old floor as veto
Evidence-threshold floor (10th-percentile evidence on derive split):
seed-62 B truth-struck 0, empty 0, mean allowed 14.77. Weaker veto,
measured safe. Combined with B's budget lock, this is the attainable
jurisdiction layer.

**Recommendation: B + D.** Old-strength evidence floor, train-derived
statistics, truth-strike budget as hard lock, floor-disabled families
named, ensemble judged at admission. Extreme floor retired unless a
future card re-earns it with large unique-stem calibration.

## 5. Self-check redesign (must not gate on floor-only winner)

Replace floor-only self-check lock with candidate-relevant locks,
all on disjoint calibration, before admission:
1. Teacher/ensemble-proxy story ≥96/128 on predicate_B
   (seed-62 teacher actual 124/128; attainable, not ceiling-chasing).
2. Floor truth-struck ≤2/128, empty ≤2/128, per-family ≤1/8.
3. Admitted predicates: every family ≥1 or family floor-disabled
   named; B AUC median reported, ≥0.75 lock.
4. Evidence-winner score reported diagnostic only, never a lock.

Failure of 1 stops (channels/teacher problem). Failure of 2 disables
floor (programme continues ensemble+conformal, floor verdict FAIL
separate) — floor failure must not again hide ensemble verdict.
Owner ruling required on this branch before manifest.

## 6. Bars and attainability

Carry seed-62 lowered stage-1 story bars unchanged (admission
≥96/128 per half, bark/bass ≥5/8, padded ≥20/32, holdout ≥160/256,
per-family ≥8/16, surface ≥36/64, UNKNOWN ≤32/256, truth-struck
≤4/256, confidence gap ≥0.12, ear ≥13/16). Attainability evidence:
seed-22 candidate 500/512 on easier admission; seed-62 teacher
124/128 train-band calibration. Admission ranges are harder, so
bars are attainable-but-not-guaranteed; lowering again after scoring
forbidden. Honesty bars unchanged.

Ablation arms separate, no rescue: ensemble-only, ensemble+floor,
global-only, pair-only, no-conformal, seed-62-extreme-floor
(diagnostic, expected fail), YAMNet, rules-only. Floor keep rule
as §4B. Ensemble direction vs single minis priced trade-off lock
as manifested seed 62.

## 7. Programme shape / runtime

Story-only programme (music/words wait; owner story-first ruling).
Reuse seed-62 code/cache architecture, fresh manifest hash before
fresh owner seed. Seed draws fresh train/calibration/admission/
holdout cases inside frozen ranges; no seed is luckier, seed
searching would destroy proof. Cases ≈2,448 story layout or smaller
if calibration unique-stem target met by shape/rep redesign without
cutting denominators. Producer estimate ~33 min at seed-62 rate;
total wall estimate 1–1.5 h including implementation changes,
overhead unmeasured, 4 h cap stop-and-report. Ear 16 playable MP3
A/B, volume 101% + limiter, no EQ, owner names first.

Burned: seed-62 scored calibration/admission material for music/words,
seed-22 admission, seed-19 sweep, seed-8 holdout. Seed-62 story
admission/holdout unspent but not reusable under changed code
without fresh manifest+seed.

## 8. Failure meaning

- Self-check proxy fail: channels/teacher regression — stop, diagnose
  producer, do not spend admission.
- Floor budget fail: floor verdict FAIL, ensemble continues if owner
  approves branch; jurisdiction claim not earned.
- Admission fail: ensemble does not generalize to harder ranges —
  story claim bounded to train-band, holdout unspent.
- Holdout fail: extrapolation bound named; stage-2 bars not earned.
- Pass: stage-1 synthetic story candidate only. Not blind, real,
  identity, words, or CORA claim.

## 9. Owner decisions

D1: B+D recommended / A ensemble-only / C enlarge calibration / stop.
D2: floor-budget-fail branch — continue ensemble with floor FAIL
separate (recommended) vs stop programme.
D3: confirm card → build manifest only, stop at hash / amend / stop.

## 10. Stress-test amendments (must-changes M1–M9, incorporated)

Separate stress pass: **26/60 CONFIRM WITH EXACT AMENDMENTS**
(STORY-FLOOR-DIAGNOSIS-CARD-STRESS-TEST.md). Diagnosis survived;
fix as first written could pass dishonestly. Amendments below
supersede conflicting text above.

- **M1 One strike rule:** candidate floor = old evidence floor only.
  Stats/thresholds derived on train split only; threshold = 10th
  percentile of evidence over **all** train cases (not truth-only).
  Expected wrong-option removal ≈8%, mean allowed ≈14.8/16 — a
  **weak veto, labelled weak**, not strong jurisdiction. No
  ≥3-groups rule this programme. Evidence min-over-predicates count
  bias named (fewer predicates score higher).
- **M2 Budget non-adaptive/disjoint:** admitted set + thresholds
  frozen before predicate_B touched; predicates admitted on A only
  for checked floor; no refit A+B after check (or predicate_C split
  with recomputed cases/runtime in manifest). Calibrating threshold
  on B forbidden. Budget computed **before** disabling; disabling
  capped ≤2 families, active ≥14/16, disabled named, floor verdict
  PARTIAL; >2 failing = floor FAIL branch. Per-surface/shape
  truth-struck reported beside total.
- **M3 Stem arithmetic corrected:** stem = fam|shape|rep group.
  Train stems actual 16 base / 32 hard families, bound named;
  ≥64 target withdrawn. Option C corrected: 16 stems × 4 surfaces
  × 16 families = 1,024/half.
- **M4 Self-check exact:** teacher lock renamed producer-sanity
  (≥96/128 B, bar set knowing burned actual 124 — labelled).
  Numeric ensemble-proxy bar on B required in manifest or explicit
  owner acceptance of admission-spend discovery. AUC lock:
  every active family mean predicate AUC on B ≥0.60 and median
  ≥0.75, fail branch = floor FAIL separate, ensemble continues
  only under D2 label rule. Zero-predicate families count toward
  ≤2 disable cap. §1 table provenance: A-only admitted set;
  recomputation script/cache hash to be frozen in manifest.
- **M5 Carry-over verbatim:** manifest must list all seed-62
  admission locks/holdout bars/trade-off/keep locks, each carry or
  retire-for-owner-ruling; §6 list alone is not the exam.
  Floor-keep reconciled with candidate ≥ ensemble-only −2
  admission lock; high-conf trade capped loss ≤8/256; high-conf
  miss = capped confidence ≥0.80 named only; inert = total wrong
  strikes <8; comparator = ensemble+conformal-no-floor shared
  alpha/dominance/base. Dropped arms restored or explicitly
  retired (no-distill, no-oversample minimum).
  Attainability prices seed-22 direction failure (500 vs 508/506/
  505) and confidence gap 0.0 vs bar ≥0.12 — unproven risks,
  calibration gap/ECE probe required in manifest.
- **M6 Fallback semantics:** floor FAIL ⇒ overall NOT PASS (full
  candidate), ensemble+conformal separate sub-verdict, unless owner
  D2 explicitly chooses PASS labelled "ensemble-only stage-1,
  jurisdiction not earned" before manifest. Floor-keep fail and
  admission arm-selection predeclared; both arms' locks reported.
- **M7 Leakage controls:** fresh programme directory;
  checkpoint/cache keys include manifest hash + seed + code hash;
  burned registry extended seed-62 all splits + seed-22/19/8 +
  run8/run9 audio+parameter hashes; design-on-burned-B researcher
  degrees listed; code freeze + hash coverage (programme,
  base/mini/fx, bundle, registry) before draw; alpha selection
  split named, leakage priced or moved off admission half 2;
  pipeline order frozen (budget/disable before channel selection
  and combiner training).
- **M8 Runtime/stop:** estimate split implementation pre-seed /
  producer ~33 min / overhead / ear+owner time; 4 h cap enforced
  in code, spent/burned/resume state predeclared; restart and
  bundle-rebuild deviation rule copied from seed-62 practice.
- **M9 Diagnosis bounds:** surface claim bounded (2-stem
  replicates); train strike rate shift-confounded; old-floor
  all-case construction + 8.2% removal stated wherever D
  recommended; ear rubric 13.0/16 scored, UNKNOWN ≤0.5.
