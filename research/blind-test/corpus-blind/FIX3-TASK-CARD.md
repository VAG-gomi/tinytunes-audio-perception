# TinyTunes naming fix 3 — voice/layered/bass boundaries + hard-gate confidence (Modder v4)

Status: **amended v2 after adversarial stress test — card only,
no code changed by this card, implementation NOT authorized by
this card.** Owner order 2026-12-15: "New card unfreezing
voice/layered/bass, fresh holdout", after FIX2 FAIL
(`fix2/FIX2-REPORT.md`); stress test 30/60 CONFIRM WITH
AMENDMENTS (`FIX3-CARD-STRESS-TEST.md`, sha256 `c91b0ad1…`);
owner ordered amend with all must-changes A1–A6 and
should-changes S1–S4 and re-show. Amendment log at end maps
each A/S item to the exact change. Awaiting owner confirm /
amend further / stop.

## Baseline preserved exactly (OBSERVED 2026-12-15)

Uncommitted FIX2 implementation is the starting point; it must not
be stashed, committed, discarded, or silently altered before this
card is confirmed.

- HEAD `fdf622f2e932dc28dabbce9f97eae14b2b4645d7` (v0.28.2.0,
  GitHub main, zip+SHA, no APK). Nothing from v2/FIX2 is on GitHub.
- Modified, unstaged, nothing staged: 6 files, **1285 insertions,
  447 deletions** — `README.md` (+11/−2), `ministries/evidence.py`
  (+2/−1), `ministries/naming.py` (+451/−331),
  `rust/tinytunes-core/src/dec_wav_flac.rs` (+5/−2),
  `rust/tinytunes-core/src/lib.rs` (+5/−2),
  `rust/tinytunes-core/src/step6.rs` (+811/−109).
  `git diff` SHA-256
  `c379315432ec0c5ca448ead80489c8e7b770eea41a141504873403ee6f6f68bb`.
- Untracked: `docs/naming-routing.md` (169 lines),
  `ministries/measure.py` (418),
  `research/tools/naming_route_fixtures.py` (448),
  `research/tools/naming_route_sweep.py` (125),
  `tests/test_naming_routes.py` (190).
- SHA-256 of the eleven baseline files, in the order above:
  `667257be…`, `3901de87…`, `25a07cef…`, `3015df96…`, `657ec23f…`,
  `8bc7bceb…`, `11e61e2c…`, `362f3243…`, `ae0b9e55…`, `a586d675…`,
  `90fbf3b0…` (full hashes verified at card preparation; stage 0
  re-verifies and records them in full before any edit — a mismatch
  stops the work and returns to the owner).
- FIX2 result being repaired: burned-24 **18/24** all stratum
  floors, pilot **6/6**, old v2 fixtures **95/96**, fresh clap
  **8/8** and drum **8/8**, confidence clamp share **0% on every
  set**, Kun/Weight guards pass, Python **158** / Rust **33** green,
  parity exact. Failed bars: fresh **85/96** (bar ≥86), holdout
  **39/48** (bar ≥43), per-family pitched_calls **5/8**,
  true_mixed **5/8**, tonal_high **6/8** (bar ≥7/8; holdout
  pitched 2/4, mixed 1/4, bar ≥3/4), high-confidence misses **3**
  on fresh-96 and holdout (bars ≤1), one miss at **0.93** (bar:
  zero misses ≥0.90). FIX2 holdout (seed 54) is burned; iterating
  against it would be fitting.

## Task card

- **Target:** the uncommitted FIX2 scored-competition namer above.
- **Requested behavior:** (1) voice / voice-range / pad / bass /
  layered route boundaries generalize to neighbouring mechanism
  ranges instead of failing where FIX2 froze them; (2) hard-gate
  labels stop reporting fixed high confidence outside route
  competition; (3) everything FIX2 earned — clap, drum,
  de-saturated confidence, burned/pilot/old-fixture regression,
  Kun/Weight guards, parity — is regression-locked below.
- **Must remain unchanged:** label vocabulary (no new labels, no
  renames, high-frequency labels hard-gated only); hard-gate
  *labels and thresholds* (only their confidence becomes
  evidence-scaled); zero identity claims; UNKNOWN honesty;
  proof_state `tuned-on-known`, confidence
  `calibrated-on-fixtures`; decoder/picture/tempo/sections/NPC/
  `.ttml`; no APK on GitHub; CORA and the answer dataset still
  wait; fresh blind test still owed before any blind claim.
- **Bar-difficulty honesty (A1, explicit):** this card does
  **not** claim "bars unchanged". Fresh/holdout bar *values* are
  **raised** (fresh ≥88/96, holdout ≥44/48; see Acceptance bars)
  to compensate for the stratified range design, and even so a
  FIX3 pass is **weaker generalization evidence than a FIX2
  all-disjoint pass would have been**, because half the holdout
  is interpolation inside tuned regions. The generalization
  claim rests on the extrapolation stratum plus the fresh blind
  test on real audio, never on the total alone. Any report
  wording implying difficulty equivalence with FIX2 fails the
  card's honesty rule.
- **Risk level:** medium-high. Wider than FIX2 (five routes
  unfrozen + global hard-gate confidence), bounded by unified
  score-swing limits, cap budget, and regression locks.
  Rollback: baseline hashes above; if released, git revert of
  the fix commit(s).

## Three-ways thinking check (each with a concrete check)

- **Meta-cognition.** Assumption named: a route boundary tuned
  inside one mechanism range is a texture boundary. FIX2 refutes
  the strong form — every family was pushed into a disjoint range
  and the frozen routes failed exactly there (pitched 2/4, mixed
  1/4 on holdout), while routes FIX2 was allowed to tune (clap,
  drum) generalized 4/4. Missing information: whether each failing
  boundary is misplaced (fixable by bounded moves) or absent
  (the features do not separate the textures at any weight — an
  honest bound). **Concrete check:** stage-1 probe must show, per
  failing family, a bounded in-scope change that separates sweep
  misses without breaking regression; a family with no such
  change is declared a bound at stage 1, not tuned on hope
  through stage 2. Bark label-flip attainability is UNKNOWN
  until that probe (D1).
