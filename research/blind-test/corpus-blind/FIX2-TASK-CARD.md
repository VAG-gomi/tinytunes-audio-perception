# TinyTunes naming fix 2 — clap family + confidence separation (Modder v4)

Status: **AMENDED v2 of this card, awaiting owner confirm/amend.
Card only — no code changed by this card, implementation NOT
authorized by this card.** Owner order 2026-12-15: "New card for
clap + confidence, fresh holdout", after the v2 implementation FAIL
(`FIX-REPORT.md` in this folder). ("v2 implementation" below always
means the uncommitted scored-competition code; "amended v2" means
this card revision.)

## Amendment log (2026-12-15, stress test 31/60)

Stress report: `FIX2-CARD-STRESS-TEST.md` (verdict CONFIRM WITH
AMENDMENTS). Original card SHA-256
`ebbdfe9e14d97a0cd6e9da5fd78d8c08364085eec31cebe12a47c56bedac12a3`.
Dispositions, one line each:

- **A1 cap count/budget:** six existing caps enumerated from code;
  "term" defined anti-smuggling; cap/coefficient bounds fixed;
  total budget **≤8 terms** (six existing retained + ≤2 new).
- **A2 confidence shape:** saturation/floor-share numeric bars
  (bar 18); zero-miss gap defined pass-by-vacuity with conditions;
  one-bit bimodal shape now fails.
- **A3 holdout author-blinding:** ranges + label sets owner-visible
  pre-tuning; mechanism-dimension disjointness with minimum gap +
  failure-neighbourhood coverage; **owner seed after manifest
  hash**; denominators never shrink; exclusion replacement fixed;
  duration multisets identical per half (means balanced).
- **A4 probe gate:** numeric gate, hashed probe artifact, owner
  approval at stage 0 and stage 1, LOFO pooled wording fixed.
- **A5 regression restored:** Kun/Weight baseline reference named
  (pre-v2 original); Kun/Weight window mean-confidence floor;
  parity gate cases + evidence/basis parity; old-fixture
  confidence gate.
- **A6 performance baseline:** restored to original pre-v2
  baseline; the quiet move to v2-baseline acknowledged and undone.
- **Diagnosis corrections:** margin 0.057 is not "wide" (winner
  term dominated); clamp share was UNKNOWN, not "many clamped".
- **Should-changes:** S1 applause/keyboard/reverberant-clap named
  as bounds; S2 clap sub-shape counts fixed; S3 effort 5–6
  sessions; S4 confidence basis string explicitly in scope.

## Baseline preserved exactly (OBSERVED 2026-12-15)

The uncommitted v2 implementation is the starting point and must not
be stashed, committed, discarded, or silently altered before this
card is confirmed. Recorded baseline:

- HEAD `fdf622f2e932dc28dabbce9f97eae14b2b4645d7` (v0.28.2.0,
  GitHub main, zip+SHA, no APK). Nothing from v2 is on GitHub.
- Modified, unstaged, nothing staged: `README.md` (+11/−2),
  `ministries/evidence.py` (+2/−1), `ministries/naming.py`
  (+407/−331), `rust/tinytunes-core/src/step6.rs` (+747/−109);
  4 files, 1167 insertions, 443 deletions.
- Untracked new files: `docs/naming-routing.md` (159 lines),
  `ministries/measure.py` (418), `research/tools/naming_route_fixtures.py`
  (448), `research/tools/naming_route_sweep.py` (125),
  `tests/test_naming_routes.py` (140).
- SHA-256 of the nine baseline files, in the order above:
  `fea58305…`, `3901de87…`, `31209762…`, `275d2ba3…`, `fd13c185…`,
  `362f3243…`, `ae0b9e55…`, `a586d675…`, `873bb16a…`
  (full hashes verified at card preparation; stage 0 re-verifies and
  records them in full before any edit — a mismatch stops the work
  and returns to the owner).
- v2 result being repaired: burned-24 **18/24** all stratum floors,
  pilot **6/6**, fixtures **93/96** (sweep 47/48, holdout 46/48),
  burned confidence gap 0.178, Kun/Weight guard pass, Python 154 /
  Rust 32 green, Python↔Rust parity exact. Failed bars, exactly
  three: **clap_trains 6/8** (bar ≥7/8), **holdout confidence gap
  0.045** (bar ≥0.10, both misses high-confidence), **fixtures-96
  confidence gap 0.132** (bar ≥0.15, 2/3 misses high-confidence).
  The v2 holdout is burned; iterating against it would be fitting.

