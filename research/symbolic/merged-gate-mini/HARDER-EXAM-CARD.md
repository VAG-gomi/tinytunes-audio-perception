# Harder exam + ensemble honesty + music identity/song words card v3 (2026-12-16)

Status: CARD ONLY v3 (owner amendment: classes/vocabulary amended
to music identity + song words; §13 supersedes §11.2/§11.3 class
and vocabulary choices). No implementation, training, draw,
download, or holdout authorized. Next owner gate: confirm card →
build manifest only → stop at hash → owner approves hash +
interpretations → owner gives fresh seed → separate
implement-and-run authorization.
Provenance: v1 sha256 `ffb2e66c…`, v2 sha256 `4103d157…`.

## 1. Why this card exists (seed-22 evidence)

Merged B+ + E + F, manifest `6cdba11f…5944`, owner seed 22:
STOP at admission, holdout unspent. Candidate **500/512** admission
(249 + 251 per half), bark/bass 16/16 both halves, padded-codec
62/64 + 64/64, balance monotonicity 1.000, truth-struck 0,
empty-allowed 0, UNKNOWN 9, conformal alpha 0.05 feasible.
Arms: global mini only **508**, pair-mini only **506**,
no-conformal **505**, no-distill 498, laws/floor only 306,
rules-only 75, YAMNet 73. Direction lock failed vs global/pair/
no-conformal; admission material burned for selection.
All story Laws A–F failed admission (active set empty). Distilled
floor admitted predicates for all 16 families, truth-struck 0,
calibration self-check 183/256 (run9 hand gate: 48/256).
Confidence gap 0.0 both halves (cap saturation); high-confidence
misses 7 + 5. Losses only in families 2, 4, 7, 12.
Proof stays `tuned-on-known`; identity UNKNOWN; echo ineligible;
repo v0.28.2.0 unchanged; CORA waits; blind real naming still owed.

Plain reading: synthetic exam is near ceiling for the mini
(508/512). Chasing 512 on the same exam teaches the exam, not the
ear. A higher *meaningful* result needs (a) an ensemble that can
beat either mini alone, (b) honesty layers priced by trade-off
instead of direction on a ceiling exam, and (c) a harder exam
where mini-alone falls and jurisdiction/floor/conformal must earn
their place or leave.

## 2. Candidate architecture (fixed order)

jurisdiction → extreme distilled floor veto → **ensemble decision**
(global mini + pair specialists, stacked) inside allowed set →
disjoint confidence calibration → conformal weak-UNKNOWN →
owner ear. Struck story cannot be resurrected. Identity forced
UNKNOWN; echo ineligible everywhere.

### 2.1 Ensemble global + pair
- Global mini: 16-way logistic floor + small MLP candidate
  (mini-manifest shape/budget carried), trained known-truth only.
- Pair specialists: 8 forbidden/legal specialists, 3-way
  A/B/neither, as seed-22 programme (logistic won tie-break there;
  architecture selection repeated fresh, selections counted).
- Stacked combiner: single logistic layer over global posterior
  (16) + pair outputs (8×3) + allowed-set mask, trained on a
  combiner split disjoint from both base trainings. No base model
  sees combiner cases in training; no combiner case trains a base.
- Ensemble must be priced: ensemble-only arm (§5) vs global-only
  and pair-only arms on same material. If ensemble ≤ best single
  mini, ensemble complexity is decoration and simplifies away.

### 2.2 Extreme floor veto only
- Distilled predicates re-derived fresh (teacher retrained on fresh
  train split; split-half sign + AUC ≥0.70 both halves; common-
  channel ban; per-surface AUC guard; cap ≤4/family — carried).
- Floor strikes a story ONLY on extreme missing defining evidence:
  at least two admitted predicates below their frozen extreme
  quantile (quantile value frozen in manifest, stricter than
  seed-22 floor), or the single admitted predicate below a stricter
  frozen quantile when only one predicate admitted. One weak
  predicate never strikes. Procedure frozen pre-draw, values not
  copied from seed-22.
- Laws A–F: all failed seed-22 admission. They do NOT enter the
  candidate by inheritance. Either retired in manifest, or re-enter
  law admission fresh on harder law-pair material with same bars;
  no slot, bonus, or tie-break from history. Active set may again
  be empty; empty laws do not stop the programme if floor admits
  ≥1 predicate for ≥9 families (seed-22 floor admitted all 16).

### 2.3 Conformal weak-UNKNOWN
- Split-conformal as before, alpha grid {0.02, 0.05, 0.10} (labelled
  change: weaker abstention than {0.05,0.10,0.15}), selected on
  admission half2 by frozen rule: smallest alpha with UNKNOWN
  ≤12.5% and singleton error ≤10%; none feasible ⇒ STOP pre-holdout.
- Singleton set names. Multi-story set names ONLY if top posterior
  ≥ frozen dominance threshold (value in manifest) — counted
  separately as dominant-multi naming, its error rate reported and
  barred (§6); otherwise UNKNOWN. Empty set = UNKNOWN.
