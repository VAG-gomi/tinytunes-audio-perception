# Displacement sub-tool prototype — task card v8 (amended)

Date: 2026-12-16. Status: **CARD ONLY — no code authorized by this
file.** Owner confirmation required before implementation. Pass
earns only a replacement-candidate card; no ministry in repo, no
category claim, CORA still waits.

## Amendment log v8 (owner ruling 2026-12-16)

Owner ruled: **add all missing connections.**

- All nine incorporated (§2D): `formant_track`, independence
  field, `lattice_track` export, split-spectra export, picture
  phase carrier, finer stereo into naming, surface-estimator
  independence, comparator mapping for all 16 families pre-draw,
  runtime cap.
- Exact requested TinyTunes output schemas, coverage and
  UNKNOWN rules specified (§2D). Repo output-field work is a
  **separate gated sub-card** (design Option C): this card
  authorizes consuming the fields if present and auditing their
  absence; it does **not** authorize silent repo/ministry change.
  Absent field = UNKNOWN/proxy ceiling, never invented.
- Stage-0 feasibility audit per connection (§6), admission +
  permutation ablation per connection (§6), separate connection
  verdicts (bar 14). Candidate bars 1–11 unchanged from v7;
  no bar weakened. Taxonomy/arms/comparators unchanged.

## Amendment log v7 (owner ruling 2026-12-16)

Owner ruled: **moderately harder bars.**

- Story ≥320/512 (was 282); texture margins +64 against each
  comparator separately (was +52); UNKNOWN ≤64/512 (was 76);
  ear ≥13.0/16 (was 12.0).
- Related floors/caps/tolerances recomputed moderately harder
  (§2C, §6–§7): per-family/surface/forbidden/legal floors,
  UNKNOWN per-family cap, confidence, balance, movement,
  trace-survival/demotion, cross-surface, excluded, ablation,
  probe stop, required-channel coverage, both filter arms.
- No bar, floor, cap, or tolerance weakened anywhere in v7.
  Taxonomy, arms, comparators, synthetic-only ruling unchanged.

## Amendment log v6 (owner ruling 2026-12-16)

Owner ruled: **all three** — classical filter (v5) plus the other
two, forgotten in first choice.

- Learned filter arm added (§2B), separate verdict: training on
  calibration sweep half only, frozen before admission/holdout;
  no burned, real, ESC-50, listening, or comparator-label training.
  Judged vs no-filter AND vs classical separately; hallucination
  guard, balance/movement/story bars, admission + ablation (§6–§7
  bar 13). Compute declared (§6).
- Stronger core/bed + movement/timing (§2C): required defining
  channels inside their jurisdiction, numeric bars, UNKNOWN ⇒
  abstain; proxies never satisfy.
- Arms never rescue each other or the candidate; candidate pass
  stands on bars 1–11 alone. 16 families/denominators unchanged.

## Amendment log v5 (owner ruling 2026-12-16)

Owner ruled: **add classical filter arm.**

- Wiener-style classical filter on TinyTunes-output trace only
  (§2A), separate arm vs no-filter Tier A+B; never merged into
  candidate verdict. (Learned filter excluded in v5; added
  as separate arm in v6, §2B.)
- Admission on sweep, permutation ablation, balance-preserved
  bars: core/bed ratio error must improve without bed simply
  being removed; movement/timing must not degrade (§6–§7).
- Hallucination/consistency guard: score up + trace-consistency
  down kills filter arm regardless of headline (§7 bar 12).
- 16 families, denominators, both comparators unchanged.

## Amendment log v4 (owner ruling 2026-12-16)

Owner ruled: **add all 3 pairs, 16 families.**

- Added pairs 6–8 (§4): clap/drum percussive / pitched
  bass-rhythmic; noise bed / tonal-high chirp; true mixed
  many-body / single dense body — each with defining channels
  and jurisdiction. Density alone never proves many-body;
  independence count decides mixed/layered jurisdiction.
- Every denominator/bar recomputed proportionally (§6–§7):
  sweep/holdout 512 each, margins +52 against each comparator,
  cross-surface 128 groups, ear 16 cases (one per family).
  Per-family denominators unchanged (32) by construction.
- Synthetic-only and both-comparators rulings from v3 stand.

## Amendment log v3 (owner ruling 2026-12-16)

Owner ruled: **synthetic first, both comparators.**

- Real arm deferred: this card is synthetic-only. No real-world,
  blind, corpus, or CORA claim from any pass under v3.
- Both comparators, run and reported separately: (A) published
  v0.28.2.0 `fdf622f`; (B) frozen FIX3 snapshot. Texture-margin
  bar applies against each separately; neither rescues the other.
