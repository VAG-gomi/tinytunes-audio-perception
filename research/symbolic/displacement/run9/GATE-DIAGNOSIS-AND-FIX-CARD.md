# Gate diagnosis + fix card v2 — B+ + E + F merged programme (2026-12-16)

Status: CARD ONLY. Owner confirmed architecture B+ + E + F (2026-12-16).
No implementation, training, draw, or holdout authorized by this card.
Next owner gate: confirm card → build manifest only → stop at hash →
owner approves hash → owner gives seed. Stress test v2 beside this file;
must-changes amended in §11.

Provenance: v1 card sha256 `060d88a5…`, v1 stress `514090e6…` (41/60).
Owner rejected narrowing to A/B/C and asked for better options; B+ pair
jurisdiction, E distillation, F conformal UNKNOWN were proposed and
owner-confirmed. Diagnosis §2 carried from v1 unchanged in substance.

Seed provenance: run9 seed 19 / mini seed 91 were Muse-picked by owner
delegation, declared pre-draw; owner-independent seed proof weakened for
those runs. Seed-19 material is KNOWN (regression only). Seed 91 was
never used for a draw. This programme needs a fresh seed; owner-given
recommended (§10 D1).

## 1. Verdict restated

Run9 probe STOP, holdout unspent: admission **48/256** (lock ≥144),
bark 5/16, bass 16/16, padded-codec 15/64, balance monotonicity 76.6%,
inseparable 0, trained comparator **244/256** on same channels.
Mini STOP at dependency gate, holdout unspent, identity UNKNOWN,
echo ineligible. Proof stays `tuned-on-known`; no blind/real/identity/
CORA claim. Repo GitHub v0.28.2.0 `fdf622f` unchanged.

## 2. Mechanical diagnosis (carried from v1, admission/calibration only)

Recomputed from seed-19 sweep + frozen thresholds, re-derivation exact.
This material is known: fix selection informed by it is tuning-on-probe
for selection purposes (§8). Holdout never produced.

1. **Derivation never validated:** calibration self-score 48/256 =
   admission 48/256. No split-half self-check existed pre-admission.
2. **16/57 gate predicates point the wrong way** (hand-assumed
   directions; e.g. machine-cycle onset assumed high, actual median 0;
   layered clusters assumed high, actual lower, saturates at 8;
   sparse-silence onset assumed low, actual high). Wrong predicate ⇒
   true story can never reach GATE_MIN ⇒ family zeros (1,6,7,8,9,15,16
   scored 0/16).
3. **Min-conjunction over midpoint thresholds:** every predicate must
   beat midpoint simultaneously; true gate ≥0.5 in only 43% admission.
4. **Common channel required:** `harm` required for 8 families, rest
   median ≈0.954, caps scores ≈0.51–0.56; margin UNKNOWN 31/256.
   Defining-vs-common violated inside the gate table.
5. **Cross-family min-scores uncalibrated:** wrong-winner 115/256 >
   UNKNOWN 93/256; easy-predicate families win by default; temperature
   NLL 2.096 near-uninformative.
6. **Bass 16/16** because predicates extreme/correct (AUC 0.97–0.98).
   Bark failure is conjunction/margin accounting, predicates mostly
   right.
7. **Surface not root:** padded-codec best surface 15/64; all collapsed.
8. **Balance probe unrepresentative:** first-64 = families 1–4 only;
   fam1 plant direction fails 12/16 (active-bin definition shifts).
9. **Smoke insufficiency:** synthetic smoke 27/27 assumed exactly the
   false directions/separability; no real-bundle smoke pre-seed.
10. **Refutations:** channels-useless refuted (comparator 244/256,
    inseparable 0); generator/seed/SR-repair refuted as main cause;
    pure min-score winner selection falsified as implemented;
    defining-evidence jurisdiction itself not yet tested with admitted
    predicates.

Design consequence: evidence says channels strong, hand directions
weak, one 16-way decision hard, confidence dishonest. B+ + E + F fixes
each failure with its working part; no restart; manifesto order kept:
laws veto, mini decides inside allowed set, gate/UNKNOWN wins, ear final.

## 3. Architecture B+ + E + F (owner-confirmed)

Order of operations, fixed:
jurisdiction → law veto + distilled defining floor (E) → pair-mini
decision inside allowed set (B+) → global calibration → conformal
UNKNOWN (F) → owner ear. Struck story cannot be resurrected by any
later stage. Identity forced UNKNOWN; echo ineligible everywhere.