- **Paradoxical-cognitive.** Two truths: (1) naming is strong on
  known material — burned 18/24 from 5/24, pilot 6/6, old96
  95/96, clap/drum 8/8 fresh; (2) the same namer loses a fifth of
  a fresh holdout (39/48) when mechanism ranges move. Mechanism
  holding both: competition + counter-evidence fixed *which route
  wins and how honestly confidence reports it* inside tuned
  ranges; the voice/layered/bass *boundaries themselves* were
  fitted to v2 ranges and frozen, so range movement is boundary
  extrapolation. **Concrete check:** interpolation and
  extrapolation strata are labelled and barred separately with
  raised values (§Range design, bars 4/6), so "generalizes"
  cannot be claimed from interpolation alone and extrapolation
  failure cannot be averaged away.
- **Asymmetry.** Stored: winner route + margin. Discarded: (a)
  runner-up *identity* — bark→layered at 0.93 means layered beat
  voice widely, and no cap prices "layered winner with voice
  counter-evidence"; (b) hard-gate distance-to-threshold —
  dense_pops and isolated_click took the core-bound gate at fixed
  0.80 confidence however marginal the gate evidence; (c) which
  mechanism dimension moved — FIX2 ranges moved every family at
  once, so failure could not be attributed per dimension.
  **Concrete check:** confusion matrices per set with winner→
  runner-up pairs listed for every miss; hard-gate confidence
  evidence-scaled by the fixed formula form (§Scope) and its
  gate-margin reported; manifest names one mechanism dimension
  per family and strata isolate its move.

## Diagnosis with numbers (OBSERVED from FIX2-REPORT + code)

FIX2 fresh sweep was 46/48; holdout 39/48. The sweep→holdout drop
concentrates in three families; everything else held ≥3/4.

### D1. pitched_calls 5/8 (sweep 3/4, holdout 2/4)

Mechanism dimension: call duration. v2 0.2–0.7 s, FIX2 sweep
0.75–0.95 s, holdout 1.05–1.35 s — every step extrapolated longer
calls. Misses: bark→layered 0.74 (sweep) and **bark→layered 0.93
(holdout, the only ≥0.90 miss)**, frog→bass 0.60 (holdout).
Layered score (OBSERVED, `naming.py` route_scores) is
0.35·partial-ramp + mixture-gated side terms, faded only by bass
share; a long pitched call with bass+mid mixture and partials
0.85–0.95 accumulates layered evidence while voice_common is
discounted by `voice_factor` when onsets are frequent and the
envelope is steady-ish, and no counter-evidence cap covers a
layered winner (caps cover percussive/pad/voice/bass/sparse
winners only). The layered 0.20 side term is absence-of-voice
pricing (`inv_ramp(max(formant, movement), 0.20, 0.60)`), so
strong voice evidence removes at most 0.20·mixture·ramp ≤ 0.20 —
too weak to veto (stress-test verified). INFERRED: at longer
call duration the call reads as a sustained tonal layer with
rhythm — texture-adjacent to layered.

**Bark label-flip attainability: UNKNOWN (A6).** Confidence
0.93 implies margin ≥0.20 (margin-ramp saturates). A layered cap
fixes confidence, not the label; pitched ≥7/8 needs the label
flipped or every other pitched variant correct in both halves.
Flipping needs >0.20 combined swing across routes; the unified
swing budget (§Scope) allows up to 0.25 per route in principle,
but whether that swing exists without breaking Kun/Weight/burned
voice floors is exactly what stage 1 must show for the bark
shape specifically (stage-1 gate, A4). Until shown, no claim
that bark is fixable in scope.

**Frog→bass 0.60 (A6 diagnosis, INFERRED from code, to be
measured at stage 1):** a low pitched call accumulates bass
evidence — bass main term 0.35·ramp(bass_share, 0.33, 0.38)·
ramp(partial, 0.40, 0.65) plus centroid/steadiness side terms —
while voice_common is gated down by bass share
(`inv_ramp(bass, 0.50, 0.80)`, exception only near-pure partials
with steady envelope) and `voice_factor` discounts frequent-
onset steady-envelope material. At extrapolated call duration
the call is steadier and more bass-dominated, so bass wins at
small margin (0.60 = near-tie honesty, wrong label). Risk named:
bass-route unfreeze can worsen frog-shape calls while repairing
mixed; stage-1 probe reports frog-shape scores/margins under
candidates, and pitched extrap floors (bar 6) catch the trade.

**Identity line (explicit, operational test in §Scope A6):**
bark/caw-vs-sustained-call separation remains **refused** (v2 A3
bound, reaffirmed in FIX2). This card does not authorize
features or terms whose mechanism is "this is a bark, not a
call". What is in scope is texture only: a layered winner
carrying strong single-source voice evidence (formant,
movement, syllabic articulation, pitch presence) is contested
*as layered texture* and may be capped / out-competed by voice
routes on that evidence. If separating bark→layered proves to
need identity-shaped evidence — judged by the counterexample
firing-rate test (§Scope), not by assertion — that is a
stop-and-bound outcome (§Stop conditions), and bark called
voice-like or sparse remains an honest texture call scored per
the manifest label set.

### D2. true_mixed 5/8 (sweep 4/4, holdout 1/4)

Mechanism dimension: pad base f0. v2 110–180 Hz, sweep 190–235,
holdout 245–290. All three holdout misses are the same shape:
voice_pad_hits → voice / voice-range at 0.60. INFERRED: as pad
base rises into the voice pitch band, pad partials supply
pitch-presence/partial evidence to voice_common while layered's
mixture term `min(ramp(mid,0.30,0.65), ramp(bass,0.03,0.09))`
weakens because energy moved out of the bass band.
`voice_factor` lowers the voice *score* in mixture conditions;
the 0.60 confidence comes from the resulting small margin /
near-tie cap — honest confidence, wrong label (wording corrected
per stress test R7). This is a voice-vs-layered boundary
placement failure, in scope to move with bounded voice/layered/
pad changes. Refutation shape: sustained_voice and Kun/Weight
windows must not flip to layered/pad in exchange.