- Input production pinned per comparator (§1, §5).

## Amendment log v2 (stress test 39/60, CONFIRM WITH AMENDMENTS)

Stress test: `DISPLACEMENT-PROTOTYPE-CARD-STRESS-TEST.md`.
All must-changes amended; should-changes S1–S6 incorporated.

- M1 taxonomy fixed (10 families in v2; 16 from v4), denominators recomputed.
- M2 bars split: story-admission gate + texture-margin gate;
  sweep separability probe with numeric stop before holdout.
- M3 ablation by permutation with numeric worsening threshold.
- M4 core/bed balance exact formula, planted-inversion sweep bar.
- M5 movement truth declared; numeric holdout bars, no report-only.
- M6 ear narration hashed before listening; 1/0.5/0 scoring.
- M7 calibration/admission sweep halves disjoint; θ frozen.
- M8 Tier A/B input production pinned (version, flags, hashes).
- M9 comparator fixed (superseded by v3 both-comparators ruling).
- M10 cross-surface groups defined and counted.
- M11 excluded cases scored as misses; no replacement draws.
- M12 confidence gap includes UNKNOWN; per-family UNKNOWN caps.

Basis: `CONNECTION-BLUEPRINT.md`, `DISPLACEMENT-DESIGN.md`,
`stack/DIAGNOSIS-CARD.md`, listening reveal/verdicts. All 8
listening cases, stack 13-seed material, symbolic v1/v2 sweeps,
FIX2/FIX3 holdouts, pilot clips, every ESC-50 draw: burned,
excluded absolutely, no tuning on them.

## Modder v4 task card

- **Target:** new displacement sub-tool package (workspace first),
  reading TinyTunes outputs only. Repo HEAD `fdf622f` v0.28.2.0
  published; local uncommitted FIX3 distinguished. Comparators:
  published v0.28.2.0 `fdf622f` AND frozen FIX3 snapshot, separate.
- **Owner/permission:** owner ordered card 2026-12-16;
  implementation not yet confirmed.
- **Domain:** AI/ML-adjacent rules/signal prototype + protocol.
- **Requested behavior:** frame-to-frame displacement from
  TinyTunes picture/partial traces; movement stories with
  required-evidence gating; judged fresh vs both weighted comparators separately.
- **Must remain unchanged:** TinyTunes repo/ministries/naming/
  weighted namer/GitHub/releases; no file thrown away.
- **Environment:** Python workspace prototype; TinyTunes CLI run
  as a tool for inputs; no new dependency without ruling.
- **Risk:** medium (false naming claim); irreversible: burned
  holdout only, guarded by manifest-first discipline.
- **Acceptance:** §7 bars, pre-registered in manifest.
- **Rollback:** ignore/delete sub-tool package; TinyTunes untouched.

## Three-ways thinking check (Modder v4)

- **Meta-cognition.** Assumption: displacement on real TinyTunes
  outputs carries defining evidence static atoms lacked. Not
  received: fresh evidence; listening cases are burned diagnosis.
  Changes my mind: sweep probe where defining channels do not
  separate families → stop, holdout unspent. Bars ≠ sound
  (Case 8): score bars, ear, naming separately.
- **Paradoxical-cognitive.** Ear match 100% with naming wrong
  (Cases 2, 8); naming right with movement wrong (Case 6).
  Mechanism: sound survival, bar agreement, story naming are
  three quantities. Three separate bars, none substitutes.
- **Asymmetry.** Stored picture magnitudes + partial phase;
  discarded picture phase, residual fine spectrum, lattice/
  formant tracks. Ear hears layers, namer emits one label.
  Core/bed balance first-class; missing = UNKNOWN never zero;
  proxies cannot satisfy required gates.

## 1. Scope

Connected sub-tool, Tier A+B, TinyTunes treated as another tool:

- **Inputs only:** Tier A analysis JSON; Tier B `.ttp`/`.ttml`.
  Running TinyTunes to produce inputs and on NPC-rebuilt audio is
  allowed. Raw-audio re-measurement / copied ministries forbidden.
  Missing field = UNKNOWN with reason.
- **Input production pinned per comparator (M8, v3):** manifest
  records, separately for comparator A (published v0.28.2.0
  `fdf622f`) and comparator B (frozen FIX3 snapshot), exact
  version/commit or snapshot hash, CLI commands and flags for
  analysis JSON, `.ttp`, `.ttml`, NPC rebuild, and re-analysis;
  every input file hashed and labelled by comparator. Tier A and
  Tier A+B arms share the same analysis JSON per case within a
  comparator; inputs never mixed across comparators. Sub-tool
  candidate inputs are produced once under a manifest-declared
  producer (published by default) and hashed; comparator naming
  runs are separate and never feed sub-tool channels.
  Naming-feature provenance recorded per case per comparator.