- Exchangeability bound carried: harder holdout extrapolates, so
  coverage is a measured bar, never a guarantee claim.

### 2.4 Confidence calibration repair
- Seed-22 failure: temperature fitted in-sample on combiner split +
  cap saturation ⇒ gap 0.0. Repair: temperature/Platt scaling fitted
  on a calibration split disjoint from base, combiner, predicate,
  and conformal splits. Confidence reported uncapped beside capped
  (cap 0.89 carried); gap computed on capped named confidence,
  UNKNOWN rate reported beside gap (carried).
- Calibration quality bars §6: gap, high-confidence misses, and
  expected calibration error (ECE, NEW) on holdout. Confidence that
  saturates at cap for >50% of named cases fails calibration lock
  at admission (STOP, holdout unspent) — saturation is the named
  defect, checked directly.

### 2.5 Hard-family training variety
- Families 2, 4, 7, 12 lost seed-22 admission cases. Training split
  adds extra replicates for these four families (labelled change;
  admission/holdout stay balanced 16×4 surfaces, denominators
  unchanged). Extra variety = wider parameter draws inside train
  ranges + harder-surface augmentation, known truth only.
  This is design informed by burned admission: selection risk §7;
  no seed-22 case, parameter, or threshold is copied into training.

## 3. Harder exam (labelled changes; exact ranges in manifest)

Train ranges: seed-22 sweep ranges widened toward holdout direction
(variety, still disjoint from admission/holdout mechanism values
where the manifest declares a gap). Admission: seed-22 holdout-range
difficulty. Holdout: extrapolation beyond seed-22 holdout ranges.
Exact numeric ranges frozen in manifest before seed; changing any
range after hash = amendment + rehash + new seed.

- Mechanism extrapolation: each family's holdout mechanism range
  extends beyond its seed-22 holdout range in the same direction
  (e.g. bass f0 above 135 Hz region, bark duration beyond 0.95 s
  region, mixed nearest-rate ratio closer to 1.0), with a declared
  gap from admission values. Families whose mechanism cannot extend
  without changing story meaning are named in manifest with the
  bound, not silently kept easy.
- Worse surfaces (holdout): room RT60/wet beyond seed-22 holdout
  (1.1 s / −8 dB region), padded-codec lower kbps + higher padding
  fraction, lossy lower kbps + lower lowpass. Admission surfaces at
  seed-22 holdout difficulty. Clean stays gain-only control.
- Mixtures (NEW): a declared fraction of admission/holdout cases
  carries a secondary body from another family at frozen relative
  level range (below primary). Truth = primary story. Generator
  must verify primary dominance by frozen energy/story rule;
  cases failing dominance are excluded-and-scored-miss, never
  relabelled. Mixture fraction and level range frozen in manifest;
  per-mixture-stratum scores reported separately so mixtures cannot
  hide inside headline.
- Real arm: NOT in synthetic verdict. Fresh blind real naming
  remains owed as its own card/programme after this one (§8);
  no real clip tunes, selects, or rescues this programme.

## 4. Material layout (disjoint; denominators never shrink)

Balanced admission/holdout as seed-22: admission 512 (halves
256/256), holdout 512 sealed, ear 16 owner-names-first
(101% + limiter, no EQ, narration hashed, UNKNOWN ≤0.5 credit).
Train/combiner/calibration/conformal/predicate splits all disjoint;
exact sizes + sub-partitions frozen in manifest with arithmetic
checked (seed-22 MG-I1 lesson: partitions must fit). Hard-family
extra training replicates counted in total. Law pairs only if laws
re-enter (§2.2). Burned registry incl. seed-8 holdout, seed-19
sweep, seed-22 admission; burned material regression only, excluded
from training/selection/proof by hash. Excluded = scored misses.
Calibration self-check lock carried (floor A→B ≥56.25%).
Real-bundle smoke pre-seed carried. Balance monotonicity stratified
probe carried (seed-22: 1.000).

## 5. Ablation arms + trade-off lock (labelled change)

Seed-22 direction lock (candidate must beat every arm) is replaced
on this harder exam by a **trade-off lock**, because honesty layers
buy abstention/error reduction at small story cost and a ceiling
exam cannot price them. Arms on same admission/holdout material,
discordant pairs beside margins, no rescue:
1. Global mini only. 2. Pair-mini only. 3. Ensemble only
(no floor/conformal). 4. Ensemble + floor, no conformal.
5. Ensemble + conformal, no floor. 6. Full candidate.
7. No-distill (hand predicates, same admission protocol).
8. YAMNet shadow + rules-only (weak-evidence bound carried).
- Ensemble earns keep iff ensemble-only ≥ best single mini +8/512
  on holdout (direction shown on admission).
