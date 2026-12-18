# TinyTunes Mini AI — symbolic laws + mini AI hybrid card v2 (CARD ONLY)

Date: 2026-12-16. Supersedes v1 architecture section only by owner
ruling D1: **symbolic laws + mini AI hybrid** (owner chose amend
architecture, then hybrid, 2026-12-16). All other v1 bounds stand.
Owner reasoning preserved: many would use an AI API; we build our own
mini AI because the narrow job can outperform generic small models;
fit the AI decision. Shadow law: **shadow follows body, shadow cannot
move body.** Fix order done first (`FIX-REPORT.md`). Nothing here is
authorized until owner confirms v2 (D3). No building, no training, no
repo/run9 change, no seed/draw/holdout, no CORA under this card alone.

## The narrow job, split in two (one decision, two kinds of work)

Given one case's TinyTunes outputs, propose story family (16) or
UNKNOWN, plus identity proposal (dog/cat-type) or UNKNOWN-identity,
each with calibrated confidence. The hybrid splits the job by what
each part can honestly do:

- **Laws strike the impossible.** Symbolic laws veto stories the
  physics forbids. Laws never name, never rank, never emit confidence.
- **Mini AI fits the decision inside what laws allow.** It learns how
  defining evidence combines among law-allowed stories only. It
  cannot resurrect a struck story at any confidence.
- **Body still decides.** Min-gate jurisdiction + UNKNOWN arbiter win
  every disagreement; owner ear is final. Shadow/mini/laws propose
  and strike; none moves the body. Promotion gate unchanged (§8).

Why hybrid, in evidence: one law genuinely worked without tuning —
one-body-one-resonance forbade bark→layered in both fresh bark cases
where the weighted namer missed at 0.74/0.93 (`SHADOW-REPORT.md`).
Formant-movement and independence sensors are real on disjoint
calibration (voice 0.64 vs static hum 0.00; layered/two-trains 1.00
vs single bark 0.00, single bass 0.07; `STACK-DESIGN.md`). And rules
alone cannot name dog/cat identity never taught, while a generic
taught model answered Music 8/24 and hallucinated identity 4/24 on
synthetic reconstructions (shadow v0; v1 fix: hallucinations 2/24,
UNKNOWN accounting 20/24). Laws bound the space; mini fits inside it.

## Excluded v1 accounting (killed, not resurrected)

Symbolic v1 failed falsification (8/24, 3/6, 42/96 vs weighted
18/24, 6/6, 85/96) and is bounded/killed. Excluded by name, with
evidence, from this hybrid:

- **Boolean atoms** — did not fire on real material (stable-machine,
  sweep, continuous-bed conditions). Laws here consume graded,
  temporal, uncertain channels; missing measurement = UNKNOWN,
  never zero, never a veto witness.
- **Residue-as-evidence** — lower residue meant a broad template
  absorbed atoms, not that the right cause was found. Residue may be
  *reported* as UNKNOWN mass; it never scores, ranks, or admits.
- **Law-strain / consistency confidence** — v1 mean ≈0.84 while often
  wrong; uncalibrated. Confidence here is NLL-calibrated probability
  or it is not printed as a number.
- **Voice-absorbs-all** — pitched+formant/event permission let voice
  absorb percussive/sparse/noise/tonal. Here voice is a jurisdiction
  with a breath/phrase/formant-movement obligation (Law C), and
  generic/resemblance labels never vote for story (H2-02/13 fix).
- **Co-occurrence legality for layered** — tonal+bass+bed co-occur in
  drums/motors; layered needs positive independence evidence (Law B).
- **Whole-file collapse** — laws judge windowed/temporal channels
  with support fractions, not one whole-file average.

## Order of operations (fixed; no step resurrects a struck story)

1. **Jurisdiction** — which family question is being asked; defining
   channels for that jurisdiction must be present or UNKNOWN.
2. **Law veto** — each admitted law with a measured witness strikes
   its forbidden stories. Law with UNKNOWN witness is silent: absence
   of measurement is not evidence of absence, and never vetoes.
