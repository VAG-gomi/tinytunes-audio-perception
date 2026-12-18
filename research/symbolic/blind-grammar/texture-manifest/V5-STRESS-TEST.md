# Design A texture blind exam — adversarial stress of amended manifest v5

**Date:** 2026-12-17 · **Manifest under stress:** `MANIFEST.json`
sha256 `e88d1ab60f9c263fa29faeef23795b3b4882ab97398323e111dffe812c347999`
(verified by `sha256sum` at spawn and again before writing; unchanged).
Owner rulings taken as fixed: grouped-8, CORA option 1 (texture
evidence only), pad combined sustained-chord family, drone tag =
sustained-chord evidence, W1–W6 fold approved as design direction,
attainability burn-risk **NOT YET RULED**, acquisition/seed blocked.
Prior stress: v4 44/60 (`V4-STRESS-TEST.md`, must-changes W1–W6,
should-changes D1–D4). **This stress edited no manifest/script/status
byte, downloaded no audio, took no owner seed/draw, trained nothing,
committed/pushed/released nothing, upgraded no claim.** Synthetic
fixtures only (test seed strings are fixtures, not an owner seed).
Proof stays `tuned-on-known / calibrated-on-fixtures`; blind kind
naming stays FAIL-known; grammar gate unchanged.

## Verdict

**Score 46/60. This hash is approvable as design-only. It is NOT yet
the final binding manifest for burn-risk ruling, pool acquisition, or
seed.** W1–W6 are genuinely folded in large part — cap-2 diversity is
real, the frozen screen implements most claimed screens and fails
closed, hashes bind metadata, acceptable maps are sealed in the
scripts, fingerprint arithmetic is consistent, ear phrases are
expanded to 202 with zero overlap, and acquisition scope is counted
(3,536 clips). But execution refutes or bounds six things prose
passes: (1) the exact draw is **systematically A/B non-exchangeable
by uploader size** (synthetic inclusion: size-1 uploaders enter A
76% / B 20%, size-20 uploaders A 1% / B 60%), so reserve B is not a
comparable reserve and the docstring's exchangeability direction is
wrong in effect; (2) score/ear still trust **caller-supplied truth,
machine strata, and ear/chain/executed booleans** — a relabelled
truth dict scores 160/160, no frozen function verifies truth against
the sealed-labels hash; (3) seed *format* does not deliver seed
*entropy* (`aaaaaaaaaaaaaaaa`, `passwordpassword`, six common words
all pass; commitment remains enumerable over weak choices); (4)
uploader/clip identity is not canonicalised (NFC vs NFD and
`Alice` vs `alice` count as distinct uploaders in draw/allocation/
burned checks, inflating diversity and bypassing burned-uploader
exclusion); (5) the manifest carries **contradictory vintages** —
gate T-d still says minima "41 selectable/16" while W1 minima are
41 cap-2 / **21** uploaders, and pad evidence appears as 70/37/66,
67/35/49, and 63/33/cap2-46 in different fields; (6) counted
acquisition scope is a **planning estimate, not a bound**: 18.71 GB
assumes every file is 30 s 44.1 kHz stereo-16, burned-115 +
fresh-control audio is outside the count, route availability is
unverified, and partial-acquisition / byte-cap-hit disposition and
post-audio-screen backfill are unpinned. No bar needs lowering;
every must-change is a pin, a script fix, or a consistency repair in
the next amended hash.

## Independent verification (executed, read-only)

- `sha256sum MANIFEST.json` = `e88d1ab6…999` — matches spawn hash.
- `build_manifest.py --check` → `CHECK PASS byte-identical`, exit 0.
- `programme.py --smoke` → **29/29 PASS** including frozen-script
  byte-hash verification; all six `frozen_scripts/*.py` mains and
  `programme.py` bare → STOP, exit 2.
- Pinned hashes: **35/35** `pinned_source_files_sha256` entries match
  current bytes (now including acquisition-scope REPORT/counts/
  recount and V4 stress); 6/6 frozen script hashes match.
- Ear lists via frozen `ear.normalize`: **202 phrases, 202 unique
  normalized, zero cross-stratum overlaps**.
- Binomial floors recomputed: equal-rate and heterogeneous D1 numbers
  exact (see burn section; joint headline+floors is lower).
