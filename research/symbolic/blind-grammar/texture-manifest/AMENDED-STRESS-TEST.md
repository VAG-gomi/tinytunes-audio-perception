# Design A texture blind exam — adversarial stress of amended manifest

**Date:** 2026-12-17 · **Manifest under stress:** `MANIFEST.json`
sha256 `b5f7a8b251d6433143d77a0116d84043c107d7b430be9455a4e13ddf73f18b99`
· Owner rulings taken as fixed: grouped-8, CORA option 1
(texture evidence only), pad sustained-only with stop if below
minima (FSD50K sustained subset 31 clips / 10 uploaders /
capped-selectable 21, below 41/16). Prior stress M1–M10 in
`STRESS-TEST.md` (34/60 on superseded hash `f188ab50…`);
T-d probe in `td-probe/TD-PROBE-REPORT.md`.
**This stress edited no manifest byte, downloaded no audio, took
no seed/draw, trained nothing, committed/pushed/released
nothing, upgraded no claim.** Proof stays
`tuned-on-known / calibrated-on-fixtures`; blind kind naming
stays FAIL-known; grammar gate unchanged.

## Verdict

**Score 40/60 (was 34/60). The amendment is real, not cosmetic:
most of M1–M10 is genuinely folded into the hash, and the
remaining gaps are now mostly named gates rather than silent
holes. This hash is approvable as design-only. It is NOT yet
the final binding manifest for pool acquisition or seed** —
for reasons the manifest itself mostly states (pad STOP on
current source, HF recount owed, frozen scripts do not exist,
attainability burn-risk not yet ruled) plus five must-changes
below that refutation exposed inside the folded text (counts
cited were measured under pre-amendment screens; pool-freeze
size and ear-subset selection are unpinned, which is where
builder discretion could still enter; the fingerprint
fresh-control bar is arithmetically too weak for pool-scale
pair counts; ear normalization is incomplete; confidence/PASS
semantics still contradict the bar-list title). No bar needs
lowering; every must-change is a pin, a recount, or a sequence
fix in the next amended hash.

## Independent verification (executed, read-only)

- `sha256sum MANIFEST.json` = `b5f7a8b2…8b99` — matches task.
- `build_manifest.py --check` → `CHECK PASS byte-identical`
  (exit 0). Hash reproducible from current pinned sources.