3. **Mini decision** — mini scores only the law-allowed set.
4. **Min-gate / UNKNOWN arbiter** — defining-evidence gates, UNKNOWN
   caps, artefact demotion; UNKNOWN wins ties and conflicts.
5. **Ear** — owner names first in own words, then narration reveal;
   ear verdict is final and separate from bars/naming.

Conflict handling: laws only strike, so laws cannot contradict by
naming; their strikes union. If strikes empty the allowed set, output
is UNKNOWN with laws named — that is information, not a forced winner.
If laws are silent (witnesses UNKNOWN), mini decides inside the full
jurisdiction set but confidence is capped by obligation coverage
(§5) and the silence is reported. No law exception lists: a law that
needs per-case exceptions is revised by new version or removed.

## Laws layer

Budget cap: **≤8 admitted laws** (new labelled cap; stack design
proposed ≤4 vetoes for the stack — hybrid allows up to 8 candidates
but admission is per law and unadmitted laws are disabled, so the
*active* set must still earn each place). A new law enters only by
admission (§4) and, at cap, only by displacing a weaker law.
Each law: mechanism → forbidden story → witness obligation →
refuting counterexample. A law that cannot state its refuter is
narration and is cut. Burned cases may illustrate a law; they may
never set its parameters. Anchors/thresholds derive from physical
definition or disjoint calibration named in the manifest, hashed
before seed.

Evidence status: **proven candidate** = worked untuned on named
cases, generality still unproven; **candidate** = mechanism +
sensor evidence, untested as veto on fresh pairs; **bound** =
reported channel only, may not veto or train until validated.

| Law | Mechanism → forbids | Jurisdiction / witness | Status |
|---|---|---|---|
| A. One body, one resonance | One body's partials share one excitation envelope → forbids splitting one coherent decaying resonance into two sustained layers (bark→layered) | Layered/single-body; envelope coherence + independence absent | **Proven candidate** (both fresh bark cases, weighted missed 0.74/0.93) |
| B. Layered needs independence | Two causes leave two fingerprints → forbids layered without positive independence (separate onsets, decorrelated envelopes, separate tracks, async stops); forbids single-source where independence is strong and one body cannot produce it | Layered/single-body; independence channels (calibration 1.00 vs 0.00/0.07) | Candidate (sensor real, veto untested fresh) |
| C. Voice needs breath and phrase | Voice-like body is breath-excited: formants move, phrases group with breath gaps, pitch controlled not cycle-locked → forbids voice for stable cycle-locked formant-static hum (machine→voice) | Voice/machine/pad; formant-movement track (calibration 0.64 vs 0.00), phrase envelope, breath noise | Candidate; voice missed 3/3 in shadow, root UNKNOWN — admission hypothesis, not assumed fix (v1 stress M6) |
| D. Machine cycle stability | Rotational/electrical excitation is periodic/stable stricter than biological repetition → forbids machine for irregular phrase-grouped trains | Machine/voice/percussive; cycle stability, jitter, hum partial stability | Candidate (v1 atom failed to fire; graded witness required) |
| E. Bed taxonomy | Padding ≠ scene silence ≠ event bed: digital silence is artefact, continuous bed is a source → forbids sparse-in-silence where bed is padding or event bed measured under events; forbids noise-bed where bed absent and events isolated | Sparse/noise-bed/padded surfaces; bed level/continuity/spectrum, padding spans (run9 detector) | Candidate (v1 forbade corpus padding→sparse, failed fresh padded 7/8 on atom firing) |
| F. Trajectory vs strike | Continuous sweep/sustain and discrete strikes are different actions → forbids percussive where trajectory continuity strong and strike atoms weak (chirp→percussive), any band | Percussive/stepped/swept/tonal; pitch-track continuity, attack sharpness | Candidate (v1 refusal failed; trajectory sensor weak, sensor-first) |
| G. Bass body joint evidence | Pitched bass-rhythmic needs low pitched partials + rhythm + low flatness jointly → forbids bass where any leg measured absent; common evidence cannot compensate a missing leg | Bass/machine/percussive; low partials, onset rhythm, spectral flatness | Candidate (run9 gate defining-evidence rule; unproven until admission) |
| H. Artefact ≠ identity | Reconstruction tick/zizz are real sound to a waveform model but are not source identity → identity proposal demoted/abstain at declared artefact anchors; story may still be named | Identity proposals; tick/zizz artefact channels (fix-validated synthetic probes; ear13 demoted) | Candidate for tick/zizz; **echo bound** — detector unvalidated (clean pad 1.0 > planted echo 0.75), echo channel reported only, excluded from veto/demotion/training until validated |

