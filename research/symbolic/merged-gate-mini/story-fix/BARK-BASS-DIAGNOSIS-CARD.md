# Bark/bass admission collapse — diagnosis + fix card (seed 11)

Status: CARD ONLY. No implementation, training, draw, manifest, or seed
authorized by this card. Owner confirmation required before any build.

Stress: separate refutation pass **32/60 CONFIRM WITH EXACT
AMENDMENTS** (`BARK-BASS-DIAGNOSIS-CARD-STRESS-TEST.md`). Must-changes
M1–M10 + should-changes S1–S5 amended in §7, which supersedes any
conflicting text in §2–§6. Recommendation revised by stress: B+C+D
alone is a falsification experiment with bass lock pace
undemonstrated; A+B+C+D (bridge training) is the attainable path.
Twin law: Modder v4 governs safety/task card/verification; Modder v5
crucible shadow (journal, kill criteria, conversion log, correction
carry). V5 alone failed its default bars (0/8 better, overhead median
+45.5%); twin use is owner ruling, not proof v5 improves output.

## 0. Verdict being diagnosed

Story-fix seed 11 (manifest `1f68f6de…`, SF-I1–SF-I11, owner seed 11
fresh after hash): **STOP at admission locks; holdout + ear unspent.**

- Self-checks all PASS: teacher 125/128, ensemble-proxy 128/128,
  very-weak floor truth-struck 0/128 (budget ≤1), floor AUC median
  0.912. Seed-62 extreme-floor collapse did not repeat; extreme
  diagnostic arm here 83/256, truth-struck 165/256 — retirement
  confirmed again.
- Admission candidate 198/256 (halves 101 + 97, lock ≥96 PASS both),
  UNKNOWN 26, truth-struck 0, padded-codec 23/32 + 22/32 PASS,
  balance monotonicity 1.000, inseparable pairs 1.
- Failed locks: bark (family 5) 3/8 + 1/8 = **4/16**, bass
  (family 12) 0/8 + 0/8 = **0/16** (lock ≥5/8 each half);
  trade-off numeric (candidate 198 vs ensemble-only 205, needed
  ≥203) and Brier (0.313 vs 0.306); cap-mass 0.687 (lock ≤0.25).
  Confidence gap 0.098, high-confidence misses 17, mixture 32/64.

All diagnosis below is recomputed from burned seed-11 cache/report
(reconstruction exact: candidate 198/unk26, ensemble-only 205/unk6,
floor-no-conformal 203, conformal-no-floor 200, global 195, pair 203)
plus seed-22/62 records. Burned material is regression/diagnosis only;
nothing here is tuned on it for a claim, and no number below may be
used to select a design that is then "proven" on the same material.

## 1. Diagnosis — two different failures wearing one name

Bark and bass did not collapse the same way. Splitting them is the
diagnosis.

### 1.1 Bass (family 12): extrapolation + shortcut channels; truth never ranked

- Mechanism: `bass_f0_hz` train 50–88, admission 92–135, holdout
  140–190. Admission is mechanism extrapolation by design (it equals
  the seed-22 *holdout* band; seed-22 admission was sweep band and
  bass scored 13/16 + 16/16 there). Oversample (hard families
  2,4,7,12, 2×) only replicated train-band draws; no-oversample arm
  also bass 0/16, candidate 198 — oversample changed nothing.
- Every learned arm bass **0/16**: candidate, ensemble-only,
  floor-no-conformal, conformal-no-floor, global, pair, simple
  average, no-oversample. Rules-only got 3/16. This is not a
  conformal/floor cost; the posterior itself never names bass.
- Candidate bass predictions: layered-two-body (6) 7, machine-cycle
  (1) 5, UNKNOWN 4. Truth posterior median 0.0075, max 0.190;
  truth rank median ≈12/16 (rank 16 in 4/16). Ensemble-only truth
  median 0.0031. Bass is not "nearly named"; it is ranked last.
- Pair specialist (11,12) is the sharpest witness: on true bass,
  median A/B/neither = 0.000 / 0.002 / **0.996**, argmax "neither"
  16/16. Jurisdiction itself refuses extrapolated bass. (Specialist
  training prior is 14/16 "neither", but 0.996 median is refusal,
  not prior drift.)
- Channel shift train→admission (medians, true bass): lat1
  0.556→0.29, lat2 0.333→0.18, mid 0.081→0.19, bass-energy
  0.918→0.81, centroid 84→129 Hz, fing_pitch 70→112 Hz,
  clusters 3.5→8. The body moved toward machine-cycle/layered
  profiles in exactly the channels the models weight.
- **Shortcut-channel evidence (burned diagnostic, global arm only):**
  selected-32 MLP bass 0/16, truth-posterior median 0.0059;
  removing embedding PCs → bass **8/16** (MLP) / 5/16 (logistic),
  posterior median 0.337; removing embedding+absolute/surface →
  6/16 / 5/16; defining-channels-only (14 ch) → bass 7–8/16,
  posterior median up to 0.388. Embedding PCs + absolute centroid
  encode train-band f0 position; under f0 extrapolation they vote
  bass out of existence. Price: headline story falls (196→186
  no-embedding MLP; 180 defining-only) and bark falls too (§1.2).
  One channel set cannot serve both failures — that is a design
  fact the fix must respect, not average away.
- Surfaces/mixtures do not explain bass: 0/4 every surface, 0/12
  non-mixture, 0/4 mixture, 0 in every shape. Clean extrapolated
  bass already fails.

### 1.2 Bark (family 5): argmax half-alive; honesty layers + layered confusion kill the lock

- Mechanism: `burst_duration_sec` train 0.15–0.45, admission
  0.50–0.95, holdout 1.0–1.4. Bark was **not** in the hard-family
  oversample list (2,4,7,12) despite carrying an admission lock.
- Global mini bark **9/16**, ensemble-only argmax 8/16 (named 8,
  layered 6, mixed 1, UNKNOWN 1), candidate **4/16** (UNKNOWN 7,
  layered 4, mixed 1). The lock needs ≥5/8 per half = ≥10/16.
  So bark fails twice: ensemble argmax is 2 short of lock pace,
  and floor+conformal then remove 4 more (ensemble 8 → +floor
  no-conformal 6 → full candidate 4; conformal-no-floor 6).