## Task card

- **Target:** the uncommitted v2 scored-competition namer above.
- **Requested behavior:** (1) clap/hit-train texture stops losing to
  sparse at slow regular rates and to noise on boom/crackle shapes;
  (2) naming confidence separates right from wrong on **unseen**
  fixture variants, per set, without diluting, retreating into
  mixed, or capping everything — i.e. the two v2 confidence bars
  pass on a fresh holdout that did not exist when the fix was tuned.
- **Must remain unchanged:** every v2 bar that passed becomes a
  regression bar below at the same value (nothing weakened); label
  vocabulary (no new labels, no renames, high-frequency labels
  hard-gated only); hard gates (audibility/DC/ultrasonic/antiphase/
  too-short/core-bound) and their labels; zero identity claims;
  UNKNOWN honesty; proof_state `tuned-on-known`, confidence
  `calibrated-on-fixtures`; decoder/picture/tempo/sections/NPC/
  `.ttml`; no APK on GitHub; CORA and the answer dataset still wait;
  fresh blind test still owed before any blind claim.
- **Risk level:** medium. Narrower than v2 (two mechanisms, most
  routes frozen), but confidence is a global surface: a formula
  change moves every label's confidence, including Kun/Weight
  segments and burned matches. Rollback: the baseline hashes above;
  if released, git revert of the fix commit(s).

## Three-ways thinking check (each with a concrete check)

- **Meta-cognition.**   Assumption named: margin over the runner-up
  measures certainty. v2 refutes the strong form — both holdout
  misses won over the *wrong* runner-up comparison (margins 0.057
  and 0.128; 0.057 is **not** wide, and that miss's confidence came
  mostly from the winner-score term, 0.398 of 0.885 — corrected per
  stress test), so margin plus winner score measured agreement
  with itself.
  Missing information: whether the winning route's own evidence is
  internally contradicted (a sparse winner whose events are regular
  hits; a percussive winner with pitch present in every frame).
  **Concrete check:** stage-1 confidence probe — a counter-evidence
  signal must separate sweep misses from sweep matches by the numeric
  bar in Stop conditions before any formula change is accepted; if
  no candidate signal separates, confidence is bounded/relabelled,
  not re-constant-tuned.
- **Paradoxical-cognitive.** Two truths: (1) routing is strong —
  93/96 fixtures, 46/48 holdout, 18/24 burned from 5/24; (2) the
  same system's confidence on unseen variants is nearly uninformative
  (gap 0.045). Mechanism holding both: competition fixed *which*
  route wins; confidence still only asks *by how much*, and the
  formula can saturate (mean match confidence 0.900 on holdout;
  the share actually at the 0.95 clamp was never reported and is
  **UNKNOWN** — mean 0.900 is consistent with zero clamped calls;
  corrected per stress test), compressing any gap from above.
  **Concrete check:** confidence distribution reported per set
  (mean, share at the 0.95 clamp, share at the 0.60 floor, share
  ≥0.75, miss count) beside the gap, with numeric distribution
  bars (bar 18): a fix that earns the gap only by pushing matches
  into the clamp, only by parking them at the floor, or only by
  dragging all confidence down against the match floors, fails
  the card by number, not by promise.
- **Asymmetry.** Stored: winner + margin. Discarded: the losing
  routes' absolute evidence and the winner's counter-evidence —
  exactly where both confident misses lived. Also discarded in v2:
  clap sub-shape (slow regular train vs boom/crackle are different
  textures sharing one family name; each failed to a different
  neighbour). **Concrete check:** confusion matrices per set with
  clap sub-shapes reported separately; evidence string names the
  counter-evidence cap when one fires, so the discarded signal
  becomes visible in output, not only in tuning.

## Diagnosis with numbers (OBSERVED from FIX-REPORT + re-measured)

Feature values below were re-measured 2026-12-15 by regenerating
the deterministic v2 clap/tonal fixtures and running the baseline
`naming_features`/`route_scores` read-only; they reproduce the
report's labels and confidences (clap v3 noise 0.60, clap v4 sparse
0.89, tonal v4 percussive 0.82). The v2 holdout is burned, so
inspecting it for diagnosis is legitimate; tuning against it is not.