- Acquisition counts reconcile: strata clips sum 3,536; per-stratum
  screen reasons sum to candidates (pad 201 = 196 unique + 5
  same-stratum dedupe); planning bytes 3,536 × 5,292,000 =
  18.71 GB; licence false-exclusions 0/8 strata (D3 counted).
- STATUS/STAGE-REPORT carry v5 hash, W1–W6 folds, counted scope,
  burn NOT RULED, acquisition/seed NO (visibility holds).

## W1–W6 + D1–D4 fold audit (truly folded, or only relabelled?)

| # | Verdict | Evidence / residual |
|---|---|---|
| W1 drawn diversity + seed canonical | **Cap folded; A/B bias + identity + entropy residual** | Loose 200×5, tight 41-cap2/21-uploader, pad-like 67/35, layered-like 952/182 pools: A and B each 20 clips, ≥10 distinct uploaders, max 2/uploader, calibration distinct; 20-uploader pool correctly `None`; duplicate IDs raise; input-order independent; int/`"7"`/short seeds raise. **Residuals:** on loose pools A is *exactly* 10 uploaders × 2 — minimum diversity, every uploader 10% of the stratum set. Inclusion probe (10 size-1 + 10 size-2 + 10 size-20 uploaders, 60 synthetic seeds): A inclusion 0.76 / 0.62 / **0.01**, B inclusion 0.20 / 0.32 / **0.60** by size — A systematically draws occasional uploaders, B prolific ones; the draw docstring ("A fills from earlier seed-rank uploaders") misstates the realised direction, and reserve-B comparability is weaker than claimed. NFC/NFD (`café` both forms) and case (`Alice`/`alice`) variants count as distinct uploaders in draw, allocation, and burned check (hash canonicalises NFC, identity keys do not). Seed format passes `aaaaaaaaaaaaaaaa` and `passwordpassword`: format ≠ entropy. |
| W2 screen implements manifest screens | **Mostly folded; keyword/identity seams remain** | Voice child/privacy, child-speech label, pad `AI pad`/`generated by AI`/`children`/`bassline`/`melodies`/`stabs`, stemmed `impersonat*`/`echo*`/`reverb*`/`cartoon*`, empty/int IDs, unknown source, Tier-A family evidence, duplicate clip_id across strata (STOP), and type validation all behave as claimed; non-string metadata fails closed with reason, never `TypeError`. **Residuals:** `kiddo`, `teenage schoolgirl`, `A.I. generated`, `artificial intelligence`, `machine generated`, `layering` (only exact `layered`), zero-width `ch<U+200B>ild`, and underscore tags `ai_generated`/`one_shot`/`single_note` all **pass**; pad records ignore `labels` entirely (Speech + Child_speech labels pass if tags say pad/drone); sparse record titled "rain falling" passes on Tier-A labels (mapping proxy, bound); burned ID/uploader sets are caller-supplied — empty sets pass a burned clip, no hash check against the registry; burned-uploader check is case/NFC-sensitive; allocation false-STOP bound remains and is now quantified by recount losses (voice 822→333, percussive 1349→680, HF 494→257 after scarcest-first claiming). |
| W3 hash/canonical binding | **Folded for records; chain inputs unvalidated** | Pool-entry hash binds title/tags/description/labels/family; duration 5 vs 5.0 identical (ms); NFC uploader hashes identically; tag order irrelevant; anonymized list is caller-order independent (pinned pool order); predict requires the anonymized list, token/raw fields, strict JSON (NaN evidence raises, duplicate/wrong-order records raise, bool confidence raises). **Residuals:** `pool_entry_hash` crashes (`KeyError`/`TypeError`) on unknown stratum / non-string title instead of failing closed, and does not itself screen records; `sealed_labels_entry_hash` accepts any dict (bogus strata, any count); `prediction_entry_hash` accepts empty/bogus chain-hash strings; evidence int keys hash identically to string keys; anon_id is 16 hex chars (64-bit, collision STOP exists — bound acceptable, stated here); seed commitment enumerable for weak-format seeds (W1 row). |
| W4 sealed score/ear values | **Acceptable maps sealed; truth/chain still caller-trusted** | No caller acceptable-map parameter exists; overlapping/substring acceptable attacks from v4 are impossible; `naming_pass` recomputes counts/identity from records (fabricated counts cannot pass); identity patterns now catch `performed by X`, `speaker: X`, `breed: Labrador`, `identified: X`, `Labrador retriever`, Bangla identity words, nested evidence; confidence renamed null/high-miss **SCREEN** with bins beside hits. **Residuals:** truth dict is caller-supplied with no verification against `sealed_labels_entry_hash` — relabelling truth to match predictions scores **160/160** and `naming_pass(..., ear_pass=True, chain_complete=True, executed_checks_complete=True)` trusts three caller booleans (truthiness: `"yes"`/`1` pass); ear truth/machine strata likewise caller-supplied, `ear_order` accepts a bogus prediction hash; identity lexical screen misses `this is John Smith singing`, `voice belongs to Maria`, `named John`, and false-fires on `artist unknown` / `no singer present` (bound named, examples now concrete); `SCREEN_PASS` beside 0/160 hits remains possible by design — rename is honest, but any downstream reader must not average it into naming. |
| W5 fingerprint arithmetic | **Arithmetic folded; control source/selection unpinned** | Per-texture minima consistent: 16 clips ⇒ C(16,2)=120 within-pairs; per-texture transform floor ≥95% (≥76/80); pair scale includes drawn-vs-burned (53,628 + 37,720 = 91,348, ~277 false pairs compatible at rule-of-three upper bound); burned-audio-missing = STOP, never skip; generic-chord bias disposition stated and reproduced (different synthetic chords score 0.109 > 0.10; same chord phase-shifted 0.984; distinct noise/silence 0 landmarks). **Residuals:** fresh controls need ≥16 independent *burned* pad + 16 noise + 16 sparse clips — existence of 16 burned pad clips is nowhere counted (burned registry is bark/ESC-centred); distinct-pair selection is unpinned (48 clips give 1,128 pairs, minimum 990 — the hardest pad-pad pairs could be the omitted 138, and cross-texture pairs are easier); gain transform lists two gains, so transform pairs are 5/clip (240) or 6/clip (288) depending on counting — ambiguous; crop/gain/quantize transforms are still descriptive strings, only codec/lowpass are commands; quarantine pair scale is per round — 3 redraw rounds multiply comparisons (~274k, ~830 false-compatible at the same upper bound, correlated not independent); same-uploader full-pool quarantine magnitude on a 3,536-clip pool is unquantified and falls hardest on pad (cap-2 margin only 8). |
| W6 ear expansion + counted scope | **Counted; bound remains, scope is planning-only** | 202 phrases, zero overlap, canonical v4 probe class covered (`a dog barking`, `rain sound`, `person is talking`, `drone sound`, `engine running`, `guitar`, …), single-word rule stated (D2), `answered` counts non-`None`. Acquisition counted integrated under v5 screens with pad claiming first, duplicate-ID quarantine 0, D3 licence false-exclusions 0. **Residuals:** a fresh 27-phrase plausible probe (`a dog is barking`, `knocking on door`, `birds are chirping`, `rainfall`, `drums`, `people talking`, `a man speaking`, `organ music`, `choir`, `car engine`, `acoustic guitar`, …) agrees only **6/27** — exact-match phrasing risk moved, not closed; generic single words now acceptable (`voice`, `drone`, `engine`, `guitar`, `sustained sound`) can agree for the wrong material (choir heard as "voice", engine drone as "drone") — expansion trades false-disagreement for false-agreement, unstated; `answered` counts empty string as answered. Counted scope critique below. |
| D1 heterogeneous burn | **Folded, floors-only** | 4×85+4×60 → 0.36%, 4×80+4×50 → 0.001%, 7×90+1×50 → 5.7% all exact and in manifest/owner gate. Joint headline+floors and ear compounding not stated (burn section). |
| D2 ear answered/single-word | **Folded** | Non-`None` answered; single-word rule stated in ear.py + manifest. Empty-string answered residual above. |
| D3 licence false-exclusions | **Folded** | Counted in recount, 0 in every stratum; exact-string rejection verified (`CC0`, lowercase rejected). Definition is narrow (CC-like variants only) — acceptable as counted. |
| D4 draw runtime | **Folded as bound** | Synthetic uniform pools at counted sizes: worst stratum ~0.9 s (noise 563/351), layered 952/182 ~0.27 s. Docstring still cites v4 cap-5 measurement; v5 runtime is not a risk. |

