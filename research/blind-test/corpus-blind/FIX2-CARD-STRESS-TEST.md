# FIX2 card stress test — adversarial correctness review (2026-12-15)

Card under test: `FIX2-TASK-CARD.md`, SHA-256 verified
`ebbdfe9e14d97a0cd6e9da5fd78d8c08364085eec31cebe12a47c56bedac12a3`.
Baseline verified OBSERVED: HEAD `fdf622f`, 4 modified files
+1167/−443, 5 untracked, per-file numstat/line counts/hash prefixes
all match the card exactly. No code or card edits made by this review;
uncommitted implementation preserved.

## Scores — 31/60, verdict CONFIRM WITH AMENDMENTS

| Category | Score |
|---|---:|
| Diagnosis | 7/10 |
| Scope | 5/10 |
| Acceptance bars | 5/10 |
| Anti-overfit / holdout | 4/10 |
| Feasibility / parity | 6/10 |
| Stop conditions | 4/10 |

The card's heart is right — counter-evidence is the missing signal,
and a fresh holdout is the right judge. But as written it can be
passed dishonestly (confidence distribution gaming, author-encoded
holdout ranges), one diagnosis count is factually wrong in a way
that breaks the scope bound, and the probe gate is not decidable.
Every PASS below survived a refutation attempt; labels
OBSERVED / INFERRED / UNKNOWN throughout.

## 1. Diagnosis — mostly code-true, two defects

PASS (OBSERVED, `ministries/naming.py:456`): formula is exactly
`0.45 + 0.55·winner + 0.65·margin`, near-tie cap 0.60, floor 0.60,
cap 0.95. Arithmetic re-derived: clap v4 0.45+0.398+0.037=0.885→0.89;
tonal v4 0.45+0.284+0.083=0.818→0.82. A 0.52-score winner at zero
margin already reads 0.736 — intercept claim true. Sparse gate
`_inv_ramp(onset,1.5,3.0)` at 1.6/s = 0.933, percussive onset ramp
0.60 — boundary-position mechanism true. Noise bed gate
`max(_inv_ramp(active_quiet,0.65,0.90), _inv_ramp(env_cv,0.50,1.00))`
passes at active_quiet 0.55–0.60 regardless of env_cv 1.7 — true.
Percussive env term is zero at env_cv>1.3 — true. Existing percussive
cap requires formant>0.30 and syllabic>0.50 and presence>0.40;
chirp formant 0 — true.

DEFECT 1 (OBSERVED, must-change A1): the card twice says **five**
existing ad-hoc caps. The code has **six** contested-evidence cap
branches (`naming.py:461–488`): percussive-formant 0.70,
percussive-bass/centroid 0.65, pad-onset 0.65, voice-onset 0.65,
bass-partial 0.62, percussive-bed 0.65 (7 `route_conf=min` lines
including near-tie). Scope D allows at most 6 counter-evidence terms
"absorbing" the existing caps — absorbing six leaves **zero** room
for the two new caps the diagnosis demands (sparse-regularity,
percussive-pitch-presence) unless existing caps are merged or
dropped, which the card never authorises or enumerates. The scope
bound as written is either infeasible or silently permits dropping
caps that burned/Kun results may depend on.

DEFECT 2 (overstatement): "both holdout misses won by wide margins
(0.057 and 0.128)" — 0.057 is not wide; it is 2.85× the near-tie
threshold, and the clap confidence came mostly from the winner-score
term (0.398 of 0.885), not margin (0.037). The mechanism story
survives, the adjective does not. Likewise "many calls clamped at
0.95" is UNKNOWN from the report: mean match 0.900 is consistent
with zero calls at the clamp (all at 0.90). Saturation share was
never reported for v2; the card asserts it as diagnosis and then
makes it report-only (bar 18) — see §4.

Also INFERRED-but-unproven: "burned separation pass is partly luck."
Plausible, labelled INFERRED in the card — acceptable.

## 2. Scope D — direction right, bound undefined

Refutation attempt: can ≤6 caps become fitted patches? Yes, three
ways the card does not close:

- **Term granularity undefined.** A "term" can be a composite
  (route terms already are: sparse has two composites with 8+
  sub-ramps). One counter-evidence "term" = max of five sub-conditions
  smuggles five caps under one count. No definition of term, no
  coefficient/cap-value bounds, no anchor discipline (route terms
  have 0.05 weight steps; caps have no equivalent). A cap set to the
  0.60 floor over a broad shape is a fitted patch with a mechanism
  name.