- Candidate bark truth posterior median 0.158, rank 1 in 7/16,
  rank 2 in 6/16 — bark is usually the runner-up to layered,
  not absent. Pair specialist (5,6) median A/B/neither =
  0.093 / 0.385 / 0.006: jurisdiction actively prefers layered.
- Channel shift train→admission (true bark) moves onto the layered
  profile: flux 14.8→10.7 (layered ≈9.7), holding_std 0.425→0.275
  (layered 0.253), lat1 0.556→0.29 (layered 0.286), phase_coh
  0.896→0.62 (layered 0.547), quiet_frac 0.312→0.0, clusters
  1→7.6, env_cv 1.77→0.99, crest 9.5→6.9. Longer bursts stop
  looking like one body in aggregate channels; one-body evidence
  (independence, cluster count, quiet gaps) is exactly what the
  selected channel set under-weights: selected-32 contains
  independence score/max but not envelope_cv, quiet_fraction,
  clusters, attack_sharpness, or onset_rate (all present in the
  pool, all rejected by greedy selection on train-band combiner
  cases, where embedding/surface/gate channels already saturate).
- Strata: candidate bark room 3/4, clean 1/4, padded 0/4, lossy
  0/4; mixture 0/4 (ensemble 1/4), non-mixture 4/12. Lossy +
  mixture bark is dead in every arm; clean bark is killed by
  conformal (ensemble clean 4/4 → candidate 1/4), not by argmax.

### 1.3 Confidence/conformal: calibration split too easy to calibrate anything

- All calibration subpartitions (predicate A/B, combiner,
  confidence, conformal) are **train-band** draws. Self-checks,
  temperature, alpha selection, and channel selection therefore
  never saw mechanism shift. Teacher 125/128 and proxy 128/128
  certify in-distribution health only.
- Alpha-select64: every alpha in {0.02, 0.05, 0.10} scored story
  64/64, UNKNOWN 0 — the split cannot discriminate alphas, so
  "smallest feasible" mechanically picked 0.02. Burned diagnostic:
  alpha 0.05 on admission would give candidate 201, UNKNOWN 15,
  bark 6/16 (bass still 0); alpha 0.10 gives 177. The chosen
  alpha was an artefact of an easy split, not a measured optimum.
  (Diagnostic only — choosing 0.05 now would be tuning on burned
  admission; the fix is a discriminating selection split.)
- qhat(0.02)=0.975 → prediction-set threshold 0.025: sets balloon
  (bark set sizes up to 16; dominant-multi naming at posterior
  ≥0.5 rescues some, dominant error ≈0.29). Conformal cost:
  candidate 198 vs floor-no-conformal 203 vs ensemble-only 205;
  UNKNOWN 26 vs 6. Added UNKNOWN bought no named-error reduction
  at the required 1-for-1 price — trade-off lock correctly failed.
- Cap-mass 0.687: 158/230 named at the 0.89 cap exactly.
  Confidence bins (candidate): cap bin accuracy 147/158 = 93%,
  0.80–0.89 bin 26/32 = 81%, 0.50–0.80 bin 25/40 = 62.5%.
  Posterior is saturated, not meaningless — but a ≤0.25 cap-mass
  lock is unattainable while confidence = min(posterior, 0.89)
  and temperature is fit on an easy split (T=1.5). Seed-22 gap was
  0.0; seed-11 gap 0.098 (bar ≥0.12). Confidence repair is still
  unproven, now with a named mechanism: easy-split fitting.
- Architecture selection also ran on easy split: MLP 118/128 vs
  logistic 117/128 on confidence128 chose MLP. Burned diagnostic:
  logistic global story 202 (bark 4, bass 1) vs MLP global 196
  (bark 9, bass 0). Neither dominates; selection split cannot see
  the trade-off that matters.

### 1.4 Floor: safe, tolerated, not the problem

Truth-struck 0 everywhere (B, admission), wrong strikes 144/256,
mean allowed 15.44/16. Floor-no-conformal 203 vs ensemble-only
205: floor costs 2, within its −2 keep tolerance, benefit NOT
ESTABLISHED, labelled tolerated. Bark floor cost is real but
small (8→6 named bark); bass floor cost is zero (0 either way).
Do not redesign the floor in this card; do not let floor changes
smuggle a bark/bass claim.

### 1.5 Refuted alternatives

- **Channels carry no signal** — refuted: teacher 125/128,
  proxy 128/128, global bark 9/16, defining-only bass 8/16 on
  burned admission.
- **Floor killed bark/bass** — refuted §1.4 (truth-struck 0).
- **Conformal alone killed them** — refuted for bass (0 in
  no-conformal arms), partial for bark (8→4 with floor).
- **Oversample insufficient quantity** — refuted as stated:
  no-oversample identical headline; oversample replicated the
  same train band. Quantity inside the band is not the missing
  axis; band coverage / invariance is.
- **Surfaces too hard** — refuted for bass (clean 0/4); bark
  lossy 0/4 is a stratum fact, not the whole failure.
- **Seed luck** — not refuted by one seed, but mechanism is
  sufficient: admission bands are extrapolation by construction,
  channel medians move onto rival profiles, specialist refusal
  is 16/16. A luck story must explain all three; none offered.
- **Generator/label error** — no evidence: excluded 0, balance
  monotonicity 1.000, inseparable 1, hunt-fix PASS.
- **"Just lower the bark/bass lock"** — rejected as fix: lock
  ≥5/8 is already the lowered stage-1 bar (62.5%); bass 0/16
  fails any non-trivial floor, and lowering hides exactly the
  extrapolation blindness the exam exists to expose.

## 2. Fix options

### A. Mechanism-bridge training strata (band coverage)
Add known-truth bridge draws spanning train→admission mechanism
values (disjoint parameter tuples; admission/holdout tuples still
excluded), all 16 families or at least lock families + rivals
(5,6,11,12,1,2). Admission becomes interpolation-adjacent,
holdout remains extrapolation. Label honestly: stage-1 bridge;
admission pass no longer proves unseen-band naming, holdout does.
Cost: producer cases; risk: bridge too close to admission turns
exam into rehearsal — bridge band must stop short of admission
band with a declared gap, or overlap must be declared and the
claim relabelled.

