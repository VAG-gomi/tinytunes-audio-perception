# Design A texture blind exam — adversarial stress of amended manifest v4

**Date:** 2026-12-17 · **Manifest under stress:** `MANIFEST.json`
sha256 `04877a752d10d181c964d08e954143bc036cb8e310126b3b30ab790dd5bb2c4b`
(verified by `sha256sum` at spawn and again before writing; unchanged).
Owner rulings taken as fixed: grouped-8, CORA option 1 (texture
evidence only), pad combined sustained-chord family, **drone tag =
sustained-chord evidence (DECIDED)**, attainability burn-risk
**NOT YET RULED**, seed blocked. Prior stress: v3 40/60
(`V3-STRESS-TEST.md`, must-changes V1–V6). **This stress edited no
manifest/script/status byte, downloaded no audio, took no seed/draw,
trained nothing, committed/pushed/released nothing, upgraded no
claim.** Synthetic fixtures only. Proof stays `tuned-on-known /
calibrated-on-fixtures`; blind kind naming stays FAIL-known; grammar
gate unchanged.

## Verdict

**Score 44/60. This hash is approvable as design-only. It is NOT yet
the final binding manifest for pool acquisition, burn-risk ruling, or
seed.** V1–V6 are genuinely folded in large part — the draw is now
exact, denominators are bars, drone consequence is stated in plain
language, fingerprint arithmetic is printed, pool-freeze artefacts are
frozen, ear normalization works — and executing the frozen scripts
confirms those fixes. But execution also refutes three things prose
passes: (1) the exact draw's preference order concentrates set A into
**4 uploaders** on any loose pool (20 clips = 4×5), so the drawn exam
can be far less uploader-diverse than the 41/16 pool minima suggest;
(2) `pool_freeze.screen_record` does not implement several screens the
manifest claims (voice child/privacy keywords pass, `impersonation`/
`echoes`/`children`/`AI pad` pass, empty IDs pass, non-string metadata
crashes instead of failing closed); (3) score/ear/predict still trust
caller-supplied acceptable maps, counts, and hash inputs — the frozen
scripts validate shapes, not that the sealed manifest values are the
ones being scored. No bar needs lowering; every must-change is a pin,
a script fix, or a counted scope in the next amended hash.

## Independent verification (executed, read-only)

- `sha256sum MANIFEST.json` = `04877a75…c4b` — matches spawn hash.
- `build_manifest.py --check` → `CHECK PASS byte-identical`, exit 0.
- `programme.py --smoke` → **26/26 PASS** including frozen-script
  byte-hash verification (V5 smoke fix confirmed); all operational
  stages and all six `frozen_scripts/*.py` mains → STOP, exit 2.
- Pinned hashes: **31/31** `pinned_source_files_sha256` entries match
  current bytes (now including `recount_a1.py` and pad-combined
  REPORT); 6/6 frozen script hashes match.
- Ear lists via frozen `ear.normalize`: **120 phrases, 120 unique
  normalized, zero cross-stratum overlaps**, no ambiguous word listed.
- Binomial floors recomputed: all-floors pass 1.87% / 48.4% / 83.7%
  at true 70/80/85% per stratum — manifest numbers exact.
- STATUS/STAGE-REPORT carry v4 hash, drone ruling, V1–V6 folds,
  burn-risk ripe NOT RULED, acquisition/seed NO (visibility holds).

## V1–V6 fold audit (truly folded, or only relabelled?)