- Full candidate passes trade-off lock iff: story ≥ ensemble-only
  −8/512 on admission AND ≥ ensemble-only −16/512 on holdout, AND
  honesty win on holdout: singleton+dominant-multi error ≤ half of
  ensemble-only named error OR high-confidence misses ≤ half of
  ensemble-only's, AND UNKNOWN inside caps. If candidate story
  ≥ ensemble-only outright, honesty win still required (layers must
  buy something measurable).
- Floor earns keep iff full ≥ arm5 −8 and truth-struck inside bar;
  conformal earns keep iff full error < arm4 error and story
  ≥ arm4 −16 (falsifiable, carried in spirit). Decoration leaves.
- Per-predicate/per-channel-group masking ablation ≥4 worsening
  carried where applicable.

## 6. Bars and admission locks

Admission locks (STOP, holdout unspent, admission burned):
story <200/256 either half (NEW, harder exam; seed-22 halves
249/251 on easier exam); bark or bass <12/16 either half;
padded-codec <48/64; inseparable families ≥7; balance
monotonicity <80%; calibration self-check fail; confidence
saturation >50% named at cap; alpha grid infeasible; ensemble
direction not shown vs both single minis; candidate trade-off
direction not shown vs ensemble-only; hunt-fix regression failure.
Holdout bars: story ≥384/512 (NEW, 75%; old bar 320 on easier
exam); per-family ≥20/32; per-surface ≥88/128; forbidden/legal
≥192/256 each; bark/bass ≥20/32 each; UNKNOWN ≤64/512 and
≤6/32 per family; identity forced UNKNOWN, zero identity claims;
confidence gap ≥0.12; high-confidence (≥0.8) misses ≤10; ECE
≤0.05 (NEW); conformal coverage ≥436/512 measured; singleton
error ≤12%; dominant-multi error ≤12% (NEW); pair false
jurisdiction ≤10% per specialist; truth-struck ≤16/512 and
≤2/32 per family (tightened, extreme floor); empty allowed
≤16/512; gain/padding stability ≤5%; generator excluded
≤20/512 scored misses; ear narration ≥13.0/16; ablation/trade-off
§5. Mixture stratum reported; no separate mixture pass claim.
Pass meaning: candidate status on harder synthetic exam only.
Promotion into gate needs bars + owner review of disagreement/
strike/conformal log + owner ruling in own words. Proof stays
`tuned-on-known`; no blind/real/identity/CORA claim.

## 7. Selection risk, runtime, failure, rollback

Selection informed by burned seed-22 admission (architecture,
hard families, trade-off lock). Protection: fresh manifest hashed
before owner seed, fresh disjoint splits, burned excluded by hash,
procedures frozen not values, selections counted, holdout once.
Runtime: reuse seed-22 programme code/cache/checkpointing; producer
cache keyed by manifest+seed+case hash; checkpoint per case, resume
without redraw (seed-22 restart deviation lesson). Caps carried:
≤4 h wall, ≤10 s/case, ≤2 GB/process, 2 workers; exceedance =
stop-and-report, never shrink denominators/drop arms. Estimate in
manifest from seed-22 actuals (resumed wall 3658 s, 4480 cases).
Failure attribution frozen in manifest: ensemble ≤ single ⇒
simplify to best mini; candidate trade-off fail ⇒ honesty layers
leave or exam still ceiling (bound named); floor truth-struck high
⇒ extreme quantile still wrong, floor leaves; conformal infeasible
⇒ UNKNOWN mechanism unearned; confidence saturation persists ⇒
calibration defect hunt, no confidence claim; all arms collapse on
harder ranges ⇒ mechanism/sensor bound, families UNKNOWN-capped,
not threshold round; mixtures dominate losses ⇒ mixture truth rule
or separation ministry next, not naming tweak.
Rollback: delete run directory; seed-22 record, repo v0.28.2.0,
proof unchanged. Workspace only; no commit/push/release/APK.

## 8. What this does not finish

Blind real naming truth still owed after this programme regardless
of verdict; identity (dog/cat-type) still UNKNOWN, story-only;
CORA learning still waits for answers; phone companion waits
(one project first, owner ruling 2026-12-16).

## 9. Owner decisions

D1: confirm card + build manifest only, stop at hash / amend / stop.
D2 (after hash): owner gives fresh seed (recommended, restores
independence as seed 22 did) + separate implement-and-run words.
Plain seed why: number after hash so draw cannot suit method;
no seed luckier; searching seeds destroys proof.

## 10. Stress-test must-changes amended (33/60, CONFIRM WITH AMENDMENTS)

