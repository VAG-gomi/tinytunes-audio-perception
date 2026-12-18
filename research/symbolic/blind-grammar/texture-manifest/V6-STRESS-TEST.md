# Design A texture blind exam — adversarial stress of final manifest v6

**Date:** 2026-12-17 · **Manifest under stress:** `MANIFEST.json`
sha256 `938ddeb57fabca151544e2aea156a59eba3d0da8d0ba322403391276ff9616f8`
(verified by `sha256sum` at spawn, during, and before writing;
unchanged). Owner rulings taken as fixed: grouped-8, CORA option 1
(texture evidence only), pad combined sustained-chord family, drone
tag = sustained-chord evidence, v5 approved as design, **v6 is final
then acquisition, no endless loop unless fatal**. Prior stress: v5
46/60 (`V5-STRESS-TEST.md`, must-changes X1–X6, should-changes
E1–E4). **This stress edited no manifest/script byte, downloaded no
audio, took no owner seed/draw, trained nothing, committed/pushed/
released nothing, upgraded no claim.** Synthetic fixtures only
(fixture seed strings are not an owner seed). Proof stays
`tuned-on-known / calibrated-on-fixtures`; blind kind naming stays
FAIL-known; grammar gate unchanged. Burn risk remains **NOT RULED**
and acquisition/seed remain **NO** until the owner rules below.

## Verdict

**Score 49/60. No fatal must-change found. This hash is approvable
as the final binding manifest for (1) the owner's burn-risk ruling
and then (2) a separately worded acquisition authorization on the
capped scope.** X1–X6/E1–E4 are materially folded in code, not
relabelled: A/B inclusion is exchangeable within sampling noise on
every pool shape tried, identity canonicalisation is consistent
across draw/allocation/burned/screen/hash, relabelled sealed truth
and boolean ear/chain inputs raise, weak-seed classes are rejected
and the binding procedure is CSPRNG/dice generation shown to the
owner, screen seams named in v5 now reject, the manifest is
single-vintage, fingerprint arithmetic and control-source counts
reconcile, and acquisition is a deterministic capped plan
(810 initial clips, reserve 336, hard byte cap 10,605,168,000 B)
with partial = STOP-incomplete. The residuals below are **nonfatal
bounds**: procedural backstops (owner-shown stage hashes, witnessed
seed ceremony, acquisition log discipline) and lexical/representa-
tiveness limits that are already named or can be pinned in the
acquisition-authorization wording without changing this hash.
Inventing a v7 for them would be the endless loop the owner ruled
out; none of them lets a false PASS through *within* the pinned
procedure, unbounds the acquisition, or contradicts a bar or ruling.

## Independent verification (executed, read-only)

- `sha256sum MANIFEST.json` = `938ddeb5…6f8` — matches spawn hash.
- `build_manifest.py --check` → `CHECK PASS byte-identical`, exit 0.
- `programme.py --smoke` → **33/33 PASS** including frozen-script
  byte-hash verification and current-number checks (pad 66/35/
  cap2-48, minima 41 cap2/21, capped 810, byte cap, joint burn);
  `programme.py` bare and all six `frozen_scripts/*.py` mains →
  STOP, exit 2.
- `tests_v6.py` → **59/59 PASS** (builder's synthetic attacks,
  re-run independently here; my own attacks below are separate).
- Pinned hashes: **40/40** `pinned_source_files_sha256` entries
  match current bytes; 6/6 frozen script hashes match.
- Ear lists via frozen `ear.normalize`: **202 phrases, 202 unique
  normalized, zero cross-stratum overlaps**.
- Burn joint arithmetic recomputed exactly (convolution): 8×70%
  floors 1.868% / joint headline+floors 0.160%; 8×80% 48.410% /
  **37.519%**; 8×85% 83.742% / 82.613%; 4×85+4×60 0.358% / 0.179%;
  7×90+1×50 5.670% / 5.669%. Ear: per-clip agreement 0.8 →
  P(≥18/24) 81.1%; 0.7 → 38.9%. Manifest E1 numbers exact.