| # | Verdict | Evidence / residual |
|---|---|---|
| V1 exact draw | **Folded, with new concentration defect** | Tight feasible pool (45 clips/12 uploaders/cap43): partition found 5/5 seeds, ~0.015 s (v3: `None` 20/20, ~4.7 s). Minimum 41 pool (8×5+1) partitions. Infeasible 48 clips/8 uploaders correctly `None` (calibration needs a 9th uploader). Large pools: 954/181 in 0.54 s, 10,000/2,000 in 5.9 s, no recursion. Duplicate/non-string/empty IDs raise `ValueError`. Input-order independent. **Residual: preference order (A before B, larger k first) makes A = 4 uploaders × 5 clips on every loose-pool seed tested (200×5 pool, seeds 0–4; 954/181 and 10,000/2,000 likewise A4/B4/cal1).** Varied uploader sizes soften it (A 11–16 uploaders) but the bias is structural: the exam's 20 A clips can come from 4 sessions, one uploader = 25% of a stratum floor. Pool minima (41/16) constrain the pool, not the drawn set. Seed type also uncanonicalised: seed `7` and `"7"` rank and commit identically. |
| V2 denominator guards | **Folded in shape, caller-trusted in values** | Score raises on 159 records, duplicate anon_ids, truth≠record IDs, 21/19 strata, 7-stratum acceptable map. Confidence NaN/1.5/bool/string → NOT ESTABLISHED; nulls 24 pass / 25 fail; 3 high-confidence misses → NOT ESTABLISHED. Ear: extra IDs raise, truth 23 raises, bogus/`None` machine stratum = disagreement not exception, missing = disagreement at fixed /24. **Residuals:** acceptable maps are caller-supplied — overlapping acceptable sets score 160/160 for one repeated name; acceptable-as-string substring-matches (a 10-char prefix "hits" 20, counted unknown simultaneously); `naming_pass` accepts fabricated counts (hits 128, identity_claims 99 in counts, identity argument 0 → `True`); identity counter misses `performed by X`, `speaker: X`, `breed: Labrador`, `identified: X`, `Labrador retriever`, Bangla identity words — and predict.py's record schema `{anon_id,name,content_confidence,evidence}` has **no token/raw field**, so the manifest's "token + raw + evidence" identity bar depends on raw output being copied into `evidence` by an unpinned caller step. Confidence verdict ESTABLISHED on **0/160 hits** at confidence 0.5 or 0.89 (null/high-miss screen only; no accuracy/calibration condition). Missing confidence key counts as null, not invalid (predict schema catches it only if caller validates). |
| V3 drone ruling | **Folded** | Owner decided drone = sustained evidence; 53/70 drone-only, 50/70 ambient, chord-required 14/10 STOP stated in manifest, feasibility risk, T-I3, and reports. Exclusion keywords widened (suno/udio/stable-audio/aigenerated/stab/single-hit/one-note/single-tone in frozen screen); drone/choir ear phrases added. Residual keyword gaps are in V5 row (screen mechanics), not the definition. Pad heterogeneity bound stands: organ/choir clips may route voice-like/layered against a 14/20 floor — measured, not assumed, correctly. |
| V4 fingerprint bound + controls | **Arithmetic folded, control definition ambiguous** | Pair-scale printed (0/990 ⇒ ~0.00303/pair ⇒ ~163 false pairs at drawn scale); transform parameters, per-texture minima, quarantine-exhaustion and same-uploader dispositions pinned. Synthetic probe: same chord different phase 0.979, chords sharing 2/3 notes 0.435, **different chords 0.109 — still above 0.10**, single tone same pitch 1.0; distinct filtered noise 0.043; white noise/silence 0 landmarks (denominator collapse, score 0). Generic-chord false quarantine is systematic, as named. **Residuals:** per-texture distinct-pair minimum ≥120 is arithmetically incompatible with per-texture clip minimum 8 if pairs are within-texture (C(8,2)=28; 120 pairs needs 16 clips) — "within" vs "involving" undefined, so the binding minimum is unclear. Transform fire ≥95% is aggregate-only: 11 misses allowed, so sustained could fire 29/40 (72.5%) while aggregate passes. Pair-scale counts within-drawn pairs only; drawn-vs-burned adds 37,720 comparisons (91,348 total, ~277 false pairs compatible at the same upper bound). Burned-audio-missing disposition ("logged missing ID+uploader only") does not state whether comparison is skipped (weaker screen) or STOP. Transform parameters are descriptive strings, not executable code (ffmpeg lowpass poles, mp3 delay unpinned). |
| V5 frozen pool-freeze artefacts | **Partial — allocation/hash frozen, screen incomplete** | Scarcest-first allocation, hash-rank, anon/seed/pool/sealed constructions, licence exact strings, acquisition route/decode pinned; smoke verifies script bytes. **Refutations:** allocation false-STOP demonstrated (shared uploader claimed by pad leaves sparse 36/41 while shared→sparse gives pad 41 + sparse 41 — bound is named in manifest, magnitude now concrete). Same `clip_id` under different uploaders/strata is kept in both strata (cross-strata duplicate recording possible; draw only dedupes within stratum). `screen_record` passes: voice-stratum "child speaking privacy name", pad "AI pad drone chord" and "generated by AI", pad "children"/"bassline"/"melodies"/"stabs", global "impersonation"/"impersonating"/"echoes"/"reverberation"/"cartoons" (stems `impersonat`/`echo` lack `*`, word-boundary exact only), empty/int clip_id, empty uploader, unknown source, sparse record titled "rain falling" (no Tier-A/family/burned check in screen — those live in recount scripts, caller integration unpinned). Non-string title/tags/description **crash** (`TypeError`) instead of fail-closed `(False, reason)`; tags-as-string silently joins characters. Pool-entry hash does not bind title/tags/description (screen-relevant metadata can change post-freeze undetected); duration `5` vs `5.0` and NFC vs NFD uploader hash differently (canonicalisation gaps); anonymized-list order depends on caller record order (same pool, reversed input → different list/hash, builder-order discretion); seed commitment is brute-forceable for a small/favourite-number seed (commitment of `7` verified by enumeration trivially). Predict hash without anonymized list accepts duplicate anon_ids and wrong schema; evidence NaN hashes as invalid JSON. |
| V6 ear completeness + semantics | **Normalization folded, list completeness still the exposure** | ZWNJ/ZWJ removal, possessive, danda, hyphen/underscore/slash, case, Bangla marks all verified working. Canonical phrases added (person/someone/man/woman talking, choir singing, organ playing, synth/ambient/drone pad, rain falling, engine/guitar sound, birds/crickets chirping). Transcription bound and abandonment FAIL stated. **Residual:** a 49-phrase plausible-canonical probe ("a dog barking", "dogs barking", "rain sound", "wind blowing", "typing on keyboard", "clapping hands", "person is talking", "drone sound", "sustained chord", "engine running", "guitar", …) agrees **0/49** — exact-match lists remain a vocabulary test at the margin; owner-vs-sealed ≥18/24 can fail on phrasing while material is correctly heard. Single-word acceptable phrases exist for noise/percussive/voice (`rain`, `clapping`, `speech`, `talking`) while `knock`/`typing`/`voice`/`music` are ambiguous-no-agreement — inconsistency is defensible per stratum but unstated as a rule. `answered` counts `None` answers as answered (reporting only). Ear acceptable map is caller-supplied (same trust gap as score). |