M1 Trade-off anti-gaming: honesty win requires BOTH named-coverage
floor (added UNKNOWN vs ensemble-only ≤ named-error reduction count,
priced 1-for-1) AND proper-score win (Brier score on uncapped
posteriors, UNKNOWN scored as uniform-over-allowed, candidate <
ensemble-only). Named error = count and rate with denominators.
Admission trade-off inequality numeric: candidate story ≥
ensemble-only −4/512-equivalent per admission total and Brier win
shown on admission; undefined "direction" language removed.
M2 Positive keep: floor wrong-strikes ≥ truth-strikes +8 with ≥16
total strikes on holdout, else floor inert = decoration, leaves.
Conformal named-error reduction ≥4 cases vs no-conformal arm, else
leaves. Inert layers never pass.
M3 Stacking: separate stacker trained per arm (mask present only in
arms whose inference uses mask; ensemble-only stacker never sees
mask). Split-provenance ledger in manifest for every fitted/selected
quantity (thresholds, quantiles, architecture, regularization,
temperature/Platt, dominance threshold, alpha) with named selection
split (never admission) and selection budget. Group-split by
parameter tuple/mechanism/surface seed across all splits.
M4 Floor budget: quantile reference distribution + sign convention +
derivation procedure frozen; per-family expected truth-strike rate
measured on disjoint predicate-calibration split, budget ≤1% per
family; channel-group de-duplication (correlated predicates count
once toward two-predicate rule); truth-struck attributed jointly
across jurisdiction + floor + empty-allowed.
M5 Dominant-multi ≤25% of named cases; dominance threshold fitted
only on calibration split disjoint from conformal/admission; alpha
selection UNKNOWN measured AFTER dominance rescue, stated; coverage
bar tied to alpha: coverage ≥ max(436/512, (1−alpha−0.05)×512).
M6 Confidence: ECE equal-mass 10 bins, min bin 20, uncapped,
UNKNOWN scored; cap-mass ≤25% named at cap on admission lock and
holdout bar; confidence is post-mask renormalized, stated, with
pre-mask beside it; high-confidence miss rate beside ≤10 count.
M7 Bounds frozen in card: mixture fraction ≤25% of admission/
holdout, secondary level −18..−10 dB rel primary, extreme quantile
≤5th percentile procedure, hard-family oversample ≤2× replicates.
Mixture-stratum story bar ≥60% of mixture cases AND non-mixture
headline bar §6 both required.
M8 Truth validity: dominance rule = energy margin + story-margin
check (secondary family evidence below primary by frozen margin);
gap table every family/mechanism/surface train vs admission vs
holdout in manifest, overlaps labelled interpolation stratum and
reported separately; family×surface×mixture factorially balanced;
extrapolation must not cross into another family's story territory
(boundary check per family in manifest).
M9 Oversampling: ratio ≤2×, combiner/calibration/conformal splits
balanced (prior-corrected), no-oversample ablation arm added,
non-hard-family regression bar: per-family ≥20/32 applies to all,
hard-family gain cannot hide non-hard collapse. Seed-22-informed
choices counted as researcher degrees of freedom in manifest:
trade-off lock, extreme floor, alpha grid, dominance, hard families.
M10 Bar consistency: admission lock raised story ≥216/256 per half
(84.4%) so harder holdout 384/512 (75%) allows ≤48-case drop;
bark/bass admission ≥13/16. Discordant-pair decision rule: ensemble
+8 margin requires discordant wins > losses with exact sign-test
p<0.10 reported; primary bars = story, per-family, UNKNOWN,
trade-off, confidence; rest diagnostic-labelled in manifest.
M11 Laws A–F retired in this programme (all failed seed-22
admission); re-entry needs own future card. No law pairs generated.
M12 Promotion bound: pass = synthetic candidate only, NOT gate
promotion. Gate promotion requires fresh blind real programme +
owner ruling. Ear narration is synthetic, not blind naming.
Extra ablations: strict conformal (no dominant-multi), seed-22-
strength floor, simple-average combiner, no-jurisdiction,
single-mini+honesty; YAMNet and rules-only separate arms;
no-distill uses same ensemble. Masking ablation diagnostic on
admission only, no keep/leave from holdout. Runtime arithmetic in
manifest from seed-22 actuals (3658 s/4480 ≈0.82 s/case) × case
count × mixture/replicate factor; arms reuse cached posteriors.
Singleton/dominant-multi error tightened ≤8%; truth-struck ≤8/512.
Failure tree: one pre-committed next step per outcome in manifest.


## 11. V2 amendment — identity + words challenge (owner-ordered)

### 11.1 D2 scope superseded, narrowly
Mini D2 ruling was story-only first, identity later (2026-12-16).
Owner amendment 2026-12-16 adds identity/words challenge to THIS
card. Superseded scope, explicit: identity naming is authorized
ONLY for taught classes in §11.2, words ONLY for taught closed
vocabulary in §11.3, inside this programme's manifest/bars.
Everything outside taught classes/vocabulary = UNKNOWN. No
open-world identity, no open-vocabulary transcription, no speaker
identification (who), no language understanding claim. Where §2/§6/
§8 say identity forced UNKNOWN / zero identity claims / story-only,
§11 supersedes for taught-class outputs only; untaught identity
claims remain zero-tolerance failures. Echo remains ineligible.
Story track (§2–§10) unchanged except verdict becomes a vector.