### D1. Clap failure is two sub-shapes losing to two neighbours

Ordinary clap bursts (variants 0,1,2,4,5,6): flatness ≈0.64,
partials 0.62–0.65, centroid ≈2.8 kHz, pitch presence 0.
Passing slow trains: v0 onset 2.0/s → percussive 0.733 over sparse
0.640; v2 onset 2.25/s → 0.800 over 0.591; v6 onset 2.36/s → 0.800
over 0.568. **Failing v4 (holdout): onset 1.6/s — the slowest train —
quiet fraction 0.880, active-span quiet 0.862, env_cv 3.70, crest
26.0, onset regularity 0.728 (highest of the family), syllabic share
0.538 → sparse 0.724 over percussive 0.667.** Mechanism (INFERRED
from route terms): at 1.6/s the sparse side terms are still nearly
ungated (`_inv_ramp(onset,1.5,3.0)` ≈ 0.93) while the percussive
hit composite is still ramping (`_ramp(onset,1.0,2.0)` = 0.60); the
two features that say "hit train, not sparse events" — regularity
0.728 and syllabic articulation 0.538 — are used by percussive but
never counted *against* sparse. The boundary is onset-rate
position, not texture: the same shape at 2.0/s passes.

Boom/crackle shape (variants 3,7; expected percussive or sparse):
flatness 0.80, centroid ≈5.33 kHz, treble share 0.31, onset
6.0–6.5/s, env_cv 1.71–1.78, quiet 0.57–0.61, regularity 0.
**v3 → noise 0.555 over percussive 0.540 (margin 0.015, contested,
confidence 0.60); v7 → percussive 0.546 over noise 0.536 (margin
0.010, confidence 0.60).** Mechanism: the noise route's bed-
continuity gate passes on active-span quiet (0.55–0.60) despite
env_cv 1.7 saying "events, not bed"; percussive loses its
envelope-band term entirely at env_cv >1.3 and its fast-hit leg at
env_cv >0.9, so boom texture is scored as a bed with pops. This
failure is a near-tie label flip with honest confidence — a routing
defect, not a confidence defect.

Refutation attempts the fix must survive: true-sparse fixtures
(isolated events, duty <0.2) must stay sparse — regularity/syllabic
evidence must not drag genuine sparse events into percussive;
noise_pops/padded_noise/quiet_eventful_noise must stay noise —
env_cv evidence must not drag eventful beds into percussive
(the v0.28.2.0 rain/frying lesson); burned clapping (percussive
match) and pilot drum/scratching must hold.

### D2. Margin confidence cannot see counter-evidenced wrong wins

Current formula (OBSERVED, `naming.py`): `0.45 + 0.55·winner_score
+ 0.65·margin`, near-tie (margin <0.02) capped 0.60, specific-label
floor 0.60, cap 0.95, plus **six** hand-written contested-evidence
cap branches (enumerated in D3-D; the original card's "five" was
wrong, stress-test A1). The two holdout misses:

- clap v4: sparse 0.724, margin 0.057 → 0.45+0.398+0.037 = **0.89**.
  Counter-evidence present but unused: regularity 0.728, syllabic
  0.538, onset 1.6/s of broadband hits.
- tonal_high v4 (chirp shape): percussive 0.517, margin 0.128 →
  0.45+0.284+0.083 = **0.82**. Counter-evidence present but unused:
  pitch presence 1.0, partials 0.905, flatness 0.141 — a pitched
  source in every frame called hits. The existing percussive cap
  requires formant >0.30 *and* syllabic >0.50 *and* presence >0.40;
  chirps have formant 0, so the cap never fires.

Three compounding causes: (1) the 0.45 intercept plus winner-score
term puts even a 0.52-score winner at 0.74 before margin is added —
absolute weakness is barely priced; (2) matches may saturate
toward the 0.95 clamp (holdout mean match 0.900; clamp share
UNKNOWN, measured at stage 0 on the v2 sets before any tuning),
so the gap is compressed from above and cannot reach 0.10 while
misses sit at 0.82–0.89; (3) counter-evidence caps are six ad-hoc
rules that happen not to cover the two observed contradiction
shapes. Burned-24 separation
passed (gap 0.178, zero high-confidence misses) because burned
misses happened to win narrowly or trigger caps — INFERRED: that
pass is partly luck of the burned set, which is why the fresh
holdout, not the burned set, is the confidence judge in this card.