C1–C3 spot-check: C1 quarantine whole-set redraw magnitude stated in
draw.py docstring — folded. C2 runtime baseline Python 3.12.3 /
numpy 1.26.4 / FFmpeg 8.1.2 in hash — folded. C3 licence exact strings
all strata in frozen screen — folded (false-exclusion bound: `CC-BY
4.0`, `CC0 1.0`, lowercase `cc0` all rejected; recount must emit exact
pinned strings or clips silently drop).

## Attainability / burn-risk arithmetic (heterogeneous strata)

Manifest binomial assumes equal true rate per stratum. Routing risks
in the manifest itself (HF fundamental <8 kHz, voice pitch/onset
limits, bass captured by voice-like-range, pad partial>0.98 +
pitch_conf<0.6) make equal rates optimistic. Exact all-floors pass:
four strata at 85% + four at 60% → **0.36%**; four at 80% + four at
50% → **0.001%**; seven at 90% + one at 50% → **5.7%**. The burn-risk
statement the owner rules on should carry a heterogeneous scenario,
not only the equal-rate 70/80/85 ladder — otherwise consent is given
against the most favourable shape of the same risk. Ear bars compound
this: owner-vs-sealed ≥18/24 must also survive exact-phrase matching
(0/49 plausible probe above).

## Score /60 (refutation attempted per row before scoring)