Not admitted as laws in v2 (bound/report only): space consistency
(SPACE may stay UNKNOWN, never spent), continuity-over-time label-flip
accounting, excitation/decay accounting beyond Laws A–H witnesses,
residue (report only). Each needs its own sensor evidence + admission
before it may strike anything.

## Law admission and ablation (per law, no exceptions)

Admission, on calibration/admission material under the fresh
manifest, forbidden/legal pairs per law (target story + legal
neighbour, so forbidding everything cannot pass): law must
(a) refuse forbidden target at pre-stated rate, (b) keep legal
neighbour at pre-stated rate, (c) improve its jurisdiction score
over hybrid-without-that-law, (d) not degrade any other jurisdiction
beyond pre-stated slack. Rates frozen in manifest before seed
(new labelled bars, §6). A law failing admission is disabled for
the holdout run — reported, not tuned on admission and re-claimed.
Ablation: removing each admitted law must worsen its jurisdiction
by a pre-stated margin on the same scored material, reported per
law; a law whose removal changes nothing is decoration and leaves.
Law false-veto rate (legal neighbour struck) is reported beside
every refusal rate; refusal without legal-keep is not evidence.

## Mini AI layer (fits decision inside law-allowed set only)

Architecture retained from v1 with reason: **A. multinomial logistic
floor** (inspectable coefficients, honest baseline) + **B. small MLP
candidate** (1 hidden layer ≤128; run9 learned-filter precedent,
numeric budget frozen pre-draw). C. gradient-boosted trees deferred:
strong tabular but calibration smoothness + library/licence cost not
justified before A/B admission shows tabular-interaction need.
Selection by numeric rule frozen in manifest (admission story +
high-confidence misses), never by holdout; admission-overfit bound
stated in report. Size ≤5 MB weights, CPU inference ≤0.5 s/case
incl. shadow embedding, deterministic seed from manifest hash +
owner seed, double-run determinism check.

Inputs allowed (all TinyTunes-derived): displacement channels (flow,
onset, independence, balance v2 + coverage, surface estimate,
padding spans), connections fields incl. formant track, gate
scores/vetoes, law strike/silence record per law (which laws fired,
which were silent — as jurisdiction facts, not as confidence),
shadow embedding + mapped label-group features from NPC
reconstruction only (mean+max+patch-fraction, churn as uncertainty),
artefact tick/zizz channels, loudness-normalised shadow input with
original loudness as separate channel, padding declared, declared
input contract (NPC wav preferred — bound: no NPC wav for the 24
regression cases, transcode agreement only), hash-verified recon,
validated label map with hash in every output.
**Echo channel excluded from inputs** until a validated detector
exists (fix bound). Voice shadow labels supporting-only; body
formant/independence carries voice jurisdiction (H2-11 bound,
voice still missed 3/3 honestly).

Forbidden: original raw audio, comparator labels, truth-derived
features, per-patch shadow labels as targets, raw Music/generic
score as story vote, raw sigmoid as confidence, law-strain/residue
as features, any burned holdout as training data, ESC-50
redistribution (private only). Embedding artefact-leak guard (v1
stress M1): mini-without-embedding reported beside mini-with; if
embedding carries story gain but artefact probes fail, embedding
is excluded.

Training answers — known truth only: synthetic generator truth
(calibration split), owner A/B difference verdicts + owner-names-first
labels only (narration-agree taps never answers, v1 stress M2),
burned cases as known regression only (never training, never
tuning). Calibration / admission / holdout disjoint under a **fresh
manifest hashed and owner-approved before owner seed**; seed
plain-why: owner's number after hash so draw cannot be chosen to
suit method; no seed luckier; searching for passing seed destroys
proof. Excluded cases scored as misses; denominators never shrink.
Channel + law admission by rules frozen pre-draw (H2-12 bound:
training waits fresh manifest separation; run9 admission evidence
gates which body channels mini/laws may use). Artefact augmentation
as declared in fix report (planted tick/zizz graded levels on
calibration reconstructions, identity target unchanged) — design
only until D3 confirms.