- **Caps are winner-conditional**, so each cap is effectively a
  per-route rule; 6 caps can target exactly the 6 observed
  contradiction shapes (2 burned-holdout + 4 sweep-adjacent) and
  generalise nowhere. Fresh holdout is the only guard, and §3 shows
  it is author-shaped.
- **Frozen-weights contradiction (partial).** Voice/pad/bass/layered
  frozen, but sparse/percussive/noise compete against them on every
  Kun window; changing three routes moves Kun agreement and
  bass+layered share without touching frozen weights. The guard
  (85/94) absorbs this, but "most routes frozen" overstates
  isolation. Tonal family label repair needs percussive to lose to
  frozen pad — allowed via percussive terms, OK; but if pad score
  itself is the deficit, scope cannot fix tonal ≥7/8 and no stop
  condition names that case.
- **Evidence surface.** Wording change is allowed, but parity bar 17
  covers label+confidence only; Python/Rust evidence strings can
  diverge silently. Confidence `basis` string still says "route-
  competition margin evidence strength" — updating it is not
  explicitly in scope. Structured fields are out of scope, so cap
  firing is visible only as free text — fine, but then say evidence
  parity is waived or add it.

What survived: rejecting novelty (clap v4 inside envelope — sound),
rejecting calibration on ~1 sweep miss (sound), monotonicity
requirement, no new identity features, Rust-parity-or-doesn't-enter.

## 3. Fresh holdout protocol — hashing does not blind the author

This is the weakest section. The same agent writes ranges, generator,
labels, then tunes. Hashing proves the ranges did not change after
the hash; it does not prove they were not chosen to be passable.

- **Range selection after seeing failures.** Author knows clap fails
  at onset 1.6/s and boom env_cv 1.7. Holdout clap range can simply
  exclude onset <1.8/s ("disjoint sub-range with a stated gap") and
  the family passes by construction. Disjointness is required in
  "at least one named dimension per family" vs v2 — that dimension
  can be trivial (burst width ±10%) while the mechanism dimension
  overlaps or retreats from the failure zone. No minimum gap, no
  difficulty-equivalence requirement, no requirement that holdout
  ranges cover the failure neighbourhood.
- **Sealed holdout ranges blind the owner, not the tuner.** Only the
  hash is shown during tuning — but the tuner wrote them. Sealing
  prevents owner audit of difficulty exactly when audit matters.
  Ranges and label sets should be owner-visible before tuning; only
  the drawn variant parameters need sealing.
- **Seed derivation is grindable.** Seed = hash(manifest‖family‖
  variant): author can iterate manifest wording/range endpoints
  offline, generate holdout variants, check difficulty, and only
  then hash-report the favourable manifest. Nothing timestamps the
  first manifest. An owner-supplied seed added after manifest hash
  (as in corpus-blind seed 7) closes this; the card does not ask.
- **Exclusions undefined.** "Pre-registered technical criteria (e.g.
  clipping, silence)" — replacement rule absent: excluded variant
  reduces denominator (bars are /96, /48, /8 — do they shrink?),
  or regenerates with what seed? Either answer is gameable if chosen
  after seeing the variant.
- **Label sets not enumerated.** "Same expected texture label sets"
  — v2 accepted sets included generous entries (pitched_calls→
  percussive accepted, rumble→percussive accepted, tonal→voice-range
  accepted per FIX-REPORT confusion matrices). Carrying them
  unenumerated lets accepted sets widen invisibly in the fresh
  manifest. They must be listed in the card or hashed manifest
  shown to owner.
- **Duration confound built in.** Sweep {5,5,20,28} mean 14.5 s;
  holdout {5,16,20,60} mean 25.25 s. Holdout is identifiable by
  16/60 s, sweep by 28 s; the 60 s duration is never tuned on and
  only tested — duration extrapolation and holdout difficulty are
  confounded, and "neither half is identifiable by length" is false
  as written. Rotation offset per family is unspecified.
- **Equal-weight counterexamples arithmetically vague.** 4 variants
  per half; tonal has ≥4 counterexample shapes (alarm/bell/horn/
  chirp) plus main shape — equal weight per shape in both halves
  cannot hold at 4 slots. Which shapes appear where is author
  choice, again difficulty-shaping.

## 4. Bars — arithmetic consistent, confidence gameable by shape

Arithmetic PASS: 12×8=96, 12×4=48, floors sum 17≤18, per-family
≥7/8 implies ≥84 so total ≥86 binds by 2, holdout ≥3/4 implies ≥36
so ≥43 binds. Kun ≥85/94 = ceil(0.90×94)=85 (90.4%), Weight ≥33/36
= ceil(0.90×36)=33 (91.7%) — **not** a weakening of v2's ≥90% in
integer terms. Suites ≥154 strengthens v2 ≥147.

