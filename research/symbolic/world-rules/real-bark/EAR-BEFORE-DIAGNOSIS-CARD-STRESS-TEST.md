# Real-bark ear-before diagnosis card — stress test

- Date: 2026-12-17. Card only attacked; card not edited. No fresh
  set, no seed, no training authorized or done here.
- Scored verdict untouched: agreement 4/12, positives 4/6, rivals
  0/6 vs bars 9/12, 5/6, 4/6 — STOP FAIL, seed unspent, set burned.
- Sources checked: diagnosis card; `acquisition/ear-before/
  OWNER-SCORING.{md,json}`, `LISTENING-INSTRUCTIONS.md`,
  `PUBLIC-CLIP-LIST.json`, `SEALED-ACCEPTABLE-SETS.json`;
  `acquisition/registry.json`, `ACQUISITION-REPORT.md`; `MANIFEST.json`.

## Score: 34/60 — diagnosis direction plausible, not yet decision-grade

| Dimension | /10 | Reason |
|---|---:|---|
| Verdict integrity | 9 | FAIL/burned/seed-unspent preserved; no rescore; hypothetical still fails. |
| R1 numbering-collision evidence | 7 | Single constrained offset, strong fits; certainty overstated (below). |
| Arithmetic | 6 | Loudness/durations verify; hypothetical 9/12 depends on post-hoc "slap" family widening; count sum unexplained. |
| Alternative explanations | 4 | Owner's own confirmed unshifted mapping, label-error, and replay/count slips not weighed. |
| Fresh-set design | 4 | Calibration-pool exhaustion, manifest/hash, attempt budget, selection rule missing. |
| Attainability / burden / D2 consequences | 4 | Rival attainability hinges on 3 hardest strata; 15–20 min understated; D2 pool/after-ear fallout unpriced. |

## 1. R1 shifted mapping: not mere overfit, but overclaimed

What survives attack:

- The offset is **one constrained parameter predicted by the delivery
  structure** (exactly 2 calibration clips first), not a searched
  permutation. The anomalous "13th" existed before any remapping and
  points at counting beyond the scored 12. Neighbouring offsets
  (+1: echo/positive/cat/positive; 0-as-scored: positive/imitation/
  positive/nonexistent) fit nothing; +2 fits door-knock→knock and
  cat→cat exactly, slap→clap by family, firing→CalB clap by family,
  and puts all 6 positives inside "rest dog barking". A random
  post-hoc story does not usually land the two most specific names
  (door knock, cat) exactly. R1 as *leading hypothesis* is earned.

What the card overstates:

1. **"Every exception lands on its truth" / "precisely" is false as
   written.** Firing ≠ clap and slap ∉ sealed acceptable set for
   Clip10 (`clap/drum/percussive/other/not dog` + Bangla). Both fits
   need the same post-hoc family widening the card elsewhere forbids
   itself. Under strict sealed sets the hypothetical is **8/12,
   positives 6/6, rivals 2/6**, not 9/12 / 6/6 / 3/6; 9/3 requires
   ruling slap = percussive-family after reveal. Either way FAIL —
   but the card must report the range and name the widening, because
   the size of the "protocol lost it" effect is exactly what D1 asks
   the owner to accept.
2. **Count arithmetic does not sum.** Summary "10 dog, 1 cat, 1 slap,
   1 door tap" = 13, but the shifted sequence has 14 slots
   (10 dog + cat + slap + door + firing). The shifted reading
   requires firing omitted from the count list while remembered in
   positions — plausible, but it is an extra assumption the card
   hides inside "(13 items)". Conversely "10 dog" matches shifted
   exactly (CalA + 6 positives + echo + layered + imitation) and
   does **not** match scored rest (9). Both facts belong on the card.
3. **The owner confirmed the unshifted mapping** (Clip02 firing,
   Clip05 door knock, Clip12 slap, rest dog) in OWNER-SCORING. The
   card says the default was "confirmed without per-clip identity
   check" but never confronts that the only witness to the counting
   apparently assented to the rival mapping. If that confirmation was
   led ("so Clip02 was firing?") it is weak evidence; if spontaneous,
   it is strong evidence against R1. The card does not say which, and
   no delivery transcript (actual attachment order in chat, whether
   calibration and scored clips were one numbered message) is cited.
   Attachment reordering or owner playing out of order are live
   alternatives the files cannot exclude.