| # | Dimension | /10 | Why not higher |
|---|---|---:|---|
| 1 | Strata grouping + vocabulary | 8 | Grouped-8 + drone decided with plain consequence; B1 counterexamples named; pad heterogeneity/ambient bounds stated. Routing attainability per stratum still weak (HF/voice/bass/pad) — candidate truth, honestly gated |
| 2 | Bars + attainability | 7 | Denominators are bars, provenance clean, binomial exact, verdicts separate; confidence ESTABLISHED at 0/160 hits, heterogeneous-rate burn scenario unstated, ear bar partly vocabulary test |
| 3 | Pool minima / burned / fingerprint | 6 | 41/16 + exact certificate, allocation frozen, pair-scale printed; screen incomplete vs manifest claims, allocation false-STOP demonstrated, control minima ambiguous, generic-chord false quarantine systematic, integrated recount + ALL-passing acquisition scope still uncounted |
| 4 | Ear protocol | 7 | 120 phrases zero overlap, normalization verified incl. ZWNJ/danda/possessive, missing=disagreement; 0/49 plausible canonical phrases agree, single-word inconsistency unstated |
| 5 | Prediction hash / candidate pin / blindness | 8 | 31/31 pins, smoke verifies script bytes, draw exact/tight/large/duplicate-safe; draw concentration A=4 uploaders, caller-trusted acceptable maps/counts, hash canonicalisation + anon-order + seed-entropy gaps, identity raw/token seam |
| 6 | Claim bounds / CORA / burden / failure | 8 | T-I1–T-I10 clean, CORA option 1 decided, attempt/changed-candidate/abandonment closed; acquisition burden uncounted (ALL-passing scope), ear burden assumes no quarantine surprises |
| | **Total** | **44/60** | (v3 40/60; V1–V6 gains real, offset by newly executable defects) |

## Must-changes (next amended hash, before acquisition/seed; none lowers a bar)

**W1 — Drawn-set uploader diversity.** Pin a minimum distinct
uploaders per drawn set (or a rank-uniform exact selection that does
not prefer larger contributions), preserving exactness/feasibility
semantics; state A/B exchangeability. A 20-clip stratum from 4
uploaders must be either impossible by construction or explicitly
owner-accepted as the exam's diversity bound. Canonicalise seed type
(int vs string) in rank and commitment.

**W2 — Pool-freeze screen must implement the manifest's screens.**
Voice child/privacy keywords; stemmed global exclusions
(`impersonat*`, `echo*`, `reverb*`, `cartoon*`, `layer*` where
intended); pad AI-evidence (`AI pad`, `generated by AI`),
`children`, `bassline`, `melodies`, `stabs` class gaps widened or
explicitly bounded; type validation failing closed with reason (never
`TypeError`); non-empty string clip_id/uploader, known source;
duplicate clip_id across strata/uploaders = STOP; burned-ID/uploader
and Tier-A family evidence either inside the frozen screen or bound
by a frozen caller contract with executed-check reconciliation.

**W3 — Hash/canonical binding closure.** Pool-entry hash binds
title/tags/description (or a screen-artefact hash over them);
canonical duration representation and Unicode NFC for all hashed
strings; anonymized list derived in a pinned pool order (not caller
order); seed format/entropy requirement stated (commitment must not
be enumerable over favourite numbers); predict hash requires the
anonymized list (no unvalidated path) and strict JSON
(`allow_nan=False`) for evidence.

**W4 — Score/ear must score the sealed values, not caller values.**
Acceptable maps and stratum IDs pinned inside frozen scripts or
hash-checked against the manifest at scoring; acceptable values
type-checked as list-of-strings, cross-stratum overlap rejected;
`naming_pass` recomputes from records or cross-checks identity/counts
internally; identity bar seam closed — prediction records carry
token/raw fields (hashed) or manifest states evidence must contain
them verbatim, with lexical patterns expanded or the bound renamed
honestly; confidence verdict either gains an accuracy/calibration
condition or is renamed to what it measures (null/high-miss screen),
so ESTABLISHED cannot sit beside 0/160.