Gaming paths that survive:

- **Bimodal confidence.** Match floors are mean ≥0.70 and ≥half
  ≥0.75. Half of matches at the 0.60 floor + half at 0.95 clamp =
  mean 0.775, floors pass; misses capped at 0.60–0.65 give gap
  ≥0.125–0.175. A steep step-function formula (monotone, legal)
  earns the gap while confidence carries one bit. The three-ways
  check says earning the gap "only by pushing matches into the
  clamp… fails the card" — but bar 18 makes saturation report-only
  with no value, so that sentence is unenforceable. Contradiction
  between §Three-ways and the bars table.
- **Undefined zero-miss gap.** If fresh fixtures/holdout/burned have
  zero misses, gap is undefined; card does not state pass/fail.
  With 1 miss, fixtures high-conf cap floor(10%×1)=0 and the whole
  gap rests on one clip — attainable and fragile, unstated.
- **Label flips to raise gap.** Capping confidence on a shape and
  flipping its label are substitutes; nothing bars trading a
  family-floor-slack label (e.g. tonal 8/8→7/8) for confidence
  separation. Per-family floors limit but do not close this.
- **Near-tie forcing.** Route-weight changes that shrink margins on
  miss-prone shapes trigger the 0.60 near-tie cap — confidence
  separation via margin engineering rather than counter-evidence.
  Legal under scope; indistinguishable in the bar table.
- **Kun confidence unguarded.** Formula is global; Kun/Weight window
  confidences can collapse to floor or saturate with no bar (only
  labels/agreement/share guarded). Burned match floors protect
  burned only.
- **Clap ≥7/8 attainability UNKNOWN.** Boom margins were 0.015/
  0.010 — tiny term changes flip them, but fresh ranges are disjoint
  by design, so fresh boom/slow-train difficulty is whatever the
  author sets (§3). Env_cv counter-evidence against noise risks
  rain/frying/sea_waves/pouring (burned noise floor 3/4, currently
  exactly 3/4; sea_waves already a percussive miss, pouring a noise
  match) and regularity-against-sparse risks genuine sparse with
  regular spacing (clock_tick is percussive match; glass/sneezing
  sparse matches regularity UNKNOWN). Simulation from card numbers
  cannot settle it — which is why range difficulty must be auditable.

## 5. Regression completeness — mostly carried, silent drops

Carried at same value: burned/floors/pilot/fresh-fixture integers/
per-set confidence/anti-retreat/mixed caps/parity sets. Old-fixture
bar 7 minimum sum = 6+7+10×8 = 93, so its ≥86/96 total is redundant;
per-family values equal v2 results exactly (no weakening, no
improvement demanded — correct for burned material). But old-fixture
**confidence** is ungated: the formula change can wreck separation
on the known 96 while passing fresh bars.

Silently dropped or ambiguous vs v2 card:
- Kun/Weight agreement **baseline reference unstated**: v2 measured
  agreement vs pre-v2 baseline (Kun 88/94, Weight 33/36). FIX2
  ≥85/94 vs *what*? Vs original baseline = same bar; vs v2 candidate
  windows = allows 3 further flips. Must name the reference.
- Performance baseline moved: ≤150% of v2-baseline (itself 0.94–0.95
  of original on burned) permits ≈1.42× original — a small real
  weakening, unacknowledged. Rust baseline now measured (good).
- Parity gate cases dropped from bar 17 enumeration (v2: gate cases
  incl. near-ties); "incl. near-ties and caps" phrase remains but no
  case set/count. Old-fixture parity not required.
- Evidence-channel outputs-unchanged regression dropped.
- Discriminator-probe family bars (pitched/drum/hum/voice ≥7/8)
  dropped as named bars — partially covered by fresh per-family
  ≥7/8, but probe-stage protection is gone (see §6).
- "Confidence movement explained" guard dropped — precisely the
  guard this card's global formula change needs (Kun confidence, §4).

## 6. Stop conditions / stages — probe not decidable

- Stage-1 gate: "cap at least the contradiction shapes present in
  sweep misses" — how many shapes, capped to what value, counted
  how? If sweep has 1 miss, capping it passes the probe trivially.
  No numeric separation bar on sweep itself (mean-match floors only).
- Leave-one-family-out fallback: "gap ≥0.10 on the left-out families
  pooled per family, reported per family" is self-contradictory
  (pooled vs per-family); gap undefined for a left-out family with
  zero misses; caps tuned excluding a family still sit on route
  weights and formula shape chosen with all families in view, and
  baseline weights were tuned on v2 sweep — LOFO here measures
  cap transfer, not signal validity. Weak evidence presented as
  go/no-go.