Calibration + identity: single global NLL temperature on calibration
only (machinery built, **not fitted** — T placeholder,
confidence=None until calibration split; fitting on regression
cases would manufacture calibration). Cap 0.89 unless owner rules
otherwise; obligation-coverage cap when law witnesses silent.
Three-way identity/resemblance/generic-abstain accounting frozen
(label-mapping.json: generic 20, resemblance 31, voice-supporting
22, identity 448/521); generic-only = abstain. Dog/cat identity
needs known real clips path (D2): owner clips known source,
reconstruction-only, bars frozen first; AudioSet contamination
bound — public-corpus-like pass earns resemblance only, fresh
owner-recorded sounds for any blind identity claim. Identity always
INFERRED, never OBSERVED. Loudness-normalisation side effect bound:
it created 2 identity hallucinations (ear7/mice4) while demotion
removed 2; net 4/24→2/24, threshold not refitted — hallucination
cap (§6) judges the trade on fresh material.

## Bars pre-stated (fresh holdout, all must pass; no rescue between bars)

Carried unchanged from v1 card / run8–9 moderately-harder set:
1. Story ≥320/512, per-family ≥15/32, per-surface ≥80/128.
2. Hard pairs bark ≥15/32 and bass ≥15/32 separately; admission
   locks bark/bass ≥8/16, padded-codec ≥40/64 or stop unspent.
3. UNKNOWN ≤64/512, ≤6/32 per family (incl. empty-allowed-set
   UNKNOWNs — laws may not buy story score with abstention flood).
4. Confidence gap ≥0.12; high-confidence (≥0.8) misses ≤10; zero
   ≥0.9 misses; zero identity claims as OBSERVED.
5. Identity hallucination ≤5% of proposals on synthetic-abstract
   cases; generic-only counts as abstain.
6. Gain/padding stability: ±6 dB and silence-append probes change
   ≤5% of proposals.
7. Ear narration ≥13.0/16, owner names first, UNKNOWN ≤0.5 credit.
New labelled hybrid bars (values frozen in manifest before seed):
8. Per admitted law: forbidden-target refusal and legal-neighbour
   keep each ≥ pre-stated rate on its admission pairs; false-veto
   rate reported; no law admitted on refusal alone.
9. Hybrid beats **each** ablation arm separately on story by
   pre-stated margin (estimate ≥+32/512 vs rules/YAMNet carried
   from v1; vs laws-only and mini-only margins frozen in manifest):
   (i) rules-only run9 gate, (ii) YAMNet shadow v1, (iii) laws-only
   (laws + rules gate, no mini), (iv) mini-only (mini + min-gate,
   no law vetoes). Neither comparator nor arm rescues another;
   admission must show direction vs all arms or stop unspent
   (v1 stress M5 extended). This is the complexity-earning test:
   if laws-only or mini-only matches hybrid, hybrid complexity is
   not earned and the simpler arm is the honest candidate.
10. Per-law ablation worsening ≥ pre-stated margin in its
    jurisdiction; per-channel-group ablation likewise (embedding
    arm included). Decoration leaves.
Attainability bound stated: bark +13/32, bass +6/32, padded-codec
+13/128 over run8, high-confidence misses 86→≤10 with UNKNOWN slack
22 — hybrid does not relax the hardest joint constraint; admission
locks exist to stop before spending holdout on an unmoved mechanism.
Probe stops keep holdout unspent. Hunt-fix regression failure =
stop and report; no body/run9 behaviour change without new owner
ruling (v1 stress M4).

## Failure meaning, attribution, effort, rollback, promotion

Failure attribution by ablation arms, pre-stated so failure teaches:
- Laws-only ≈ hybrid > mini-only → laws carry it; mini complexity
  unearned, bound mini out, keep veto layer candidate.
