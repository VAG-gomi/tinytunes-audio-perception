# Design A texture blind exam — adversarial stress of amended manifest v3

**Date:** 2026-12-17 · **Manifest under stress:** `MANIFEST.json`
sha256 `21d703a5f013284896c17dfded874a6bf0d05287779f3f357e9506a15cf75a3b`
(verified by execution at spawn and again before writing; unchanged).
Owner rulings taken as fixed: grouped-8, CORA option 1 (texture
evidence only), pad combined sustained-chord family
(synth-pad+organ+choir union; exclude AI-generated/one-shot/
single-note; ambient alone insufficient), attainability burn-risk
**NOT YET RULED**, seed blocked. Prior stress: `STRESS-TEST.md`
34/60 (hash `f188ab50…`), `AMENDED-STRESS-TEST.md` 40/60 (hash
`b5f7a8b2…`, must-changes A1–A5). **This stress edited no manifest
byte, downloaded no audio, took no seed/draw, trained nothing,
committed/pushed/released nothing, upgraded no claim.** Synthetic
fixtures only for frozen-script probing; pad recount replicated
read-only in memory (write suppressed). Proof stays
`tuned-on-known / calibrated-on-fixtures`; blind kind naming stays
FAIL-known; grammar gate unchanged.

## Verdict

**Score 40/60 (same total as amended stress, different composition:
A1/A4/A5 genuinely folded and the frozen scripts now exist, but
executing those scripts refuted parts of A2/A3 that prose alone had
passed — the gains are offset by newly testable defects, which is
exactly what freezing early is for). This hash is approvable as
design-only. It is NOT yet the final binding manifest for pool
acquisition or seed.** Three findings drive that: (1) the pad
metadata PASS depends entirely on `drone` tag alone counting as
sustained-chord evidence (53/70 clips; chord-required reading is
14/10, STOP) — the exact tags are in the hash, but the plain-language
consequence is nowhere stated for the owner's ruling; (2) the frozen
draw algorithm returns STOP (node-cap exhaustion) on feasible tight
pools — 20/20 seeds on a cap-43/12-uploader feasible pool — and
crashes with `RecursionError` on a 2,000-clip pool, so a legal pool
plus an unlucky owner seed can kill the exam with no redraw allowed;
(3) frozen score/ear scripts pass incomplete denominators (naming
PASS with a whole stratum missing; ear PASS on 18 answers; confidence
ESTABLISHED on all-NaN). No bar needs lowering; every must-change is
a pin, a recount, a script fix, or a sequence fix in the next
amended hash.

## Independent verification (executed, read-only)

- `sha256sum MANIFEST.json` = `21d703a5…a3b` — matches spawn.
- `build_manifest.py --check` → `CHECK PASS byte-identical`, exit 0.
- `programme.py --smoke` → **24/24 PASS**, exit 0.
  `programme.py pool|seed|draw|predict|ear|score|bogus` → all STOP,
  exit 2. All five `frozen_scripts/*.py` run as main → STOP, exit 2.
- Pinned hashes: all **27/27** `pinned_source_files_sha256` entries
  match current bytes; all 5 `frozen_scripts_sha256` entries match
  and duplicate the same hashes in the pinned list. **Not pinned:**
  `a1-recount/recount_a1.py` (the Tier-A label sets the manifest
  points to — "pinned via counts" is not a pin; counts hash does not
  bind the script), `pad-combined/REPORT.md`. Programme smoke checks
  only that 5 frozen-hash keys exist — it does **not** verify frozen
  script bytes against the pinned hashes, so script drift passes
  smoke (build `--check` catches it only indirectly, by re-rendering
  current hashes).
- Ear lists via frozen `ear.normalize`: **103 phrases, 103 unique
  normalized, zero cross-stratum overlaps**, no ambiguous word in any
  list. Build asserts the same using the frozen module itself (good:
  one normalization implementation, not two).
- Pad counts replicated read-only from
  `pad-combined/recount_pad_combined.py` logic: combined **70 clips /
  37 uploaders / capped 66**, CC0 42/CC-BY 28, sources FSD50K 20 /
  BSD35k-CS 46 / BSD10k 4, eligible-IDs hash matches
  `pad-combined/counts.json` exactly. Manifest citations
  (70/37/cap66; organ 15/11/cap15; choir 12/4/cap9) match counts.json.
- A1 citations checked against `a1-recount/counts.json` post-cross:
  sparse 271/194/cap263, HF 259/172/cap251, noise 563/352/cap514,
  percussive 681/301/cap475, voice 349/114/cap215, bass
  417/212/cap346, layered 954/181/cap377, organ-pad 40/14/cap30 —
  all match manifest `pool.honesty`; no "8/8" claim anywhere in the
  manifest (integrated recount correctly still owed).