- Acquisition counts reconcile: capped sum 738 (pad 66 + 96×7),
  reserve sum 336 (48×7, pad 0), per-stratum screen reasons sum to
  unique candidates in all 8 strata, pass = eligible, allocated +
  lost = eligible (losses pad 0, sparse 1, bass 18, noise 98,
  HF 235, layered 266, voice 487, percussive 612 — E4 exact).
  Byte cap: (738+48+24)×10,584,000 + 384×5,292,000 =
  8,573,040,000 + 2,032,128,000 = **10,605,168,000 B** exact.
- STATUS/STAGE-REPORT carry the v6 hash, X1–X6/E1–E4 folds, capped
  scope, burn NOT RULED, acquisition/seed NO (visibility holds).

## X1–X6 + E1–E4 fold audit (executed attacks, not prose)

| # | Verdict | Evidence / residual |
|---|---|---|
| X1 A/B exchangeability + canonical identity | **Folded** | Inclusion probe, 297 fixture seeds/shape: v5 shape 10×(1,2,20) uploaders — A inclusion 0.405/0.460/0.433 vs B 0.395/0.442/0.455 by size (v5 was A 0.76/0.01, B 0.20/0.60); mixed 8×(1,3,7,20) A 0.371–0.439 vs B 0.368–0.436; capped-96 (96×1) A = B = 0.208, 20 distinct uploaders/set; pad-like 66/35 A 0.304/0.392 vs B 0.336/0.392, ≈13.4 distinct/set; concentrated 30×20 A 0.412 vs B 0.410; tight-41 exactly 10 distinct/set, A = B = 0.500. All A/B gaps ≤0.032, consistent with sampling noise plus the seeded post-partition swap. Calibration inclusion is size-tilted (size-1 0.046 vs size-20 0.030) — calibration is unscored and burned, bound only. Identity: `Alice`/`alice`/`ALICE`/padded/zero-width and NFC/NFD `café` are one key in draw and pool_freeze (functions agree on all variants tried); burned-uploader case/zero-width variants reject; allocation claims canonical uploader once (Alice+alice, café NFC+NFD → pad only); canonical duplicate clip raises. Residuals (bound): fullwidth `Ａlice` and leading-zero clip ID `0104002` are distinct keys (no NFKC / numeric normalisation) — real pipeline IDs come from source metadata verbatim, so this is not a bypass unless metadata is hand-edited, which the pool hash would bind; `ß`→`ss` merging can false-merge distinct uploaders, which errs toward *less* diversity / false burned exclusion (safe direction). |
| X2 sealed truth/chain artefacts | **Folded internally; owner-shown comparison is the backstop (bound)** | Relabelled sealed A raises in score and ear (not 160/160); ear/chain inputs `True`/`1`/`"yes"`/`None` all raise; edited ear counts without hash recomputation raise; bogus prediction hash raises in `ear_order`; missing executed-check artefact raises; pool/sealed hash schema attacks (bogus manifest hash, unknown stratum, non-string title, speech-label record, extra key, empty sealed) all fail closed; pool hash binds title, is tag-order/uploader-case/duration-ms canonical, input-order independent; burned sets embedded 115/75, registry hash matches, wrong registry hash fail-closed, no empty-set path. **Residual (nonfatal bound):** the frozen functions verify *internal consistency*, not identity with owner-shown values. A wholly fabricated self-consistent chain (fake manifest/anon/seed-commitment hashes, fake executed-check artefact hashes `e…e`, duplicate/extra executed checks) passes `naming_pass`, and a fabricated ear artefact with counts 999/999 and a recomputed self-hash also passes — score.py does not bound ear counts to ≤24 or recompute them from the artefact's answers. This does not break the pinned procedure: manifest hash_chain requires every stage hash owner-shown, prediction hash owner-shown before ear/reveal, and the ear artefact binds answers+loudness+package. But `naming_pass` output alone is **not** proof; the operator must compare chain manifest/pool/anon/seed/sealed/prediction hashes, the ear-entry hash, and executed-check artefact hashes against the owner-shown/logged values before any PASS is claimed. Name this in the score-stage log; no hash change needed. |
| X3 seed entropy + screen mechanics | **Folded as procedure + widened screen; lexical bound remains** | Rejected: `aaaaaaaaaaaaaaaa`, `passwordpassword`, six common words, `one two … eight`, repeated-substring, `0123456789abcdef`×2 (sequence), `deadbeef`×4, keyboard walks, favourite/context phrases (`texture-blind-exam-seed-…`, owner-name seed), int/short seeds; draw and pool_freeze validators agree on every candidate tried; degenerate entropy bytes raise. Binding procedure is generation (16 CSPRNG bytes → 32 hex, or 8 CSPRNG/dice words), shown to owner, never owner-invented. Residuals (bound): the validator alone cannot prove entropy — an owner-invented uncommon 8-word phrase and patterned hex `a1b2c3…` pass format, and `seed_from_entropy_bytes(bytes(range(16)))` renders; a builder generating privately could in principle grind seeds before showing one. Mitigation is procedural and already available under this hash: owner-rolled dice **or** witnessed one-shot CSPRNG generation with immediate commitment, no reroll. Screen: every v5 seam now rejects (`kiddo`, `teenage schoolgirl`, `A.I. generated`, `artificial intelligence`, `machine generated`, `layering` in default strata, zero-width `ch<ZWSP>ild`, underscore `ai_generated`/`one_shot`/`single_note`, pad Speech/Child/Talking/Conversation/Narration labels, burned casefold); musical `minor chord pad` passes, `minor child`/`minors` reject; licence exact strings only. Fresh seams that still pass (lexical bound, named): `girl/boy/youth/preteen/tween/juvenile/adolescent/under age` speaking (voice and pad), `generated by machine`, `neural generated`, leet/spaced `ch1ld`/`c-h-i-l-d`. Tier-A child-speech label exclusion, privacy keyword screen, residual speech-content bound, and owner-ear flag rule (clip counts as miss, never replaced after prediction) already cover the consequence; this is a keyword screen, not a semantic guarantee. |
| X4 single vintage | **Folded** | Manifest string scan: no `41 selectable/16`, no `40/16`/`41/16`, no 18.71 GB; minima 41 cap2/21 in counts, gates T-c/T-d, every stratum field (41/21 ×8), fingerprint disposition; pad binding 66/35/cap2-48 margin 7 everywhere it binds, historical 70/37/cap66, 67/35/cap2-49, 63/33/cap2-46 and ALL-passing 3536 explicitly labelled superseded/historical in both places they appear; smoke checks current numbers. One stale comment survives in `fingerprint.py` (v5 recount 67, margin 8, ≥5 pairs) and `PAIR_SCALE["pad_cap2_margin_v5_recount"] = 8` — explicitly labelled v5, manifest binding margin is 7 / ≥4 disjoint pairs. Cosmetic; not a consent defect. |
| X5 fingerprint arithmetic + control source | **Arithmetic folded; control representativeness bound** | All numbers exact: 16/texture ⇒ C(16,2)=120 within pairs, 3×120+768 cross = **1128 all pairs** (hardest not omittable), per-texture within false-fire 0 explicit in `evaluate_controls`; gain = 2 variants ⇒ 6/clip, 96/texture, fire ≥92/96, 288 total; quarantine 53,628+37,720 = 91,348/round, 3 rounds 274,044, rule-of-three upper ≈243/round, ≈729 cumulative (correlated magnitude, stated); burned-audio-missing = STOP; crop/gain/quantize executable, codec/lowpass pinned commands; crop <16,000 samples raises. Control sources counted metadata-only: pad pool 42 (burned 0 + licence/burned/echo/reverb-excluded 42, 16 uploaders), noise 351, sparse 567, all meets-16; priority burned-family > excluded-family > allocation-lost/reserve, and since source-1+2 ≥42 for every texture, the first 16 in hash order never reach reserve clips (controls cannot burn backfill reserve unless HEAD/licence skips exhaust sources 1–2). Derived: even skipping all licence-failing controls, pad retains 31 (echo 3 + reverb 28), noise 87 — meets-16 survives a licence-skip rule. Bounds: pad controls are mostly echo/reverb-excluded material (31/42), so distinct-pair false-0 on them bounds selectable-pad collisions only imperfectly (generic-chord bias already named, direction against pad); control duration is uncounted (metadata `duration_s` absent), so a too-short control is a STOP, not a silent pass; `evaluate_controls` accepts NaN/bool/out-of-range scores (NaN counts as non-fire) — scores from `offset_score` are finite in [0,1], but the executed-check log must show the actual finite scores, the verdict dict alone is not proof. Pad cap2 margin 7: ≥4 disjoint same-uploader/generic-chord collision pairs can breach minima = STOP, no refit — named in manifest. |
| X6 capped acquisition completion | **Folded; authorization wording must pin four execution details (bound)** | Deterministic plan: capped 738 + controls 48 + burned-missing 24 = **810 initial**, reserve 336 not downloaded unless backfill, backfill allowance max 384, hard cumulative byte cap 10,605,168,000 B, per-file HEAD max 10,584,000 B, HEAD-verify before GET, scarcest-first, partial/route-block/cap-hit = STOP-incomplete, no freeze, no retry under this hash, partial quarantined; dedupe passing copy wins over licence-failing first copy, case-variant IDs dedupe canonically, passing copy in two strata quarantines both; backfill replaces failures from reserve in pinned order, exhaustion flagged (all-fail → 48 survivors, exhausted True); HEAD validator rejects non-200/http/oversize/bool-length/wrong content-type. Burned audio 91/115 local by filename, 24 ESC missing counted in scope. Bounds for the authorization wording (no hash change): (a) **HEAD-fail class** — manifest says HEAD fail = STOP, pool_freeze docstring says oversize HEAD = exclude + backfill, controls explicitly skip in hash order; authorization should state which HEAD failures backfill (oversize) vs stop (route block), noting pad has reserve 0 so one pad route failure can stop the whole acquisition with partial bytes spent and no retry under v6 — owner accepts that harshness explicitly. (b) **Reallocation release** — `released_uploaders` returns uploaders, not a clip order; if reserve backfill exhausts, released clips must be taken in the same deterministic hash-rank round-robin order, total backfill downloads ≤384, logged — otherwise builder choice re-enters pool composition. (c) **Route provenance** — HEAD validator accepts any https audio URL (`evil.example` passes); authorization/log must name the exact HF-mirror and per-Freesound-ID URL templates/hosts, HEAD-verify backfill clips before their GET too, and log cumulative bytes against the cap (backfill allowance is planning bytes: 336 backfill files at HEAD max would exceed the cap by ≈1.52 GB, so cap-hit STOP can trigger during backfill — pinned, but owner should know backfill completion is not byte-guaranteed). (d) **Concentrated-pool cap** — `acquisition_plan` round-robin does not enforce the docstring's max-3/uploader capped (synthetic 10 uploaders ×30 → capped 96 with 9–10/uploader); counted real strata cap at 96 uploaders/96 clips (pad 66/35), so the counted scope is unaffected, and draw cap-2 + minima still protect the exam — bound only. |
| E1 joint burn | **Folded** | Joint headline+floors + ear compounding in owner gate, attainability, and burn ruling text; numbers exact (above). Bound: UNKNOWN cap ≤24/160 is an additional tightening beyond headline+floors (hits 128 with 25–32 UNKNOWNs would fail), and identity-0 is lexical (below); burn consent covers those too. |
| E2 ear generic/answered | **Folded, exact-phrase bound stands** | Answered counts non-empty normalized only (empty answer in tests: answered 23/24, disagreement); generic single-word false-agreement bound named in ear.py and manifest (`voice`/`drone`/`engine`/`guitar`/`sustained sound` agree for their stratum). Fresh plausible probe still agrees only on listed forms (`a dog is barking`, `knocking on door`, `birds are chirping`, `rainfall`, `drums`, `people talking`, `a man speaking`, `organ music`, `choir`, `car engine`, `acoustic guitar` all disagree; canonical `dog barking`, `rain sound`, `person is talking`, `drone sound`, `engine running`, `guitar` agree). Exact-match phrasing risk is part of the ear burn probability the owner rules on, not a hidden defect. |
| E3 identity examples + bin | **Folded, lexical bound concrete** | `voice belongs to Maria`, `this is John Smith singing`, `named John`, `the singer is Maria`, `Labrador retriever`, `breed: Labrador`, `speaker: Maria`, `performed by Maria` fire; `artist unknown`, `no singer present` do not; confidence last bin `[0.9,1.0]` inclusive. Residuals: `Maria is singing` and negation-bypass `singer unknown but voice is Maria` do not fire; `unknown artist` false-fires. Lexical screen + owner reveal review backstop, as stated. |
| E4 allocation losses | **Folded** | Losses named in manifest counts/allocation text and reconcile exactly with counts-v6 (above); need-aware variant not adopted, false-STOP bound mitigated by reserve backfill + reallocation release (with bound (b) above). |