## Burn-risk arithmetic (heterogeneous, joint bars)

Manifest D1 scenarios are exact for **all-floors only**. The owner
burns on **all naming bars jointly** — headline ≥128/160 *and*
floors, plus UNKNOWN cap, identity 0, and ear ≥18/24 + ≥15/24.
Exact joint headline+floors (convolution, independent strata):

| True per-stratum rates | All-floors | Headline + floors joint |
|---|---:|---:|
| 8 × 70% | 1.87% | < 1.87% |
| 8 × 80% | 48.4% | **37.5%** |
| 8 × 85% | 83.7% | 82.6% |
| 4 × 85% + 4 × 60% | 0.36% | **0.18%** |
| 7 × 90% + 1 × 50% | 5.67% | 5.67% (floor-bound) |

Ear compounds independently of naming: if per-clip owner-vs-sealed
agreement probability were 0.8, P(≥18/24) ≈ 81%; at 0.7, ≈ 39% —
and exact-phrase matching (6/27 fresh plausible probe) is part of
that probability, not separate from it. Routing risks named in the
manifest (HF fundamental <8 kHz, voice pitch/onset, bass captured
by voice-like-range, pad partial>0.98 + pitch_conf<0.6) make the
heterogeneous rows the realistic consent basis, not the equal-rate
ladder. **Burn consent should be given against joint bars +
heterogeneous rates + ear phrasing bound together**; the current
owner-gate text lists floors only and therefore understates the
spend. This is a statement-completeness defect, not a bar defect.