- Stage order enforceability: previous card's deviation was an
  unrecorded B′ stage. This card requires owner report at stage 0
  hashes and "where a bar is at risk" — self-judged. No per-stage
  artifact/hash, no owner approval gate before tuning, no rule that
  stage-1 probe results are recorded before stage-2 edits. Repeat
  of the deviation is fully possible within the letter.
- Stage-2 stop: clap sweep ≥3/4 "with both sub-shapes represented"
  — representation count undefined (1 boom + 3 ordinary?).
- Effort 4–5 sessions: feature-cache sweep makes tuning iterations
  cheap (OBSERVED in sweep tool), but stage 0 (manifest + generator
  + overlap audit + baseline + perf) and stage 2 (clap + confidence
  + five regression sets) are each plausibly 2 sessions. Estimate
  optimistic, not dishonest; stage gates absorb it if enforced.

## 7. Counterexamples the card misses

- Applause crowd (dense irregular claps, decay tail) vs rain/frying:
  env_cv/regularity counter-evidence pushes both ways; no family.
- Castanets/keyboard typing: regular broadband hits at 3–8/s —
  regularity-against-sparse + percussive terms untested there.
- Reverberant/quiet claps: quiet fraction and active-span quiet
  collapse; absolute −50 dBFS floor interaction unmentioned.
- Chirp vs alarm: tonal label repair depends on frozen pad;
  confidence cap on percussive-pitch may cap correct pitched-drum
  and castanet wins (presence high) — drum family floor is the only
  guard, fresh ranges author-set.
- Mixtures: counter-evidence caps firing on correct Kun bass/layered
  windows (pitch presence in music) — no Kun confidence bar (§4).
- Rain on tin (pilot) is the historical env_cv trap; card names it
  in refutation attempts (good) but no bar isolates it beyond pilot
  6/6 label.

## 8. Three-ways check — concrete, one unenforceable promise

Meta-cognition names the assumption and a probe; asymmetry names
discarded signals and makes them visible in evidence. Paradoxical
check promises clamp-pushing "fails the card" while bar 18 is
report-only — recitation at exactly the point where a number was
needed. Fix by giving saturation a bar (A2 below).

## Must-change amendments

- **A1.** Correct cap count to six; enumerate existing caps and
  which may merge/drop; define "term" (one feature, one ramp, stated
  anchors), cap-value bounds, and coefficient discipline equivalent
  to route A5. State total cap budget including new caps.
- **A2.** Saturation/distribution bars: share of matches at 0.95
  clamp ≤50% per set and share of matches at 0.60 floor ≤25% (or
  owner-ruled equivalents), making the three-ways promise decidable
  and closing bimodal gaming. Define zero-miss gap = pass-by-vacuity
  stated explicitly, with miss-count reported beside every gap.
- **A3.** Holdout blinding repair: ranges + expected label sets
  owner-visible before tuning (seal only drawn parameters);
  disjointness required in the named mechanism dimension per family
  with minimum gap and failure-neighbourhood coverage stated;
  owner seed (or owner nonce) added after manifest hash to defeat
  hash-grinding; exclusion replacement rule fixed (denominators
  never shrink); duration sets mean-balanced or imbalance justified
  and identifiability claim corrected.
- **A4.** Probe gate numeric and decidable: e.g. sweep misses capped
  ≤0.70 while sweep match floors hold, minimum miss count or LOFO
  pooled-across-families gap ≥0.10 with per-family table and
  zero-miss handling defined. Record probe artifact hash before
  stage-2 edits; owner approval at stage 0 and stage 1 gates.
- **A5.** Name Kun/Weight agreement baseline reference; add Kun/Weight
  window mean-confidence floor (e.g. ≥0.65) or explicit waiver;
  restore parity gate-case set and evidence-parity statement;
  old-fixture confidence reported with a floor or explicit waiver.
- **A6.** Acknowledge performance-baseline move (150% of v2 ≈142% of
  original) or restore original baseline.

## Should-change

- S1. Add applause/keyboard/reverberant-clap counterexample shapes or
  name them as bounds.
- S2. Stage-2 sub-shape representation counts (≥2 boom, ≥2 slow
  regular in clap sweep).
- S3. Effort re-estimate 5–6 sessions.
- S4. Confidence basis string update explicitly in scope.

Verdict: **CONFIRM WITH AMENDMENTS** — diagnosis and direction are
sound; do not implement until A1–A6 are in the card, because A1
makes the scope bound infeasible as written and A3 is the difference
between a fresh holdout and an author-shaped one.