**W5 — Fingerprint control definitions made arithmetic-consistent.**
Define per-texture distinct pairs (within vs involving) so minima are
jointly satisfiable and binding (120 within-pairs ⇒ ≥16 clips);
per-texture transform fire-rate floor (aggregate cannot mask sustained
failure); pair-scale statement includes drawn-vs-burned comparisons;
burned-audio-missing disposition pinned (skip = named weaker screen,
or STOP); transform parameters executable/pinned to command level;
generic-chord quarantine bias disposition stated (expected pad
exclusions, bias direction) before pool audio exists.

**W6 — Ear list bound + counted acquisition scope.** Either expand
canonical phrasings against a predeclared plausible-phrase probe (the
0/49 class: article/plural/gerund variants, "X sound", "person is
talking") with zero-overlap re-verified, or owner explicitly accepts
the vocabulary-test bound with examples shown. Count ALL-passing
acquisition scope (clips/bytes/route per stratum, integrated
cross-strata metadata recount under combined-pad claiming) **before**
acquisition authorization — "uncounted" cannot be the scope the owner
approves.

## Should-changes

- **D1.** Burn-risk statement adds a heterogeneous-rate scenario
  (e.g. 4×85% + 4×60% ⇒ 0.36% all-floors) beside the equal-rate ladder.
- **D2.** Ear `answered` counts only non-`None` answers; single-word
  acceptable vs ambiguous rule stated.
- **D3.** Licence false-exclusion bound quantified at recount
  (exact-string variants dropped, count reported).
- **D4.** Draw runtime bound stated for ALL-passing pool sizes
  (10,000 clips ≈ 6 s/stratum measured; layered-scale pools fine).

## Counterexamples that survived (design holds)

- Exact draw on tight/minimum/large pools, duplicate-ID rejection,
  infeasible STOP with seed-burned/attempt-not-consumed semantics.
- Denominator guards: no shrunk-denominator PASS in score or ear;
  invalid confidence cannot establish; missing ear answer is
  disagreement at fixed /24.
- Drone consequence plainly stated and owner-decided; piano-as-pad,
  organ-any, synthetic filling, stratum dropping, reserve-B rescue,
  cosmetic B-unlock, bar lowering, confidence flipping naming: all
  pre-forbidden with burn/STOP consequences.
- 31/31 pinned hashes, byte-identical rebuild, 26/26 smoke with
  script-byte verification, 120 ear phrases zero overlap, STOP
  skeleton everywhere.
- Burn-risk correctly NOT RULED with seed blocked; hash approval is
  design-only (T-I8).

## Gate recommendation

1. **Owner may approve this hash as design-only** (grouped-8, CORA
   option 1, pad combined + drone direction, V1–V6 direction) — that
   approval must not be read as burn-risk, acquisition, or seed
   authorization.
2. **Burn-risk ruling: NOT YET.** Burn consent should name the actual
   machinery being burned on; W1 (draw concentration) and W2/W4
   (screen/scoring trust gaps) change what the exam measures, so
   ruling burn risk on v4 consents to a different exam than the one
   that would run. Sequence: W1–W6 in amended v5 hash → owner approves
   v5 → burn-risk ruling on v5 (with D1 heterogeneous scenario) →
   acquisition authorization on counted scope (W6) → T-a…T-d pool
   freeze → seed last.
3. **Pool audio acquisition: NO** until v5 is owner-approved and
   scope is counted. **Seed: NO** until acquisition, pool freeze +
   anonymized-list hash, and explicit burn-risk acceptance.
4. Decisions owed: (D-v4-1) approve/amend/stop hash v4 design-only;
   (D-v4-2) W1 diversity bound — minimum uploaders per drawn set, or
   accept 4-uploader concentration explicitly; (D-v4-3) burn-risk
   acceptance — after v5, not now; (D-v4-4) acquisition authorization
   — separately, after v5 + counted scope. Nothing in this stress
   authorizes seed, draw, download, prediction, ear package, training,
   commit, push, release, or claim upgrade. Rollback: delete this
   file; manifest unchanged.