### D3. Second-signal options, evaluated

- **A. Absolute winner score alone.** Rejected: clap v4's wrong
  winner scored 0.724 (higher than correct tonal pad wins at
  0.543); score magnitude does not separate these misses.
- **B. Feature novelty vs fixture envelope** (distance of the
  feature vector from sweep-fixture ranges). Rejected as the main
  signal: clap v4 sits *inside* the sweep envelope (near-identical
  to passing v0 except onset rate), so novelty reads "familiar" on
  a miss; it would also penalise real burned audio for being real,
  threatening the burned match-confidence floors, and adds an
  envelope-storage/parity surface. May be reported as evidence
  text only, never as a confidence term in this card.
- **C. Calibration mapping fitted on sweep** (Platt/isotonic from
  margin to empirical accuracy). Rejected: sweep has ~1 miss in 48;
  a mapping fitted on author fixtures with almost no misses encodes
  the author's fixtures, not correctness, and cannot price
  counter-evidence it never saw.
- **D. Generalised counter-evidence caps + de-saturated formula
  (RECOMMENDED).** Confidence = monotone function of winner score
  and margin, minus/capped by a small pre-registered set of
  mechanism-named contradiction terms computed from existing
  shared-measurement features (regularity, syllabic share, pitch
  presence, partials, flatness, env_cv, active-span quiet — no new
  identity features, no new measurement unless stage-0 audit proves
  one necessary and Rust-parity feasible).

  **Existing caps enumerated (OBSERVED, `naming.py:461–488`, six
  branches; near-tie cap is separate and carried):**

  | # | Winner | Condition (all must hold) | Cap |
  |---|---|---|---:|
  | C1 | percussive | formant >0.30, syllabic >0.50, pitch presence >0.40 | 0.70 |
  | C2 | percussive | bass share >0.70, centroid <200 Hz | 0.65 |
  | C3 | pad | onset rate >2.0/s | 0.65 |
  | C4 | voice / voice_range | onset rate >8.0/s | 0.65 |
  | C5 | bass | partial fraction <0.55 | 0.62 |
  | C6 | percussive | active-span quiet <0.02, env_cv <0.70, quiet <0.02 | 0.65 |

  **Term definition (anti-smuggling, A1):** one counter-evidence
  term = one cap rule for one winner route (the voice/voice_range
  pair counts as one route, as in C4), whose condition is a
  conjunction of **at most 3** single-feature tests, each test one
  named feature against one stated threshold anchor (or one ramp
  with two stated anchors). No OR, no max/min composite, no nested
  condition, no feature arithmetic inside a test — a composite
  hiding five sub-caps under one count is a card violation.
  **Bounds:** cap values in [0.60, 0.75], multiples of 0.01; if a
  term is implemented as a continuous penalty instead of a cap,
  its coefficient is a multiple of 0.05 and ≤0.35, applied once.
  Each term names the one texture contradiction it prices.

  **Total budget ≤8 terms:** the six existing caps are retained
  (re-expressed under the term definition, values may re-sweep
  inside the bounds) plus **at most 2 new terms**, the two the
  diagnosis demands: sparse-winner regularity/syllabic hit
  evidence, and percussive-winner pitch-presence/partials evidence
  (the chirp shape C1 misses). No existing cap may be merged or
  dropped to make room — merging is exactly the smuggling A1
  forbids; dropping one is a deviation requiring mechanism +
  regression evidence reported before delivery. Coefficients/caps
  swept on fresh sweep variants only; formula monotone
  non-decreasing in winner score and margin, monotone
  non-increasing in each counter-evidence term; specific-label
  floor 0.60, cap 0.95, near-tie cap 0.60, mixed fixed 0.50 — all
  carried from v2. Saturation is barred numerically (bar 18), and
  the match floors (mean ≥0.70, ≥half ≥0.75) prevent earning the
  gap by global deflation.

## Fresh holdout protocol (the anti-fitting core)