- Fingerprint extraction claim verified: `load_wav`/`resample`/
  `landmarks`/`offset_score` in `frozen_scripts/fingerprint.py` are
  **AST-identical** to `pre-seed/build_pre_seed_gates.py`, where the
  0.10 threshold was fitted. The dangling pointer is closed.
- Binomial bound recomputed: all-floors pass 1.87% / 48% / 84% at
  true 70/80/85% per stratum — manifest numbers exact; floors named
  as binding constraint (B6 folded).
- STATUS/STAGE-REPORT carry the v3 hash, pad recount, A2–A5 folds,
  burn-risk NOT RULED, seed blocked (visibility holds).

## A2–A5 fold audit (truly folded, or only relabelled?)

| # | Verdict | Evidence / residual |
|---|---|---|
| A2 pool-freeze size/selection | **Partial — prose folded, script refuted** | ALL-passing freeze, seed-only A/B/calibration/ear via frozen draw, mechanical-only privacy screen with named residual bound: all in hash. But draw.py fails feasible tight pools (below); cross-strata B3 solver ("lexicographically smallest by hash-rank") is **not** a frozen script and "hash-rank" is undefined (which hash? seed does not exist yet at freeze); anonymized-ID construction, seed commitment, pool/sealed-label hash constructions unpinned (predict.py takes them as opaque strings); pool-freeze screen implementation (duration/licence/Tier-A application at audio stage) not frozen; ALL-passing acquisition scope uncounted (~3,564 metadata clips across strata before audio screens) and BSD pad audio route (46/70 pad clips; Freesound-direct was 403-blocked at metadata stage) unpinned. Builder discretion narrowed, not closed. |
| A3 fingerprint algorithm + pair-scale | **Partial — algorithm folded, arithmetic relabelled** | Algorithm pinned + AST-verified; independence from fitting clips, transform names, scope narrowing to drawn 328, quarantine/replacement rules in hash. But 0 false-fire on ≥990 distinct pairs does not bound the per-pair rate at pool scale: rule-of-three 95% upper bound ≈0.30%/pair, compatible with ~163 expected false pairs among 53,628 within-drawn pairs; expected <1 false pair needs per-pair <1.9e-5, i.e. ~161k zero-fire pairs to demonstrate. ≤1% became 0/990 — better, still ~2 orders short. Transform parameters (crop fraction, gain, lowpass cutoff, quantize bits) unpinned; per-texture minima unpinned (44 sparse + 1 sustained satisfies the text); quarantine-round exhaustion disposition unstated (collisions remaining after round 3: proceed or STOP?); same-uploader full-pool collision disposition unstated; generic-chord false collision demonstrated synthetically (below). |
| A4 ear mechanics | **Mostly folded** | Danda/comma/hyphen/underscore/slash normalization executed and works on Bangla phrases; calibration format fixed (category after naming, phrases not shown); mixed/gate/out-of-vocabulary = automatic disagreement; canonical-example clause removed; ear order hash-ranked from prediction hash. Residual: `score_ear` passes on a shrunk denominator (18 answers → PASS, total=18); bogus machine stratum raises `KeyError` instead of disagreement; ZWNJ variant of a sealed Bangla phrase fails exact match (Cf category kept); apostrophe splits ("dog's bark" → "dog s bark", no agreement); canonical phrasings still missing ("person talking", "choir singing", "synth drone", "ambient drone", "drone pad" all agree with no stratum — acute for pad, whose pool is drone-evidence); transcription-by-Muse discretion bound still unstated. |
| A5 verdict semantics / changed candidate | **Folded in prose, script validation missing** | Separate naming/confidence verdicts in T-I1, bar text, and score.py; attempt consumed at prediction-hash showing; confidence-only failure = no retest; cosmetic change cannot unlock B; CORA inert option deleted (B5). Residual: score.py `naming_pass` returns **True on 140 records / 7 strata** (128 hits, missing stratum never checked — `all()` over present strata only); duplicate records inflate hits (146/160 from duplicated 20); confidence verdict ESTABLISHED on all-NaN and on confidence=1.5 (bins empty, no finite/range validation); identity-claim counting is an external integer — no frozen counter over token/raw/evidence; executed-checks bar has no stated mapping into `naming_pass`; abandonment after prediction-hash showing (before ear) has no stated attempt/burn disposition. |