- Mini-only ≈ hybrid > laws-only → laws decoration or witnesses too
  weak; laws bound to proven-candidate A only or removed.
- Hybrid > both but bars fail → decision fitting improved, evidence
  still insufficient at edges; bound failing families UNKNOWN
  jurisdiction or add sensor connections. Not another threshold
  round, not API rental by default.
- Hybrid < either arm → interaction defect (laws strike legal
  neighbours mini needed, or mini learns around strikes); named
  mechanism hunt before any new version.
- Per-law: refusal high + legal-keep low = law too broad (voice-
  absorbs-all shape in reverse); refusal low = witness does not fire
  (boolean-atom failure shape). Either bounds that law, not the set.
Effort estimate only: manifest session + law admission pairs build
+ training/admission machine <1 h + ear ~30 min; law witness
channels mostly exist (fix + connections), Law F trajectory sensor
is the named risk. Rollback: delete shadow-ai mini/hybrid directory;
body byte-identical. Promotion into gate only after bars pass on
fresh holdout, owner reviews disagreement + law-strike log, owner
rules promotion in own words. Pass earns candidate status, not
blind/real/CORA claim. Shadow still cannot move body.

## Decisions for owner

D1 architecture: **ruled hybrid** (this v2). D2 **ruled story-only
first, identity later** (2026-12-16). Laws list **amended by owner
ruling 2026-12-16: all candidate laws enter admission, admission
decides** (binding amendment at end of card). D3 confirm v2 card as
amended (authorizes manifest build only, stops at manifest hash for
owner approve + seed) / amend / stop. Run9 manifest ruling still
separately pending; hybrid does not change it.

## Amendment + stress disposition log

v2 amendment (owner D1 hybrid): laws layer §§, order of operations,
excluded-v1 list, ablation arms (iii)/(iv) and bars 8–10 added;
v1 stress amendments M1–M6/S1–S2 retained in text above.
v2 stress test: **36/60 CONFIRM WITH AMENDMENTS**
(`MINI-AI-CARD-V2-STRESS-TEST.md`, sha256 `5f9b938c…`), below v1
42/60 because law layer was unpriced. All must-changes V2-M1..M12
and should-changes V2-S1..S5 amended below as binding overrides;
where below conflicts with earlier v2 text, below wins.

## V2 stress amendments (binding; disposition V2-M1..M12, V2-S1..S5)

**V2-M1 Active law cap.** Candidates ≤8, *admitted active* story
laws ≤4 (stack budget restored). Displacement at active cap.
Mirrored pairs A/B and C/D count as one slot unless each proves
non-redundant gain with the other present on admission material.

**V2-M2 Veto-only enforcement.** Law B second clause (forbid
single-source where independence strong) is struck from the law:
naming-by-elimination is not a veto. Law G is reclassified as the
run9 min-gate defining-evidence rule, not a law, and does not
consume law budget or claim law admission credit. Law H moves to
identity: own admission definition (identity-bearing vs
artefact-only pairs) or bound/report-only until D2 identity branch.
Any strike leaving a single legal story in jurisdiction is logged
as naming-by-elimination with rate reported.

**V2-M3 Admission numbers in card.** Per law, admission pairs
n=64 (32 forbidden-target + 32 legal, hardest/failure-neighbourhood
legal cases, boundary ranges disjoint from calibration). Refusal
≥24/32, legal-keep ≥28/32 measured across all legal stories in
jurisdiction (not neighbour only), other-jurisdiction degradation
slack ≤2/32, strike breadth mean ≤2.0 stories struck/case in
jurisdiction, per-law ablation margin floor ≥4 jurisdiction cases.
Manifest may tighten, never loosen. Forbid-everything-but-neighbour
fails legal-keep + breadth by construction.

**V2-M4 No strike-record leak.** Law strike/silence record and gate
vetoes are report-only (strike log), removed from mini inputs.
Training is masked to law-allowed set; calibration fitted
post-masking on final admitted law set. Mini-with-record variant is
forbidden unless a future card pre-states the leak ablation.