## Burn-risk statement (what the owner would consent to)

Burn consent is against **joint** bars, not floors alone: headline
≥128/160 **and** every stratum ≥14/20 **and** UNKNOWN ≤24/160
(≤6/20) **and** identity 0 (lexical) **and** ear ≥18/24 + ≥15/24,
with seed + set A spent on reveal/scoring and no retest of the same
candidate. At a uniform true 80% per stratum the joint
headline+floors pass probability is **37.5%** (floors alone 48.4%);
heterogeneous 4×85%+4×60% is **0.18%**; ear exact-phrase matching
compounds independently (≈81% at 0.8 per-clip agreement, ≈39% at
0.7, before the 6/27-style phrasing bound). Routing risks (HF
fundamental <8 kHz, voice pitch/onset, bass captured by
voice-like-range, pad partial>0.98 + pitch_conf<0.6) make the
heterogeneous rows the realistic basis. This is now stated
completely enough to rule on; the ruling itself is the owner's.

## Acquisition scope (what authorization would cover)

Initial download **810 clips** (738 capped pool: pad 66 all
passing + 96×7 strata, 96 uploaders each except pad 35; 48
fingerprint controls 16/texture from counted non-selectable pools;
24 burned-missing ESC IDs; 91/115 burned already local by filename)
plus **reserve 336 clips only if backfill triggers** (total
backfill downloads ≤384 including any reallocation-release clips),
**hard cumulative byte cap 10,605,168,000 B**, per-file HEAD max
10,584,000 B, HEAD-verify every URL before its GET, scarcest-first
order, FSD50K per-file HF mirror + BSD pad per-Freesound-ID only,
never whole archive, decode pinned, partial/route-block/cap-hit =
STOP-incomplete with partial quarantined and no retry under v6.
ALL-passing 3,536-clip acquisition is historical and **not**
authorized. Pool freeze after audio screens still requires
41 cap2-selectable / 21 uploaders + exact partition certificate in
every stratum or STOP NOT ESTABLISHED; pad margin is 7 cap2 with
reserve 0, the thinnest point.