- **Placement:** workspace package only. No repo ministry, app,
  or APK in this card. Requested output fields (§2D) are a
  separate gated sub-card: implementing/exporting them in the
  TinyTunes repo requires its own owner confirmation, tests and
  parity ruling; no silent repo change under this card. This
  card consumes fields when the declared producer emits them,
  audits absence at stage 0, and treats absence as UNKNOWN.
- **Outputs:** `tinytunes.displacement/v1`, story with
  INFERRED/OBSERVED/UNKNOWN labels, proof ceiling
  `tuned-on-known`, movement narration (template frozen in
  manifest, S5), sealed predictions/results.

## 2A. Classical filter arm (v5 owner ruling)

Separate arm: **Tier A+B + classical filter** vs no-filter
Tier A+B candidate, same cases/inputs, reported separately;
neither rescues the other, filter verdict never changes
candidate pass/fail.

- **Form:** Wiener-style gain per picture bin / partial trace
  point, G = max(S−N,0)/S form (exact estimator, floor, gain
  bounds declared+hash-frozen in manifest), where S/N estimated
  only from TinyTunes outputs: picture rows, bed floor (§3),
  decoder/discards, partial traces. No raw-audio access, no
  copied ministries, no learned weights/training data in this
  arm (learned filter is the separate §2B arm).
- **Balance-preserved law:** filter judged by core/bed ratio
  preserved, not bed removed (owner ear Cases 1,4,5,7). Gain
  floor >0 declared in manifest so bed cannot be zeroed;
  bed-level shift reported per case.
- Missing input ⇒ filter UNKNOWN for that case, counted in
  denominators, never silently no-filter.

## 2B. Learned filter arm (v6 owner ruling)

Separate arm: **Tier A+B + learned filter**, same cases/inputs,
reported separately vs no-filter candidate AND vs classical arm;
neither comparison rescues the other, and learned verdict never
changes candidate or classical pass/fail.

- **Form:** learned gain/mask model on TinyTunes-output trace
  only (picture, bed floor, discards, partials, displacement
  channels). No raw audio, no copied ministries. Architecture,
  features, hyperparameters, training objective declared +
  hash-frozen in manifest before draw; no architecture search
  on admission/holdout.
- **Training discipline:** train ONLY on calibration sweep half
  (256, §6), targets from generator truth for those cases only.
  Frozen (weights hashed) before admission half is scored and
  before holdout draw scoring. No training/tuning on admission
  half, holdout, burned material (listening cases, stack seeds,
  symbolic/FIX sweeps+holdouts, pilot), real audio, ESC-50, or
  comparator labels/predictions. Early stopping/validation split
  inside calibration half only, declared in manifest.
- **Balance-preserved law:** same as classical (§2A): judged by
  core/bed ratio preserved, gain floor >0, bed shift reported;
  bed suppression alone never improvement.
- Missing input ⇒ learned UNKNOWN for that case, counted in
  denominators, never silently no-filter/classical.
- **Compute:** training + inference cost measured on sweep,
  runtime/memory cap declared in manifest; training runs once
  on calibration half, no retrain after admission/holdout seen.

## 2C. Stronger core/bed + movement/timing (v6 owner ruling)

Core/bed balance (§3) and movement/timing channels are
**required defining channels inside their jurisdiction**, not
supporting evidence:

- **Jurisdiction:** any story whose defining claim is about
  layer balance (layered 6, sparse-padded 8, noise bed 13,
  true mixed 15, single dense 16) requires known core/bed
  balance; any story whose defining claim is movement
  (machine-cycle 1, stepped 3, swept 4, voice-glide 9,
  percussive 11, bass-rhythmic 12, chirp 14) requires known
  movement/timing channel (flow, onset displacement, or cycle
  stability as declared per family in manifest).
- Required channel UNKNOWN/absent/low-coverage (<50% windows,
  §3) ⇒ abstain (UNKNOWN story), never name from common
  evidence, proxies, or comparator labels. Abstentions count
  in UNKNOWN caps (bar 3) and per-family floors (bar 1) —
  abstaining cannot game accuracy.
- Numeric bars: balance bar 5 and movement bar 6 are pass
  gates for candidate (not report-only); per-family required-
  channel coverage ≥80% of holdout cases in jurisdiction
  families, else that family is bounded UNKNOWN-capped and
  bar 1 per-family floor still applies.