### B. Two-view channels: defining view beside embedding view
Keep selected-32 view; add a defining-evidence view (independence,
clusters, quiet_fraction, envelope_cv, attack_sharpness,
onset_rate/regularity, low_partial_energy, pitch_track_presence,
harmonic_fraction, split_holding) with embedding PCs and absolute
centroid/surface indicators excluded. Stack both views; pair
specialists (5,6) and (11,12) must consume defining view.
Channel selection, if any, runs on shifted validation (§D), never
train-band greedy alone. Burned evidence: defining view rescues
bass (7–8/16), embedding view carries bark/headline; neither
alone passes both locks.

### C. Pair-specialist jurisdiction repair
Class-balance pair specialists (neither down-weighted or binary
pair head + separate jurisdiction head), so 14/16 neither prior
cannot veto extrapolated pair members. Predeclare specialist
claim bars on shifted calibration: true pair members claimed
≥50% per pair, false jurisdiction ≤10% (existing holdout bar).

### D. Shifted calibration/conformal/confidence splits
Calibration subpartitions drawn from bridge/shifted bands
(disjoint tuples), not train band: channel/architecture
selection, temperature, conformal fit, and alpha selection all
see mechanism shift. Alpha selection split must discriminate:
predeclare STOP/repair if all alphas tie at ceiling (the seed-11
failure mode), instead of mechanically taking smallest.
Cap-mass: either fit temperature on shifted split and keep
≤0.25 lock, or replace cap-mass with a named saturation bar
(e.g. cap-bin accuracy ≥85% and gap ≥0.12) — owner ruling,
labelled, never silent.

### E. Restore seed-22 scale (train 2048, calibration 1024)
More data, same bands. Seed-22 scale passed bark/bass at sweep
band; no evidence scale alone fixes extrapolation (bass truth
rank ≈12 is bias, not variance). Runtime roughly doubles.
Not recommended alone; may combine if runtime allows.

### F. Accept UNKNOWN for extrapolated bark/bass (honesty bound)
Declare bark/bass beyond train band UNKNOWN-by-design, remove
locks, label bound. Honest but abandons the naming claim the
owner ordered; bass currently names wrong confidently
(median conf 0.74), so even this needs confidence repair first.
Not recommended.

## 3. Recommendation: B + C + D, with A limited to calibration bridge

- **B** two-view channels (defining view mandatory for pair
  specialists), **C** specialist class-balance, **D** shifted
  calibration/conformal/alpha/temperature with tie-STOP.
- **A limited:** bridge band used for calibration/selection
  splits only, not training. Training stays train-band, so
  admission remains an extrapolation test; calibration stops
  being blind to shift. If B+C+D fails admission again, full
  bridge training (A) is the next card, with relabelled claim.
- Floor unchanged (very weak, tolerated label until benefit
  shown). Laws A–F stay retired. Echo ineligible. Identity
  UNKNOWN. No arm switching; candidate fixed pre-draw.

Rationale in one line: bass needs defining channels + jurisdiction
that cannot refuse; bark needs one-body channels + conformal that
was calibrated under shift; both need selection splits that can
see the failure before admission burns.

## 4. Bars — unchanged stage-1, plus pre-admission shifted probe

No bar lowered. Admission locks verbatim seed-11: story ≥96/128
per half, bark ≥5/8 and bass ≥5/8 per half, padded ≥20/32,
balance ≥80%, inseparable <7, ensemble direction, trade-off
numeric ≥ ensemble−2 and Brier < ensemble, cap-mass ≤0.25
(or owner-ruled replacement §2D), hunt-fix PASS. Holdout bars
verbatim (story ≥160/256, per-family ≥8/16, bark/bass ≥8/16,
UNKNOWN ≤32/256, gap ≥0.12, ECE ≤0.05, truth-struck ≤2/256,
ear ≥13.0/16, etc.).

New pre-admission gate (stops before admission burns):
- **Shifted probe:** disjoint bridge-band probe split, ≥8/family,
  candidate argmax bark ≥5/8 and bass ≥5/8, ensemble-proxy
  ≥96/128-equivalent rate, specialist claim rate ≥50% for pairs
  (5,6) and (11,12) true members. Probe fail = STOP, admission
  + holdout unspent, diagnose — do not proceed hoping admission
  is kinder; it is farther than the probe.
- **Alpha discrimination:** alpha-select split must not tie all
  alphas at ceiling; tie = STOP/repair split design pre-admission.
- Attainability, stated plainly: bark needs candidate 4→≥10/16
  (ensemble argmax already 8; conformal repair + defining view
  must add ≥2 argmax and stop removing 4). Bass needs 0→≥10/16;
  burned defining-view diagnostic reached 7–8/16 global-only, so
  lock pace is **not yet demonstrated attainable** — the shifted
  probe exists precisely to fail cheap if B+C cannot close the
  remaining gap. If probe bass <5/8, this design is falsified
  before admission; next step is full bridge training (A) under
  fresh card, not bar lowering.

## 5. Fresh programme shape (for manifest, if confirmed)

- Fresh directory, fresh manifest hash, owner seed after hash.
  Seed draws fresh train/calibration/probe/admission/holdout/ear
  cases and splits; no seed is luckier, searching for a passing
  seed destroys the proof. Seed-11/62/22/19/8 material burned,
  excluded by registry hash; holdout/ear from seed 11 were never
  produced and still may not be reused under changed code
  without fresh manifest + seed ruling (this card is that ruling
  request).
- Cases: keep 2,448 shape if possible — train 1,280 (hard extra
  reallocated: families 2,4,5,6,7,11,12 lock/rival set, declared),
  calibration 640 shifted-bridge band, probe 128 bridge band
  (new; take from calibration or add — manifest arithmetic must
  reconcile exactly), admission 256, holdout 256, ear 16.
  Denominators never shrink; excluded scored misses.
- Runtime estimate: implementation 45–90 min (two-view stacker +
  specialist balance + shifted splits), producer ≈33–40 min,
  total run 1.5–2.5 h estimate, not promise; 4 h cap
  stop-and-report. Ear: 16 playable MP3 A/B, volume 101% +
  limiter, no EQ, owner names in own words before narration
  reveal, ≥13.0/16, ear cannot rescue machine verdict.
- Failure meaning predeclared: probe fail = B+C+D insufficient,
  bridge training next; admission bark/bass fail again = defining
  view + jurisdiction repair falsified at extrapolation, claim
  bound or bridge training; cap-mass/trade-off fail alone =
  confidence/conformal still unproven even if naming passes.
  Any lock fail = holdout unspent, overall NOT PASS, no rescue.