## Score /60 (refutation attempted per row before scoring)

| # | Dimension | /10 | Why not higher |
|---|---|---:|---|
| 1 | Strata grouping + vocabulary | 8 | Grouped-8 + drone decided, pad combined, counterexamples named; per-stratum routing attainability still weak (HF/voice/bass/pad) — candidate truth, honestly gated |
| 2 | Bars + attainability | 8 | Denominators are bars, E1 joint burn exact, confidence SCREEN separated; UNKNOWN-cap tightening beyond joint table, identity lexical false-pos/neg concrete, SCREEN_PASS possible at 0/160 by design |
| 3 | Pool minima / burned / fingerprint / acquisition | 8 | Cap2/21 minima, embedded burned, counted capped scope with byte cap/backfill/partial pins, control sources counted; pad margin 7 reserve 0, HEAD-fail class + reallocation order + route-host + control licence/duration execution bounds, control representativeness |
| 4 | Ear protocol | 8 | 202 phrases zero overlap, answered non-empty, generic false-agreement bound named; exact-phrase probe still narrow, calibration phrases unshown by design |
| 5 | Prediction hash / candidate pin / blindness | 8 | 40/40 pins, A/B exchangeable, canonical identity, sealed truth/chain artefacts, seed procedure; fabricated self-consistent artefacts pass internally (owner-shown comparison backstop), seed generation must be witnessed/dice |
| 6 | Claim bounds / CORA / burden / failure | 9 | Single-vintage manifest, CORA option 1, capped burden with hard cap, attempt/abandonment/partial semantics closed; one stale labelled-v5 comment in fingerprint.py, authorization wording still owed |
| | **Total** | **49/60** | (v5 46/60; X1–X6/E1–E4 gains real, residuals now procedural/lexical bounds) |