### 11.2 Identity track (taught classes, synthetic + real separate)
Classes frozen in manifest, recommended 8: dog-bark, cat-meow,
human-voice, piano, guitar, flute/whistle, engine/machine,
rain/water-noise. Final class list is owner decision D3 (§11.8);
swapping a class after hash = amendment + rehash + new seed.
Two strata, judged separately, neither rescues the other:
(a) Synthetic identity: generated instrument/voice/machine/water
and animal-LIKE bark/meow synthesis. Pass claims only
synthetic-class naming; animal-like synthesis is NOT dog/cat
identity evidence (named bound).
(b) Real identity: labelled real clips from public corpora,
owner-free collection (no owner clip hunting). Candidate sources
named in manifest with licence per source (e.g. ESC-50 CC BY-NC
private testing only, never redistributed in MIT repo; FSD50K /
UrbanSound8K per their licences). Download list + hashes frozen
in manifest before seed; clips failing licence/provenance check
excluded-and-scored-miss, never substituted after draw.
Input contract: original → TinyTunes → NPC reconstruction B;
identity namer reads TinyTunes channels + B only, never original
audio. Arms: identity mini (logistic + small MLP, known-truth
train only), YAMNet shadow on B (contamination bound: AudioSet
training may include corpus material — shadow is comparator,
never proof), story-only UNKNOWN baseline, channels-only vs
B-embedding ablation. Artefact channels tick/zizz included;
echo excluded. Identity output: taught class or UNKNOWN-identity,
labelled INFERRED, confidence calibrated disjointly, conformal
weak-UNKNOWN same honesty rule as story.
Disjointness: train/admission/holdout disjoint by SOURCE
(recording/session/uploader/speaker/instrument instance), not
only by clip; near-duplicate fingerprint screen across splits
and against burned registry; same animal/instrument/session in
two splits = leakage failure, programme STOPs for re-card.
OOV challenge: untaught identities (e.g. bird, bell, siren,
speech-word clips) in admission/holdout at frozen fraction;
correct answer UNKNOWN-identity. False-accept on OOV is the
hallucination bar.
Sizes frozen in manifest, recommended: train 800 (100/class),
admission 256 (32/class incl. OOV stratum counted separately),
holdout 256 sealed. Denominators never shrink.

### 11.3 Words track (taught closed vocabulary, reconstruction-only)
Closed vocabulary frozen in manifest, recommended 10 words from
a public speech-commands corpus (e.g. Speech Commands CC BY:
yes/no/up/down/left/right/on/off/stop/go) — final list/language
is owner decision D4 (§11.8); Bangla vocabulary needs its own
data-source ruling (corpus scarcity named, TTS-only Bangla would
be synthetic stratum only, never real-word claim).
Synthetic stratum: TTS/formant-synthesized taught words, voices
disjoint across splits; judged separately, no rescue.
Real stratum: labelled real speakers, train/admission/holdout
disjoint by SPEAKER (no speaker in two splits; accent/sex/age
strata reported where metadata exists, UNKNOWN where not).
Phoneme sub-challenge (diagnostic): taught vowel/consonant
classes on synthetic + real isolated sounds where corpus allows;
reported separately, cannot rescue word verdict.
Input: TinyTunes channels + NPC reconstruction B only; no
original audio, no pretrained ASR in candidate (generic ASR/
shadow comparator arm allowed, contamination labelled, never
proof). Output: taught word or UNKNOWN-word. OOV challenge:
untaught real words + non-speech + silence/noise at frozen
fraction; correct UNKNOWN-word. Word naming ≠ transcription ≠
understanding; claim bounded to closed vocabulary.
Sizes recommended: train 1000 (100/word), admission 320,
holdout 320 sealed, OOV strata counted separately.

### 11.4 Verdict vector, no rescue
Programme verdict = (story, identity-synthetic, identity-real,
words-synthetic, words-real) each PASS/STOP/FAIL separately.
No track rescues another; headline never averages tracks.
Overall "harder exam pass" requires story PASS plus at least
identity-real and words-real PASS (synthetic strata diagnostic);
owner may rule otherwise at D5 before manifest, not after results.
Admission locks per track STOP that track with its holdout
unspent; other tracks continue only if their material/selection
is uncontaminated by the stopped track (frozen independence
check in manifest), else whole programme STOPs.