## 6. Owner decisions

- D1: B+C+D with calibration-only bridge (recommended) /
  full bridge training A+B+C+D / E scale / F bound / stop.
- D2: cap-mass lock keep ≤0.25 with shifted temperature fit /
  replace with cap-bin-accuracy + gap bar (labelled).
- D3: confirm card → build manifest only, stop at hash /
  amend / stop.

## 7. Stress amendments (supersede §2–§6 where in conflict)

Dispositions: M1 bridge defined+relabelled; M2 probe named-output
with margin+factorial; M3 exact arithmetic; M4 per-family specialist
bars+exact balancing; M5 two-view architecture exact, no selection
leakage; M6 alpha objective+discrimination+burn on repair; M7
cap-mass replacement labelled lowered; M8 ablation arms, bundle
attribution; M9 burned registry includes seed 11; M10 diagnostic
hashed; S1–S5 stated below.

### 7.1 Bridge band, claim label (M1)
Bridge mechanism range per family = midpoint band
`[ (train_lo+admission_lo)/2 , (train_hi+admission_hi)/2 ]`
(e.g. bass 71–111.5 Hz, bark 0.325–0.70 s; decreasing mechanisms
analogous; family 10 bound unchanged), surfaces = admission
surfaces, parameter tuples disjoint from every other split.
Bridge overlaps train and admission bands by construction and is
declared. Any use of bridge cases to fit combiner, temperature,
conformal, alpha, or base models is **bridge training of that
layer**; the honest claim label is "bridge-calibrated / bridge-
trained stage-1", never pure unseen-band extrapolation. Holdout
band remains beyond admission and is the extrapolation test.

### 7.2 Recommendation revised (stress attainability)
B+C+D without bridge training must beat the best burned bass arm
(8/16 defining-only argmax, headline 180, bark degraded) by ≥2 net
named bass after honesty layers while restoring headline ≥192/256
and bark ≥10/16. Undemonstrated; priced as falsification
experiment, one fresh seed, probe as cheap kill gate.
**Recommended: A+B+C+D** — bridge training strata for lock/rival
families (5,6,11,12 plus 1,2 as bass confusers) added to train,
two-view channels, specialist balance, bridge calibration.
Owner may still choose B+C+D falsification knowingly (D1).

### 7.3 Exact layout arithmetic (M3)
Total **2,704** cases: train 1,280 (base 1,024 = 64/family +
hard-extra 256 families 2,4,7,12 unchanged; bridge-train strata
for A are *inside* hard-extra reallocation only if manifest
reconciles per family/surface/shape integers — otherwise added
cases increase total and runtime, declared in manifest);
calibration 768 (predicate_A 128 train-band, predicate_B 128
train-band, combiner 256 bridge, confidence 128 bridge,
conformal 128 bridge fit64/select64); probe 128 bridge;
admission 256; holdout 256; ear 16. 1280+768+128+256+256+16 =
2,704. Predicate splits stay train-band so floor self-check bars
keep their meaning; probe is separate from predicate_B.
Factorial everywhere: admission/probe 2 per family-surface cell,
25% mixture, shapes declared in manifest.

### 7.4 Probe gate (M2, M4)
Full-candidate **named** output (floor+conformal applied), bridge
band, admission-mirroring factorial: bark ≥7/8, bass ≥7/8
(margin above 5/8 lock pace at easier band), story ≥104/128,
specialist claim per family bark ≥5/8 and bass ≥5/8 separately,
false jurisdiction ≤10% per specialist, pair discrimination
(bark-vs-layered, bass-vs-clap correct side) ≥5/8 each.
Probe fail = STOP, admission+holdout unspent, probe/calibration
burned; any redesign needs fresh manifest + fresh seed.

### 7.5 Two-view architecture exact (M5)
View 1: selected-32 as seed 11 (fixed, no re-selection).
View 2 defining (14): low_partial_energy, pitch_track_presence,
harmonic_fraction, onset_regularity, independence_score,
independence_max, split_holding_fraction, formant_movement,
spectral_flatness, flow_magnitude, trajectory_continuity,
bed_level, bed_present, balance_coverage — of which genuinely
new vs view 1 are the bark one-body channels added in manifest
(envelope_cv, quiet_fraction, clusters, attack_sharpness,
onset_rate) replacing declared view-2 slots; manifest lists final
view-2 exactly, ≤16 channels, no embedding PCs, no absolute
centroid, no surface indicators. Two globals (one/view) + 8 pair
specialists on view 2 only; stacker inputs 16+16+24+mask16 = 72,
trained on combiner-256 bridge. No channel selection on combiner
split; architecture choice on confidence-128 bridge only.
Specialist balance exact (M4): sample weights, pair-member
weight 1, neither weight = pair_count/neither_count in train
(e.g. bark pair 128 vs neither 1,152 → 1/9), counts per
specialist reported.

### 7.6 Alpha, confidence, cap-mass (M6, M7)
Alpha objective predeclared: maximise story subject to singleton
error ≤10% and UNKNOWN ≤12.5% on alpha-select64; tie → larger
alpha. Discrimination criterion: story range across alphas ≥3/64
or UNKNOWN range ≥3/64, else STOP (split cannot select);
repair = fresh manifest + fresh seed, calibration/probe burned.
Cap-mass: default keep ≤0.25 lock with temperature fit on
confidence-128 bridge, saturation risk at farther admission
shift named. Replacement (cap-bin accuracy ≥85% + gap ≥0.12)
is a **labelled lowered/replaced bar** — seed-11 cap-bin already
93% — and if owner chooses it, §4 "no bar lowered" is withdrawn,
with cap-bin denominator ≥64 named and named fraction ≥75%
floors added.

### 7.7 Attribution, registry, diagnostics (M8–M10)
Ablation arms on cached channels, separate verdicts, no rescue:
full A+B+C+D; no-defining-view; no-specialist-balance;
no-bridge-training (B+C+D); ensemble-only; floor-no-conformal;
conformal-no-floor; global view1; global view2; rules; YAMNet.
Component claims only where an ablation isolates them; otherwise
bundle verdict. Oversample/hard-extra allocation named as an
intervention wherever it changes.
Burned registry for fresh programme explicitly scans seed-11
train/calibration/admission (2,176 cases) plus seed-62/22/19/8
and run8/run9 material; hash covers code + diagnostic artifacts;
excluded = scored miss.
Diagnosis diagnostics hashed: `BARK-BASS-DIAGNOSTIC.py` sha256
`c972b62f…0f2f`, output `BARK-BASS-DIAGNOSTIC-OUTPUT.txt` sha256
`f1a95ba7…16ff` (exact reconstruction candidate 198/unk26,
ensemble 205/unk6; posterior/specialist/channel-shift/subset
numbers in §1 from this artifact).