### D3. tonal_high 6/8 (sweep 3/4, holdout 3/4)

Mechanism dimension: chirp/alarm carrier. v2 2200–5500 Hz, sweep
1400–1800, holdout 700–1050 — extrapolated *downward* into the
core band. Both misses are chirp_train→percussive at 0.62 (cap N2
fired: pitch presence >0.70, partials >0.80, bass <0.30).
Confidence is already honest; the label is wrong because at
700–1800 Hz carrier the chirp is inside the core, hf_share no
longer discounts percussive onset/syllabic terms
(`inv_ramp(hf_share, 0.15, 0.50)`), and pad's pitch-confident-
source discount (0.65·pitch_conf·presence) plus voice_range's
formant expectation leave percussive the winner. Expected labels
for chirp_train are HF-tonal / pad / noise — never percussive.
In scope: pad/voice_range/layered terms pricing sustained
pitched trains; percussive terms are regression-locked
(clap/drum) and may move only under the same swing budget with
clap/drum regression checked after each change.

### D4. Hard-gate confidence 0.80 / fixed bases

OBSERVED (`naming.py`, confidence table): labels outside route
competition take fixed base confidence — HF noise-like **0.80**,
HF tonal 0.85, ultrasonic 0.90, silence/DC/too-short/antiphase
0.95. FIX2 holdout misses dense_pops→HF-noise 0.80 and
isolated_click→HF-noise 0.80 are exactly this base: the core-bound
gate (`above_core_share ≥ 0.5 OR centroid ≥ 8 kHz`, sparse-duty
exception quiet ≥0.9 ∧ active_quiet ≥0.9 ∧ crest > threshold)
fired, and confidence reported 0.80 however close the gate
evidence was. Two of three high-confidence misses are therefore
not route errors at all but unpriced gate marginality. The core
cannot hear above 8 kHz; certainty about above-bound texture is
bounded by construction and 0.80 overstates it. In scope:
evidence-scaled hard-gate confidence by fixed formula form
(§Scope, S3), capped **≤0.74** so a capped gate miss is never a
high-confidence miss by the ≥0.75 definition (A3). Gate
thresholds and labels stay frozen — only confidence moves.
Interaction named (stress R6): gate *matches* capped ≤0.74 drag
mean-match and ≥half-≥0.75 floors (bar 10) and can add
0.60-floor matches against bar 18; attainability under the cap
is UNKNOWN until the stage-1 hard-gate probe (A4) shows bar-10
floors reachable.

### D5. Extrapolation design defect in FIX2 (named, not hidden)

FIX2 required every family's fresh ranges disjoint from v2 *and*
sweep/holdout disjoint, so the holdout tested extrapolation in
all 12 families simultaneously, at centre shifts up to ~2 range
widths (pitched duration holdout centre 1.20 s vs v2 centre
0.45 s). That design cannot distinguish "boundary misplaced"
from "range moved further than texture identity survives", and it
spent the whole holdout on the hardest question. FIX3 range
design (§Range design) separates the questions instead of
repeating the defect or retreating to easy ranges — at the
stated cost that total-bar evidence is weaker than FIX2's design
(A1 honesty above).

### D6. Motor am_hum→voice 0.60 (A6 diagnosis; family at floor)

Motor fresh was exactly **7/8** (sweep 4/4, holdout 3/4;
am_hum→voice 0.60). Mechanism OBSERVED in code: voice_common's
bass-share gate has an exception — near-pure partials
(`ramp(partial, 0.95, 0.99)`) with steady envelope
(`inv_ramp(env_cv, 0.10, 0.30)`) restore voice evidence despite
bass domination — and `voice_factor` boosts solo sustained
pitched sources (few onsets, not bass-dominated) by up to 1.15.
A steady motor hum with near-pure partials can therefore price
as voice texture at small margin. Risk named: voice unfreeze
aimed at pitched/mixed can worsen motor below its 7/8 floor;
bar 5 (per-family ≥7/8), bar 7 motor floor ≥7/8 on FIX2-96, and
stage-1 reporting of am_hum-shape margins under candidates are
the brakes. No motor-specific term is authorized beyond the
voice/bass swing budget.

## Range design: interpolation + neighbouring extrapolation strata

Decision: **stratified ranges with separate, raised bars.** Each
family keeps 8 variants (4 sweep + 4 holdout), identical shape
and duration multisets per half. Within each half, 2 slots are
**interpolation** and 2 are **extrapolation**, labelled in the
manifest per slot:

- **Interpolation slot:** mechanism-dimension value inside the
  union of the v2 and FIX2 sweep ranges for that family (the
  region tuning has legitimately seen), drawn by owner seed —
  exact values are new, the region is known. This is
  **tuned-region regression**, labelled as such (A1): expected
  score from observed tuned-region rates is 23.0–23.75/24
  (FIX2 sweep 46/48, old96 95/96), so the interp bar is raised
  to **≥23/24** holdout (was 22/24 in v1 of this card).
- **Extrapolation region (A2 definitions, replacing v1's
  ambiguous centre-shift rule):**
  - *Union edge* = the outermost edge of the v2 ∪ FIX2-sweep
    union **on the manifest-named failure side**. The union may
    be two disjoint intervals (e.g. pitched 0.2–0.7 ∪
    0.75–0.95 s); interior gaps between intervals are **not**
    interpolation territory and are unused by either stratum.
  - *Extrapolation region* = the interval starting at the union
    edge, extending outward on the failure side, total width
    **≤2.0× the FIX2 sweep width** for that family.
  - The region is split into a **sweep half** (nearer the union
    edge) and a **holdout half** (farther out), disjoint, with a
    gap **≥10% of FIX2 sweep width** between them carved from
    the sweep half's outer edge. Sweep extrapolation slots draw
    from the sweep half, holdout slots from the holdout half.
    This replaces v1's "band between union and holdout band"
    geometry, which squeezed sweep extrapolation to a sliver
    (pitched ≈0.95–1.03 s) with thin tuning signal (stress R2).
  - *Sweep half not squeezed:* sweep-half width **≥50% of FIX2
    sweep width** and ≥40% of the extrapolation-region width.
  - *Centre shift* is measured from the union edge (origin
    defined here) to the holdout-half centre; it is therefore
    ≤2.0× sweep width by construction and is reported per
    family in the manifest audit.