4. **Alternatives not eliminated:** (a) genuine mishearing under the
   scored mapping — short loud Clip02 bark as firing and distorted
   Clip12 as slap are percussive-plausible, imitation as door knock
   is percussive-plausible — plus a counting slip producing "13th
   cat" (e.g. a replay counted, calibration counted once, arithmetic
   slip) while the cat clip itself defaulted to dog; this needs two
   errors but neither is exotic; (b) label error (R3) making some
   "misses" correct hearing under either mapping. R1 needs fewer,
   more specific coincidences, so it stays primary — as a ranked
   hypothesis with named rivals, not as established root cause.
5. D1 as phrased ("accept … or dispute") is **leading**: it shows the
   owner the fitted mapping, then asks him to ratify a memory of his
   own counting. His answer after reveal cannot independently confirm
   R1. Record his recollection verbatim, neutrally worded, and state
   in advance that either answer leaves score and fresh-set protocol
   unchanged — otherwise D1 manufactures agreement.

## 2. R2/R3: granularity vs label error are confounded; ranking unproven

- R2 is real: echo + layered are 2/6 rivals containing barking, plain
  "dog barking" is boundary-unknown, so rival bar 4/6 partly tests
  modifier naming. Calibration ear-showed only bark vs clap (the
  written menu did name echo/two-dogs/imitation — named, not shown;
  card should say so, since R5 priming and R2 untaught pull opposite
  ways and both are partly true).