**V2-M5 Arms frozen.** Mini-only = retrained without law vetoes and
without strike record, same material/budget. Laws-only = admitted
laws + run9 rules gate, no mini. Rules-only = run9 gate as
admitted (if run9 admission/manifest ruling has not produced an
admitted gate, that arm is reported NOT ESTABLISHED and hybrid
cannot claim beating it). YAMNet story score = v1 shadow mapped
family proposal or abstain-as-miss, denominator 512. Margin floors
in card: hybrid ≥ laws-only +16/512 and ≥ mini-only +16/512;
≥ rules-only +32/512 and ≥ YAMNet +32/512 (estimate label kept);
discordant-pair counts reported beside every margin; margins never
set after admission direction seen. Per-law ablation =
inference-masking of that law (mini not retrained), stated choice;
admission criterion (c) and ablation are reported as one test, not
two independent evidences.

**V2-M6 Truth-struck / empty-set / jurisdiction bars (new labelled
bars).** Admission stop: truth-struck >3/64 pairs for any law, or
empty-allowed-set >2/64, stops that law (disabled). Holdout:
truth-struck ≤25/512 overall and ≤3/32 per family; empty set
≤16/512 and ≤2/32 per family; union false-veto rate reported;
jurisdiction-error (truth outside jurisdiction set) ≤16/512
reported with bound. UNKNOWN caps remain beside these, not instead.

**V2-M7 Confidence contract.** Applicable law = law whose
jurisdiction includes the case family question; silent = applicable
but witness UNKNOWN; not-applicable excluded from denominator.
Coverage = measured applicable witnesses / applicable laws (1.0 if
none applicable, reported). Confidence cap = 0.55 + 0.34×coverage
(max 0.89). Story and identity heads have separate NLL temperatures.
Confidence gap denominator = non-UNKNOWN proposals only, UNKNOWN
rate reported beside gap. Zero ≥0.9 misses bar deleted as vacuous
under 0.89 cap; high-confidence (≥0.8) misses ≤10 stands.

**V2-M8 Identity denominator + D2 gating.** If D2 identity branch:
bar 5 requires ≥32 identity proposals on identity-bearing material
and identity recall ≥50% there, else identity claim fails (not
vacuous pass); hallucination ≤5% of proposals stands. If D2
story-only: bar 5 and Law H suspended, identity output forced
UNKNOWN-identity. Identity proposals pass artefact demotion +
min-gate in order of operations, no exemption. Echo-in-embedding
bound: excluding echo channel does not exclude echo from waveform
embedding; artefact probes must include planted-echo cases and
embedding exclusion rule (M1) applies to echo probe failure too.

**V2-M9 Selection-overfit bound.** Admission material split in two
disjoint halves: law admission on half 1, architecture + channel
selection on half 2; selection decisions counted and reported.
Failed lock burns admission material for selection: no
amend-and-redraw under same manifest; reuse only as known
regression, new selection needs new manifest + owner ruling.

**V2-M10 Effort/dependency honesty.** Re-estimate: 2–3 build
sessions (law witnesses C/D/F, pair builds, 4 arms, per-law +
per-channel ablations) + manifest session + machine <2 h + ear
~30 min. Estimate only. Run9 dependency branch: if run9 admission
fails or manifest ruling stalls, hybrid training stops at manifest
gate and reports; channels not admitted by run9 are excluded by
rule, not substituted. Embedding dimension, MLP parameter count,
and training-case count must be stated in manifest; MLP hidden
≤128 and parameters ≤ training cases/4 or architecture B is
disallowed by rule.

**V2-M11 Attribution completion.** "≈" = within 8/512 story cases.
Strike rate, silence rate, truth-struck rate reported beside every
attribution. Added rows: all arms fail locks → no holdout spend,
bound mechanism; laws mostly silent → witness bound, not law
decoration verdict; jurisdiction-error dominant → jurisdiction
design defect, laws/mini not judged; story pass + identity/ear
fail (or reverse) → claims split, no rescue across quantities.
No promotion from any failed-bars arm without new owner ruling.