### 7.8 Should-changes stated (S1–S5)
S1 small-n: at true 62.5% rate, P(≥5/8 both halves) ≈0.42/family,
≈0.18 bark+bass jointly; fail may be noise, pass is weak evidence.
S2 absolute floor beside trade-off: admission per-family reported
all 16, any family 0/16 named in verdict; ensemble-only absolute
story reported beside candidate.
S3 runtime restated: building 45–90 min; machine produce+shadow
≈55–70 min for 2,704 cases (seed-11: produce ≈32 + shadow ≈19
min / 2,176) + training/arms; total 1.5–2.5 h estimate, not
promise; owner ear 16 cases listening only.
S4 wording: no-oversample headline-identical only (unk/Brier
differed); conformal bought named-error reduction 45→32 at 20
added UNKNOWN vs 13 bought — priced out, not zero; §4 lock list
is summary, manifest copies full lock/bar lists verbatim.
S5 holdout expectation predeclared: admission pass at 92–135 Hz
still faces holdout 140–190 Hz bass ≥8/16, UNKNOWN ≤3/family;
best burned bass diagnostic is 8/16 at admission band pre-honesty.
Admission pass may burn a failing holdout; that is the exam
working, not rescue pressure.

### 7.9 Owner decisions (revised D1)
- D1: A+B+C+D bridge-trained (recommended) / B+C+D falsification
  experiment / E scale / F bound / stop.
- D2: cap-mass keep ≤0.25 / labelled replacement bar.
- D3: confirm amended card → build manifest only, stop at hash /
  amend / stop.

## 8. Runtime amendment — smaller/faster (owner ruling, card only)

Owner rulings frozen: **A+B+C+D bridge** (§7.2) and
**cap-mass lock kept ≤0.25** (§7.6 replacement rejected; no
bar lowered). Twin law: v4 governs, v5 crucible shadow.
Separate stress pass on this section: **26/60 CONFIRM WITH
EXACT AMENDMENTS** (`BARK-BASS-RUNTIME-AMENDMENT-STRESS-TEST.md`);
must-changes M1–M7 + should-changes S1–S5 amended below,
which supersede the pre-stress §8 draft (1,936-case layout
withdrawn: predicate_A/confidence 64-cuts were false economy).
This section supersedes §7.3 layout and §7.8/S3 runtime where
in conflict; all other §7 amendments stand. No manifest,
implementation, draw, or seed authorized.

### 8.1 Layout: 2,704 → 2,064 cases (−640, −23.7%) [M2, M3]

Cuts fall on train (−512) and combiner calibration (−128).
Every judged denominator is preserved, so no judged bar is
rescaled; combiner shrinkage is a labelled fitting change
(§8.2 stacker semantics frozen):

| Split | Old (§7.3) | New | Cut |
|---|---|---|---|
| Train | 1,280 | **768** | −512 |
| Calibration | 768 | **640** | −128 |
| Probe (bridge) | 128 | 128 | 0 |
| Admission | 256 | 256 | 0 |
| Holdout | 256 | 256 | 0 |
| Ear | 16 | 16 | 0 |
| **Total** | **2,704** | **2,064** | **−640** |

Train 768 = 48/family × 16. Bridge families (1,2,5,6,11,12):
24 train-band + 24 bridge-band each. Other 10 families: 48
train-band. Hard-extra 256 retired. Per-family old→new
exposure [M7]: families 4/7 total 128→48 (−62.5%); families
2/12 train-band 128→24 (−81%, +24 bridge); families 1/5/6/11
train-band 64→24 (−62.5%, +24 bridge); other families 64→48
(−25%). Families 4/7 losing oversample+base is a named risk;
per-family admission reporting (S2) catches a new collapse,
no rescue.

Calibration 640 = predicate_A 128 train-band + predicate_B
128 train-band + combiner 128 bridge (cut from §7.3 256) +
confidence 128 bridge + conformal 128 bridge fit64/select64.
(Predicate_A/confidence restored to 128 by stress M2/M3
because at 64 the per-surface AUC guard had 1 positive per
surface-family cell and architecture+temperature shared 64
cases; combiner 128 retained from draft with stacker
semantics frozen §8.2.) Alpha-select64 with §7.6 objective, tie→larger
alpha, and ≥3/64 discrimination STOP stand verbatim.

Factorial/mixture/shape allocation [M1] — exact, manifest may
not choose differently: inherited design 4 surfaces × 4
shapes; admission halves are shape pairs {0,1} vs {2,3}.
Full surface×shape factorial holds only for non-bridge train
families (4×4×3 reps = 48). Bridge bands (24/family) use
shape reps [2,2,1,1] rotated by surface and family so each
shape totals 6/family/band and each surface totals 6:
balanced coverage, **not factorial**; band×shape interaction
unidentified. Calibration/probe splits at 128 = 8/family =
4 surfaces × 2 shapes; probe/combiner therefore cover only
2 shapes/family and admission half 2 (shapes 2,3) is
shape-unprobed — bound named in any verdict. Mixture:
train/calibration 0% (as seed 11, no intervention);
probe/admission/holdout 25% (probe 2/8, admission 4/16,
holdout 4/16 per family); ear 0%.

Floor/teacher/PCA refit [M2]: floor stats/thresholds
(5th-percentile rank ceil(0.05×768)=39), teacher,
embedding-PCA basis, and gate thresholds all fit on train
768 mixed-band; PCA basis now bridge-contaminated, changing
what view-1 embedding PCs mean vs seed 11 — named
intervention. Empty-family count >2 is floor FAIL = overall
NOT PASS (owner floor law), predeclared live attainability
risk, not a reporting item; a weaker/emptier floor easing
truth-struck/trade-off is exactly why predicate_A stayed 128.

### 8.2 Bars verbatim; fitting semantics frozen [M3, M4]