The v2 fixture suite (manifest sha256 `1af2041d…`) is burned as a
tuning target: its sweep and holdout variants, ranges, and seeds
must not be reused. A **fresh fixture suite** replaces it for the
fixture bars, at identical integers: **12 families × 8 = 96**
(48 sweep-visible + 48 holdout), same family names, expected
texture label sets enumerated in the manifest exactly as v2
(widening a label set is a card amendment, never a manifest edit).

Hashing alone does not blind the author (stress-test A3): the same
agent writes ranges, generator, and labels, then tunes. The
protocol therefore blinds by owner visibility + owner seed, not
by sealing:

1. **Ranges and labels owner-visible before tuning.** Stage 0
   writes the fresh manifest and shows it to the owner **in full**
   before any sweep, tuning, or probe run: per-family sweep and
   holdout parameter ranges, expected label sets, shape roster and
   per-half shape counts, duration assignment, exclusion criteria.
   Only the *drawn variant parameters* are sealed (by hash,
   reported before tuning). Sealing ranges would blind the owner,
   not the tuner.
2. **Mechanism-dimension disjointness + failure-neighbourhood
   coverage.** Per family the manifest names the mechanism
   dimension(s) (the dimension the v2 failure/boundary lived on,
   e.g. clap onset rate and boom env_cv). Sweep and holdout
   sub-ranges are disjoint **in the named mechanism dimension**
   with a stated minimum gap of at least 10% of the v2 range width
   in that dimension, and disjoint from the v2 ranges in that same
   dimension, proven by an owner-visible overlap-audit table.
   Disjointness in a trivial dimension does not count. Holdout
   ranges must **cover the failure neighbourhood**: where v2
   observed a miss or a near-tie boundary, the holdout range must
   intersect that zone — concretely, clap holdout must include
   slow regular trains covering onset 1.4–1.8/s (the 1.6/s failure
   zone) and boom/crackle shapes with env_cv ≥1.5; each other
   family lists its boundary zone in the manifest or states none
   was observed. Retreating from the failure zone fails stage 0.
3. **Owner seed after manifest hash.** Manifest + generator are
   hashed and reported; the owner approves stage 0 and then gives
   **one seed number** (his only work, as corpus-blind seed 7).
   Variant parameters are drawn by PRNG with seeds derived
   mechanically as sha256(manifest ‖ owner_seed ‖ family ‖
   variant), never hand-picked and not grindable before the
   manifest is fixed, because the seed does not exist yet. No
   owner seed = no draw and no tuning.
4. **Denominators never shrink.** No variant may be excluded,
   regenerated, or re-seeded after generation except under
   pre-registered technical criteria (e.g. clipping, silence)
   stated in the manifest. An excluded variant is replaced by the
   next PRNG draw from the same family/shape/duration slot
   (seed-stream continuation defined in the manifest), each
   exclusion and replacement logged with its criterion; if the
   replacement also fails the criterion, the slot counts as a
   **miss** in every denominator (/96, /48, /8, /4 never shrink).
5. **Shapes and durations balanced by construction.** Per family,
   sweep and holdout carry the **identical shape multiset and
   identical duration multiset** {5, 5, 20, 60} s (mean 22.5 s
   each half — the v2 {5,5,20,28}/{5,16,20,60} split, means 14.5
   vs 25.25 s, was identifiable by length and confounded duration
   extrapolation with holdout difficulty; corrected). Shape↔
   duration pairing is rotated per family by a manifest-fixed
   offset so shape is orthogonal to duration. Every named
   counterexample shape (short bark/caw, pitched drum, motor hum
   vs sustained voice, low-partial residue, tonal alarm/bell/
   horn/chirp, padded bed, quiet eventful noise, boom/crackle
   clap, slow regular clap) appears in **both** halves at the
   count in the manifest shape table — no shape is holdout-only
   (untuned) or sweep-only. Clap halves are exactly 2 boom/crackle
   + 2 slow-regular each (S2), so clap ≥7/8 must be earned on the
   two failure sub-shapes, not on easy ordinary bursts.
6. **Holdout scored once.** Holdout variants are generated and
   scored exactly once, at the end, after all tuning is frozen.
   Any tuning after holdout scoring burns the fresh holdout and
   fails the card by rule; the report states the scoring order.