### 3.1 B+ Pair-jurisdiction mini specialists
- 8 specialists, one per forbidden/legal pair:
  (1 machine-cycle / 2 sustained-pad), (3 stepped / 4 swept),
  (5 bark-one-body / 6 layered-two-body),
  (7 sparse-silence / 8 sparse-padded-event-bed),
  (9 voice-glide / 10 static-hum),
  (11 clap-drum-percussive / 12 pitched-bass-rhythmic),
  (13 noise-bed / 14 tonal-high-chirp),
  (15 true-mixed-many-body / 16 single-dense-body).
- Each specialist is 3-way: family A / family B / **neither**
  (jurisdiction abstention). Trained on known-truth calibration only:
  its 2 families as A/B, other 14 families as neither, class weights
  frozen in manifest. Specialist claims jurisdiction only when
  P(neither) below frozen threshold procedure; false-claim rate
  reported per specialist on admission.
- Specialist model: multinomial logistic (inspectable floor) over
  admitted input channels (≤32, same pool/selection rule as mini
  manifest M-I3); small MLP variant (hidden ≤8) is an architecture
  selection on admission half2 by frozen rule, selections counted.
  Parameter budget per specialist frozen in manifest.
- Global combiner: single logistic stacking layer over 8 specialists'
  (P(A), P(B), P(neither)) outputs + allowed-set mask, trained on
  calibration split disjoint from specialist training (§5), producing
  16-way posterior over allowed stories only. One global NLL
  temperature on combiner split; confidence cap
  `0.55 + 0.34 × coverage` carried from mini manifest (max 0.89).
- Hard pairs get own ministry: bark/layered and percussive/bass
  specialists reported separately; confusion matrix emitted.

### 3.2 E Distilled predicates → defining floor
- Teacher: trained-comparator recipe that scored 244/256 on run9
  admission (logistic over body channels), **retrained on fresh
  calibration train split only**. Seed-19 material never trains teacher.
  Teacher is never the candidate and never names in candidate path.
- Extraction procedure frozen pre-draw (procedure, not values): per
  family, one-vs-rest teacher coefficients standardized by channel
  scale; candidate predicates = top-5 channels by |standardized
  coefficient|, sign = coefficient sign.
- Predicate admission, each candidate separately, on predicate-
  calibration split halves: sign consistent + AUC ≥0.70 in extracted
  direction on **both** halves; common-channel ban (rest-median near
  ceiling or AUC <0.70 ⇒ cannot be required); per-surface AUC reported,
  predicate whose AUC <0.60 on padded-codec or lossy surface is
  surface-fragile and excluded from floor (generator/surface-trick
  guard). Cap ≤4 admitted floor predicates per family, ranked by
  worst-half AUC, frozen tie rule (tie at cutoff disables tied).
- Floor: story struck before mini if any admitted required witness
  evidence below floor threshold; threshold procedure frozen pre-draw
  (family evidence quantile on predicate-calibration split, quantile
  value in manifest). Struck-rate and truth-struck reported per family.
- Laws A–F (mini card) still enter law admission unchanged: pooled +
  split-half bars, cap ≤4 active, mirrored-pair slot rule, tie-disable.
  Law G remains gate rule, not law; Law H deferred story-only; echo
  ineligible. If all laws fail admission AND floor admits <1 predicate
  for >8 families: STOP, holdout unspent (veto layer unearned).
- Generator-trick risk named: distilled predicates may encode
  generator artefacts, not sound laws. Protections: split-half +
  per-surface admission, holdout range extrapolation, no-distill
  ablation arm (§6), real arm deferred, proof `tuned-on-known`.
  A distilled predicate is a candidate witness, never called a law
  until it survives holdout + ear review.

### 3.3 F Conformal UNKNOWN layer
- Split-conformal classification on conformal-calibration split
  (disjoint from all training): nonconformity `1 − p_true` on global
  posterior; quantile at frozen alpha. Prediction set =
  {story : p ≥ 1 − q̂}. Singleton set → name; empty or multi-story
  set → UNKNOWN (set reported in narration record).
- Alpha selected from frozen grid {0.05, 0.10, 0.15} on admission
  half2 by frozen rule (smallest alpha whose admission UNKNOWN rate
  ≤12.5% and singleton error ≤10%; if none, STOP before holdout —
  conformal layer cannot meet UNKNOWN cap honestly). Selection counted.
- **Exchangeability bound named:** holdout ranges extrapolate beyond
  sweep ranges, so conformal coverage guarantee does NOT hold on
  holdout. F is a calibrated UNKNOWN mechanism; coverage is a measured
  holdout bar (§7), never claimed as guaranteed.
- UNKNOWN interaction: conformal UNKNOWNs count inside unchanged caps
  (≤64/512, ≤6/32 per family, incl. empty-allowed-set UNKNOWNs).
  No post-hoc alpha loosening, no dropping F to rescue story bar;
  no-conformal arm is ablation only (§6).

## 4. Merged programme — dependency amendment (explicit)