Unchanged denominators/values: probe gate §7.4 (bark ≥7/8,
bass ≥7/8, story ≥104/128, specialist claim ≥5/8 per family,
false jurisdiction ≤10%, discrimination ≥5/8) **plus probe
cap-mass ≤0.25 on probe named output** [M3] (denominator
≥104 by story gate; probe UNKNOWN/gap/ECE reported; probe
cap-mass >0.25 = STOP before admission, same burn rules as
probe fail — cap-mass flattening exploit gated pre-admission,
gap bar remains holdout). Admission locks §4 (story ≥96/128
per half, bark/bass ≥5/8 per half, padded ≥20/32, trade-off,
Brier, **cap-mass ≤0.25**); holdout bars §4 (story ≥160/256,
per-family ≥8/16, UNKNOWN ≤32/256, gap ≥0.12, ECE ≤0.05,
truth-struck ≤2/256, ear ≥13.0/16); predicate_B self-checks
(teacher ≥96/128, ensemble-proxy ≥96/128, floor budget
truth-struck ≤1/128, floor AUC). Self-check meaning bound
[S4]: teacher/proxy on train-band predicate_B with
bridge-trained models certify train-band health only; probe
is the bridge gate.

Architecture/temperature [M3]: one architecture choice shared
by both globals, metric Brier on confidence-128, tie →
logistic; both architectures' scores reported. Temperature
fit after selection on same split, labelled in-sample;
confidence-split cap-mass diagnostic only, never a gate.
Stacker [M4]: multinomial logistic on 72 inputs (§7.5),
inputs standardized on combiner-128, loss = mean cross-entropy
+ 0.01·‖W‖²_F (weights only, intercept unpenalized), no class
weights, zero init, full-batch gradient descent lr 0.05,
3,000 epochs, deterministic. Penalty fixed in card;
burned-regression smoke may not select/revise it. Globals
attainability at 48/family UNKNOWN, probe-gated: MLP view-1
408 params / view-2 280, logistic 528/272, train 768.
Specialist weights [M4, S2]: sample weights **replace**
inverse-frequency weighting (code change named in building
delta; existing `SoftmaxModel` has no sample-weight parameter
and applies 14:1 inverse-frequency — multiplying both is
forbidden double balancing). Pair members 96, neither 672,
neither weight 1/7, weighted prior member/member/neither
25%/25%/50%, weighted ESS 336, reported per specialist.

### 8.3 Cache, staged production, burn rules [M5, M6]

- Produce each case once, checkpointed; cache key =
  manifest+seed+code+train-set hash+PCA/gate/floor artefact
  hashes. All 11 ablation arms (§7.7) score cached channels,
  never re-produce. Ablation training sets exact:
  no-bridge-training arm trains on 624 (bridge families 24
  train-band, others 48) and refits PCA/gate/floor on that
  subset, else labelled contaminated.
- Shadow/rules (YAMNet) only on probe+admission+holdout
  (640 cases), never train/calibration. This subsetting is a
  §8.3 amendment available to any layout, **not** credited as
  a layout-cut saving [M5]. NPC/ear only after admission pass.
- Staged tranches: tranche 1 = train+calibration+probe
  (1,536 cases). Gate order: self-checks → alpha
  discrimination/feasibility → probe (incl. probe cap-mass).
  Floor FAIL caps overall NOT PASS; admission still produced
  for ensemble sub-verdict (seed-11 SF-I2 law), named.
  Admission produced only after alpha+probe pass;
  holdout+ear only after admission locks pass.
- Burn/seed [M6]: any scored case burns its split **and the
  seed**. After any tranche-1 scoring (including partial,
  including shadow/rules on probe), redesign or code fix
  requires fresh manifest + fresh seed; unproduced
  admission/holdout/ear draws from a scored seed are burned
  as draws, parameter-tuple hashes entered in burned
  registry, never produced under any later manifest. Resume
  same manifest+seed+code only, no fixes. All tranche-1
  splits burn on any STOP. STOP after tranche 1 saves
  ≈11.7 min machine time (producer 528 cases + shadow 512);
  building/training sunk.

### 8.4 Runtime estimate, power, decision tree [M5, M7]

Producer basis **0.88 s/case** (seed-11 implied ≈32 min/
2,176; seed-22 0.82 superseded): old 2,704 ≈39.7 min; new
2,064 ≈**30.4 min**; tranche 1 (1,536) ≈22.6 min. Bridge
cases may cost more per case; mix shift named. Shadow 640
≈5.6 min at linear seed-11 rate, startup unmeasured.
Training/arms overhead UNKNOWN, budgeted **10–44 min**
(seed-11 remainder ≈44 min incl. resumes; 11 ablation arms
retrain globals+specialists+stacker; ear NPC/MP3,
monotonicity, hunt-fix, stability transforms inside this
budget, ear production time reported separately [S5]).
Machine ≈**46–80 min**. Building **45–90 min** (§7 estimate
stands; §8 adds staging/spec/weight work — no reuse
double-count). **Total ≈1.5–2.8 h per attempt, not promise**
(old layout honest range overlaps; saving is ≈9 min producer
+ staged-stop option, not a guaranteed total). 4 h cap
stop-and-report unchanged; owner ear 16 listening unchanged.
Estimate restated at seed ask and run start.

Power [M7, S1]: judged noise unchanged — admission lock
P(≥5/8 both halves) ≈0.42/family, ≈0.18 bark+bass jointly
at true 62.5%; probe ≥7/8 P≈0.81/family at true 90% but
**≤0.66 bark+bass jointly** (0.54 at 87.5%, 0.25 at 80%)
before story/specialist/alpha gates — a good design can fail
tranche 1 ≥1 time in 3, each failure burning seed+tranche 1;
expected attempts ≥1.5 on family gates alone, repeat cost
part of runtime claim. Alpha range ≥3/64 is a non-tie check,
not selection-quality evidence; singleton denominator
reported. Holdout story CI half-width ≈5.9 pp, per-family
≈24.5 pp normal-approx; exact Clopper–Pearson intervals
reported beside [S1]. Probe story reported split
bridge-family vs other-family [S3] (10 non-bridge families
probed on bridge band without bridge training).

Decision tree predeclared [M7]: probe/alpha STOP → return to
owner ruling (full-scale 2,704 card / bound / stop); no
automatic second small attempt, no seed-shopping. Admission
bark/bass fail → bridge-at-small-scale falsified; full-scale
A+B+C+D neither confirmed nor falsified (shrinkage ambiguity
is the price of speed, accepted pre-run or not at all).
Cap-mass-only fail → confidence unproven, no bar change.
Pass → stage-1 bridge-trained smaller-runtime only, never
claimed equivalent to 2,704-case design; shrinkage effect
unidentified (no full-scale comparator arm in-programme).