- Filter arms inherit this: filtered balance/movement values
  must meet same required-channel rule; a filter that creates
  known-looking balance/movement where no-filter was UNKNOWN
  counts as invented evidence under hallucination guard
  (bars 12e/13e), not as coverage gained.


## 2D. Missing connections — all nine (v8 owner ruling)

Each connection is on probation like every channel: stage-0
feasibility audit (§6), sweep admission, permutation ablation,
separate verdict (bar 14). A connection may satisfy a required
defining gate only if admitted AND per-case coverage ≥80% of
master windows in its jurisdiction; otherwise proxy/UNKNOWN
ceiling applies and §2C abstention stands. Filter arms may not
create connection values where input was UNKNOWN (invented
evidence, bars 12e/13e). All schemas versioned
`tinytunes.connections/v1`, emitted by TinyTunes (sub-card) or
absent; sub-tool never re-measures raw audio to fill them.
Common rules: `t0_sec`, `frame_sec`, `coverage` (known frames /
total frames), `unknown_reason` per absent span; null = UNKNOWN
never zero; alignment to master picture window (0.25 s) by
declared aggregation, no interpolation inventing movement;
duration disagreement >0.25 s hard error.

1. **`formant_track`** `{frame_sec:0.05, peaks_hz[T][K≤3]
   (null-able), strength[T][K]∈[0,1], coverage}` from
   fingerprint/measure ministries. Defining (when admitted) for
   voice-glide 9 vs static-hum 10/machine 1: peak trajectory
   velocity + dwell. Absent ⇒ `formant_proxy` UNCERTAIN ceiling
   (§2), never required-gate satisfying.
2. **Independence field** `independence{frame_sec:0.25,
   clusters[T] (int|null), cluster_energy_share[T][],
   decorrelation[T]∈[−1,1]|null, birth_death_sync[T]∈[0,1]|null,
   grade, coverage}`. Defining for layered 6, true mixed 15,
   single dense 16, bark 5 veto input. Absent ⇒ Tier B cluster
   derivation / Tier A proxy ceilings (§2); proxy never vetoes.
3. **`lattice_track`** `{frame_sec:0.05, f0_hz[T][2] (null-able),
   assigned_fraction[T][3], layer_energy_share[T][3],
   identity_continuity[T]∈[0,1]|null, coverage}`. One-body /
   grouped-motion evidence for 5/6/15/16. Absent ⇒ UNKNOWN;
   summary `assigned_fraction[3]` alone is common evidence only.
4. **Split spectra export** `split_spectra{frame_sec:0.25,
   holding_db[W][64], hitting_db[W][64],
   holding_fraction[W]∈[0,1]|null, coverage}` aligned to
   picture bins. Holding/hitting displacement for percussive
   11 vs bass 12, noise 13, layered 6. Absent ⇒ summary holding
   fraction only, common evidence; WAV paths are not spectra.
5. **Picture phase carrier** declared in manifest, one of:
   (a) Tier B partial phase (`.ttml partial_phase_q` / `.ttp`
   complex) — phase-advance residual per partial track; or
   (b) requested `picture_phase{frame_sec:0.25,
   phase_rad[W][64] (null-able), coherence[W][64]∈[0,1],
   coverage}`. Phase velocity computed only where coherence
   ≥ θ_phase frozen in manifest; elsewhere UNKNOWN. Tier A
   magnitude-only ⇒ phase channel UNKNOWN, never reconstructed
   or assumed; 85.18% phase bound vs 99% picture bar unchanged.
6. **Finer stereo into naming** `stereo_fine{frame_sec:0.25,
   balance[W]∈[−1,1]|null, correlation[W]∈[−1,1]|null,
   width_side_share[W]∈[0,1]|null,
   lr_track_asymmetry[W]|null, coverage}` replacing 5 s coarse
   windows for displacement; stereo movement may enter story
   evidence (spatial/layered/mixed jurisdiction declared in
   manifest) but never identity. Mono input ⇒ UNKNOWN, not
   centred-zero. `stereo-cancellation` discard ⇒ mono channels
   UNKNOWN-content (§2), stereo is the honest channel.
7. **Surface-estimator independence:** surface/desk estimate
   (§2) inputs are disjoint from core/bed balance metric (§3):
   surface uses decoder id/report, discards, band-edge shares,
   padding spans; balance uses picture-row floor estimator.
   Manifest lists both input sets; any shared estimator/input
   must be declared and bar 5/12/13 balance claims labelled
   weaker (circularity bound), never silently independent.
   Surface flags bound interpretation, never subtract invented
   desk/bed from trace.