B1–B6 spot-check: B1 counterexamples named in feasibility fields
(cricket <8 kHz, fan hum, typing/clapping sparse, noise-before-
percussive, layered no-rhythm) — folded. B2 fail-closed dirty parser
+ runtime record/mismatch-void — folded as bound (no baseline
FFmpeg/Python values in hash; freeze-time record becomes baseline).
B3 allocation feasibility + exact DP certificate + cap-exhaustion
STOP — prose folded, solver unfrozen (A2 row). B4 keyword mechanics
— pinned per recount, but two mechanics sets coexist (A1
word-boundary/stems vs pad tag-token; `impersonat*` in pad only,
imitation only in A1) with freeze recount told to use "one pinned
mechanics set per stratum as cited" — citable, but licence mechanics
also differ (A1 exact strings vs pad substring normalization).
B6 floors-binding wording — folded, arithmetic exact.

## Frozen-script refutation detail (synthetic fixtures)

- **draw.assign**: constraints hold on loose feasible pools
  (954/181 layered-like 0.001 s; deterministic, input-order
  independent, seed-sensitive; ear subset = 3 from A). Refutations:
  (i) feasible tight pool (45 clips, 12 uploaders, capped 43,
  uploader-disjoint A20/B20/cal1 partition exists by construction)
  → `None` on **20/20 seeds**, ~4.7 s each (2M node cap): A-first
  greedy consumption of uploaders makes backtracking explode exactly
  when the pool is near minima — pad after duration/fingerprint
  screens is the stratum most likely to be there. Cap exhaustion =
  STOP with no redraw/reseed, and whether the revealed seed/attempt
  is consumed is unstated. (ii) 2,000-clip/8-uploader pool →
  `RecursionError` (depth = pool size), a crash, not a STOP; frozen
  pool is ALL passing clips, layered metadata alone is 954.
  (iii) Duplicate clip_ids are assigned as distinct clips (41 slots,
  21 unique IDs; same ID can land in A and B) — uniqueness is assumed,
  never asserted. Int/str clip_id rank identically. (iv) Quarantine
  re-run reshuffles wholesale, not replacement-only: removing 2 A
  clips changed B by 3/20 and replaced calibration — disclosed as
  "re-running", but the reshuffle magnitude and its interaction with
  already-computed fingerprint collisions (new drawn set, new pairs)
  should be stated.
- **ear.normalize/agrees/score_ear**: danda, comma, hyphen,
  underscore, slash, case all normalize as claimed, Bangla marks
  kept. Refutations in A4 row (denominator, KeyError, ZWNJ,
  apostrophe, list gaps).
- **score.score_naming/naming_pass/confidence_verdict**: UNKNOWN set
  = residual + 5 gates, correct; wrong-stratum specific name is a
  miss, not UNKNOWN, correct. Refutations in A5 row (missing
  stratum PASS, duplicates, NaN/out-of-range confidence).
- **fingerprint.landmarks/offset_score** (synthetic probe, not pool
  evidence): same chord, different phases (distinct-recording proxy)
  scores **0.947**; chords sharing 2/3 notes score 0.538 — both far
  above 0.10, so distinct generic pad chords will false-quarantine
  systematically, biasing the drawn pad set away from canonical
  chords. White noise yields 0–1 landmarks (denominator collapse:
  score unstable/meaningless for noise-like clips). This is the
  false-quarantine generic-texture bias the manifest names — now
  demonstrated, not hypothetical; its magnitude on real pad/noise
  material is NOT ESTABLISHED and fresh controls must measure it
  per texture, not in aggregate.
- **predict.prediction_entry_hash**: canonical-JSON hash function
  only; record order ("anonymized-list order"), record schema
  validation, evidence-field format, and every input hash's
  construction are docstring, not code.

## Pad definition / count honesty

Counts are honest as metadata upper bound and replicated exactly.
The definition is the exposure. Of the 70 combined clips, sustained
evidence is: `drone`-only **53**, `chord/chords` present 14,
`sustained/sustain` present 4 (overlaps aside); **50/70 are
`ambient`-tagged**, admitted via the drone tag. Sensitivities on the
eligible set: no-drone-only → 17/12/cap17 (STOP); chord-required →
14/10/cap14 (STOP); FSD-only → 20/10/cap17 (STOP); no-BSD10k →
66/35/cap63 (still PASS). So "ambient alone insufficient" is
technically honoured and "sustained-chord" is carried almost entirely
by drone-as-evidence plus BSD35k-CS crowd metadata (46/70). A drone
can be a single pitch — the opposite of the candidate name "no
single pitch" — and organ/choir subsets (15+12, overlap-adjusted
~19/70) are the clips most likely to route voice-like/layered, so a
drawn A-pad of 20 carries ~5 systematically-hard clips against a
14/20 floor. None of this is hidden — exact tags are in the hash —
but no sentence tells the owner, in plain language, "this PASS
requires drone tag = sustained-chord evidence; without it, STOP."
Exclusion keyword sets are narrow in the other direction:
AI regex misses "made with Suno/Udio", "stable audio", "aigenerated",
bare "AI pad"; one-shot misses "single hit/stab"; single-note misses
"one note"/"single tone"; tag subtoken splitting admits
"not-a-pad"+chord and "organ-pipe" as family evidence. Conservative
false exclusions also exist (`lead`/`bass` anywhere in description).
These are bounds to pin or explicitly accept, not silent waivers.