7. **Old suite demoted to burned regression.** The v2 96 fixtures
   are reported whole (labels + confidence) and gate as regression
   (bar 7): labels ≥86/96, clap ≥6/8, tonal ≥7/8, others 8/8, and
   confidence no worse than v2 (gap ≥0.10, high-confidence misses
   ≤2, zero misses ≥0.90, distribution bar 18) — known numbers,
   fitting them proves nothing new, wrecking them proves harm.

Named bounds, not in the fresh suite (S1): applause crowd,
castanets/keyboard typing, reverberant or very quiet claps
(absolute −50 dBFS floor interaction). The fix makes no claim on
these shapes; the fresh blind test may expose them.

## Scope bounds

**May change** (swept on fresh sweep variants only, checked against
burned/pilot/Kun/Weight as regression):

- Sparse, percussive, and noise route terms/weights, within the v2
  A5 spec (≤6 terms/route, weights multiples of 0.05, per-route sum
  ≤1.00, [0,1] scores) — specifically terms pricing regularity/
  syllabic hit evidence against sparse, and env_cv/event structure
  against noise, per D1.
- The confidence formula and counter-evidence term set, within the
  D3-D bounds (≤8 terms under the A1 term definition, monotonicity,
  floor/cap/near-tie/mixed values carried).
- Evidence string wording to name a fired counter-evidence cap,
  and the confidence `basis` string updated to name counter-
  evidence alongside margin (S4) — Python and Rust identically.
- Fresh fixture generator/manifest/sweep tooling in
  `research/tools/`, tests, docs/CHANGELOG/README wording.

**Frozen** (change only on regression demand, reported as deviation
with mechanism before delivery, and re-swept from fresh sweep):

- Voice, voice-range, pad, bass, layered route weights/terms.
- Label vocabulary, hard gates, mixed floor 0.35, tie priority,
  rounding spec (features/scores 6dp round-half-even, confidence
  2dp, fixed summation order — v2 A5 carried verbatim).
- Shared measurement feature set, unless stage-0 audit proves a
  needed feature missing; any addition needs Rust parity and a
  performance check. No identity-like features (bark/caw-vs-call
  separation remains refused, v2 A3 bound stands).
- Rust mirror must track every Python change under the same parity
  spec; a confidence term that cannot reach exact Rust parity does
  not enter.

## Acceptance bars (fixed before implementation, integers, none weakened)

Arithmetic shown: fresh fixtures 12 × 8 = 96; holdout 12 × 4 = 48;
burned stratum floors 4+2+3+2+3+3 = 17 ≤ total bar 18; clap fresh
family = 4 sweep + 4 holdout = 8. Confidence definitions as v2:
gap = mean match confidence − mean miss confidence; high-confidence
miss = miss at ≥0.75. **Zero-miss rule (A2):** if a set has zero
misses, its gap passes by vacuity **only if** that set's match
floors and distribution bar 18 also pass; every reported gap is
printed with its miss count beside it (a one-miss gap is fragile
and is labelled so). Distribution shares are counts over matches:
clamp share = matches at exactly 0.95 / matches; floor share =
matches at exactly 0.60 / matches. All v2 passed bars reappear at the same
values as regression bars; the three failed bars reappear repaired
on fresh evidence at the same values.