This card + owner confirm **amends** mini manifest `run9_dependency`:
run9 gate no longer gates channels or training; run9+mini merge into
one programme whose admission is the admission. Channel/predicate
admission happens inside this programme (§3.2, M-I3 pool rule carried).
Rules-only arm redefined §6 with bound. No silent replacement: run9
manifest `66a83b08…` and mini manifest `baa2b185…` remain historical
records; merged programme gets fresh manifest + fresh hash + fresh seed.
Bars/margins carried unchanged unless labelled NEW in §7.

## 5. Material layout (disjoint; sizes labelled change, bars unchanged)

Families/surfaces/ranges verbatim from run9/mini manifests (sweep ranges
calibration/admission, holdout ranges holdout; changing any range =
amendment + rehash before seed). Denominators never shrink; excluded
scored misses; burned material excluded by hash registry incl. seed-19
sweep and seed-8 holdout; seed-19 usable only as known regression.

- Train split 2048 = 16×4×4×8, sweep ranges: teacher, pair
  specialists, global-mini arm training (known generator truth only).
- Combiner/calibration split 1024 = 16×4×4×4, sweep ranges, disjoint
  draw: global combiner + NLL temperature + predicate admission halves
  (512/512) + conformal calibration. Sub-split assignment frozen in
  manifest so predicate admission, combiner training, and conformal
  calibration do not share cases (exact partition in manifest,
  arithmetic checked).
- Law pairs 384 = 6 laws × 64, carried from mini manifest.
- Admission 512 = 16×4×4×2: half1 256 law/floor story material,
  half2 256 architecture/alpha/channel selection; selections counted.
- Holdout 512 = 16×4×4×2, holdout ranges, sealed until admission
  locks pass; scored once.
- Ear 16, one per family from holdout under manifest sub-seed;
  owner names in own words before narration reveal; UNKNOWN narration
  ≤0.5 credit; narration hashed before listening; 101% + limiter, no EQ.
- Total generated 4480 (labelled increase from 3456 for disjoint
  combiner/conformal material; runtime §9).
- Calibration self-check lock: derive predicates/floor on
  predicate-calibration half A, score half B story direction; below
  frozen lock (≥56.25% of half, mirroring 144/256) ⇒ STOP before
  admission material spent.
- Real-bundle smoke pre-seed: known/burned regression cases through
  full pipeline; synthetic-only smoke insufficient (diagnosis §2.9).
- Balance monotonicity probe stratified all 16 families, plant method
  validated per family type; estimator fix or bound named in manifest.

## 6. Ablation arms (separate, no rescue; discordant pairs beside margins)

Candidate = B+ + E + F full. Arms scored on same holdout 512:
1. **Pair-mini only** — specialists + combiner, no laws/floor/conformal
   (margin UNKNOWN). Candidate ≥ arm +16/512.
2. **Global mini only** — 16-way logistic/MLP (mini manifest shape),
   retrained without veto/floor/record, same material/budget.
   Candidate ≥ arm +16/512.
3. **Laws/floor only** — admitted laws + distilled floor, winner =
   highest floor evidence among allowed, else UNKNOWN; no mini.
   Candidate ≥ arm +16/512.
4. **No-distill** — hand gate-table predicates through same admission
   protocol + pair mini + conformal. Candidate ≥ arm +8/512 (NEW
   margin; distillation must earn its complexity or leave).
5. **No-conformal** — full candidate with margin UNKNOWN instead of F.
   F earns keep iff candidate singleton error < arm error AND
   candidate story ≥ arm story −16/512; if arm dominates
   (story ≥ candidate +16 and error ≤ candidate), F is decoration/
   harmful and leaves (NEW falsifiable rule, labelled).
6. **YAMNet shadow v1** — mapped family proposal or abstain-as-miss.
   Candidate ≥ arm +32/512 (carried).
7. **Rules-only** — run9 gate as-is. Candidate ≥ arm +32/512 carried
   for continuity; bound named: gate already failed admission
   (48/256), so beating it is weak evidence, never proof.
Per-law and per-channel-group inference-masking ablation ≥4 worsening
carried; decoration leaves. If pair-mini-only ≈ candidate, laws/floor/
conformal are decoration and hybrid claim fails even if bars pass.

## 7. Bars and admission locks

Admission locks (STOP, holdout unspent, no tweak-and-rerun):
admission story <144/256 on either half; bark <8/16 or bass <8/16;
padded-codec <40/64; inseparable families ≥7; balance monotonicity
<80% (stratified probe); calibration self-check lock fail (§5);
all-laws-fail + floor-empty branch (§3.2); alpha grid no feasible
value (§3.3); candidate direction not shown vs all arms on admission;
hunt-fix regression failure. Failed lock burns admission material for
selection; new selection needs new manifest + owner ruling.