## Acquisition counted-scope critique (W6)

Counted scope is real progress: integrated recount under frozen v5
screens, pad claiming first, reconciled reasons, eligible-ID hashes,
licence false-exclusions counted. What the count does **not** bound:

- **Bytes are planning, not cap.** 18.71 GB = 3,536 × 30 s ×
  44.1 kHz stereo-16. Actual files can exceed every factor (longer
  than 30 s before the duration screen can run, 48/96 kHz, 24-bit):
  60 s stereo-16 alone doubles to 37.4 GB. Manifest honestly says
  actual bytes NOT ESTABLISHED + HEAD/cumulative-cap STOP — but then
  a cap hit mid-acquisition leaves a partial pool that cannot freeze
  as "ALL passing", and acquisition order, partial disposition, and
  retry/amendment path are unpinned. Owner authorization must state
  whether they approve 3,536 clips whatever the bytes, or a byte cap
  with STOP-incomplete as the outcome.
- **Burned/control audio is outside the count.** Fingerprint scope
  needs drawn-vs-burned (115) comparisons and fresh controls
  (≥48 burned clips); burned-audio-missing = STOP. Whether that
  audio is already local, and its acquisition scope/route, is not
  counted in 3,536 / 18.71 GB.
- **Route availability unverified.** FSD50K per-file HF mirror and
  BSD pad per-Freesound-ID (48 of 67 pad clips) are asserted routes;
  no HEAD/availability probe is counted, and direct-block = STOP
  means pad feasibility rests on an untested route. Pad margin is
  thin: 67 clips / 35 uploaders / cap-2 49 against minima 41/21 —
  cap-2 margin **8** before duration/session/fingerprint/privacy
  audio screens, same-uploader quarantine, and generic-chord false
  quarantine (bias direction against pad, magnitude unknown).
- **No backfill after audio screens.** Allocation claims uploaders
  on metadata; clips excluded by claiming (voice −489, percussive
  −669, HF −237) are not acquired. If allocated clips then fail
  duration/fingerprint/privacy screens, there is no pinned
  reallocation/backfill from unallocated clips — false-STOP risk is
  structural, largest exactly where allocation loss is largest.
- **Dedupe first-copy wins.** Pad candidates 201 → 196 unique:
  same clip_id across FSD50K/BSD sources keeps the first-encountered
  metadata (source order in recount code) before screening; a
  licence-failing first copy can discard a passing second copy, and
  uploader/title differences between copies are unexamined.
- **ALL-passing size is itself the burden decision.** 3,536 clips /
  ~19–37+ GB / fingerprint same-uploader pairs over the full pool,
  to draw 328. Manifest correctly offers the alternative
  (deterministic pool cap re-card under amended hash) — that choice
  belongs to the owner *before* acquisition authorization, with the
  byte/partial/backfill pins above either way.

## Score /60 (refutation attempted per row before scoring)