| # | Bar | Value |
|---|---|---|
| 1 | Burned-24 strict, zero identity | **≥18/24** |
| 2 | Burned stratum floors voice/bass/noise/sparse/percussive/tonal | **≥4/5, ≥2/3, ≥3/4, ≥2/4, ≥3/4, ≥3/4** |
| 3 | Pilot-6, zero identity | **6/6** |
| 4 | Fresh fixtures total | **≥86/96** |
| 5 | Fresh fixtures per family (incl. **clap ≥7/8**) | **≥7/8 every family** |
| 6 | Fresh holdout total / per family | **≥43/48**, **≥3/4 per family** |
| 7 | Old v2 fixtures regression | labels **≥86/96**; clap ≥6/8, tonal ≥7/8, others 8/8; confidence gap **≥0.10**, high-conf misses **≤2**, misses ≥0.90 **0** |
| 8 | Burned confidence: gap / high-conf misses / misses ≥0.90 / mean match / matches ≥0.75 | **≥0.15 / ≤1 / 0 / ≥0.70 / ≥half** |
| 9 | Pilot mean match confidence | **≥0.65** |
| 10 | **Fresh fixtures-96 confidence**: gap / high-conf misses / misses ≥0.90 / mean match / matches ≥0.75 | **≥0.15 / ≤⌊10% of misses⌋ / 0 / ≥0.70 / ≥half** |
| 11 | **Fresh holdout-48 confidence**: gap / high-conf misses / misses ≥0.90 | **≥0.10 / ≤1 / 0** |
| 12 | Anti-retreat: specific-label floor; mixed caps burned/pilot/fresh-fixtures/fresh-holdout | **0.60; ≤2/24, 0/6, ≤8/96, ≤4/48** |
| 13 | Kun guard vs **pre-v2 original baseline** windows/share (0.851): whole dense bass-heavy; window agreement; voice flips; bass+layered share drop; window mean confidence | **held; ≥85/94; 0; ≤10pp; ≥0.65** |
| 14 | Weight guard: same form vs pre-v2 original baseline (share 0.694) | **held; ≥33/36; 0; ≤10pp; ≥0.65** |
| 15 | Performance: naming runtime vs **original pre-v2 stage-0 baseline** (Python; burned-24 42.50 s reference) and vs v2-candidate baseline (Rust, no original recorded — bound stated) | **≤150%** each, Python and Rust; segment count unchanged; ratios vs both baselines reported |
| 16 | Suites, none weakened/deleted | **Python ≥154, Rust ≥32** (v2 counts, may grow) |
| 17 | Python↔Rust parity exact (label + confidence + naming evidence + confidence basis), incl. near-ties and every counter-evidence cap firing ≥1 case; `gate_step6.py` GATE PASS incl. clicks near-tie | fresh 96/96, old fixtures 96/96, burned+pilot 30/30, Kun 94/94, Weight 36/36 windows; evidence-channel outputs unchanged vs v2 baseline except additive keys |
| 18 | Confidence distribution per set (fresh-96, fresh holdout-48, burned-24, old-96): clamp share / floor share of matches | **≤50% at 0.95 clamp; ≤25% at 0.60 floor**, every set; near-tie-cap share reported |

Anti-gaming, carried from v2 A2 and extended by stress-test A2:
confidence judged **per set**, never combined; match-confidence
floors block global deflation; mixed caps + specific-label floor
block retreat; distribution bar 18 blocks the one-bit bimodal
shape (half of matches at the 0.60 floor fails the ≤25% floor
share; half at the 0.95 clamp is the ceiling, not a target);
near-tie-cap share is reported so margin engineering is visible;
the fresh holdout blocks fixture dilution because its variants
did not exist during tuning and its ranges were owner-visible
before tuning. Kun/Weight window mean-confidence floors (bars
13–14) guard the global formula change on real music segments,
and confidence movement on Kun/Weight is explained in the report. Confusion matrices reported whole per set (fresh sweep,
fresh holdout, old fixtures, burned, pilot — five matrices, none
merged), clap sub-shapes separated, per-stratum burned results
listed. Proof state stays `tuned-on-known` /
`calibrated-on-fixtures` whatever the outcome.

## Effort, stage gates, stop conditions

- **Stage 0 — baseline + manifest (1 session, owner approval
  gate):** re-verify baseline hashes; measure v2 clamp/floor
  shares on the v2 sets (the UNKNOWN in D2); write fresh manifest
  (owner-visible ranges/labels/shapes/durations, mechanism
  dimensions, failure-neighbourhood coverage, overlap audit);
  hash manifest + generator; report to owner. **Gate: owner
  approves the manifest and gives the one seed number; no draw
  or tuning before both.** Drawn-parameter hashes reported after
  the draw, before tuning.