- But R3 undercuts R2's ranking: Clip01 echo has no Bark label
  (Chirp/Bird/Dog/Animal — possibly bird+dog, stratum from title
  alone), Clip07 layered is plain Bark with ambiguous title (possibly
  a single dog, take #2), Clip05 imitation is Bark/Dog-labelled
  (possibly a real dog; FSD50K annotators heard bark). Under the
  shifted mapping all three were named dog — consistent with
  *correct hearing of mislabelled strata*, not only with missing
  modifier granularity. The card cannot rank R2 above R3 on n=1 per
  stratum, and D2 (keep vs move echo/layered) is premature until
  label evidence tiers exist: deciding the boundary rule before
  knowing whether the boundary clips were what their strata claim
  bakes the label error into the symbol definition.
- Symmetry hole: positives are not held to "plain single bark"
  (Clip08 bark+Growling labels, distant/indoor/repeated contexts
  admitted), while rivals are held to modifier precision. If the
  symbol is plain-single-bark vs everything else, positive contexts
  need the same audit; if it is bark-presence, echo/layered/imitation
  handling must be argued on one principle, not three.
- "Material direction is right" from positives 4/6 (6/6 shifted) is
  overreach at n=6 with rivals 0/6: the easiest stratum saying bark
  does not establish direction for the boundary the gate exists to
  test. Exception names are not all "precise": door/cat yes;
  firing/slap are generic percussive.

## 3. R4 loudness: numbers verify, causal story does not

- Recomputed achieved = input LUFS + gain from PUBLIC-CLIP-LIST:
  Clip11 −28.37 (shortfall −12.37), Clip03 −24.72 (−8.72), Clip07
  −21.73 (−5.73), Clip08 −20.29 (−4.29), Clip04 −20.10 (−4.10),
  Clip09 −18.90 (−2.90), CalB −24.80 (−8.80); Clip01/02/05/10/12 at
  −16.0, Clip06 −16.6, CalA −16.52. Card figures correct; durations
  0.816–14.07 s correct. Peak cap overriding gain is correctly
  identified, and "−16 LUFS target" presentation claim was not honest
  as achieved loudness.
- Direction test fails: under the shifted mapping the two quietest
  rivals (cat −12.4, knock −8.7) were named *correctly*, the three
  rival misses were at target (echo, imitation) or −5.7 (layered),
  and quiet positives (−4.3, −4.1, −2.9) were named dog. Loudness
  shortfall therefore explains none of the shifted misses; at most it
  is an uncontrolled presentation confound to fix, not a ranked cause
  of this FAIL. "Rivals sat up to 12 dB under positives" is max-vs-max
  cherry-picking: positives themselves span −16.0 to −20.29.
- Clip02 "loudest input (−9.96 LUFS)" is irrelevant post-gain: it was
  delivered at −16.0. Shortness (1.15 s) may matter; input loudness
  does not.
- Fix hazard: forcing ±1 dB via limiter on peak-capped sparse clips
  **changes transients** — the very attack grammar distinguishing
  bark/clap/knock/slap. "Limiter declared" is not a bound. Prefer
  excluding clips that cannot reach tolerance by gain alone, or
  predeclare limiter settings + a claim bound; integrated LUFS on
  sub-second/sparse clips is also measurement-unstable and needs a
  stated method on the delivered MP3.

## 4. Fresh-set design holes (fix §3)

1. **Calibration exhausts the scarce strata.** Registry remainder is
   exactly 36 positive / 24 rival (echo 2, imitation 2, layered 5,
   knock 5, clap 6, other 4); calibration quarantine holds only
   2 positive + 2 clap. Ear-showing every distinction (fix 1) plus a
   scored clip per stratum consumes both remaining echo and both
   imitation clips — and the 2 echo remainders are the same-uploader/
   same-session pair (545440/545441), so calibration would teach the
   scored clip's own dog/session/reverb: leakage, not calibration.
   D3 "remaining audited pool" is therefore not viable as written for
   echo/imitation; new acquisition or a reduced calibration menu must
   be priced before D3 is offered as a real choice.
2. **Consumption unpriced.** A fresh before-set burns another 6+6
   (plus calibration burns), leaving remainder 30/18 before any
   machine splits, with after-ear 6+6 still reserved. A second FAIL
   burns again. No attempt budget or stopping rule: repeated fresh
   sets until pass inflates pass probability and must be capped
   pre-hoc (how many ear-before attempts before "not grounded in this
   pool" is the verdict?).
3. **No fresh manifest/hash.** Calibration composition, duration band,
   ±1 dB/limiter, one-by-one protocol, and any D2 strata move all
   depart from the approved manifest (which also fixed duration
   0.5–15 s, RB-I7); manifest fail clause requires fresh
   pool/manifest/before-set. Card §3 never says so.
4. **Selection rule missing.** After seeing which strata failed,
   hand-picking fresh clips (or audit-excluding hard ones) is adaptive
   difficulty-lowering. Fresh selection must be predeclared hash-rank
   within audited strata, audit applied pool-wide blind to assignment,
   rejections counted — and who audits echo/layered/imitation without
   listening? Muse ear-screening is forbidden cherry-picking under
   the manifest; FSD50K has no echo/layered/imitation labels, so
   "label+description evidence, not title alone" needs defined text
   evidence tiers or it is unsatisfiable / discretionary.
5. **Ear-easy subset vs pool claim.** Excluding distorted/short/
   out-of-band clips from the ear set while keeping them in the pool
   (fix 3) means an ear pass grounds a narrower symbol than the pool
   later trains/tests on. Either exclude from pool too, or carry the
   narrowed claim wording (duration band, non-distorted, gain-
   reachable) into every downstream denominator. Duration must also
   be balanced across positive/rival, or length itself becomes a cue.
6. **One-by-one protocol underspecified.** No-feedback rule (Muse must
   not react/confirm between clips, else within-gate training),
   clip-identity echo-back, randomized order by predeclared hash,
   replay-cap enforcement (sequential delivery makes replay trivial;
   honour system must be named), mid-set stop rule (manifest: stop
   after start = NOT PASS incomplete), and composition leak: one
   calibration exemplar per rival type teaches the owner the scored
   composition menu. Calibration also converts the gate from
   spontaneous naming to calibrated discrimination — claim wording
   must change accordingly; that may be right, but it is a different
   grounding than the first attempt and results are not comparable.
7. **Disjointness not rechecked.** Remainder shares uploaders with the
   burned before-set (Glitchedtones, Jagadamba, cognito perceptu,
   toiletrolltube) and with after-ear reserved (Jace); fresh
   before vs after uploader-disjointness (Level B) and burned-registry
   updates for calibration clips must be explicit selection
   constraints, further thinning scarce strata.

## 5. Attainability and burden

- Bars have zero slack (5/6 + 4/6 = 9/12). Under the shifted reading,
  rival attainability hinges entirely on the three hard strata
  (echo/layered/imitation all missed): with knock/clap/other all
  correct, ≥1 of 3 hard rivals must convert; one easy-rival slip
  requires 2 of 3. Calibration may convert echo/layered naming, but
  if R3 label error is the real cause it converts nothing. The card
  prices no such conditional attainability (manifest's 85%-per-clip
  p≈0.74 assumes homogeneity the strata refute).
- Burden 15–20 min is understated: 6+ calibration exemplars in a
  separate session + 12 sequential one-by-one exchanges with
  confidence + replay capture + chat latency is realistically
  30–45 min of owner attention, vs 18–24 min estimated for the failed
  batch attempt. Split sessions need a declared rule; burden honesty
  is part of the gate, not packaging.

## 6. D2 consequences the card does not price

- **Echo/layered → positive-context:** rival bar becomes non-bark-only
  (easier: percussive/other-animal), positive bar absorbs modifier
  clips where plain "dog" now agrees; bars numerically unchanged but
  **not equally hard** — "bars unchanged" must not be sold as
  difficulty unchanged. Symbol claim becomes bark-presence including
  reverberant/multi-dog; no modifier grammar is grounded, and no later
  machine score may treat echo/layered as rival boundary. Pool
  arithmetic moves (rival minima layered 7 + echo 4 leave the rival
  side; rival pool 36→25, positives 48→59) and the reserved after-ear
  set (containing echo + layered as rivals) must be rebuilt with
  disjointness redone. Imitation then needs its own ruling: bark-like
  sound, non-dog source — presence or source principle?
- **Echo/layered stay rivals:** claim is modifier discrimination;
  calibration exemplars are mandatory (with the exhaustion problem
  above), boundary-unknown counting in the agreement denominator must
  be predeclared as fail (currently implicit), and acceptable sets
  need pre-sealed family rules (is "slap" percussive? "firing"?)
  so the next hypothetical never needs post-hoc widening.

## Must-changes before owner decisions are put

- **M1.** Report hypothetical as 8–9/12, 6/6, 2–3/6 with the slap/
  firing family widening named; fix count-sum (13 vs 14, firing
  omission assumption) on the card.
- **M2.** Demote R1 wording to leading hypothesis; add alternatives
  (led vs spontaneous confirmation, attachment/play order, replay/
  count slip + genuine mishearing, label error) and cite or mark
  UNKNOWN the actual delivery order/transcript.
- **M3.** Reword D1 neutrally, verbatim record, pre-stated no-effect
  on score/protocol either way.
- **M4.** Unrank or jointly rank R2/R3; define label evidence tiers
  for echo/layered/imitation before D2; apply plainness audit
  symmetrically to positives.
- **M5.** Loudness: keep as presentation confound, remove causal
  ranking for this FAIL; replace limiter-by-default with
  gain-reachable exclusion or bounded limiter + claim bound; state
  LUFS measurement method on delivered MP3.
- **M6.** Price calibration consumption per stratum; admit D3
  remaining-pool cannot supply echo/imitation calibration + scored
  disjointly (same-session echo pair) — new acquisition or reduced
  menu must be a priced option, not a footnote.
- **M7.** Add fresh manifest/hash gate, predeclared hash-rank
  selection, pool-wide blind audit with rejection counts, Level-B
  disjointness vs after-ear, burned-registry update.
- **M8.** Add attempt budget/stopping rule and pool-consumption
  arithmetic for repeat FAILs.
- **M9.** Specify one-by-one protocol fully: no feedback, identity
  echo-back, order hash, replay rule, mid-set stop, composition-leak
  mitigation, calibrated-discrimination claim wording.
- **M10.** Narrowed-claim carry-through for every ear-set exclusion
  (distorted/short/duration/loudness) or pool-wide exclusion;
  duration balanced across sides.
- **M11.** Conditional attainability (hard-strata conversion needed)
  and honest burden (30–45 min, split-session rule).
- **M12.** D2 presented with difficulty change, pool-minima move,
  after-ear rebuild, imitation principle, and pre-sealed family
  acceptable-set rules — before sealing, as card already requires.

Proof stays `tuned-on-known`; repo v0.28.2.0 unchanged; CORA waits;
bass frozen partial cannot rescue bark. No fresh set/seed/training.