| # | Dimension | /10 | Why not higher |
|---|---|---:|---|
| 1 | Strata grouping + vocabulary | 8 | Grouped-8 + drone decided, pad combined, counterexamples named; per-stratum routing attainability still weak (HF/voice/bass/pad) — candidate truth, honestly gated |
| 2 | Bars + attainability | 7 | Denominators are bars, D1 heterogeneous folded, confidence screen renamed; burn statement floors-only (joint headline+ear lower), SCREEN_PASS possible at 0/160, identity lexical false-pos/neg examples |
| 3 | Pool minima / burned / fingerprint / acquisition | 7 | Cap-2/21 minima, complete-ish frozen screen, counted scope, fingerprint arithmetic consistent; pad margin 8, byte planning-not-bound, partial/backfill/route/burned-audio scope unpinned, control source/selection unpinned, allocation false-STOP quantified but unrepaired |
| 4 | Ear protocol | 8 | 202 phrases zero overlap, canonical class covered, normalization verified, D2 folded; fresh plausible probe 6/27, generic single-word false-agreement trade unstated |
| 5 | Prediction hash / candidate pin / blindness | 8 | 35/35 pins, sealed acceptable maps, hash binds metadata, cap-2 draw exact; A/B size-bias, caller truth/chain booleans, weak-seed entropy, NFC/case identity splitting |
| 6 | Claim bounds / CORA / burden / failure | 8 | T-I1–T-I10 clean, CORA option 1, attempt/abandonment closed, counted burden; contradictory manifest vintages (T-d 16 vs 21, three pad counts), acquisition burden decision still owed |
| | **Total** | **46/60** | (v4 44/60; W1–W6 gains real, offset by newly executable residuals) |

## Must-changes (next amended hash, before burn/acquisition/seed; none lowers a bar)

**X1 — Draw exchangeability + identity canonicalisation.** Repair or
honestly re-bound A/B selection: rank-uniform exact selection or
post-partition seeded A/B assignment so uploader size does not
systematically sort occasional uploaders into A and prolific into B
(measured 0.76/0.01 vs 0.20/0.60 inclusion); correct the docstring
direction. Canonicalise uploader/clip identity keys (NFC + casefold
or source-verified exactness) consistently across draw, allocation,
burned checks, screen, and hash, so one person cannot count as two
uploaders or bypass burned exclusion by case/encoding variant.

**X2 — Frozen scripts verify sealed truth/chain, not caller values.**
Score/ear derive or verify truth and machine strata against
`sealed_labels_entry_hash` + anonymized mapping (relabelled truth
must raise, not score 160/160); `naming_pass` ear/chain/executed
inputs become artefacts/hashes verified inside the frozen scripts,
not caller booleans; chain-hash inputs format-validated in predict/
ear_order; burned ID/uploader sets hash-bound to the registry at
screen/validate time (empty-set path impossible); `pool_entry_hash`
and `sealed_labels_entry_hash` validate schema/strata/counts and
fail closed with reason.

**X3 — Seed entropy procedure + screen keyword mechanics.** Pin a
seed generation procedure with stated entropy (e.g. CSPRNG/dice
words shown to owner) and reject weak-format seeds
(repeated/common-password class), or owner explicitly accepts
owner-chosen-seed enumerability as a named bound — format alone must
not be claimed as entropy. Widen screen mechanics or bound them
explicitly: underscore/zero-width keyword variants, `A.I.` /
`artificial intelligence` / `machine generated`, teen/minor/kiddo
class, `layering` class; pad screen checks labels (speech/child
labels cannot pass on tags alone).

**X4 — Manifest single-vintage consistency.** One binding number per
fact: gate T-d minima 41 cap-2 / **21** uploaders (not 16); pad
evidence unified to the v5 recount (67/35/cap2-49) with older
70/37/66 and 63/33/cap2-46 explicitly labelled historical or
removed; A1 honesty counts labelled superseded by integrated
recount; programme smoke checks current numbers, not stale ones.
Owner must not approve a hash whose gates contradict its minima.

**X5 — Fingerprint control source/selection pins.** Count existence
of ≥16 independent burned pad/noise/sparse control clips (or rule
the control source) before burn; pin distinct-pair selection
(per-texture within-pair false-fire = 0 required explicitly, hardest
pairs not omittable); resolve gain-variant pair counting
(240 vs 288) and per-texture denominators; state quarantine-round
pair scale (3 rounds) and same-uploader full-pool quarantine
magnitude/bound at counted pool size, pad margin interaction named.