**V2-M12 D2/D3 sequence.** D2 decided before or inside D3, scope
stated per branch above. D3 confirm authorizes **manifest build
only**, stopping at hash for owner approve + seed; admission/
training authorization is the explicit next step after hash
approval + seed. Seed-draw mapping stated in manifest: one owner
seed after hash draws calibration/admission/holdout disjoint
splits by hashed sub-seeds named in manifest; no other draw.

**V2-S1** Sensor evidence: formant 0.64 vs 0.00 and independence
1.00 vs 0.00/0.07 are calibration point values; n/spread not in
card sources = UNKNOWN, must be stated in manifest or sensors
re-measured on calibration split. Law A labelled n=2, and in both
cases symbolic still named voice wrongly (0.95/0.86): law forbade
wrong answer, did not produce right one; mini can make same voice
error inside allowed set — voice family floor judges it.
**V2-S2** Residue-as-UNKNOWN-mass deleted; residue not computed,
not reported as quantity, barred from ranking/arbiter/inputs.
**V2-S3** Ear cases: one per family drawn under manifest; narration
generated by system under test is circularity-bound — ear bar
judges narration-vs-owner-hearing agreement only, never story truth.
**V2-S4** Gain/padding stability denominator: story proposals and
identity proposals separately, each ≤5% changed.
**V2-S5** All laws fail admission → hybrid claim withdrawn, stop,
holdout not spent as mini-only under this card; mini-only path
needs its own owner ruling/card.

## Owner laws amendment 2026-12-16 (binding; admission decides)

Owner ruling: **all candidate laws, admission decides.** No law is
pre-selected active by the assistant, and no law's evidence label
buys priority: Law A's "proven candidate" status (n=2) earns no
slot, margin bonus, or tie-break. Law G remains a run9 min-gate
rule, not a law (V2-M2), and does not enter law admission.

**Who enters.** Story Laws A–F all enter law admission on the
fresh-manifest admission material (half 1, V2-M9). Law H
(artefact ≠ identity, tick/zizz) enters the admission registry,
but under D2 story-only its admission run is deferred until the
identity branch opens; until then H is bound/report-only, consumes
no story-law cap slot, and identity output stays forced
UNKNOWN-identity (V2-M8). **Echo is ineligible for admission**:
the current echo detector is unvalidated (clean pad scores above
planted echo, `FIX-REPORT.md`), so no admission result on this
detector can admit echo to veto, demotion, training, or mini
inputs. Echo admission requires a future validated detector under
its own card amendment; the echo-in-embedding probe bound (V2-M8)
stands meanwhile.

**Eligibility (all must hold; manifest may tighten, never loosen).**
Pooled V2-M3/V2-M6 bars unchanged: n=64 pairs (32 forbidden +
32 legal), refusal ≥24/32, legal-keep ≥28/32 across all legal
stories in jurisdiction, other-jurisdiction degradation ≤2/32,
strike breadth mean ≤2.0, per-law ablation margin ≥4 jurisdiction
cases, truth-struck ≤3/64, empty-allowed-set ≤2/64. Added by this
amendment (multiple-comparison guard, see stress-check below):
admission pairs are pre-split in the manifest into two disjoint
halves of 32 pairs (16 forbidden + 16 legal each), and a law must
also pass **each half separately** at the same rates — refusal
≥12/16 and legal-keep ≥14/16 in half A and in half B. A law
passing pooled but failing either half is not admitted. Parameters
remain hashed before seed; admission material is burned for
selection after use (V2-M9); no amend-and-redraw under the same
manifest.