- `programme.py --smoke` → **19/19 PASS**, exit 0 (count now
  matches the amended STATUS/STAGE-REPORT amendment sections;
  the 13/13 in the historical sections is the old hash's).
- `programme.py pool|seed|draw|predict|ear|score|bogus` → all
  STOP, exit 2. Skeleton refuses every operational stage.
- Candidate pin re-hashed by hand: all 7 pinned files match;
  all 39 dirty/untracked files in `dirty_files_sha256` match
  current bytes; `git status --porcelain` shows exactly those
  39 lines (no untracked directory, rename, or deletion today);
  producer fingerprint recomputed from
  {base_commit, pinned, dirty} matches the manifest value.
  All 15 `pinned_source_files_sha256` entries match.
- Burned registry: 115 unique IDs; 70 unique real-bark
  uploaders; ESC-known 6 names match the manifest breakdown;
  union = 75 unique, overlap exactly {`toiletrolltube`}. M3
  arithmetic is exact, not asserted.
- Ear lists: 94 acceptable phrases (EN+BN), 94 unique after
  the manifest's normalization, **zero cross-stratum overlaps**
  — the M8 overlap attack now fails against the lists.
- Binomial bound recomputed: at true 70%/stratum,
  P(one floor ≥14/20) = 0.608, all 8 floors = **1.87%** —
  manifest's "~1.9%" is exact. At true 80%/stratum all-floors
  pass is still only 48%; at 85%, 84%. The attainability
  warning is not rhetoric.
- Candidate rule order/thresholds read in
  `ministries/naming.py` `name_from_features`: gates → sparse
  (quiet ≥0.5, onset ≤3, env_cv ≥1.0) → HF (above-core share
  ≥0.5 or centroid ≥8 kHz; tonal split partial >0.88) → noise
  → percussive (onset ≥2.5 & env_cv >0.8, or ≥4 & ≥0.62) →
  voice-like (pitch_conf ≥0.8, pitch ≤200 Hz, partial >0.9,
  onset <2) → pad (partial >0.98, pitch_conf <0.6) →
  voice-like-range (pitch_conf ≥0.6, 70–500 Hz, partial >0.9,
  onset <1) → bass (partial >0.88, bass share >0.35) → layered
  (partial >0.88, no rhythmic requirement in code despite the
  name) → mixed. Manifest's rule-order string and per-stratum
  threshold claims match the code.

## M1–M10 fold audit (truly folded, or only relabelled?)

| # | Verdict | Evidence / residual |
|---|---|---|
| M1 minima 41 + partition + allocation | **Partial** | 41/16, partition certificate, scarcest-first fixed order all in hash. But no count in the manifest was measured under the amended rules (see A1); certificate method is "max-flow/greedy" (greedy can fail a feasible partition — which one binds?); draw attempt-cap deferred to the future script, and cap-exhaustion ≠ no legal partition; cross-strata claiming is feasibility-blind (an uploader with 1 pad clip and 20 sparse clips is claimed by pad first — deterministic, but can manufacture a later STOP another allocation would avoid, inviting discretionary reallocation). |
| M2 per-family modifier | **Partial** | Canonical material no longer killed for pad/layered strata. But pad exception is silent on `layered`/`loop` (allowed or excluded?); modifier list omits `atmospher*` that the pad family rule requires; keyword mechanics (substring vs token, fields, stemming) and the exact single-note text strings are unpinned; global `echo`/`reverb` exclusion still kills canonical sustained organ in a reverberant space. Recount under the exact amended screen not yet run. |
| M3 ESC uploaders | **Folded** | 75 verified by execution above; build asserts T-d exclusion totals; names in hash. |
| M4 attainability | **Folded as gate** | Woodpecker/alarm removed; per-stratum routing risks + exact binomial bound in hash; seed explicitly blocked until owner accepts burn risk or rules redesign; bars not lowered. Residual: three canonical counterexamples remain unnamed (cricket fundamental also typically below 8 kHz, so "cricket is the stronger HF family" is itself optimistic; Mechanical_fan hum is tonal/stable-pitch and routes voice-range/layered, not noise; sparse Typing/Clapping routes sparse, and the noise route runs *before* percussive so flat-spectrum drum/typing can land in noise). These are mapping risks the exam measures — but the owner should accept burn risk knowing them, so name them. |
| M5 provenance | **Folded** | Floor/UNKNOWN/ear bars now `[proposal]`, per-stratum ≤6/20 flagged new, headline `[inherited]`. |
| M6 pin verification | **Mostly folded** | Build verifies all 7 pinned files (executed above); scored field = whole-file `name`, timeline diagnosis-only; decode config pinned; dirty tree hashed; producer fingerprint defined in pinned build script and recomputed. Residual (should-change): FFmpeg binary/version and Python runtime unpinned; dirty-file parser silently skips untracked directories/renames/deletions (none exist today — verified — but a future rebuild could hide one instead of failing closed). |
| M7 fingerprint | **Partial** | Collision disposition (burned-collision excluded, within-pool pair both quarantined, recount, STOP below minima, no favourable listening) and fresh-control bars are in the hash. But: algorithm pointer dangles — "see `landmarks()` in build script", and no `landmarks()` exists in this directory's build script; fresh controls may reuse the same burned clips the 0.10 threshold was fitted on (not independent), transform set and texture coverage unpinned (sparse-only bound can survive the "fresh" test); and the distinct-pair bar is arithmetically too weak at pool scale (A3). |
| M8 ear scoring | **Mostly folded** | Mechanical exact-match after stated normalization, ambiguous unqualified words agree with no stratum, overlaps verified zero, priming/base-rate bound disclosed, burden honestly re-estimated (45–70 min, ≤25 min sessions). Residual: ear-subset selection rule absent (A2); normalization incomplete (A4); calibration answer format unstated (category name vs exact acceptable phrase — the latter turns 18/24 partly into phrase recall, which should be a stated bound, not a discovery). |
| M9 blindness / frozen scripts | **Gate-deferred, correctly blocked** | Anonymized-list hash stage, frozen draw/predict/score/ear script hashes in a further amended hash *before* seed, no-manual-inspection-after-freeze, discretionary exclusion voids attempt. None of it exists yet — the manifest says so and seed is blocked until it does. That is honest folding of the requirement, not completion. Pool-freeze size gap (A2) sits inside this item. |
| M10 attempt budget | **Mostly folded** | One attempt per frozen candidate; unchanged-candidate reserve-B rerun forbidden as partition seed-searching; B blindness bound disclosed. Residual: "changed candidate" undefined — a cosmetic byte change + fresh partition could retry a materially identical candidate on B; owner ruling gates it, but the material-change test should be written. Confidence-fail-only retest rule unstated (A5). |

Owner rulings audit: grouped-8 in hash with within-pair bound
(T-I4); CORA option 1 decided in hash, PASS = texture evidence
only, dataset bars still owed, no CORA learning authorized
(the inert option-2 wording still doesn't define "items", but
it is decided against — should-change hygiene only); pad
sustained-only in hash, organ-any and piano forbidden, STOP
named, new source only under amended hash. All three rulings
are in the manifest bytes, not only in reports (S8 closed for
these). Attainability burn-risk is correctly still
NOT YET RULED — silence is not consent, seed blocked.

## Score /60 (refutation attempted per row before scoring)

| # | Dimension | /10 | Why not higher |
|---|---|---:|---|
| 1 | Strata grouping + vocabulary | 7 | Grouped-8 decided, counterexamples removed, pad STOP honest; pad stratum currently dead, cricket/fan/typing counterexamples unnamed, modifier ambiguities (M2) |
| 2 | Bars + attainability | 6 | Provenance fixed, binomial exact, seed gated on burn-risk ruling; floors still structurally hard (that is the candidate's truth, honestly gated), confidence/PASS semantics contradictory (A5), ear exact-match bar attainability untested |
| 3 | Pool minima / burned / fingerprint | 6 | 41/16 + certificate + 75 burned verified; counts stale under amended screens (A1), pool-freeze size unpinned (A2), fingerprint bar too weak at pair scale + dangling algorithm pointer (A3) |
| 4 | Ear protocol | 6 | Frozen mechanical scoring, zero overlaps, priming bound, honest burden; subset selection unpinned (A2), normalization/transcription gaps (A4) |
| 5 | Prediction hash / candidate pin / blindness | 7 | Full pin + dirty fingerprint verified by execution, scored field/decode pinned, hash-before-ear/reveal; frozen scripts/anonymized list still future artefacts, runtime environment unpinned |
| 6 | Claim bounds / CORA / burden / failure | 8 | T-I1 clean-pool bound in the PASS sentence, CORA option 1 decided, attempt budget imported; cosmetic-change loophole, confidence verdict vs "all must pass" title |
| | **Total** | **40/60** | (prior hash 34/60) |

## Must-changes (next amended hash, before acquisition/seed; none lowers a bar)

**A1 — Recount metadata under the amended rules; stop citing
pre-amendment counts as current evidence.** Every count in the
manifest (sparse 271/194, voice 347/113, bass 414/210, tonal
563/140, "7/8 strata meet metadata minima", pad 31/10/21) was
measured under the old global modifier screen, old 40/16
minima, and (for HF) with Alarm included. The manifest flags
the HF recount and pad STOP, but `pool.honesty`'s "7/8 meet"
and the per-stratum feasibility fields still present
old-screen numbers as the amended design's evidence. Under
amended rules the numbers move both ways (tonal/pad screens
loosen, single-note exclusion and 41-capped-plus-partition
tighten, cross-strata order is now the fixed scarcest list).
Required: one metadata-only recount, all 8 strata, exact
amended screens (with M2 ambiguities resolved first), 41
capped-selectable + 16 uploaders + constructive partition
certificate per stratum, counts reconciled. Until then pool
feasibility under this hash is NOT ESTABLISHED for any stratum,
not only pad. This is metadata-only; it needs no audio, seed,
or acquisition authorization.

**A2 — Pin pool-freeze size and every selection rule; builder
discretion is the remaining blindness hole.** The manifest
never says whether the frozen pool is exactly 41/stratum
(builder-chosen — seed then only partitions, and the builder
effectively selected the exam knowing labels) or all admitted
clips frozen by hash (seed draws 41 — blindness real). It also
never says how the ear subset (3/stratum from A) or calibration
clips are selected; chosen after prediction, ear subset could
be the easiest clips. Pin: frozen pool = all clips passing
screens at freeze (or an exact N with a mechanical truncation
rule), anonymized-list hash over that pool, A/B/calibration
**and ear subset** assigned by owner seed through the frozen
draw script, calibration drawn the same way. Likewise pin the
audio-stage privacy screen (who/what listens, mechanical rule,
logged exclusions) — "privacy beyond keywords (audio stage)"
plus "no manual inspection after freeze except mechanical
logged screens" currently leaves a discretionary exclusion
channel before freeze.

**A3 — Fingerprint: pin the algorithm and fix the pair-scale
arithmetic.** (i) `landmarks()` must exist in a pinned file
with a hash; today the pointer dangles. (ii) Fresh controls:
require independence from the threshold-fitting clips, a
pinned transform set (crop/gain/codec/lowpass at minimum, as
in existing controls), and texture coverage beyond sparse
(generic sustained/noise textures are where false collisions
live). (iii) Scale: a 328-clip selectable pool has 53,628
within-pool pairs. The fresh-control bar (≤1% false-fire on
≥256 distinct pairs) is compatible with a true per-pair rate
near 1%, which expects ~536 false-colliding pairs and ~3.3
false partners per clip — both-quarantine would then gut or
bias the pool (systematically removing generic-texture clips),
or STOP the exam for a screen artifact. Even 0.1% expects ~54
pairs. The control evidence must bound the per-pair rate far
below 1/53,628-scale relevance, or the disposition/scope must
change (e.g. fingerprint only against burned + same-uploader/
session neighbours, with the bound stated). As written, T-c
can pass and pool freeze can still collapse. (iv) State
within-pool scope: all admitted candidates (pairs explode) vs
seed-drawn selectable set — interacts with A2's pool-size pin.

**A4 — Complete the ear scoring mechanics.** Normalization
must define: Bangla danda (।) and other trailing punctuation,
internal punctuation (the sparse BN phrase contains a comma —
transcribed without it, exact match fails), hyphen vs space
("bass-heavy" vs "bass heavy"), who transcribes (discretion
moved, not removed), and machine-name→stratum mapping for
mixed/gate/out-of-vocabulary names in owner-vs-machine
(presumably automatic disagreement — say so). Reconcile the
bar text's "or same canonical example" with the frozen rule,
which has no such clause. State calibration answer format
(category vs exact phrase) and, if phrases are shown, add
phrase-recall to the priming bound. Consider expanding lists
pre-seed for canonical owner phrasings now missing ("person
talking", "bird sound", "synth pad"/"ambient pad" if the pad
source changes) — exact-match against a narrow list makes
18/24 partly a vocabulary test; that bound is accepted in
principle, but list completeness is still fixable before seed
and unfixable after.

**A5 — Fix verdict semantics and the attempt-budget loophole.**
The bar list is titled "all must pass, no rescue" and contains
the confidence bar, whose text says naming can pass while
confidence fails; T-I1's PASS sentence omits confidence.
State in T-I1 itself: naming PASS and confidence verdict are
separate; which combinations burn the set, consume the one
attempt, or permit a confidence-only retest. Define "changed
candidate" materially (behaviour-affecting change to pinned
files, owner-ruled) so a cosmetic edit cannot unlock reserve B.

## Should-changes

- **B1.** Name the residual M4 counterexamples (cricket <8 kHz,
  fan hum tonal, typing/clapping sparse, noise-before-percussive
  capture, layered route has no rhythmic requirement) in
  feasibility fields before the owner rules on burn risk.
- **B2.** Build fail-closed: dirty parser must error on
  untracked directories/renames/deletions instead of skipping;
  pin FFmpeg version + Python runtime in candidate block.
- **B3.** Allocation: add a global feasibility check (or
  backtracking rule) so scarcest-first claiming cannot
  manufacture a false STOP; pin certificate method to max-flow
  (exact), not "max-flow/greedy"; state draw attempt-cap
  exhaustion disposition (STOP, not redraw-until-legal).
- **B4.** Keyword mechanics pinned once (token vs substring,
  fields, stemming) and shared by modifier, sustained, and
  single-note screens; resolve pad `layered`/`loop` and
  `atmospher*` inconsistencies.
- **B5.** CORA option-2 text: define items or delete the inert
  option now that option 1 is decided.
- **B6.** Headline wording: "true accuracy ~80%+ on every
  stratum at once" overstates — headline can pass with a
  14/20 stratum if others compensate; floors are the binding
  constraint (48% all-floors pass even at true 80%). Say that.

## Counterexamples that survived (design holds)

- Piano-as-pad, organ-any broadening, synthetic filling,
  stratum dropping, reserve-B rescue, unchanged-candidate B
  rerun, bar lowering after FAIL: all pre-forbidden in hash
  with burn/STOP consequences. Pad STOP is declared against
  the design's own interest — the honesty machinery works.
- Mixed/gate names are misses inside the UNKNOWN cap;
  non-naming cannot pass. Headline/floors/caps mutually
  coherent in value.
- No adapter; raw names scored; grouped pairs disclosed with
  within-pair bound; claim wording does not smuggle
  kind/identity/words/universal/confidence/CORA/grammar.
- Hash reproducibility, full pin verification, burned-75
  arithmetic, ear-list non-overlap, binomial bound, and STOP
  skeleton all verified by execution above, not taken from
  reports. STATUS/STAGE-REPORT amendment sections now carry
  the amended hash, rulings, pad STOP, and 19/19 smoke.

## Gate recommendation

1. **Owner may approve this hash as design-only** (grouped-8,
   CORA option 1, pad sustained-only, M1–M10 direction) and
   authorize the **pad new-source metadata probe** (e.g.
   Freesound-direct per `PAD-SOURCE-RESEARCH.md`, metadata
   only, no audio) plus the **A1 metadata recount** — both are
   how the two known NOT-ESTABLISHED counts get resolved
   without spending seed, ear, or burn.
2. **Sequence matters:** pad source route and A1 recount first,
   then next amended hash carrying A2–A5 (+ exact pad family if
   a source fills minima, with ear-list updates), frozen
   draw/predict/score/ear scripts pinned in that hash (M9),
   T-a/T-b/T-c executed. **Attainability burn-risk ruling
   after** the pad family is known — pad routing risk depends
   on the source, so ruling before then spends consent on an
   unspecified stratum.
3. **Pool audio acquisition: NO** until the next amended hash
   above is owner-approved. **Seed: NO** until acquisition,
   pool freeze + anonymized-list hash, and explicit burn-risk
   acceptance, per T-a…T-e.
4. Nothing in this stress authorizes seed, draw, download,
   prediction, ear package, training, commit, push, release,
   or claim upgrade. Rollback: delete this file; manifest
   unchanged.