### 8.5 Owner decisions (runtime amendment)

- D1/D2 already ruled: A+B+C+D bridge; cap-mass ≤0.25 kept.
- D3 revised: confirm amended card (2,064-case layout §8,
  stress 26/60 must-changes amended) → build manifest only,
  stop at hash / amend more / stop. Seed after hash draws
  fresh train/calibration/probe/admission/holdout/ear cases
  and splits; no seed is luckier, searching for a passing
  seed destroys the proof. Building 45–90 min, machine
  46–80 min, total ≈1.5–2.8 h per attempt estimate.

## 9. Calibration amendment — stronger bridge cross-fit (owner ruling, card only)

Owner ruling: **stronger bridge calibration cross-fit** inside
confidence-128. D1/D2 stand (A+B+C+D bridge; cap-mass ≤0.25 kept,
no bar lowered); layout 2,064 cases (§8) unchanged; twin law v4
governs / v5 crucible shadow. Separate stress pass on this
section: **38/60 CONFIRM WITH EXACT AMENDMENTS**
(`BARK-BASS-CALIBRATION-AMENDMENT-STRESS-TEST.md`); must-changes
M1–M8 + should-changes S1–S6 amended below. This section
supersedes **only** the §8.2 architecture/temperature paragraph
(one architecture, Brier on confidence-128, temperature fit after
selection on the same split labelled in-sample). All bars,
denominators, the probe cap-mass ≤0.25 gate (§8.2), the 0.89
confidence cap, conformal/alpha rules (§7.6), staged tranches and
burn rules (§8.3) stand verbatim. No new gate is added. No
manifest, implementation, draw, or seed authorized.

### 9.1 Attribution, rejected alternatives [M8]

The **bridge band is the candidate cap-mass mover**; cross-fit is
selection honesty. Median fold temperature will land near the
pooled bridge NLL optimum — near what §8.2's full-split bridge
fit would already produce, ± fold noise — so expected ΔT from
cross-fitting alone is small. Cap-mass attainability (seed 11:
158/230 named at cap, 0.687; ≤0.25 needs ≤57/230 at that named
count) is **undemonstrated**; evidence in order: fold-temperature
saturation/spread → OOF diagnostics (§9.4, diagnostic only) →
probe cap-mass gate jointly with probe story/bark/bass gates.
NLL-only temperature fitting is the anti-flattening property and
also why attainability is open: T will not flatten past the NLL
optimum to chase cap-mass, and flattening would fight ECE ≤0.05,
gap ≥0.12, dominance rescue, and the trade-off Brier lock.
Rejected alternatives, named: **lowering the 0.89 cap is
backwards** — more named cases sit exactly at a lower cap, so
cap-mass rises, not falls; **more UNKNOWN** repeats seed-11's
failed 1-for-1 trade (UNKNOWN 26 vs ensemble 6 bought
insufficient named-error reduction, trade-off lock correctly
failed). Neither may be revived as a repair on a scored seed.

### 9.2 Folds — deterministic, exact [M2]

Confidence-128 bridge carries shapes **0 and 1 for every family**
(8/family = 4 surfaces × shapes {0,1}; admission half 2 shapes
2/3 remain shape-unprobed, §8.1 bound stands). Cell pairs, in
this order (pair_index 0–3): {(clean,0),(room,1)},
{(padded-codec,0),(lossy,1)}, {(clean,1),(room,0)},
{(padded-codec,1),(lossy,0)}. Fold =
(pair_index + family − 1) mod 4, family 1–16. Assignment from
family/surface/shape only — no outcome, no seed shuffle, frozen
here; manifest may not choose rotation or shape mapping
differently. Balance (recomputed mechanically in stress pass):
32/fold, 2/family/fold, 8/surface/fold, 16/shape/fold,
4 per surface×shape cell/fold, 12 bridge-family + 20
other-family cases/fold. Fold counts unit-tested pre-draw;
a confidence split not matching this allocation is a design
STOP before scoring, not a re-folding opportunity.

### 9.3 Cross-fit procedure, grid, deployed temperature [M1, M5]