**X6 — Acquisition scope completion before authorization.** Pin:
actual byte bound vs clip-count authorization and cap-hit/partial
disposition (acquisition order scarcest-first, STOP-incomplete =
no freeze, retry path); route availability verification method
(HEAD/metadata probe, no audio) for HF mirror + BSD per-ID, direct-
block consequence for pad; burned-115 + control-48 audio scope
counted or shown already-local; post-audio-screen backfill/
reallocation rule (or explicit false-STOP acceptance with allocation
loss magnitudes); dedupe copy-selection rule across sources; owner
choice ALL-passing (3,536) vs deterministic pool cap re-card stated
as the decision being authorized.

## Should-changes

- **E1.** Burn-risk statement adds joint headline+floors table and
  ear-compounding illustration beside D1 floors (8×80%: 48.4% floors
  vs 37.5% joint; 4×85+4×60: 0.36% vs 0.18%).
- **E2.** Ear generic single-word false-agreement bound stated
  (`voice`/`drone`/`engine`/`guitar`/`sustained sound`); `answered`
  counts non-empty answers.
- **E3.** Identity lexical bound carries concrete false-positive
  (`artist unknown`) and false-negative (`voice belongs to Maria`)
  examples; confidence bin label `[0.9,1.0]` inclusive corrected.
- **E4.** Allocation need-aware variant costed as bound (claiming by
  scarcest *need* vs earliest eligibility) — measured losses
  voice −489 / percussive −669 / HF −237 named in manifest.

## Counterexamples that survived (design holds)

- Cap-2 draw: ≥10 distinct uploaders per set, max 10% per uploader,
  tight/minimum/large pools exact, infeasible STOP with seed-burned/
  attempt-not-consumed semantics, duplicate-ID rejection.
- Frozen screen fails closed on type errors; voice child/privacy,
  pad AI/one-shot/single-note, stemmed globals, Tier-A evidence,
  duplicate-across-strata STOP all execute as claimed.
- Sealed acceptable maps: v4 caller-map attacks impossible;
  denominator guards hold in score and ear; missing ear answer is
  disagreement at fixed /24; confidence screen honestly renamed.
- Hash binds screen-relevant metadata; anonymized order pinned;
  predict requires anon list + token/raw + strict JSON.
- 35/35 pinned hashes, byte-identical rebuild, 29/29 smoke with
  script-byte verification, 202 ear phrases zero overlap, counted
  acquisition scope reconciled, STOP skeleton everywhere.
- Burn-risk correctly NOT RULED with seed blocked; hash approval is
  design-only (T-I8); CORA option 1 and drone ruling decided.

## Gate recommendation

1. **Owner may approve this hash as design-only** (grouped-8, CORA
   option 1, pad combined + drone, W1–W6 direction, counted-scope
   approach) — that approval must not be read as burn-risk,
   acquisition, or seed authorization.
2. **Burn-risk ruling: NOT YET.** X1 (A/B composition), X2 (truth/
   chain verification), and X4 (contradictory minima) change what
   the exam measures and what consent covers; ruling burn risk on v5
   consents to a different exam than the one that would run.
   Sequence: X1–X6 in amended v6 hash → owner approves v6 →
   burn-risk ruling on v6 (with E1 joint-bar statement) →
   acquisition authorization on completed scope (X6) → T-a…T-d pool
   freeze → seed last.
3. **Pool audio acquisition: NO** until v6 is owner-approved, burn
   risk is ruled, and X6 scope (bytes/partial/route/backfill/
   burned-audio) is pinned. **Seed: NO** until acquisition, pool
   freeze + anonymized-list hash, X3 seed procedure, and explicit
   burn-risk acceptance.
4. Decisions owed: (D-v5-1) approve/amend/stop hash v5 design-only;
   (D-v5-2) ALL-passing 3,536-clip acquisition vs deterministic
   pool-cap re-card (X6, before authorization); (D-v5-3) burn-risk
   acceptance — after v6, not now; (D-v5-4) acquisition
   authorization — separately, after v6 + burn ruling. Nothing in
   this stress authorizes seed, draw, download, prediction, ear
   package, training, commit, push, release, or claim upgrade.
   Rollback: delete this file; manifest unchanged.