## Score /60 (refutation attempted per row before scoring)

| # | Dimension | /10 | Why not higher |
|---|---|---:|---|
| 1 | Strata grouping + vocabulary | 7 | Grouped-8 decided, B1 counterexamples named, pad family exists at metadata level, synth/ambient pad ear phrases added; pad PASS is drone-evidence-dependent with plain-language consequence unstated, organ/choir heterogeneity vs pad route/floor, ambient 50/70 |
| 2 | Bars + attainability | 6 | Provenance clean, binomial exact, A5 semantics folded, burn-risk gate ripe and seed blocked; score/ear scripts pass incomplete denominators, ear 18/24 partly vocabulary-list test with canonical phrasings missing, floors structurally hard (candidate truth, honestly gated) |
| 3 | Pool minima / burned / fingerprint | 6 | A1 7/8 + pad 70/37/cap66 replicated, 41/16 + exact certificate, algorithm AST-pinned; pair-scale bar still ~2 orders short, transform/per-texture pins missing, quarantine-exhaustion disposition unstated, generic-chord false quarantine demonstrated, integrated cross-strata recount + all audio screens owed |
| 4 | Ear protocol | 7 | Frozen mechanical scoring executed: danda/comma/hyphen/Bangla normalization works, 103 phrases zero overlap, calibration format and machine mapping fixed; denominator-shrink PASS, ZWNJ/apostrophe gaps, list completeness (person talking / choir singing / drone phrases), transcription bound unstated |
| 5 | Prediction hash / candidate pin / blindness | 6 | 27/27 pinned hashes verify, frozen scripts exist and refuse, draw deterministic with constraints on loose pools; draw fails feasible tight pools 20/20 + RecursionError + duplicate IDs, cross-strata solver/anon-ID/seed-commitment/identity counter unpinned, recount_a1.py unpinned, smoke does not verify script hashes |
| 6 | Claim bounds / CORA / burden / failure | 8 | T-I1 clean-pool + pad-family + separate-confidence wording, CORA option 1 decided with inert text deleted, attempt/changed-candidate semantics closed; abandonment-after-prediction unstated, executed-checks bar unmapped in code, ALL-passing acquisition burden/route unestimated |
| | **Total** | **40/60** | (amended hash 40/60; composition changed — see verdict) |

## Must-changes (next amended hash, before acquisition/seed; none lowers a bar)

**V1 — Make the frozen draw exact or prove it on tight pools.**
Replace/augment backtracking with an exact uploader-level solver
(max-flow/DP over uploader capacities, then rank-ordered clip fill)
or demonstrate node-cap success across tight feasible distributions
at/near 41-cap; iterative depth (no recursion limit); assert unique
clip_ids (and ID type) at pool freeze; state cap-exhaustion
disposition for seed/attempt consumption. A feasible pool must not
STOP because of search order.

**V2 — Frozen score/ear validation: denominators are bars.**
Assert exactly 160 records / 8 strata / 20 per stratum / unique
anon_ids before scoring; ear exactly 24 answers (missing/refused/
privacy-flagged = disagreement by stated rule, never denominator
shrink); confidence finite and in [0,1] else confidence verdict NOT
ESTABLISHED (or attempt void — pin which); machine stratum outside
acceptable map = disagreement, not exception; freeze the
identity-claim counter over token/raw/evidence and map the
executed-checks bar into the verdict function.

**V3 — Pad definition: owner rules the drone question in plain
language.** State in the manifest interpretations: 53/70 clips rest
on `drone` tag alone, 50/70 ambient-tagged, chord-required reading
14/10 STOP. Owner explicitly rules drone = sustained-chord evidence
(or the family is recounted under the ruled reading and STOP stands
if below minima — no substitute family, no piano, no organ-any).
Widen or explicitly bound AI/one-shot/single-note keyword sets
(Suno/Udio/stable-audio/aigenerated, stab/single-hit, one-note/
single-tone) and tag-subtoken false positives; add drone/choir
canonical ear phrases either way.