For each architecture (logistic, MLP — one architecture shared
by both globals; specialists/stacker exactly as §7.5/§8.2,
unchanged by this section) and each fold k: fit temperature by
true-label NLL on the other 96 confidence cases, apply to held
fold 32. Base models/stacker/floor/PCA never saw confidence-128
(fit on train/combiner), so each held case is out-of-sample for
selection + temperature. Temperature grid frozen verbatim:
**[0.25, 0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5, 2.75,
3.0, 3.25, 3.5, 3.75, 4.0]** (existing `fit_temperature_nll`
default). Manifest may not choose, widen, or extend it; optimum
at either edge = saturation, named per fold/architecture, no
extension. Architecture chosen by mean out-of-fold Brier over
all 128 (§9.4 form; each case once, with its fold temperature);
tie = exact Brier equality → logistic; margin and both scores
reported, margin <0.01 named **coin-flip** (diagnostic label
only, tie rule stands — seed-11 margin was 0.0091). Selection
compares (architecture + its fold temperatures) bundles, not
architecture alone, and Brier-optimal need not be
cap-mass-optimal; both named in the verdict. Deployed
temperature = **exp(mean of the two middle log T_k)** over the
chosen architecture's 4 fold temperatures; may fall off-grid,
reported as-is with all fold temperatures and spread
(max/min). No refit on all 128 [S3]: median-of-96-case fits
discards information versus a refit-on-128 deployed T (rejected
alternative, more data-efficient, honest OOF selection retained
either way) — owner cross-fit ruling prefers no-refit; the
efficiency cost is accepted pre-run and named in any verdict.
Honesty claim, corrected [M5]: per-case OOF scores are
out-of-sample for selection+temperature **before** selection;
the winning architecture's OOF Brier is selection-biased
(winner's curse over 2 architectures); deployed median T is
derived from all 128 confidence cases via overlapping fold fits
(each case in 3 of 4 fits, fold training sets overlap in 64)
and is **not** out-of-sample with respect to confidence-128;
the deployed pipeline is out-of-sample with respect to
probe/admission/holdout only — as §8.2's fit also was. Cross-fit
buys an honest selection estimate, not a purer deployed
temperature; fold spread understates T uncertainty (correlated
fits) and is reported as a stability diagnostic, not a CI.

### 9.4 OOF metrics, exclusions — frozen definitions [M3, M4]

OOF naming rule: margin rule, p_top ≥0.18 and margin ≥0.05
(seed-11 selection rows), applied to each case's OOF posterior;
excluded cases and empty allowed sets are UNKNOWN. Brier form:
raw OOF posterior for named; UNKNOWN → uniform over allowed;
empty allowed or missing probs → uniform over 16
(Brier 0.9375); denominator **all 128, no skipped rows** (a
stated code change from seed-11 `brier()`, which skipped
probs=None rows). OOF story reported diagnostic only, never
selection. OOF cap-mass = at-cap (p_top ≥0.89) / named, named
count reported, plus argmax-all cap fraction (p_top ≥0.89 over
128) beside it; ECE = 5 equal-mass bins on named capped
confidence min(p_top, 0.89), empty bins skipped, named count
reported; confidence gap reported null-named if no correct or
no wrong named case. OOF diagnostics split bridge-family vs
other-family, with bark/bass argmax cap fraction beside pooled
numbers [S2] (one global T can hide lock-family saturation).
All OOF cap-mass/gap/ECE are **diagnostic only, never a gate**,
and OOF cap-mass under the margin rule is **not comparable** to
the probe gate's conformal-named cap-mass; OOF cap-mass >0.25
is named probe-fail risk only, no repair loop on the same seed
(§8.3 burn rules). Exclusions, truthfully [M4]: temperature fit
excludes truth-struck and empty-allowed cases (existing
`fit_temperature_nll` behaviour), counts reported per fold and
architecture; non-finite logits are excluded from the fit and
counted (seed-11 code silently returned T=1.0 — that behaviour
is forbidden here; a fold fit with zero finite kept cases is a
design STOP, not T=1.0), and a held-fold non-finite case is
scored by the Brier fallback above; excluded (scored-miss)
cases are counted and never removed from any denominator.

### 9.5 Comparator/ablation temperatures [M6]

No arm keeps §8.2 in-sample temperature. Ensemble-only
(trade-off comparator) and every §7.7 ablation arm with a
stacker temperature get the **same cross-fit procedure on their
own confidence-128 logits** (same folds §9.2, same grid §9.3,
same median rule), inheriting the candidate's chosen
architecture. Confounding label: arm verdicts isolate the named
component under candidate architecture + per-arm cross-fit
temperature; architecture itself is not ablated per arm (bundle
attribution §7.7 stands). Simple-average arm keeps T=1 by
construction, named; rules/YAMNet arms have no temperature,
named. Per-arm fold temperatures, saturation, and exclusion
counts reported beside arm scores.

### 9.6 Order, conformal interaction [M7, S6]

Frozen order: cross-fit architecture+temperature (§9.3) →
freeze arch/T → ensemble-proxy self-check on predicate_B →
conformal fit64 (qhat/dominance roles unchanged) →
alpha-select64 (§7.6 objective, tie→larger alpha, ≥3/64
discrimination STOP unchanged) → probe incl. probe cap-mass
gate (§8.2). No confidence case enters qhat/alpha; no conformal
case enters architecture/temperature. Construction order
asserted in code/audit: no full-confidence temperature fit and
no qhat/dominance fit before the freeze, even if discarded
(seed-11 Ensemble constructor did both at construction — that
pattern is forbidden here). Flattening interaction pre-named:
larger T → larger qhat, lower set threshold, bigger prediction
sets, fewer dominance rescues, more UNKNOWN at alpha-select64,
alpha feasibility/discrimination STOP risk; such a STOP is read
as confidence/conformal interaction, not surprise. Dominance-
rescue count and alpha-select UNKNOWN reported beside deployed
T in the tranche-1 verdict [S6]. Temperature bounds carried
into verdict language [S4]: fit sees bridge band, 0% mixture,
shapes {0,1}; probe/admission are 25% mixture, admission half 2
is shapes 2/3, holdout band beyond admission — bridge→admission
extrapolation is band + mixture + shape, and cap-mass/gap/ECE
bars are judged there, not on confidence-128.

### 9.7 Saturation/spread consequence, runtime, failure [S1, S5]

Predeclared consequence [S1]: ≥2 folds of the chosen
architecture at a grid edge, or fold-temperature spread >2×,
proceeds to probe as evidence with **expected-fail named**
(confidence scoring already burns split+seed, §8.3; probe is
the pre-admission cap-mass check) — no added STOP, no grid
extension, no re-folding, chosen here before any values are
seen. Runtime: no new cases (2,064 stands); machine delta is
8 candidate temperature fits + per-arm cross-fits (§9.5) on
cached logits, <1 min claimed for candidate, per-arm inside
§8.4 training/arms overhead 10–44 min; building delta itemized
[S5] — fold assignment + unit tests, OOF row/metric
construction, median/fallback semantics, per-arm temperature
rules, construction-order refactor — inside §8.4 building
45–90 min, labelled unproven for the building part. Total
≈1.5–2.8 h per attempt estimate unchanged, not promise,
restated at seed ask and run start (§8.4). Failure meaning:
probe/admission cap-mass fail → confidence unproven, no bar
change, no lower cap, no more UNKNOWN (§9.1); alpha STOP after
flattening → confidence/conformal interaction (§9.6);
architecture coin-flip margin → selection noise named, verdict
does not credit architecture choice. Pass earns stage-1
bridge-trained smaller-runtime claim only (§8.4), with
cross-fit selection honesty labelled; it never claims
cross-fitting rescued cap-mass (§9.1).

### 9.8 Owner decisions (calibration amendment)

- D1/D2 already ruled: A+B+C+D bridge; cap-mass ≤0.25 kept.
  Cross-fit ruled: stronger bridge calibration cross-fit
  (§9.2–§9.7, stress 38/60 must-changes amended).
- D3 revised: confirm amended card (2,064-case layout §8 +
  cross-fit §9) → build manifest only, stop at hash / amend
  more / stop. Seed after hash draws fresh
  train/calibration/probe/admission/holdout/ear cases and
  splits; no seed is luckier, searching for a passing seed
  destroys the proof. Building 45–90 min, machine 46–80 min,
  total ≈1.5–2.8 h per attempt estimate, not promise.