## Fatal must-changes

**None.** No defect found that (a) spends owner burden/bytes on an
exam that cannot validly run, (b) allows a false PASS within the
pinned procedure, (c) contradicts a bar or owner ruling, or
(d) leaves acquisition unbounded. The X2 fabricated-artefact seam,
X3 seed-generation trust, and X6 execution details are the closest
candidates; each is closed by a pinned procedural backstop
(owner-shown stage hashes, dice/witnessed generation option,
STOP-incomplete + deterministic plan) plus authorization/log
wording, so they are nonfatal bounds, not v7 material.

## Nonfatal bounds (carry into authorization + execution logs)

1. Score/ear/chain verification is internal-consistency only:
   compare every stage hash and executed-check artefact hash
   against owner-shown/logged values before claiming PASS;
   ear counts in an artefact are not recomputed by score.py.
2. Seed ceremony: owner-rolled dice or witnessed one-shot CSPRNG
   generation, commitment shown immediately, no reroll/search;
   validator format alone is not entropy proof.
3. Acquisition wording pins: HEAD-fail class disposition
   (oversize backfill vs route STOP; pad reserve 0 harshness),
   reallocation-release clip order + total backfill ≤384,
   exact route URL templates/hosts, HEAD before backfill GETs,
   cumulative-byte log vs cap, control licence/duration skip rule
   (licence-skip still meets-16: pad 31, noise 87 derived).