- **Stage 1 — confidence-signal probe (1 session, numeric
  go/no-go, owner approval gate):** counter-evidence candidates
  (≤8 terms, A1 definition) evaluated on fresh sweep variants +
  burned/pilot regression. **Numeric gate, all required:**
  (a) if fresh sweep misses ≥3: every sweep miss capped to
  confidence **≤0.70**, sweep gap **≥0.15**, sweep mean match
  ≥0.70, ≥half of sweep matches ≥0.75, distribution bar 18 on
  sweep; (b) if sweep misses <3: leave-one-family-out — tune
  caps/formula excluding one family, score that family, pool all
  left-out predictions across families into **one pooled gap**
  (per-family table reported beside it; a left-out family with
  zero misses contributes matches only and its gap is vacuous) —
  pooled gap **≥0.10** with pooled misses **≥3**, pooled mean
  match ≥0.70, ≥half ≥0.75, bar 18 pooled. Pooled misses <3 =
  probe **inconclusive**, which is a stop, not a pass. LOFO here
  measures cap transfer, not full signal validity, and is
  reported as such. The probe artifact (candidate terms,
  coefficients, per-set numbers, miss counts) is written and
  **hashed before any stage-2 edit**; **owner approves stage 1**
  before stage 2 begins. Failure/inconclusive = stop: confidence
  bounded/relabelled honestly (evidence-strength wording, lower
  caps), report to owner, do not proceed to formula tuning on
  hope.
- **Stage 2 — clap contest + confidence formula (1–2 sessions):**
  sparse/percussive/noise terms and confidence swept on fresh
  sweep only; burned/pilot/Kun/Weight/old-fixtures regression
  checked after each accepted change. Clap sweep is 2 boom +
  2 slow-regular (protocol point 5). **Stop:** if clap sweep
  cannot reach ≥3/4 with at least 1/2 in each sub-shape, or any
  regression bar (1–3, 7–9, 13–14) breaks and cannot be restored
  inside scope bounds, stop and report the bound — do not unfreeze
  other routes silently, do not fit burned clips. If tonal repair
  proves to need frozen pad-score changes, that is a named stop,
  not a silent unfreeze.
- **Stage 3 — Rust mirror + parity (1 session):** port terms and
  confidence; parity bar 17 incl. near-tie, every cap firing,
  evidence/basis strings, and `gate_step6.py`.
- **Stage 4 — holdout scoring once + docs/release (1 session):**
  freeze, score fresh holdout once, full bar table, report.
  Total **5–6 sessions** (S3), owner approval at stage 0 and
  stage 1 gates, owner report at any later gate where a bar is
  at risk. Stage artifacts (manifest, probe, sweep log, holdout
  scoring order) are hashed as produced — an unrecorded stage is
  a deviation, per the v2 B′ lesson.
- **Release rule:** only if **all** bars 1–18 pass — commit, push
  main, CI green on head, fixes-line release zip+SHA only, **no
  APK**, local HEAD = GitHub main verified, visitor-visible release
  link in the report. Any bar failed: no commit/push/release as
  passed; implementation stays uncommitted for owner ruling, fresh
  holdout is burned and named so, report leads with the failures.
- **Bounded honest naming is an acceptable outcome; a fitted pass
  is not.** If confidence separation proves unreachable inside the
  D3-D bounds, the honest outcome is relabelled confidence with
  stated caps — proposed to the owner, never shipped silently.

## Out of scope

CORA/learning, answer dataset, identity/instrument/word naming,
learned classifier or calibration mapping, novelty-as-confidence,
label vocabulary breaks, denser pitch tracking, melody-input voice
terms, structured evidence-schema fields, decoder/picture/tempo/
sections/NPC/`.ttml` changes, APK, re-running seed 7/pilot/v2
holdout as proof, tuning on burned-24 or v2 fixtures as sole
evidence, fresh blind test itself (still owed after, own ruling).

## Owner decisions needed

1. **Confirm/amend this amended card:** D3-D scope (counter-
   evidence caps + de-saturated formula, **≤8 terms** = six
   existing retained + ≤2 new, A1 term definition), fresh-suite
   protocol (owner-visible ranges/labels, mechanism-dimension
   disjointness + failure-neighbourhood coverage, identical
   shape/duration multisets per half, old-fixtures demotion),
   bars table (especially distribution bar 18 replacing
   report-only saturation, Kun/Weight mean-confidence floors,
   restored performance baseline). No label ruling needed.
2. **Your seed role:** at stage 0, after the manifest hash is
   reported and you approve it, you give **one seed number** —
   that is your only work in the protocol, and it is what makes
   the fresh holdout ungrindable. No seed, no draw.
3. **Fresh blind test path after this fix** (owner 12 clips / new
   corpus / smaller 17-class draw, weaker label) — can wait until
   the fix lands; CORA still waits for that answer either way.