8. **Comparator mapping, all 16:** manifest contains the full
   weighted-label → story-family mapping table for families
   1–16, identical for comparators A and B, hashed before draw
   (§5). Every family has a declared mapped label set or
   explicit `unmapped=miss`; no family left undecidable, no
   remapping after scoring.
9. **Runtime cap:** manifest declares numeric caps before draw:
   wall-clock per case, total programme wall-clock, learned
   training time, memory ceiling — estimated from a declared
   sweep pilot subset, covering 1024 cases + NPC/re-analysis +
   both comparators + both filter arms + connection channels.
   Checkpoint per case, resume without redraw. Exceeding cap =
   stop-and-report with partial results labelled incomplete,
   never redraw, shrink denominators, or drop arms silently.

**Repo sub-card gate:** fields 1–6 require TinyTunes repo
output work. That work is NOT in scope here; it needs its own
task card (schema, ministry ownership, Python/Rust parity or
declared asymmetry, tests, version/proof labelling, rollback)
and owner confirmation before any repo edit. Until then stage 0
audits which fields each producer (published / frozen FIX3 /
declared candidate producer) actually emits; missing fields
bound their connections honestly and candidate bars stand.

## 2. Channels (all on probation)

Appearance/disappearance above bed floor; frequency flow +
sub-bin peak movement; amplitude velocity + decay; partial-track
displacement (Tier B, Tier A UNKNOWN); bed shake + core/bed
balance (§3); onset displacement + cycle stability; melody
displacement; formant proxy (UNCERTAIN ceiling, never required);
independence (Tier B clusters, Tier A proxy never veto alone);
stereo movement; long-scale movement; surface/desk estimate
(bounds, never invented subtraction). Proxy-ceiling enforcement
unit-tested (S4). Alignment per design §3: master picture
window, no interpolation, coverage counts, tail flagged,
duration disagreement >0.25 s hard error.

## 3. Core/bed balance — exact definition (M4)

Per master window w, picture row P[w][b] dB, floor[b] = 10th
percentile of P[*][b] over the file, same estimator for A and
reconstruction B, computed per file:

- active bins: P[w][b] > floor[b] + 6 dB.
- `core_db[w]` = 10·log10(mean over active bins of
  10^((P[w][b]−floor[b])/10)); no active bins ⇒ UNKNOWN.
- `bed_db[w]` = median of P[w][b] over inactive bins;
  no inactive bins ⇒ UNKNOWN.
- `balance_db[w] = core_db[w] − bed_db[w]`.
- Balance error per case = median over windows where both A and
  B known of |balance_A − balance_B|; coverage reported, cases
  with coverage <50% scored UNKNOWN and counted against bar 6
  denominator.
- Planted-inversion sweep test: synthetic core/bed gain swaps
  (±6 dB) must be detected with correct direction ≥80% before (v7)
  holdout balance bar counts.

## 4. Story accounting + taxonomy (M1)

Min-gate over required defining channels; absent/UNKNOWN required
⇒ abstain. Negative evidence priced; layered pays complexity and
needs positive independence. Jurisdiction → veto → gated score →
tie/UNKNOWN. No global boosts or weighted vote inside sub-tool.
Sensor-family registry in output; correlated counted once.
Confidence: Platt scaling fitted on calibration sweep half only,
frozen; UNKNOWN carries its fitted confidence into gap (M12).

Exactly **16 families**, 8 forbidden/legal pairs (v4):
1. machine-cycle (forbidden target) / 2. sustained-pad (legal)
3. stepped (forbidden) / 4. swept (legal)
5. bark one-body (forbidden) / 6. layered two-body (legal)
7. sparse-silence (forbidden) / 8. sparse-padded/event-bed
   (legal; two shapes balanced 50/50 within family)
9. voice-glide (forbidden) / 10. static-hum (legal)
11. clap/drum percussive (forbidden) / 12. pitched
    bass-rhythmic (legal)
13. noise bed (forbidden) / 14. tonal-high chirp (legal)
15. true mixed many-body (forbidden) / 16. single dense
    body (legal)

Defining channels + jurisdiction, added pairs (v4):

- **11 percussive:** required onset displacement (sharp
  appearance, fast decay) + appearance/disappearance cycling;
  sustained partial track / stable melody vetoes toward 12.
  Jurisdiction: onset/decay channels only; bed level alone
  never names percussive.
- **12 bass-rhythmic:** required low partial track persisting
  between hits + pitch stability; amplitude cycle common, not
  defining. Jurisdiction: partial-track channel; fast onset
  rate alone never vetoes pitched bass.