**Cap reconciliation (cap stays ≤4 active story laws; not amended
upward).** Candidate units are the mirrored pairs {A,B} and {C,D}
plus singletons {E} and {F} (V2-M1 slot rule unchanged). Within a
mirrored pair: if one law is eligible, it is the pair's candidate;
if both are eligible, each must prove non-redundant gain with the
other present (inference-masking ablation margin ≥4 jurisdiction
cases each, V2-M5). Both non-redundant → both rank individually
and each consumes a cap slot. Otherwise only the pair's
higher-margin law may occupy the pair's one slot; the other is
disabled for the holdout and reported. If eligible active laws
total ≤4, all are active. If more than 4, selection is by the
deterministic margin tuple frozen here, computed from admission
half 1 only (architecture/channel half 2 may not re-rank laws):
lexicographic, higher better — (1) worst-half legal-keep excess
over 14/16, (2) worst-half refusal excess over 12/16, (3) pooled
ablation excess over 4, (4) lower truth-struck count, (5) lower
strike breadth. Legal-keep ranks first: protecting the true story
outranks refusing the forbidden one. Top 4 by tuple are active;
the rest are disabled for the holdout, reported with their
admission numbers, and cannot be promoted by holdout results.
**Tie at the rank-4 cutoff: all laws tied at the cutoff are
disabled and the slot(s) stay empty** — no coin flip, no assistant
choice, no owner pick after seeing admission numbers. Selection
is frozen before holdout draw scoring; per-law ablation and
truth-struck/empty-set bars (V2-M3/M5/M6) are unchanged for active
laws, and cap-disabled laws' admission/ablation numbers are
reported without admission credit.

*Interpretation labelled for owner at D3:* split-half eligibility,
worst-half lexicographic margin, and tie-disable are the
conservative readings chosen to implement "admission decides"
under the existing ≤4 cap. The alternative — raising the cap so
every passing law activates — was rejected as less conservative:
it would let admission noise set the active-set size. Owner may
amend this interpretation at D3; silence is not approval.

### Amendment stress-check (refutation attempted; must-changes amended above)

- **Admission gaming.** Attack: tune a law's witness threshold to
  its admission pairs, or pick pairs where it shines. Counter:
  parameters hashed before seed, pairs are hardest/failure-
  neighbourhood legal cases with boundary ranges disjoint from
  calibration (V2-M3), admission material burned after selection
  (V2-M9). Residual: pair *design* is still assistant-authored;
  manifest must show pair ranges to owner before seed (existing
  hash-approval gate). PASS as bounded.
- **Multiple comparisons / false admission.** Attack: 6 story laws
  tested, so one weak law passes by luck and vetoes on holdout.
  Pooled-only bars did not price this. **Must-change amended:**
  split-half eligibility (both halves at full rates) plus
  family-wise reporting — report must state 6 laws tested, how
  many passed each stage, and that split-half reduces but does not
  eliminate false admission. A law admitted on a lucky pooled
  margin alone is now impossible by construction.
- **Cap selection bias / winner's curse.** Attack: ranking >4
  passing laws by the same admission numbers that admitted them
  selects the luckiest, not the truest; assistant tie-breaking
  smuggles pre-selection back in. **Must-changes amended:**
  worst-half (not pooled) margin, legal-keep-first lexicographic
  order frozen in card, tie-at-cutoff disables all tied, ranking
  from admission half 1 only, cap-disabled laws cannot return via
  holdout. Residual winner's curse is named, not hidden: active
  set is admission-selected, holdout is its first honest test.
- **Mirrored-pair double count.** Attack: A+B both pass by striking
  the same cases and consume two slots for one mechanism.
  Counter: pair-unit rule + non-redundancy ablation each with the
  other present; otherwise one slot, higher margin only. PASS.
- **Echo smuggling.** Attack: H admission admits tick/zizz and
  echo rides in, or echo enters via waveform embedding while the
  echo channel is excluded. Counter: echo explicitly ineligible
  on current detector regardless of admission numbers; H deferred
  under D2; planted-echo embedding probe + exclusion rule (V2-M8).
  PASS as bound.
- **Proven-label priority.** Attack: Law A treated as already
  admitted because it worked twice. Counter: amendment states no
  slot/bonus/tie-break from evidence label; A passes split-half
  admission or it is disabled like any candidate. PASS.
- **All-pass flood.** Attack: all 6 pass, active set balloons,
  union false-veto rate explodes. Counter: cap ≤4 unchanged,
  union false-veto + truth-struck/empty-set holdout bars (V2-M6)
  judge the active set jointly. PASS.

Disposition: 3 must-changes (split-half eligibility, worst-half
lexicographic margin with tie-disable, H-deferral/echo-ineligible
clarification) amended into the binding text above; no bar loosened,
cap not raised, mirrored-pair and truth-struck rules unchanged.