Holdout bars carried unchanged from mini manifest:
story ≥320/512, per-family ≥15/32, per-surface ≥80/128,
forbidden ≥160/256, legal ≥160/256; bark ≥15/32 and bass ≥15/32
separately; UNKNOWN ≤64/512 and ≤6/32 per family incl. conformal and
empty-set UNKNOWNs; identity forced UNKNOWN, zero identity claims;
confidence gap ≥0.12, high-confidence (≥0.8) misses ≤10, cap 0.89;
gain/padding stability ≤5% proposal change; ear narration ≥13.0/16;
truth-struck ≤25/512 and ≤3/32 per family; empty allowed set ≤16/512
and ≤2/32 per family; jurisdiction-error ≤16/512 reported;
generator excluded ≤20/512 scored misses; ablation margins §6;
trace-survival / filter / cross-surface bars carried from run9
manifest where applicable to merged candidate (exact list frozen in
manifest, any drop labelled amendment).

NEW bars (labelled, F and B+ specific):
- Conformal coverage measured: truth in prediction set ≥85% holdout
  (≥436/512); per-family coverage reported, bark/bass coverage named.
- Singleton error ≤12% of named cases.
- Pair-specialist false jurisdiction claim ≤10% per specialist on
  holdout neither cases, reported per specialist.
Pass meaning: candidate status only. Promotion into gate needs bars
pass + owner review of disagreement/law-strike/conformal-set log +
owner ruling in own words. Proof stays `tuned-on-known`.

## 8. Tuning-on-probe and selection risk

Diagnosis and architecture selection were informed by known seed-19
material. Protection: fresh manifest hashed before seed, fresh disjoint
splits, seed-19 excluded from all training/proof (hash registry),
procedures frozen not values copied, bars unchanged, selections on
admission half2 counted and reported, holdout scored once.
Pass on fresh holdout is proof; admission movement alone is not.
Teacher distillation circularity bound: teacher and candidate read same
channels; E can only re-express teacher knowledge as witnesses — it
adds honesty/jurisdiction, not new information. No-distill arm prices it.

## 9. Runtime, failure attribution, rollback

Runtime caps carried: total programme wall ≤4 h, per-case ≤10 s,
memory ≤2 GB/process, workers 2, checkpoint per case resume without
redraw; exceedance = stop-and-report incomplete, never shrink
denominators or drop arms. 4480 cases estimate <2 h machine (bundle
≈0.8 s CPU/case + shadow ≈0.31 s/case basis carried).
Failure attribution rows frozen in manifest, incl.: pair-only ≈
candidate ⇒ veto/conformal decoration; global ≈ pair ⇒ pair
jurisdiction unearned, simplify; no-distill ≈ candidate ⇒ distillation
leaves; no-conformal dominates ⇒ F leaves; laws/floor-only ≈ candidate
⇒ mini unearned; candidate > arms but bars fail ⇒ evidence insufficient
at edges, bound families UNKNOWN or add sensors, not threshold round;
candidate < any arm ⇒ interaction defect, mechanism hunt first;
all arms fail locks ⇒ no holdout spend, bound mechanism.
Rollback: delete merged run directory; run9/mini records, repo
v0.28.2.0, proof `tuned-on-known` unchanged. Workspace only;
no commit/push/release/APK; CORA waits.

## 10. Owner decisions

D1 seed provenance: owner-given seed for merged programme
(recommended; restores owner-independent draw) / delegate again with
deviation recorded in every verdict.
D2: confirm card v2 + build manifest only, stop at hash / amend / stop.
Architecture B+ + E + F already owner-confirmed 2026-12-16; D2 confirms
this card as its faithful scope. Manifest build does not authorize
training/draw; hash approval + seed are separate owner acts.
Plain seed why: your number comes after the manifest hash so the draw
cannot be chosen to suit the method; no seed is luckier than another,
and searching for a seed that passes would destroy the proof.

## 11. Stress-test v2 must-changes amended

See GATE-DIAGNOSIS-AND-FIX-CARD-V2-STRESS-TEST.md. Amended into card:
V2-M1 neither-class jurisdiction + false-claim bar (§3.1, §7);
V2-M2 combiner/conformal/predicate splits disjoint (§5);
V2-M3 conformal exchangeability bound + measured coverage bar (§3.3, §7);
V2-M4 alpha grid + STOP if infeasible, no post-hoc loosening (§3.3);
V2-M5 per-surface predicate AUC guard vs generator tricks (§3.2);
V2-M6 no-conformal falsifiable keep rule (§6.5);
V2-M7 rules-arm weak-evidence bound (§6.7);
V2-M8 distillation circularity bound + no-distill margin (§6.4, §8).