### 11.5 Bars (NEW, labelled; exact counts frozen in manifest)
Identity admission locks: macro story-style accuracy ≥70%
admission, per-class ≥50%, OOV false-accept ≤15%, UNKNOWN ≤35%.
Identity holdout bars: macro ≥75% real / ≥80% synthetic,
per-class ≥60% real, OOV false-accept ≤10%, UNKNOWN ≤30%,
identity hallucination (named wrong class at confidence ≥0.8)
≤5% of named, confidence gap ≥0.10, ECE ≤0.08.
Words admission locks: accuracy ≥70%, per-word ≥50%, OOV
false-accept ≤15%, UNKNOWN ≤35%.
Words holdout bars: accuracy ≥75% real / ≥85% synthetic,
per-word ≥60% real, OOV false-accept ≤10%, UNKNOWN ≤30%,
high-confidence word misses ≤5% of named, gap ≥0.10, ECE ≤0.08.
Arms priced: identity/words mini must beat YAMNet/ASR shadow
comparator direction on admission and margin +16-equivalent on
holdout, or shadow complexity/contamination bound is the finding
and mini identity/words claim fails. Channels-only vs B ablation
reported; decoration leaves.
Ear: identity/words ear package separate from story ear 16:
24 cases (12 identity + 12 words), playable MP3 A/B 101% +
limiter no EQ, owner names in own words BEFORE reveal, truth
sealed until verdicts; ear agreement ≥18/24-equivalent bar
frozen in manifest. Owner burden = listening only, no collection.

### 11.6 Contamination + leakage bounds
- Pretrained shadow/ASR trained on broad corpora: comparator
  only, contamination UNKNOWN, never candidate proof.
- Corpus overlap: hash + fingerprint + metadata source screen
  train vs admission vs holdout vs burned; overlap = excluded
  scored miss pre-draw, leakage STOP post-draw.
- Synthetic generators: parameter ranges disjoint mechanism
  values admission vs holdout as story track; TTS voices disjoint.
- Reconstruction artefacts (tick/zizz/echo): tick/zizz channels
  priced by ablation; echo ineligible; artefact-only naming
  (identity flips under gain/padding stability probe >5%) fails
  stability bar carried from story track.
- Class/vocabulary selection informed by shadow v0 failures
  (dog/cat untested, voice missed 3/3): counted researcher
  degree of freedom in manifest.

### 11.7 Runtime / data burden
Owner-free: corpora downloaded by programme, licences checked,
no owner hunting/labelling; owner only ear package + seed.
Runtime arithmetic in manifest from seed-22 actuals
(0.82 s/case producer) × added identity/words cases + NPC
reconstruction + shadow inference; checkpoint/resume carried.
If arithmetic exceeds 4 h cap, manifest must either raise cap
as labelled owner decision or split identity/words into a
sequenced second programme under same card — never shrink
denominators, drop OOV, or drop arms to fit. Download size/
licence list in manifest; no corpus audio committed to repo.

### 11.8 Owner decisions added
D3 identity class list (recommended 8 above / amend).
D4 words vocabulary + language (recommended 10 English commands
real corpus / Bangla synthetic-only bound / amend).
D5 verdict rule (all-real-tracks pass required / separate
verdicts only). D1/D2 unchanged: confirm card v2 → manifest
only → hash → owner seed → separate implement-and-run.

### 11.9 Failure meaning (pre-committed)
Identity synthetic pass + real fail ⇒ generator-class naming only,
real identity still UNKNOWN, next = real-data teaching card.
Words synthetic pass + real fail ⇒ TTS-voice naming only, speaker
generalization bound. OOV false-accept fail ⇒ closed-set forced
naming, UNKNOWN mechanism unearned, identity/words stay UNKNOWN
in product. Shadow beats mini ⇒ contamination or mini capacity
bound named, no identity claim. Story pass + identity/words fail
⇒ story candidate only, D2 story-only posture restored until
fresh identity card. All fail on harder material ⇒ sensor/
reconstruction bound, not threshold round.

## 12. V2 stress-test must-changes amended (see stress file v2)
M13 verdict vector + no-rescue + overall-pass rule frozen pre-draw.
M14 source/speaker/session disjointness + near-duplicate screen;
leakage STOP rule.
M15 OOV strata mandatory identity + words; false-accept bars;
closed-set forced naming prohibited (UNKNOWN always available).
M16 synthetic animal-like/TTS strata never claim real identity/
words; separate verdicts.
M17 shadow/ASR contamination: comparator only, margin priced,
never proof; corpus licence/provenance per clip, private-only
where licence requires, nothing redistributed.
M18 reconstruction-only input enforced by hash/refusal tests
(renamed-original, tampered-B, shuffled-label refusals carried
from shadow fix); artefact stability probe identity/words.
M19 per-class/per-word floors + macro bars; class imbalance
prior-correction; UNKNOWN caps beside accuracy (abstention gaming
priced 1-for-1 as story M1).
M20 runtime/data arithmetic honest vs 4 h cap; split-programme
branch pre-committed; owner burden listening-only.
M21 ear identity/words owner-names-first, sealed truth, separate
from story ear; ear cannot rescue machine verdict.
M22 D2 supersession scope table in manifest (taught only);
untaught identity claim = zero-tolerance failure.

## 13. V3 amendment — music identity + song words (owner-ordered)

Owner chose "Music identity + song words" over animals/daily-life
classes and spoken-command vocabulary. §13 supersedes §11.2 class
list, §11.3 vocabulary, and owner decisions D3/D4. Everything else
in §11–§12 stands: verdict vector, no rescue, reconstruction-only
input, OOV UNKNOWN, disjointness, contamination/licence bounds,
ear owner-names-first, D2 supersession taught-only.