4. Lexical bounds: screen child/AI synonyms (`girl/boy/youth/
   preteen/juvenile/under age`, `generated by machine`), identity
   paraphrases (`Maria is singing`, negation bypass), ear
   exact-phrase narrowness + generic single-word false agreement.
5. Representativeness bounds: pad controls mostly echo/reverb-
   excluded, generic-chord fingerprint bias against pad, pad
   margin 7 (≥4 disjoint collision pairs → STOP), mapping-proxy
   truth, grouped-pair distinction untested, calibration
   size-tilt, fullwidth/leading-zero identity variants.

## Gate recommendation

1. **Owner may approve this hash `938ddeb5…6f8` as final binding**
   for the burn-risk ruling and acquisition authorization. That
   approval alone authorizes neither download nor seed.
2. **Burn-risk ruling next, on the joint statement above**
   (headline+floors+UNKNOWN+identity+ear, heterogeneous rates,
   exact-phrase bound): accept and spend seed+set A knowingly, or
   redesign/stop. Seed remains blocked until after pool freeze.
3. **Acquisition authorization separately, on the capped scope
   above** (810 initial + ≤384 backfill downloads, byte cap
   10,605,168,000 B, HEAD-first, scarcest-first, partial
   STOP-incomplete/no-retry), with nonfatal-bound items 3 written
   into the authorization/log plan. No ALL-passing download.
4. Then T-a…T-d: candidate re-pin, burned registry re-verify,
   fingerprint fresh controls (all-pairs 1128, transform ≥92/96
   per texture), audio screens + backfill, pool freeze minima/
   partition certificate, anonymized-list hash owner-shown.
   **Seed last**, by dice/witnessed CSPRNG procedure.
5. Nothing in this stress authorizes seed, draw, download,
   prediction, ear package, training, commit, push, release, or
   claim upgrade. Rollback: delete this file and the STATUS/
   STAGE-REPORT stress lines; manifest unchanged.