- **13 noise bed:** required bed-shake broadband movement +
  absence of coherent flow/melody/partial track (negative
  evidence priced). Jurisdiction: bed channel; loudness or
  flatness alone never names noise.
- **14 tonal-high chirp:** required continuous frequency flow
  + melody cents velocity + coherent partial track; any one
  absent/UNKNOWN ⇒ abstain, never fall back to noise.
  Jurisdiction: flow/melody channels over bed channel.
- **15 true mixed many-body:** required independence ≥2
  clusters with separable movement (core/bed or flow);
  complexity priced. Jurisdiction: independence channel first,
  before density/loudness stories.
- **16 single dense body:** required single independence
  cluster + shared movement envelope despite density; absent
  positive independence vetoes 15 and layered (6). Density
  alone is common evidence, never defining for many-body.

Identity/words UNKNOWN always. Taxonomy frozen in manifest.

## 5. Comparators (M9, v3 owner ruling: both)

Two comparators, run and reported separately, never averaged:

- **A — published:** v0.28.2.0, commit `fdf622f`, clean public
  tree/zip as released.
- **B — frozen FIX3:** snapshot `stack/comparator-b-fix3-frozen/`
  (restore-verified), run from snapshot never live tree.

Changing either comparator = scope change requiring re-card.
Weighted-to-story texture mapping for **all 16 families**
declared as a full table in manifest before draw (§2D.8),
identical mapping for A and B; unmapped = miss, never
remapped after scoring; no family undecidable. Each comparator gets its own sealed
predictions, score table, and texture-margin verdict (§7 bar 2).
Beating one and losing to the other is reported exactly so;
neither result rescues or cancels the other.

## 6. Fresh test protocol

- **Stage 0 feasibility audit (v8, before seed):** table of all
  nine connections (§2D) × producer (published A / frozen FIX3 B /
  declared candidate producer): field present/absent, schema
  validation result, frame rate, coverage on declared known
  smoke fixtures (not tuning material), UNKNOWN behaviour,
  runtime per case. Absent/invalid field ⇒ connection bounded
  UNKNOWN/proxy for this run, named in manifest; audit failure
  to declare = stage 0 incomplete, no seed. Repo field work
  itself remains separate gated sub-card (§2D).
- **Connection admission + ablation (v8):** each connection
  channel admitted on admission sweep half only if it separates
  its jurisdiction families (declared numeric threshold in
  manifest) without reducing story accuracy; permutation of
  connection values across cases within family-surface strata
  on sealed holdout must worsen jurisdiction accuracy ≥5 cases
  (M3/v7 threshold), else decoration and leaves. Non-admitted
  connection never satisfies a required gate.
- **Stage 0 manifest:** generator spec (incl. ground-truth onset
  times, flow direction, core/bed gains), taxonomy, θ_* values
  frozen (not ranges to search), calibration method, admission
  thresholds, bars, both comparators+mapping, exclusion reasons,
  narration template, input-production commands — hashed before
  draw. Owner seed after hash: seed timing stops draw being
  chosen to suit method; no seed luckier; seed-searching would
  destroy proof. Single seed default (S6); multi-seed only if
  pre-registered with aggregate bars recomputed in manifest.
- **Material:** 16 families × 4 surfaces (clean/room/padded-codec/
  lossy, parameter ranges declared, sweep/holdout disjoint not
  catastrophic, S3) crossed with family. Sweep 512 (16×4×8),
  split stratified calibration 256 / admission 256 disjoint (M7).
  Holdout 512 fresh, scored once. Excluded scored as misses in
  every denominator, no replacement draws (M11).
- **Sweep probe stop (M2, v7 harder):** admission-half story
  accuracy <56.25% (i.e. <144/256)
  or ≥7 families without separating defining channel ⇒ STOP,
  holdout unspent, report bounded channels.
- **Arms:** weighted-alone A (published), weighted-alone B
  (frozen FIX3), Tier A, Tier A+B (candidate, no filter),
  Tier A+B + classical filter (v5, separate verdict),
  Tier A+B + learned filter (v6, separate verdict).
- **Filter admission (v5):** on admission sweep half only,
  filter must (a) reduce median balance error vs no-filter by
  ≥0.5 dB, (b) not reduce story accuracy, (c) pass
  planted-inversion ≥80%; fail any ⇒ filter arm dropped before holdout, reported
  bounded, holdout still scored for candidate. Parameters
  fitted on calibration half only, frozen (M7 discipline).
- **Filter ablation (v5):** permutation of filter gains across
  cases within family-surface strata on sealed holdout must
  worsen balance error or jurisdiction accuracy ≥5-case
  equivalent (M3 threshold, v7); else decoration, arm leaves.