### 13.1 Music identity track (taught classes)
Taught classes frozen in manifest, recommended 8: piano, guitar,
violin, flute, drums/percussion, bass, synth/keyboard, human
singing voice. Owner may swap a class before manifest hash;
after hash = amendment + rehash + new seed. Untaught instruments
(e.g. trumpet, cello, harmonium, tabla if untaught) and non-music
sounds are OOV: correct answer UNKNOWN-identity.
Strata, judged separately, none rescues another:
(a) Synthetic/rendered: MIDI/sample-rendered instruments and
synthesized singing-like voice, disjoint sample libraries/voices
across splits. Pass claims rendered-class naming only.
(b) Real solo: labelled real solo instrument/singing clips.
(c) Real mixture: two-to-four-body music mixtures. Output is a
presence set of taught classes (multi-label), not one forced
winner. Mixture ownership bound explicit: naming which taught
instruments are present does NOT establish which notes, melody,
rhythm, or emotion belong to which instrument; ownership stays
UNKNOWN unless a future separation programme earns it.
Disjointness: train/admission/holdout disjoint by performer,
song/composition, recording session/source, and instrument
instance where metadata allows (UNKNOWN metadata named, never
assumed disjoint). Same song in another mix/stem/key/tempo across
splits = leakage. Near-duplicate audio fingerprint + melody/
chroma fingerprint screen across splits and burned registry;
leakage post-draw = STOP that track, holdout unspent if unscored.
Input: TinyTunes channels + NPC reconstruction B only, never
original. Arms: music-identity mini (logistic + small MLP,
known-truth train only), YAMNet/music-tagging shadow on B
(contamination labelled, comparator never proof), story-only
UNKNOWN baseline, channels-only vs B-embedding ablation,
solo-trained vs mixture-trained ablation. Tick/zizz priced;
echo ineligible. Output INFERRED with calibrated confidence +
conformal weak-UNKNOWN; mixture presence probabilities calibrated
per class disjointly.
Sizes frozen in manifest, recommended: train 1600 solo
(200/class) + 800 mixtures, admission 256 solo + 128 mixtures,
holdout 256 solo + 128 mixtures sealed, OOV strata separate.
Denominators never shrink; excluded = scored misses.
Bars (NEW, labelled): admission locks solo macro ≥70%,
per-class ≥50%, mixture presence macro-F1 ≥0.55, OOV false-accept
≤15%, UNKNOWN ≤35%. Holdout bars solo macro ≥75% real / ≥80%
rendered, per-class ≥60% real, mixture macro-F1 ≥0.65 with
per-class F1 ≥0.50, OOV false-accept ≤10%, UNKNOWN ≤30%,
high-confidence (≥0.8) wrong identity ≤5% of named, gap ≥0.10,
ECE ≤0.08, gain/padding stability flips ≤5%. Mini must beat
shadow comparator direction on admission and +16-equivalent
margin on holdout solo, or shadow/contamination bound is the
finding and mini music-identity claim fails.

### 13.2 Song words track (taught sung vocabulary)
Closed sung vocabulary frozen in manifest, recommended 10 sung
words/phrases, language owner decision D4′ (§13.5): English,
Bangla, or split English+Bangla strata judged separately.
Recommended English set: love, night, heart, light, home, river,
sky, dream, song, forever. Recommended Bangla set (transliteration
frozen with script in manifest): bhalobasa, raat, hridoy, alo,
ghar, nodi, akash, shopno, gaan, chirodin. Final list is owner's;
swapping after hash = amendment + rehash + new seed.
Copyright bound: training/eval phrases are original, traditional/
public-domain, or licence-cleared corpus material only. No
copyrighted lyric text is reproduced in card, manifest, repo, or
reports; corpus clips stay private where licence requires, hashes
+ metadata only in manifest, nothing redistributed. A familiar
commercial song is never a training shortcut or ear-package item
unless licence/provenance is cleared and frozen pre-seed.
Strata, judged separately, none rescues another:
(a) Synthetic sung: TTS/singing-synthesis taught words, voices
and melodies disjoint across splits; synthetic claim only.
(b) Real sung solo: labelled real singing, a cappella.
(c) Real sung accompanied: singing over taught/untaught
accompaniment; accompaniment identity reported beside word
verdict, word truth independent of instrument naming.
(d) Spoken control: same taught words spoken, diagnostic only;
spoken pass never rescues sung fail (singing stretches vowels,
pitch, timing — different mechanism).
Disjointness: singers, songs/compositions, and melodies disjoint
train/admission/holdout; same singer humming another take, same
melody with new words, or same song another recording across
splits = leakage STOP. Accent/sex/age/register strata reported
where metadata exists, UNKNOWN where not. Bangla real-sung corpus
scarcity named: if licence-cleared real Bangla sung material
cannot fill frozen sizes owner-free, Bangla real stratum is
NOT ESTABLISHED and only synthetic Bangla may run, labelled
synthetic — denominators never filled with English or TTS
pretending real.
Input: TinyTunes channels + NPC B only. No original audio, no
pretrained ASR/lyrics model in candidate. ASR/shadow comparator
arm allowed, contamination labelled (pretrained ASR may know
songs/languages broadly), never proof. Output taught word/phrase
or UNKNOWN-word. OOV: untaught sung words, humming without words,
instrumental, spoken untaught words, silence/noise at frozen
fraction; correct UNKNOWN-word. Closed vocabulary naming is not
lyrics transcription, not language understanding, not singer
identification (who stays UNKNOWN).
Sizes recommended per language stratum: train 1000 (100/word),
admission 320, holdout 320 sealed, OOV separate, accompanied
stratum counted separately inside admission/holdout.
Bars (NEW, labelled): admission locks sung-solo accuracy ≥65%,
per-word ≥45%, OOV false-accept ≤15%, UNKNOWN ≤40%. Holdout bars
sung-solo ≥70% real / ≥80% synthetic, accompanied ≥60% real,
per-word ≥55% real sung-solo, OOV false-accept ≤10%,
UNKNOWN ≤35%, high-confidence word misses ≤5% of named,
gap ≥0.10, ECE ≤0.08, stability flips ≤5%. Mini must beat ASR
comparator direction on admission and +16-equivalent margin on
holdout, or ASR/contamination bound is the finding.