**V4 — Fingerprint: state the pair-scale bound honestly and pin
the controls.** Print the arithmetic in the manifest (0/990 ⇒
~0.3%/pair upper bound ⇒ up to ~163 expected false pairs at drawn
scale; quarantine/redraw absorbs some, bias remains), pin transform
parameters and per-texture fresh-control minima (sustained and noise
each, not aggregate), pin quarantine-exhaustion and same-uploader
full-pool collision dispositions, and either enlarge distinct-pair
evidence, narrow comparison scope further, or change disposition —
threshold stays 0.10, never refit on pool.

**V5 — Close remaining builder discretion with frozen artefacts.**
Freeze/pin: cross-strata allocation solver + hash-rank definition;
anon_id assignment; seed-commitment, pool-entry, sealed-labels and
anonymized-list hash constructions; pool-freeze screen implementation
(duration/licence/Tier-A/modifier/privacy application, one keyword-
mechanics set per stratum); `a1-recount/recount_a1.py` hash;
acquisition scope and route (ALL-passing clip count/download burden,
BSD pad audio source given Freesound-direct block, audio format/
decode-to-WAV procedure for fingerprint). Programme smoke must
verify frozen script hashes, not count keys.

**V6 — Ear list completeness + residual semantics.** Pre-seed list
expansion for canonical owner phrasings (person/someone talking, man/
woman speaking, choir singing, organ playing, synth/ambient/drone
pad, rain falling, engine/guitar sound, birds/crickets chirping) or
explicitly accept the vocabulary-test bound at current lists;
normalization for ZWNJ/ZWJ and apostrophe; transcription-correction
bound; abandonment-after-prediction-hash disposition.

## Should-changes

- **C1.** State quarantine reshuffle magnitude (whole-set re-draw,
  calibration can change) beside the replacement rule.
- **C2.** Record baseline FFmpeg/Python/numpy versions in the hash
  (B2 currently records at freeze, builder-chosen environment).
- **C3.** One licence-mechanics rule across strata (exact strings
  everywhere, pad included) at freeze recount.
- **C4.** Ear burden re-estimate if ALL-passing acquisition or
  quarantine rounds add owner-visible steps (currently 45–70 min).

## Counterexamples that survived (design holds)

- Piano-as-pad, organ-any, synthetic filling, stratum dropping,
  reserve-B rescue, cosmetic-change B unlock, bar lowering after
  FAIL, confidence flipping naming verdict: all pre-forbidden in
  hash with burn/STOP consequences.
- A1 7/8 and pad 70/37/cap66 counts replicate exactly and are cited
  as metadata upper bound only; no 8/8 joint-feasibility claim;
  pool freeze NOT ESTABLISHED stated for every stratum.
- Hash reproducibility, 27/27 pin verification, ear-list
  non-overlap under frozen normalization, fingerprint AST-identical
  extraction, binomial bound, STOP skeleton (programme + all frozen
  mains exit 2) verified by execution, not taken from reports.
- Burn-risk correctly still NOT RULED with seed blocked; approving
  this hash is stated to approve design only (T-I8).

## Gate recommendation

1. **Owner may approve this hash as design-only** (grouped-8, CORA
   option 1, pad combined direction, A2–A5 direction) — that
   approval must not be read as acquisition or seed authorization.
2. **Sequence:** V3 drone ruling first (it can STOP the pad family
   outright), then V1/V2/V4/V5/V6 script-and-pin fixes in the next
   amended hash, **then** attainability burn-risk ruling on that
   hash (burn consent should name the actual draw/score/fingerprint
   machinery and pad definition being burned on), then acquisition
   authorization separately, T-a…T-e, pool freeze, seed.
3. **Pool audio acquisition: NO** until the amended hash above is
   owner-approved. **Seed: NO** until acquisition, pool freeze +
   anonymized-list hash, and explicit burn-risk acceptance.
4. Decisions owed: (D-v3-1) approve/amend/stop hash v3 design-only;
   (D-v3-2) drone-tag = sustained-chord evidence, yes/no;
   (D-v3-3) burn-risk acceptance — after V-fixes, not now;
   (D-v3-4) acquisition authorization — separately, after amended
   hash. Nothing in this stress authorizes seed, draw, download,
   prediction, ear package, training, commit, push, release, or
   claim upgrade. Rollback: delete this file; manifest unchanged.