- **Learned filter admission (v6):** trained/frozen per §2B;
  on admission sweep half only, must (a) reduce median balance
  error vs no-filter by ≥0.5 dB, (b) not reduce story accuracy
  vs no-filter, (c) pass planted-inversion ≥80%, (d) not degrade
  flow-sign/onset timing beyond bar 13 tolerances; fail any ⇒
  learned arm dropped before holdout, reported bounded,
  candidate+classical unaffected. No retrain after admission.
- **Learned filter ablation (v6):** permutation of learned
  gains across cases within family-surface strata on sealed
  holdout must worsen balance error or jurisdiction accuracy
  ≥5-case equivalent (M3, v7); else decoration, arm leaves.
  Also zero-gain-floor ablation reported: if learned ≈ bed
  removal, balance-preserved law fails it (bar 13b).
- **Ablation (M3):** channel values permuted across cases within
  family-surface strata on sealed holdout, recomputed without
  tuning; kept channel must worsen jurisdiction-family accuracy
  by ≥5 cases (per-family denominator 32, unchanged; v7) under
  permutation, else decoration and leaves.
- **Real arm deferred (v3 owner ruling):** no real arm in this
  card. Synthetic-only label on every result and pass. No
  real-world, blind-tested, corpus-blind, or CORA claim. A future
  real arm needs its own card: fresh corpus/new rubric or owner
  clips, sealed predictions, licence checked before use (S2),
  burden-free path first.
- **Ear arm:** 16 fresh A/B cases (one per family, v4) derived
  from seed by declared derivation; narration generated+hashed
  before listening;
  owner may stop anytime, stopped cases scored as not-agree
  unless stop before any listening (then ear bar UNKNOWN, pass
  cannot claim ear). 101% + limiter, no EQ, sealed key.
- **Compute (S1):** 1024 synthetic cases (512 sweep + 512
  holdout) TinyTunes runs + NPC + re-analysis + both comparator
  naming runs + classical/learned filter recomputation on same
  inputs (no extra TinyTunes runs; NPC/re-analysis only if a
  filter changes reconstruction inputs, declared in manifest)
  + learned training once on calibration half (§2B) +
  connection channels (§2D); checkpoint per case, resume
  without redraw; numeric runtime/memory caps declared in
  manifest before draw (§2D.9), estimated from declared sweep
  pilot subset; cap exceedance = stop-and-report incomplete,
  never redraw or shrink denominators.

## 7. Acceptance bars (holdout 512 unless stated)

Pass gate = bars 1–2 both (M2 split), plus all others:

1. **Story admission (v7):** Tier A+B story accuracy ≥320/512
   (62.5%); per-family ≥15/32 each (floors sum 240, slack 80);
   per-surface ≥80/128 each; forbidden ≥160/256, legal ≥160/256.
2. **Texture margins (both, separately):** Tier A+B ≥
   comparator A (published) +64 AND ≥ comparator B (frozen
   FIX3) +64 on mapped labels, each scored and reported alone.
   Separate from bar 1; neither margin rescues the other, and
   neither rescues bar 1. Losing either margin = bar 2 FAIL.
3. UNKNOWN ≤64/512 and ≤6/32 per family; zero identity claims.
4. Confidence gap ≥0.12 including UNKNOWN at fitted confidence;
   misses ≥0.80 confidence ≤10; zero misses ≥0.90. Story-correct
   but movement-bar-failed cases counted as movement misses in
   bars 5–6, not naming misses (declared, M12).
5. Balance: median case balance error ≤1.75 dB, 90th ≤3.5 dB,
   denominator all 512 (low-coverage counted fail); planted
   inversion direction ≥80% on sweep (gate to count this bar).
6. Movement: flow-sign ≥80% separately on stepped (jump
   direction) and swept (continuous direction), each /32 truth
   cases with declared direction; onset timing median |error|
   ≤50 ms vs generator truth on machine+bark+layered+
   percussive+bass-rhythmic (160 truth cases, v4);
   invented-movement flag ≥80% on planted holdout mismatch
   subset declared in manifest (numeric, M5).
7. Bars vs ear separate: picture row-correlation ≥0.9 share
   reported, no substitution. Ear narration score ≥13.0/16
   (agree 1, partial 0.5, disagree 0).
8. Trace-survival ≥85% required channels; cap applied.
   Planted wrong-story demotion ≥80%, false demotion ≤15%.