### 13.3 Verdict vector v3, no rescue
Verdict = (story, music-identity-rendered, music-identity-real-
solo, music-identity-mixture, song-words-synthetic, song-words-
real-sung-solo, song-words-accompanied) each PASS/STOP/FAIL.
Spoken control and phoneme diagnostics never enter verdict.
Overall harder-exam pass requires story PASS + music-identity-
real-solo PASS + song-words-real-sung-solo PASS; mixture and
accompanied are named sub-verdicts owner may promote to required
at D5′ before manifest, never after results. Admission lock
stops that track holdout-unspent; other tracks continue only
under frozen independence check (§11.4).

### 13.4 Ear, runtime, failure meaning
Ear package separate: 24 cases (12 music identity incl. mixtures,
12 song words incl. accompanied), playable MP3 A/B 101% + limiter
no EQ, owner names instruments/words in own words BEFORE reveal,
truth sealed, agreement bar frozen in manifest (recommended
≥18/24). Owner burden listening only; no song hunting/labelling.
Runtime arithmetic in manifest from seed-22 actuals × added
music/words cases + NPC + shadow/ASR inference vs 4 h cap;
split-programme branch pre-committed (§11.7), never shrink
denominators/OOV/arms. Corpus download size + licence per source
in manifest; no corpus audio/lyrics committed to repo.
Failure meaning pre-committed: rendered pass + real fail ⇒
sample-library naming only. Solo pass + mixture fail ⇒ presence/
separation bound, ownership UNKNOWN stands. Sung-solo pass +
accompanied fail ⇒ accompaniment masking bound, next separation
ministry not word tweak. Spoken pass + sung fail ⇒ singing
mechanism bound. OOV fail ⇒ forced naming, identity/words stay
UNKNOWN in product. Shadow/ASR beats mini ⇒ contamination or
capacity bound named, no claim. Story pass + music/words fail ⇒
story candidate only, D2 posture restored for identity/words.

### 13.5 Owner decisions v3
D3′ music class list (recommended 8 §13.1 / amend).
D4′ song-words language + list (English / Bangla / split strata;
recommended lists §13.2 / amend).
D5′ verdict rule (mixture+accompanied required or sub-verdicts).
D1/D2 unchanged: confirm card v3 → manifest only → hash →
owner seed → separate implement-and-run.

## 14. V3 stress-test must-changes amended (see stress file v3)
M23 music classes taught-only; untaught instrument OOV UNKNOWN,
zero-tolerance untaught claim.
M24 mixture presence multi-label + ownership UNKNOWN bound;
solo/mixture separate verdicts.
M25 performer/song/session/instrument-instance disjointness +
audio/melody fingerprint leakage STOP.
M26 sung vs spoken separate; spoken never rescues sung;
accompanied separate stratum.
M27 singer/song/melody disjointness; same-melody/same-song
variants are leakage.
M28 lyrics copyright: original/public-domain/licence-cleared
only, no lyric reproduction/redistribution, hashes only.
M29 Bangla real-sung scarcity: NOT ESTABLISHED branch, synthetic
never fills real denominators.
M30 shadow/ASR contamination comparator-only, margin priced.
M31 per-class/per-word floors + mixture F1 floors + abstention
pricing; UNKNOWN caps beside accuracy.
M32 runtime/licence arithmetic vs cap, split branch, owner
burden listening-only; ear owner-names-first separate.