- **Failure-neighbourhood coverage with teeth (A2):** for each
  failing family, **holdout-half ∩ failure zone ≥50% of the
  failure-zone width** (intersect-only coverage is retreat and
  fails stage 0). Failure zones: pitched call duration
  1.05–1.35 s, true_mixed pad base 245–290 Hz, tonal carrier
  700–1050 Hz, clap onset 1.4–1.8/s + boom env_cv ≥1.5
  (regression-locked mechanism, coverage retained; clap
  sub-shape geometry shown in the feasibility proof). Other
  families list their boundary zone or state none observed, with
  the same ≥50% rule where a zone is named.
  Worked feasibility (arithmetic, manifest must re-prove per
  family): pitched — union edge 0.95, sweep width 0.20, region
  ≤0.40 wide (0.95–1.35), sweep half 0.95–1.13, gap 0.02,
  holdout half 1.15–1.35 covers 0.20/0.30 = 67% of zone ✓;
  mixed — edge 235, sweep width 45, region 235–290 (width 55
  ≤90), sweep half 235–258, gap 4.5, holdout half 262.5–290
  covers 27.5/45 = 61% ✓; tonal — edge 1400, sweep width 400,
  region 700–1400 (width 700 ≤800), sweep half 1075–1400, gap
  40, holdout half 700–1035 covers 335/350 = 96% ✓.
- **Stage-0 feasibility proof (A2):** before the seed is asked
  for, the manifest audit proves numerically per family that
  interp union, sweep half, gap, holdout half, ≥50% coverage,
  width bounds, and identical shape/duration multisets fit
  simultaneously. Infeasibility for any family stops stage 0
  and returns to the owner — constraints are never silently
  relaxed to fit.