9. Cross-surface (M10): groups = 128 family-shape groups × 4
   surfaces; story kept or abstain-with-surface-named in ≥104/128
   groups; silent rename (different story, no surface flag,
   UNKNOWN→story counts as rename) ≤24/128.
10. Ablation per M3; hallucination signature kills part.
11. Generator excluded ≤20/512 (3.9%), scored misses regardless;
    above ⇒ generator failure verdict, not sub-tool pass/fail.
12. **Classical filter arm (v5, separate verdict, holdout):**
    all must hold or filter arm FAILs (candidate unaffected):
    (a) median balance error ≤ no-filter median −0.75 dB and
    ≤1.75 dB; 90th ≤3.5 dB; (b) bed not simply removed:
    median |bed_db shift| ≤2.5 dB and bed UNKNOWN share does
    not increase; core/bed ratio error is the judged quantity,
    bed suppression alone never counts as improvement;
    (c) movement not degraded: flow-sign and onset-timing
    bars (bar 6) met by filter arm at same thresholds, and
    neither metric worse than no-filter by >1 percentage
    point / >6.25 ms median; (d) story accuracy ≥ no-filter
    −4 cases and UNKNOWN ≤64/512; (e) hallucination guard:
    planted wrong-story demotion ≥80%, false demotion ≤15%,
    trace-survival ≥85% — score up with consistency down
    kills filter arm regardless of (a)–(d).
13. **Learned filter arm (v6, separate verdict, holdout):**
    judged vs no-filter AND vs classical separately; all must
    hold or learned arm FAILs (candidate/classical unaffected),
    and beating one baseline never rescues losing to the other:
    (a) balance: median balance error ≤ no-filter median
    −0.75 dB, ≤ classical median −0.25 dB, and ≤1.75 dB;
    90th ≤3.5 dB;
    (b) bed not simply removed: median |bed_db shift| ≤2.5 dB,
    bed UNKNOWN share does not increase vs no-filter, gain
    floor >0 honoured; (c) movement not degraded: bar 6
    thresholds met, neither flow-sign nor onset timing worse
    than no-filter or classical by >1 percentage point /
    >6.25 ms median; (d) story accuracy ≥ no-filter −4 and
    ≥ classical −4, UNKNOWN ≤64/512; (e) hallucination guard:
    planted wrong-story demotion ≥80%, false demotion ≤15%,
    trace-survival ≥85%, invented-evidence rule §2C — score up
    with consistency down kills learned arm regardless (a)–(d);
    (f) training provenance audit: weights hash, calibration-
    only training log, no burned/real/comparator data (§2B);
    audit failure = arm FAIL regardless of scores.

14. **Connections verdict (v8, separate per connection):**
    each of §2D.1–2D.7 reported admitted/bounded/decoration
    with coverage, admission and ablation numbers; §2D.8
    mapping table hash and §2D.9 runtime-cap compliance
    reported. Connection failure bounds that connection only;
    candidate bars 1–11 and filter bars 12–13 unchanged, no
    connection rescues a failed bar, and no absent connection
    is scored as zero evidence.

## 8. Stop / failure / pass meaning

Sweep probe stop (§6) spends no holdout. Any bar missed = FAIL
as written, bars never lowered after draw. Filter-arm failure (classical or learned) bounds that arm
only; arms never rescue each other; candidate verdict stands
on bars 1–11. Channel failure
bounds channel; sub-tool failure returns parts to candidate;
weighted stands; CORA waits. Pass = replacement-candidate card
only, synthetic-only label (real arm deferred by owner ruling).
Blind truth,
answer dataset, transient/speech/HE-AAC bounds remain pre-CORA.

## 9. Effort / owner burden

Build+generator+manifest: focused session class, hours.
Compute: 1024+ TinyTunes runs checkpointed. Owner: one seed after
manifest hash + 16 listening cases, stop-anytime rule above.
Failure cost: fresh material burned, no repo damage.

## 10. Owner decisions before implementation

1. Confirm taxonomy 16 families + bars as amended, or amend.
2. ~~Real-arm path~~ Ruled 2026-12-16: synthetic first, real
   arm deferred, synthetic-only label.
3. ~~Comparator~~ Ruled 2026-12-16: both comparators
   (published v0.28.2.0 `fdf622f` + frozen FIX3), separate.
4. ~~Filter~~ Ruled 2026-12-16: all three — classical arm,
   learned arm (separate verdicts, §2A–§2B), stronger required
   core/bed + movement/timing channels (§2C).
5. ~~Missing connections~~ Ruled 2026-12-16: add all nine
   (§2D). Repo output-field implementation remains a separate
   gated sub-card requiring its own confirmation; this card
   does not authorize repo edits.