- **Stratum bars (anti-averaging, A1 raised values):** holdout
  interpolation **≥23/24** and holdout extrapolation **≥21/24**
  (sum = holdout bar **≥44/48**, raised from FIX2's 43/48 and
  from v1's 22+21); fresh strata interpolation **≥46/48** and
  extrapolation **≥42/48** (sum = fresh bar **≥88/96**, raised
  from 86/96). Reported per family per stratum. A pass earned
  only on interpolation fails by number; the extrapolation
  stratum (21/24 = 87.5% at neighbouring shift) carries the
  generalization claim, and whether that is harder or easier
  than FIX2's observed 39/48 at up to ~2-width shifts is
  UNKNOWN — the card does not imply equivalence.
- **Failing-family extrapolation floor (A1/R3):** pitched,
  true_mixed, tonal_high holdout extrapolation combined
  **≥5/6** (≤1 extrap miss across the three repaired families)
  **and each ≥1/2**. Without this, each repaired family could
  miss 1 of 2 extrap slots — 50% extrapolation failure where
  the repair claim lives — and still pass every total bar.
- Justification: FIX2 proved all-extrapolation-at-once cannot
  attribute failure; all-interpolation would prove nothing new.
  Neighbouring extrapolation with bounded region width is the
  strongest claim the evidence can honestly support in one card;
  further extrapolation is the fresh blind test's job, on real
  audio.

Owner-visible manifest, overlap/strata audit table, coverage
arithmetic, and disjointness proof are stage-0 deliverables.

## Fresh holdout protocol (FIX2 amended, carried)

1. Ranges, label sets (enumerated per shape, identical to FIX2
   manifest sets — widening a label set is a card amendment),
   shape roster, strata assignment, durations owner-visible in
   full before tuning; only drawn parameters sealed by hash.
2. Mechanism dimension named per family; sweep/holdout
   extrapolation halves disjoint in that dimension with ≥10%
   gap; interpolation slots inside the named union intervals;
   audit table proves both, plus ≥50% failure coverage (A2).
3. **Owner seed after manifest hash** (his only work):
   sha256(manifest ‖ owner_seed ‖ family ‖ half ‖ slot) PRNG
   derivation; no seed = no draw, no tuning; seed locks, no redraw.
4. Denominators never shrink: pre-registered technical exclusions
   only (clipping >0.98, RMS <−60 dBFS, NaN/Inf), replacement =
   next PRNG draw same slot, logged; second failure = miss.
5. Identical shape/duration multisets per half {5,5,20,60} s,
   mean 22.5 s; shape↔duration rotation offset manifest-fixed;
   every counterexample shape in both halves; clap halves exactly
   2 slow-regular + 2 boom/crackle. Stratum (interp/extrap)
   assignment balanced across shapes/durations per manifest table
   so stratum is not identifiable by length or shape alone.
   **Shape↔stratum rotation (S1):** for the failing families
   (pitched, mixed, tonal) the same shape is not extrapolation
   in both halves; the manifest rotation table proves stratum
   is not confounded with shape for those families, and reports
   the assignment for all families.
6. Holdout generated and scored **once**, at the end, after
   tuning frozen. Tuning after burns it and fails the card.
   **Parity retention (S2):** at scoring, holdout artefacts
   (generated audio and/or extracted feature records, exactly as
   scored) are hashed and retained in the workspace; Rust parity
   (bar 17) runs on those same artefacts. A second evaluation
   of retained artefacts for parity is **not** a re-draw and not
   tuning; no parameter, weight, or threshold may change after
   holdout scoring for any reason.
7. **Old suites demoted to burned regression, no-trade floors
   (A5):** v2 96 and FIX2 fresh 96 both reported whole and gated
   (bar 7). FIX2-96 per-family floors at observed values for
   **every** family — pitched ≥5/8, mixed ≥5/8, tonal ≥6/8,
   motor ≥7/8, noise_pops ≥7/8, sparse ≥7/8, clap 8/8, drum
   8/8, remaining families 8/8 (floors sum to the observed
   85/96, so no family loss can be compensated by a gain
   elsewhere); total ≥85/96. v2-96 labels ≥86/96 with clap
   ≥6/8, tonal ≥7/8, others 8/8 (FIX2 bar, unchanged). Both
   suites confidence gap ≥0.10, high-confidence misses ≤3 with
   identities a subset of the named FIX2 three (bark→layered,
   dense_pops→HF-noise, isolated_click→HF-noise) — no new
   high-confidence miss shape; **≥0.90 misses: v2-96 zero;
   FIX2-96 at most the single named bark→layered, ≤0.93, no
   new ≥0.90 miss anywhere** (a new 0.92 replacing bark's 0.93
   fails). Distribution bar 18 on both. Fitting burned suites
   proves nothing; wrecking them proves harm.

Named bounds, not in the fresh suite: applause crowd,
castanets/keyboard typing, reverberant/very quiet claps,
bark/caw identity separation (D1 line), applause-vs-rain,
quiet floor absolute −50 dBFS. The fresh blind test may expose
these; this card claims nothing on them.

## Scope bounds

**May change** (swept on fresh sweep variants only, regression
checked after each accepted change):

- Voice, voice-range, pad, bass, layered route terms/weights,
  under **unified score-swing accounting (A3)** — one budget
  per route, **Σ swing ≤0.25**, counting *every* change at its
  maximum possible score effect:
  - weight change: |Δweight|;
  - new term: its **full weight from zero** (new-term weight
    ≤0.10 each, at most 2 new terms per route, route term
    count ≤6, weights multiples of 0.05, per-route weight sum
    ≤1.00, scores [0,1] — v2 A5 spec carried);
  - removed term: its full prior weight;
  - anchor move: (|Δanchor_low| + |Δanchor_high|) / interval
    width, capped at 1.0, × term weight (max ramp change ×
    weight); each anchor move additionally ≤25% of interval
    width;
  - multiplicative factor coefficient change (voice_factor,
    pad/layered/bass discounts): |Δcoefficient| × 1.0 (max
    affected pre-factor score bound), counted in the route
    budget of every route the factor scales;
  - per-term weight change ≤0.10 retained as a separate cap.
  A change that cannot be expressed in this accounting does not
  enter. Every change names the boundary mechanism it moves.
  Stage-1 probe artifact includes the swing ledger per route.
- **Term definition for weights (A3, anti-smuggling):** a term
  is one normalized feature, or a conjunction (product) of at
  most 2 single-feature ramps, with one weight. No max/min/OR
  composites as new terms. Existing composites are enumerated
  in the stage-0 audit (voice_common 5 subterms, hit_composite
  max-of-3, sparse quiet/event composites, mixture min-of-2,
  voice_factor, bass factors, layered side-term gate); changing
  a subterm inside an existing composite counts its swing at
  the composite's weight, and adding a subterm to a composite
  counts as a new term at full effective weight.
- Sparse/percussive/noise terms only under the same swing
  budget and only where a failing-family mechanism demands it;
  clap and drum mechanisms are **regression-locked**: clap ≥7/8
  fresh with both sub-shapes ≥3/4 combined halves, drum ≥7/8,
  old-suite clap 8/8, drum 8/8 — any change breaking these is
  reverted, not traded. (Fresh clap 7/8 lock is the FIX2 bar;
  bar 7's 8/8 old-suite floor is the second brake, stress R5.)
- **Hard-gate confidence (S3 formula form fixed in card):**
  core-bound labels (HF tonal, HF noise-like) confidence =
  `0.60 + 0.14 · gate_margin`, capped **≤0.74**, floor 0.60,
  where `gate_margin = max(ramp(above_core_share, 0.50, A),
  ramp(centroid_hz, 8000, B))` covers both OR paths of the
  gate; anchors A ∈ [0.70, 0.95], B ∈ [10000, 16000] chosen at
  stage 0, manifest-visible, hashed before tuning. Sparse-duty
  exception interaction: when the gate fires but exception
  proximity holds (quiet_fraction ≥0.85 ∧ active_quiet ≥0.85,
  i.e. near the ≥0.9/≥0.9 exception that would have routed to
  sparse), confidence is additionally capped **≤0.65** —
  marginal gate, marginal certainty. Ultrasonic confidence =
  `0.60 + 0.14 · ramp(ultrasonic_share, 0.90, 1.0)`, capped
  ≤0.74 (lowered from v1's 0.85, A3). Silence/DC/too-short/
  antiphase keep 0.95 (gate evidence is definitional there).
  Basis string names gate margin and which path fired;
  Python/Rust identical. Gate thresholds/labels frozen.
- **Counter-evidence caps: budget stays ≤8, ceilings below the
  high-confidence threshold (A3).** Existing eight (C1–C6 + N1
  sparse-regularity + N2 percussive-pitch, FIX2 values
  0.60/0.62) enumerated in the stage-0 audit. Any new or
  replacement cap value ∈ **[0.60, 0.70]** (layered-winner cap
  ≤0.70 specifically); no cap may sit at 0.75, which is itself
  a high-confidence miss by definition. A new cap enters **only
  by named replacement or merging** of an existing cap, chosen
  at stage 1 and hashed in the probe artifact — candidate: C5
  (bass partial <0.55, sample-unreachable in FIX2 — INFERRED,
  not proven, stress-verified wording) replaced by a
  layered-winner voice-counter-evidence cap (formant/movement/
  syllabic conjunction, A1 term definition: one winner route,
  ≤3 single-feature tests, no OR/max/min/nesting, cap step
  0.01, penalty coefficient ≤0.35 step 0.05 if continuous). At
  most **2 replacements**; budget increase beyond 8 requires
  owner ruling as a card amendment, not a stage decision.
  **Sample-level firing (A3):** every cap in the final set must
  fire on at least one real sample in sweep + burned + old
  suites combined; feature-level-only firing is insufficient.
  A cap with no sample-level firing at stage 1 is replaced,
  merged, or removed (budget shrinks) — it does not ride along
  unproven. Replaced cap's regression duty must be shown
  covered (feature tests updated, burned/old-suite effect
  reported).
- **Identity-line operational test (A6):** before any layered
  cap or voice-term change is accepted, the probe reports its
  condition-met rate (cap condition evaluated regardless of
  winner) on counterexample sets, against pre-stated acceptable
  rates fixed here: **Kun + Weight windows (94+36=130):
  condition-met ≤13/130 (≤10%) and zero whole-file label
  flips** (bar 13/14 guards also apply); **burned single-source
  call set (crow, rooster, dog, sheep): condition-met on ≥2/4**
  — the mechanism must fire on single-source voice texture
  generally, not only on the sweep bark shape; **sustained_voice
  variants (fresh sweep + old suites): condition-met reported,
  winner must remain voice/voice-range on every variant that
  was correct at baseline.** Failing any rate declares the
  mechanism identity-adjacent fitting: stop-and-bound for that
  mechanism, return to owner. Rates are not adjustable at
  stage 1.
- Confidence formula form (margin-ramp) may re-sweep coefficients
  inside FIX2 bounds; monotonicity, floor 0.60, cap 0.95,
  near-tie 0.60, mixed 0.50 carried.
- Evidence/basis wording; fresh generator/manifest/tooling;
  tests; docs/CHANGELOG/README.

**Frozen:**

- Label vocabulary, hard-gate thresholds/labels, mixed floor
  0.35, tie priority, rounding spec (6dp round-half-even,
  confidence 2dp, fixed summation order).
- Shared measurement feature set, unless stage-0 audit proves a
  needed feature missing; any addition needs Rust parity +
  performance check. No identity-like features (D1 line), no
  learned classifier, no calibration mapping, no
  novelty-as-confidence (all refuted in FIX2 D3, not reopened).
- Rust mirror tracks every Python change; a term that cannot
  reach exact Rust parity does not enter.

## Acceptance bars (fixed before implementation, integers)

Bar-value changes from FIX2 / card v1, each labelled (A1):
fresh total 86→**88**, holdout total 43→**44**, holdout interp
22→**23** (extrap 21 held), fresh strata bars added
(46/48 + 42/48). No other bar value is lowered; bar 7 floors
are tightened to observed per-family values (A5); cap ceilings
lowered (A3). Raised totals compensate interpolation ease in
value; difficulty equivalence with FIX2 all-disjoint is still
**not** claimed (§Task card honesty).

Arithmetic: fresh 12×8=96, holdout 12×4=48, holdout strata
24+24, stratum bars 23+21=44=holdout bar, fresh strata
48+48, 46+42=88=fresh bar, burned floors 4+2+3+2+3+3=17≤18,
per-family ≥7/8 implies ≥84 so ≥88 binds, holdout ≥3/4/family
implies ≥36 so ≥44 binds, FIX2-96 family floors sum to 85 =
its total floor. Confidence definitions as FIX2: gap = mean
match − mean miss; high-confidence miss ≥0.75 **including
hard-gate labels** (gate cap 0.74 and cap ceiling 0.70 sit
below this threshold by construction, A3); zero-miss gap passes
by vacuity only if match floors + bar 18 pass; miss count
printed beside every gap; distribution shares over matches.

| # | Bar | Value |
|---|---|---|
| 1 | Burned-24 strict, zero identity | **≥18/24** |
| 2 | Burned stratum floors voice/bass/noise/sparse/percussive/tonal | **≥4/5, ≥2/3, ≥3/4, ≥2/4, ≥3/4, ≥3/4** |
| 3 | Pilot-6, zero identity | **6/6** |
| 4 | Fresh fixtures total / strata | **≥88/96**, interp **≥46/48**, extrap **≥42/48** |
| 5 | Fresh per family (incl. clap, drum, motor) | **≥7/8 every family** |
| 6 | Fresh holdout total / per family / strata / failing-family extrap | **≥44/48**, **≥3/4 per family**, interp **≥23/24**, extrap **≥21/24**, pitched+mixed+tonal extrap **≥5/6 combined, each ≥1/2** |
| 7 | Burned-suite regression, no-trade (v2-96 + FIX2-96) | v2 labels ≥86/96, clap ≥6/8, tonal ≥7/8, others 8/8, zero misses ≥0.90; FIX2 labels ≥85/96 with per-family floors pitched ≥5/8, mixed ≥5/8, tonal ≥6/8, motor ≥7/8, noise_pops ≥7/8, sparse ≥7/8, clap 8/8, drum 8/8, rest 8/8; both gap ≥0.10, high-conf misses ≤3 with identities ⊆ named FIX2 three, FIX2 ≥0.90 miss at most named bark→layered ≤0.93, no new ≥0.90 miss |
| 8 | Burned confidence gap/high/≥0.90/mean match/≥0.75 share | **≥0.15 / ≤1 / 0 / ≥0.70 / ≥half** |
| 9 | Pilot mean match confidence | **≥0.65** |
| 10 | Fresh-96 confidence gap/high/≥0.90/mean/≥0.75 | **≥0.15 / ≤⌊10% of misses⌋ / 0 / ≥0.70 / ≥half** |
| 11 | Fresh holdout confidence gap/high/≥0.90 | **≥0.10 / ≤1 / 0** |
| 12 | Anti-retreat: specific floor; mixed caps burned/pilot/fresh/holdout | **0.60; ≤2/24, 0/6, ≤8/96, ≤4/48** |
| 13 | Kun guard vs pre-v2 baseline (share 0.851): whole label; agreement; voice flips; share drop; window mean conf | **held; ≥85/94; 0; ≤10pp; ≥0.65** |
| 14 | Weight guard vs pre-v2 baseline (share 0.694) | **held; ≥33/36; 0; ≤10pp; ≥0.65** |
| 15 | Performance vs original pre-v2 baseline (Python burned-24 42.50 s ref; Rust vs v2 candidate, bound stated) | **≤150%** each; segments unchanged; both ratios reported |
| 16 | Suites, none weakened/deleted | **Python ≥158, Rust ≥33** |
| 17 | Parity exact label+confidence+evidence+basis incl. near-ties, hard-gate confidence; **every cap fires sample-level ≥1 case** (sweep+burned+old suites); `gate_step6.py` PASS | fresh sweep 48/48 + holdout parity on retained scored artefacts without re-draw (S2), old suites 96/96 each, burned+pilot 30/30, Kun 94/94, Weight 36/36; evidence channel unchanged except additive keys |
| 18 | Distribution per set (fresh-96, holdout-48, burned-24, v2-96, FIX2-96): clamp/floor share of matches | **≤50% at 0.95; ≤25% at 0.60**, every set; near-tie share reported |

Anti-gaming explicit: per-set confidence, never combined;
match floors block deflation; mixed caps + specific floor block
retreat; bar 18 blocks one-bit bimodal; stratum bars + raised
totals block interpolation-only passes (without claiming FIX2
difficulty equivalence); failing-family extrap floor blocks
50%-extrap-failure in repaired families; hard-gate cap ≤0.74
and cap ceiling ≤0.70 are stated certainty bounds below the
high-confidence threshold, not gaming paths — gate labels still
count in every label bar and confusion matrix, gate-margin
formula form is fixed in card with anchors manifest-visible;
cap replacements named at stage 1, hashed, budget ≤8, every
cap sample-level firing; unified swing ledger blocks boundary
refits and anchor/factor/new-term smuggling; bar-7 no-trade
floors block family compensation and new ≥0.90 misses;
identity counterexample rates block bark-shape fitting; label
flips traded for confidence separation are visible in
per-family floors + confusion matrices (winner→runner-up per
miss); near-tie share reported so margin engineering is
visible. Confusion matrices whole per set (fresh sweep by
stratum, fresh holdout by stratum, v2-96, FIX2-96, burned,
pilot — none merged), clap sub-shapes separated. Proof stays
`tuned-on-known` / `calibrated-on-fixtures` whatever the
outcome.

## Effort, stage gates, stop conditions

- **Stage 0 — baseline + manifest + feasibility proof
  (1 session, owner gate):** re-verify baseline hashes; write
  manifest (owner-visible ranges/labels/shapes/strata/durations,
  mechanism dimensions, failure zones, strata/disjointness/
  coverage audit, cap + composite enumeration, hard-gate
  anchors); **feasibility proof per family (A2)** that interp
  union, sweep half (≥50% sweep width), gap, holdout half,
  ≥50% coverage, and multisets fit simultaneously; hash
  manifest + generator; report. **Gate: owner approves manifest
  and gives one seed number; no draw/tuning before both.
  Infeasibility stops here and returns to owner.**
- **Stage 1 — boundary probe (1 session, numeric go/no-go at
  FIX2 strength, owner gate; A4):** per failing family
  (pitched incl. bark-shape and frog-shape, mixed, tonal),
  motor am_hum-shape, + hard-gate confidence, candidate bounded
  changes evaluated on fresh sweep + burned/pilot/old-suite
  regression, with swing ledger. **Numeric gate, all required:**
  sweep **interp ≥23/24 and extrap ≥21/24 separately** (total
  ≥44/48 with composition fixed — v1's undivided ≥44/48 was
  weaker than FIX2's achieved 46/48 all-disjoint sweep and is
  replaced; composition-fixed 44 half-interp is still not
  claimed equivalent to FIX2's 46 all-disjoint); pitched/mixed/
  tonal sweep extrap **≥5/6 combined, each ≥1/2**, and sweep
  each ≥3/4 overall; **bark-shape sweep miss either label-
  flipped or capped ≤0.70 in probe** (attainability shown, not
  assumed); sweep misses (if ≥3) every miss ≤0.70 and gap
  ≥0.15, match floors + bar 18 on sweep; if sweep misses <3,
  LOFO pooled gap ≥0.10 with pooled misses ≥3 else inconclusive
  = stop; **hard-gate probe showing bar-10 floors attainable
  under the ≤0.74 gate cap** (projected fresh mean match ≥0.70,
  ≥half matches ≥0.75, bar 18 shares, with gate matches counted
  at capped values); cap replacement(s) named, every final cap
  sample-level firing shown; identity counterexample rates
  (§Scope A6) within pre-stated bounds; frog-shape and
  am_hum-shape margins under candidates reported, neither
  worsened past its family floor; no regression bar (1–3, 7–9,
  13–14) broken by candidates. Probe artifact hashed before any
  stage-2 edit; **owner approves stage 1** before stage 2.
  A family with no bounded separating change is declared a bound
  here, with numbers, and returns to owner — not carried silently.
- **Stage 2 — boundary contest (3 sessions):** voice/layered/
  bass/pad terms + hard-gate confidence swept on fresh sweep
  only; regression after each accepted change; clap/drum locks
  checked each change; swing ledger updated per change.
  **Stop:** any regression bar breaks and cannot be restored
  inside swing budget; pitched/mixed/tonal sweep cannot reach
  ≥3/4 each with extrap ≥5/6 combined; separation proves to
  need identity-shaped evidence (A6 test) or moves beyond
  budget; **extrapolation sweep regresses while interpolation
  improves** (S4 interpolation-fitting signal: an accepted
  change improving interp sweep and worsening extrap sweep by
  ≥1 is reverted and the pattern reported; a second occurrence
  stops stage 2 for owner ruling) — stop, report bound, do not
  unfreeze further silently.
- **Stage 3 — Rust mirror + parity (1 session):** bar 17 incl.
  hard-gate confidence and cap replacements.
- **Stage 4 — holdout once + docs/release (1 session):** freeze,
  score holdout once (strata + failing-family extrap reported),
  retain + hash scored artefacts, parity on retained artefacts
  (S2), full bar table, report. Total **7 sessions + 1 named
  contingency = 7–8 sessions (S4)**, owner gates at stage 0 and
  1, owner report at any later gate where a bar is at risk.
  Stage artifacts hashed as produced; an unrecorded stage is a
  deviation.
- **Release rule:** only if **all** bars 1–18 pass — commit, push
  main, CI green on head, fixes-line release zip+SHA only, **no
  APK**, local HEAD = GitHub main verified, visitor-visible link
  in report. Any bar failed: no commit/push/release as passed;
  implementation uncommitted for owner ruling, holdout burned and
  named, report leads with failures, and report wording states
  the A1 difficulty bound (pass/fail evidence weaker than
  FIX2 all-disjoint design).
- **Bounded honest naming is an acceptable outcome; a fitted pass
  is not.**

## Out of scope

CORA/learning, answer dataset, identity/instrument/word naming,
bark/caw identity separation, learned classifier, calibration
mapping, novelty-as-confidence, label vocabulary breaks, hard-gate
threshold changes, denser pitch tracking, melody-input voice
terms, structured evidence-schema fields, decoder/picture/tempo/
sections/NPC/`.ttml` changes, APK, re-running seed 7/54 or burned
holdouts as proof, tuning on burned sets as sole evidence, fresh
blind test itself (still owed after, own ruling).

## Owner decisions needed

1. **Confirm amended v2 / amend further / stop:** unfreeze scope
   under unified swing budget (Σ ≤0.25/route counting weights,
   anchors, factors, new terms), cap budget ≤8 with named
   replacement only and ceilings ≤0.70 (hard-gate ≤0.74),
   hard-gate confidence by fixed formula form, **stratified
   range design with raised bars** (holdout interp ≥23/24 +
   extrap ≥21/24 = ≥44/48, fresh ≥88/96 — values raised, yet
   pass evidence explicitly weaker than FIX2 all-disjoint;
   extrapolation region split sweep/holdout halves with ≥50%
   failure-zone coverage and stage-0 feasibility proof),
   failing-family extrap floor ≥5/6, bar-7 no-trade floors,
   identity counterexample test with pre-stated rates, effort
   7–8 sessions.
2. **Your seed role:** at stage 0, after manifest hash +
   feasibility proof reported and approved, one seed number —
   your only protocol work.
3. **Fresh blind test path after this fix** (owner 12 clips / new
   corpus / 17-class draw) — can wait; CORA still waits either way.

## Amendment log (stress test A1–A6, S1–S4 → exact change)

| Item | Change in amended v2 |
|---|---|
| A1 stratum difficulty honesty | Interp bar 22→23/24, holdout 43→44/48, fresh 86→88/96 with fresh strata 46/48+42/48 (bars 4/6, §Range design); explicit statement pass evidence weaker than FIX2 all-disjoint, no "bars unchanged" claim (§Task card, bars preamble, release rule); failing-family holdout extrap floor ≥5/6 combined, each ≥1/2 (bar 6) |
| A2 failure coverage teeth | Coverage ≥50% of failure-zone width, intersect-only = retreat (§Range design); union-edge / centre-shift origin / multi-interval gap defined; extrapolation region ≤2.0× sweep width split sweep/holdout halves with ≥10% gap, sweep half ≥50% sweep width (not squeezed); worked feasibility arithmetic; stage-0 feasibility proof obligation before seed, infeasibility stops |
| A3 unified delta accounting | One Σ swing ≤0.25/route counting weight Δ, new terms full weight from zero (≤0.10 each), removals, anchor moves as max ramp change × weight, factor Δ × 1.0 (§Scope); A1-style term definition for weights, existing composites enumerated at stage 0; cap ceilings hard-gate ≤0.74, new/replacement caps ≤0.70, ultrasonic 0.85→0.74; every cap sample-level firing required, non-firing cap replaced/merged/removed (bar 17) |
| A4 stage-1 gate FIX2 strength | Stratum-split sweep interp ≥23/24 + extrap ≥21/24 composition-fixed; failing-family sweep extrap ≥5/6 each ≥1/2; bark-shape flipped or capped ≤0.70 in probe; hard-gate probe showing bar-10 floors attainable under ≤0.74 cap (§Stage gates) |
| A5 bar-7 no-trade floors | FIX2-96 per-family floors at observed values all families (pitched 5, mixed 5, tonal 6, motor/noise/sparse 7, rest 8; sum 85); ≥0.90 miss only named bark→layered ≤0.93, no new ≥0.90 anywhere, v2-96 zero ≥0.90; high-conf miss identities ⊆ named three (bar 7, protocol §7) |
| A6 identity test + diagnoses | Counterexample firing-rate test with pre-stated rates: Kun/Weight condition-met ≤13/130 + zero flips, burned calls ≥2/4, sustained_voice winner held; failure = identity-adjacent, stop-and-bound (§Scope); frog→bass and am_hum→voice mechanisms diagnosed with family-floor risk (D1, D6); bark label-flip attainability UNKNOWN stated (D1, stage-1 gate); D2 confidence wording corrected |
| S1 shape↔stratum rotation | Failing families same shape not extrap in both halves, manifest rotation table (protocol §5) |
| S2 holdout parity retention | Scored artefacts hashed + retained at scoring, Rust parity on same artefacts, second evaluation ≠ re-draw, no post-scoring changes (protocol §6, bar 17, stage 4) |
| S3 hard-gate margin formula | Formula form fixed in card: both OR paths via max of ramps, anchors bounded + stage-0 manifest-visible, sparse-duty exception proximity cap ≤0.65, ultrasonic form (§Scope) |
| S4 effort + interp-fitting stop | Effort 6→7–8 sessions (stage 2: 2→3 + 1 contingency); stage-2 stop/revert if extrap sweep regresses while interp improves (§Stage gates) |
