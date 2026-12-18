# TinyTunes displacement run 8 — diagnosis + targeted fix card

Date: 2026-12-16. Owner ordered diagnosis + targeted fix card after ear scoring.
**CARD ONLY.** No code edits, no implementation, no commit/push/release, no new
seed/draw, no tuning on the burned seed-8 holdout, no CORA work. Implementation
is unauthorized until the owner confirms this card as amended.

## Amendment disposition (stress-test must-changes)

Stress test: `DIAGNOSIS-AND-FIX-CARD-STRESS-TEST.md`, score **44/60, CONFIRM
WITH AMENDMENTS**. All must-changes incorporated below:
- M1 ear UNKNOWN narration capped (bar 7 amended, owner-ruled tightening).
- M2 ablation requires permutation AND drop evidence (bar 10 amended).
- M3 single global calibration frozen in manifest (fix scope 5).
- M4 gate thresholds frozen pre-seed, calibration only; probe fail ⇒ new manifest.
- M5 balance coverage ≥90% labelled owner-ruled bar addition (bar 5).
- M6 filter corrected metric defined exactly + costed (fix scope 7).
- M7 cross-surface tightened baseline ≤85/128, gap ≥19 stated.
- M8 onset estimator fix scoped (fix scope 9).
- M9 gate table for all 16 families required in manifest before seed.
- M10 admission locks labelled new owner-ruled bars; probe limits stated.
Should-changes also incorporated: ≥54 high-conf conversions stated; holdout
planted cost stated; padding-span detector instrument named.

## Plain-English diagnosis first

Run 8 did not fail because nothing worked. It failed in a specific shape:

1. **The headline passed, the edges collapsed.** Story 358/512 beat the 320 bar
   and both comparators (A 186, B 203), but bark scored 2/32, bass 9/32,
   sparse-padded 14/32, and the padded-codec surface 67/128. Averages hid
   exactly the families the owner has repeatedly caught failing.
2. **The arbiter that ran was not the arbiter that was designed.** The card
   specified jurisdiction → veto → min-gate over defining evidence → UNKNOWN.
   The code ran a calibration-trained multinomial logistic model over all
   channels (deviation 4). Common evidence could therefore compensate for
   absent defining evidence — the exact failure the design existed to prevent.
3. **Several bars were failed by construction flaws, not by weak hearing.**
   Confidence temperature was chosen to maximize confidence itself; ablation
   permuted channel values *within* the same family, so shuffled values still
   looked like that family; the filter balance metric added the original error
   to the filtered error, making the required improvement near-impossible.
   These invalidate those bars as measurements. They do not rescue the run:
   bark, bass, padded-codec, balance, and cross-surface failures are real.
4. **Balance measurement is not yet a measurement.** Median error 2.63 dB,
   p90 = 99 (the low-coverage sentinel, meaning >10% of cases had no usable
   balance), planted-inversion direction only 31.25% — worse than coin flip,
   which means the estimator systematically moves the wrong way when core/bed
   gains swap, it does not merely add noise.
5. **The ear paradox is real and informative.** Narration describing the
   original agreed with the owner's ear 15.0/16 (PASS), while reconstruction
   B matched only 2/16 and naming floors collapsed. Description, reconstruction
   survival, and naming are three different quantities. The tool often
   describes a sound the owner recognises, while the rebuilt sound adds
   tick/tap/echo/zizz or changes strength/rhythm, and the family name is
   wrong in the hard families. Note Cases 05 and 06 both narrated
   "layered two-body" and the owner agreed with both — narration agreement
   cannot distinguish bark one-body from layered two-body, so the ear pass
   must never be read as naming evidence.

Verdict stands: **FAIL as written.** Proof remains `tuned-on-known`, synthetic
only, GitHub v0.28.2.0 unchanged, CORA waits. No restart is demanded by the
evidence: channels carry information (admission drop tests below), the
producer/bundle/connections worked, trace survival passed. The repair is
targeted: restore defining-evidence accounting, fix three construction flaws,
repair balance, and re-prove on a fresh disjoint holdout with bars unchanged.

## Modder v4 task card

- **Target:** displacement sub-tool programme (workspace only,
  `workspace/tinytunes-symbolic/displacement/`), run-8 code frozen
  `25518bc8…`, manifest v4 `71ea2525…`. Not the published repo.
- **Owner/permission evidence:** owner ordered "Now diagnosis + targeted fix
  card" 2026-12-16 after ear scoring. Card only; implementation not authorized.
- **Domain:** AI/ML heuristic + measurement method.
- **Requested behavior:** diagnose run-8 failure mechanisms from report + code,
  and specify the smallest targeted fix with fresh-proof bars, for owner ruling.
- **Must remain unchanged:** published repo v0.28.2.0 `fdf622f`; FIX3 frozen
  snapshot; connections-clean implementation; all run-8 bars (see §Bars);
  burned-material exclusion; proof label `tuned-on-known`; no CORA.
- **Environment:** Linux VM, Python programme + Rust bundle, 2 workers.
- **Risk level:** medium. Irreversible actions: none in this card. The future
  run burns a fresh holdout once scored — that is the irreversible step and it
  needs its own seed ruling.
- **Acceptance tests:** §Bars, all numeric, fixed before draw.
- **Domain guide:** Modder v4 + stress-test-before-confirmation skills.
- **Rollback artifact:** run-8 code/report frozen as-is; fix implemented in a
  new run directory; deleting it restores the exact current state. Repo trees
  untouched (baseline git-status hashes recorded in stress test).

## Three-ways thinking check (each produces a concrete check)

- **Meta-cognition.** Assumption named: "channels are decoration" (ablation
  bar) assumes permutation removed the channel's information. It did not —
  permutation was within family+surface strata (`programme.py` ablation loop),
  preserving family-typical values. Check produced: every future ablation must
  permute *across* families within surface, and admission drop-to-mean results
  (spectral 230→37, balance 230→119, independence 230→140 on admission) must
  be reported beside permutation so the two instruments cannot be confused.
  Measurement-vs-thing check: narration balance values of 60–210 dB were
  "agreed" by ear — agreement measured story plausibility, not balance truth.
- **Paradoxical-cognitive.** Two truths: (a) headline story 358/512, margins
  +172/+155, ear narration 15.0/16 — the system hears a lot; (b) bark 2/32,
  B matched 2/16, high-confidence misses 86 — the system is confidently wrong
  exactly where defining evidence matters. Mechanism holding both: a trained
  weighted arbiter averages common evidence, so easy families carry the total
  while hard families get a confident wrong name instead of UNKNOWN. Missing
  information that would dissolve it: per-case confusion matrix — REPORT.json
  does not contain one, and mining the burned holdout per-case to tune is
  forbidden; the fresh run must emit confusion + per-case records by design.
- **Asymmetry.** Stored: aggregate scores. Discarded: which family each miss
  became, confidence distribution per family, balance coverage per surface.
  Judge asymmetry: UNKNOWN counts against story but honest UNKNOWN narration
  earned ear agreement (Cases 15, 16) — the ear rewards honesty the story bar
  punishes, so the two must stay separate. Quantity asymmetry: balance error
  mixes a sentinel (99) with decibels; p90 = 99 is a coverage statement
  wearing a dB costume. Check produced: future balance reporting splits
  coverage rate and error-on-covered, with the bar applied to both separately.

## Evidence: mechanism by mechanism

Labels: OBSERVED = in REPORT.json/code/ear files; INFERRED = mechanism the
numbers+code support but no direct instrument; UNKNOWN = not established.

### Headline pass vs floor collapse — OBSERVED
Per-family (of 32): machine 31, pad 23, stepped 32, swept 31, **bark 2**,
layered 21, sparse-silence 19, **sparse-padded 14**, voice 21, static 32,
clap 21, **bass 9**, noise 24, chirp 32, mixed 24, dense 22. Sum 358.
Forbidden 174/256, legal 184/256 (bars 160 each, PASS). The total is carried
by stepped/swept/static/chirp/machine (≥31). Floors exist precisely to stop
this dilution, and they caught it. Needed to reach floors: bark +13, bass +6,
sparse-padded +1, padded-codec surface +13 (67→80).

### Bark one-body 2/32 — OBSERVED score; mechanism INFERRED
UNKNOWN only 3/32, so bark was confidently renamed, not abstained. Ear Case 05
(truth bark) narrated "layered two-body" and owner agreed with the narration
while B did not match (tick-tick stayed). Prior FIX3 also showed bark→layered
at 0.93 confidence. Code: bark synth is one burst source, no bed
(`programme.py` fam 5, bed zero ⇒ bed gain −60); layered is burst core plus a
sustained bed body (fam 6). INFERRED: burst envelope + harmonic decay is being
read as two bodies because no defining-evidence gate requires *independent*
second-body evidence (separate onset train / cluster count / sustained bed)
before "layered" may win. UNKNOWN: exact confusion counts (no matrix in
REPORT.json; instrument needed in fresh run).

### Bass 9/32 — OBSERVED score; mechanism INFERRED
Ear Case 12 (truth bass) narrated "machine-cycle", B weak, did not match.
Code: bass is low-f0 tone with rhythmic burst envelope (fam 12); machine-cycle
is hum + pulse train (fam 1); clap is noise bursts (fam 11). INFERRED: without
a gate requiring low pitched partials + rhythmic regularity + low flatness
jointly, bass collapses into machine/clap neighbours. UNKNOWN 1/32 — again
confident renaming, not abstention.

### Sparse-padded 14/32 and padded-codec 67/128 — OBSERVED
Per-surface: clean 102, room 98, lossy 91, **padded-codec 67** (bar 80).
Holdout padded-codec is extrapolation by design: padding fraction 0.32–0.50
(sweep 0.10–0.25), AAC 64–96 kbps (sweep 128–192). Sparse-padded fam 8 also
switches mechanism by shape (padding mask vs event-bed). INFERRED: padding
silence is being read as story evidence (sparse/quiet) instead of surface
evidence, so surface change renames the story — consistent with cross-surface
renames 43. The surface estimator and story channels are not separated in the
trained arbiter: quiet_frac, rms, balance coverage all enter the same model.

### Balance + planted inversion — OBSERVED, estimator flawed
Median error 2.63 dB (bar ≤1.75), p90 = 99 sentinel (bar ≤3.5), planted
direction 31.25% (bar ≥80%). Code `balance_series`: floor = 10th percentile
per bin over time; active bins > floor+6 dB; core = mean power above floor;
bed = median inactive bin. When bed gain rises (planted inversion), the floor
rises with it, active-above-floor shrinks, and "balance" can move opposite to
the true core−bed gain change — INFERRED mechanism for below-chance direction,
consistent with 31.25% < 50%. Also balance values in narration reach 209.5 dB
because bed sits at the −140 floor: the estimator has no sanity cap and no
coverage honesty in the narration. Planted rate was measured on the sweep and
reused in the holdout bar (code: `planted_rate` from sweep planted set) — a
reporting flaw; the bar as written was not measured where it claimed.

### Cross-surface 85/128, renames 43 — OBSERVED, definition flawed
Bars ≥104 kept, ≤24 renames. Code: group = (family, shape, replicate) across
4 surfaces; "kept" if ≤1 distinct non-UNKNOWN story. Two flaws: (a) an
all-UNKNOWN group counts as kept — retreat into UNKNOWN would game this bar;
(b) "abstain-with-surface-named" from the card was never implemented, surface
is never named. Deviation 5 (group truth ignoring surface) is by construction
correct — same underlying stems, surface applied after — it weakens nothing;
the kept-definition is the flaw. Real signal remains: 43/128 groups changed
story when only surface changed.

### Ablation all decoration — OBSERVED, instrument invalid
Worsening −5…+3 per channel group (bar ≥5). But permutation shuffled values
within (family, surface) strata, so a shuffled channel still carries
family-typical values; the model barely notices. Admission drop-to-mean
(zeroing before standardization) showed large dependence: spectral −193,
balance −111, independence −90, onset −40, movement −22, stereo −27,
phase −11, split −10, formant −5 (of 230). Conclusion: channels are **not**
shown to be decoration; the ablation instrument was. Bar 10 as measured is
invalid, neither pass nor honest fail. Redundancy is also real (INFERRED):
correlated channel groups let a trained model compensate, which is why
min-gate accounting, not just a better permutation, is in the fix scope.

### Filters classical + learned — OBSERVED fail, metric partly impossible
Classical: median balance error 23.44 dB, bed shift 11.48 dB (bar ≤2.5),
story 358, UNKNOWN 44. Learned: 8.65 dB, bed shift 3.33 dB, story 357.
Code `filter_metrics`: error = median|filtered balance − original balance|
**+ original balance_error**. That sum is ≥ the original error term-by-term in
expectation, so the bar "improve median by ≥0.75 dB vs no-filter" was
near-impossible by construction. Real failure underneath: classical Wiener
gain floor 0.1 suppresses bed bins by up to 20 dB — bed shift 11.5 dB is bed
removal, exactly what the card forbade ("bed not simply removed"). Learned arm
was trained to imitate the classical gain, so it inherited the bed-removal
target; its failure is not independent evidence. Story was preserved
(358/357 vs 358) — filters did not hurt naming; they hurt balance/bed.

### Confidence — OBSERVED, selection bug
Gap 0.152 PASS (≥0.12) but high-confidence (≥0.8) misses 86 (bar ≤10).
Code temperature search: `loss = -mean(log(conf))` where conf = max
probability regardless of correctness. That objective is maximized by
sharpening; it selected temp 0.5, the grid minimum. Confidence was literally
optimized to be confident. The gap passing while 86 misses sit ≥0.8 is the
signature. This invalidates bar 4 as measured and explains part of
bark/bass confident renaming (INFERRED for the per-family share).

### Deviations: what each invalidates vs weakens
1. Planted inversion full-bundle fallback — weakens nothing semantically;
   cost time only. Planted *rate reuse from sweep* (separate flaw above)
   invalidates bar 5's planted sub-measurement location.
2. Invented-movement renders collided: 32 unique swept renders reused for 128
   slots, flag 128/128 — **invalidates** the invented-movement sub-bar of
   bar 6 as evidence (a swept render trivially trips the flow threshold).
   Flow sign 32/32 + 32/32 and onset 53.3 ms remain valid measurements.
3. Filter balance approximation — **invalidates** filter balance-improvement
   measurement (see above); bed-shift and story measurements remain valid
   and still fail/pass respectively on their own.
4. Trained arbiter instead of min-gate jurisdiction — does not invalidate
   scores; it means the designed method was never tested. All story numbers
   describe the trained model, not displacement accounting.
5. Cross-surface group truth ignoring surface — correct by construction;
   weakens nothing. Kept-definition flaw is separate (above).
6. Machine time 37.2 min inside 4 h cap — no effect on verdict.

### Ear paradox — OBSERVED
Narration 15.0/16 PASS (agree 14, partial Cases 04 swept / 08 sparse-padded,
disagree 0). A/B survival matched 2 (03, 09), partly 7, did-not 7; movement
changed 9, unsure 7, same 0. Owner observations cluster: tick/tap added or
staying (02, 04, 05, 09, 10), echo/double-echo (06, 07, 08), zizz too strong
(13), B weak (11, 12), B too strong (14), rhythm changed + background buzz
(15), buzzing weaker-and-stronger (01), volume stayed without cinematic fall
(03, layer prominence, not the 101% law — measured earlier). INFERRED: NPC
reconstruction re-renders partials without the original's transient/bed
balance, so periodic picture-frame artefacts (tick), smeared decays (echo),
and level rebalancing (weak/strong) appear even when the story description
is right. Ear narration and B survival must both be reported; neither
substitutes for naming floors.

## Targeted fix scope (smallest changes, no restart)

Keep: bundle producer, connections fields, channel extraction, generator
families/surfaces/ranges structure, comparators, ear protocol, all bars.
Change only the accounting and the flawed instruments:

1. **Arbiter — owner decision required (see Decisions).** Recommended:
   restore designed accounting — jurisdiction → veto → min-gate over defining
   channels → tie/UNKNOWN — with the trained model demoted to a *reported
   comparator inside the programme*, never the candidate. Alternative:
   trained arbiter + hard jurisdiction vetoes. The card must not silently
   pick; run 8's deviation happened exactly there.
2. **Defining evidence per hard pair** (gate = min over required channels;
   absent defining evidence ⇒ that story cannot win, UNKNOWN instead):
   - Bark one-body vs layered: "layered" requires independent second body —
     independence clusters ≥2 sustained, or second onset train, or sustained
     bed body present; burst envelope alone is not two bodies. "Bark"
     requires single onset train + harmonic decay coherence + bed absence.
   - Bass rhythmic: requires low pitched partials (f0/bass band) + onset
     regularity + low flatness jointly; machine-cycle requires hum+pulse
     structure; clap requires noise flatness. Each gate named in manifest.
   - Sparse vs padded: quiet/padding evidence is surface evidence first;
     story gate uses event structure in non-padded spans only; padding
     fraction estimated by surface estimator, never fed as story channel.
3. **Balance estimator repair:** floor from a robust low percentile with
   sentinel handling (bed at −140 ⇒ coverage loss, not 200 dB balance);
   cap reported balance; split coverage vs error-on-covered; monotonicity
   probe on calibration (planted gain sweep must move estimate same
   direction ≥80% before admission, else stop). Planted inversion measured
   on the holdout planted set it claims, production form declared in manifest.
4. **Surface handling:** story channels computed surface-blind where possible;
   surface estimate reported separately; cross-surface kept = same
   non-UNKNOWN story, or abstain **with surface named**; all-UNKNOWN group
   counts as not kept. Silent rename definition unchanged.
5. **Confidence:** single global temperature/calibration selected by
   true-label NLL on calibration (never by confidence itself, never
   per-family), frozen in manifest; confidence capped below 0.9 unless
   calibration supports it; high-confidence miss bar unchanged. Arithmetic:
   86→≤10 needs −76; UNKNOWN slack is 22, so **≥54 high-conf misses must
   become correct**, not merely abstain.
6. **Ablation instrument:** permute across families within surface (label-
   breaking), plus drop-to-mean reported beside it; worsening bar unchanged.
   Admission inseparable count computed per family properly (run-8 code took
   max over families, so it could never trigger — fix and unit-check).
7. **Filters — owner decision required.** Recommended: fix separately as its
   own arm. Corrected metric defined exactly: apply filter gain to the
   reconstruction picture, recompute balance_series on filtered
   reconstruction, error = median |filtered-recon balance − original
   balance| on covered windows (no error-sum). Cost: picture-domain only,
   no extra bundle renders; negligible vs programme time. Gain floor raised
   so bed shift ≤2.5 dB is attainable; learned target = balance-preserved
   gain, not classical imitation. Alternative: bound filters out of the
   pass gate for one run, reported only. Either way filter failure must not
   be hidden inside story success.
8. **Deviation repairs:** unique case-id per invented render (128 unique,
   hash-listed); invented flag tested on static truth with planted movement
   in the *trace*, not by rendering a different family; planted production
   form declared and costed in manifest; confusion matrix + per-case records
   emitted by design (fresh run only — burned holdout stays unmined).
9. **Onset estimator (M8):** sub_rms resolution 31.25 ms and 93.75 ms min
   separation put the 50 ms median bar near instrument resolution (run 8:
   53.3 ms). Fix scoped: finer onset timing from picture flux / partial
   onsets in TinyTunes outputs, or owner-ruled instrument bound. Not
   silently carried.
10. **Gate table (M9/M4):** manifest must contain defining-evidence gate
    table for **all 16 families** before seed; thresholds derived from
    calibration half only, frozen and hash-listed pre-seed. Probe failure
    ⇒ new manifest + new seed request; no threshold tweak and rerun.
    Padded-codec instrument: padding-span detector accuracy reported on
    admission (span overlap vs truth), named before seed.

Out of scope: repo ministry, real/blind/corpus arm, CORA, identity/words,
NPC reconstruction quality beyond ear reporting, new families, bar changes
(except owner-ruled below), speed work.

## Fresh proof design

- New manifest (v5) hashed and shown to owner **before** any seed.
  Seed sentence, plain: your number comes after the manifest hash so the draw
  cannot be chosen to suit the method; no seed is luckier than another, and
  searching for a seed that passes would destroy the proof.
- Disjoint holdout: new seed ⇒ new draws; all burned sets excluded by hash
  list (seed-8 holdout, stack, FIX2/FIX3, corpus-blind, pilot, symbolic).
  Sweep calibration/admission halves disjoint as before; excluded cases
  scored as misses; denominators never shrink.
- **Bars carry over unchanged** from run 8 (moderately harder set). Proposed
  changes are instrument corrections only, each tightening or repairing
  measurement, none lowering a bar: ablation permutation strata, cross-surface
  kept definition, filter balance metric, confidence selection objective,
  planted measurement location. Owner must rule each; any bar *value* change
  requires explicit owner ruling with reason recorded in manifest.
- Regression locks: per-family floor ≥15/32 applies to all 16 (protects
  stepped/swept/static/chirp/machine ≥31 and mid families 19–24). New
  owner-ruled admission locks (M10, not carried bars): bark and bass ≥8/16
  on admission half and padded-codec ≥40/64 admission surface score, else
  stop with holdout unspent. Limit stated: admission uses sweep ranges,
  easier than holdout extrapolation; passing probe does not prove holdout
  attainability, it only prevents spending holdout on a visibly unmoved
  mechanism.
- Probe/stop: admission <144/256, inseparable families ≥7 (properly
  computed), balance monotonicity probe <80%, or regression-lock probe miss
  ⇒ STOP, holdout unspent, report, no seed redraw without new manifest.
- Ear protocol carried over: 16 cases one per family, narration hashed before
  listening, A/B verdicts before reveal, agree/partial/disagree after,
  playable audio delivery, volume 101% + limiter, no EQ. Ear cannot rescue
  a failed run; B-survival reported beside narration score.

## Bars (numeric, arithmetic checked)

Carried unchanged unless owner rules otherwise:
1. Story ≥320/512; per-family ≥15/32 each (floors sum 240, slack 80);
   per-surface ≥80/128 each (4×80=320, zero slack vs total — every surface
   must reach 80 even if total exceeds 320); forbidden ≥160/256 and
   legal ≥160/256 (sum 320, zero slack vs total).
2. Margins +64 against comparator A and B separately.
3. UNKNOWN ≤64/512 and ≤6/32 per family (per-family caps sum 96; total binds).
4. Confidence gap ≥0.12; high-conf (≥0.8) misses ≤10; zero ≥0.9 misses;
   zero identity claims.
5. Balance median ≤1.75 dB, p90 ≤3.5 dB on covered cases; coverage ≥90%
   of 512 is a **new owner-ruled bar addition** (M5; run-8 p90 sentinel
   already implied ~90% but never stated it); planted inversion ≥80%
   measured on holdout planted set (extra renders costed: run-8 planted
   took 674 s full-bundle; core-only declared form must be costed in
   manifest inside the 4 h cap).
6. Movement flow-sign ≥80% stepped and swept separately; onset median
   ≤50 ms; invented-movement flag ≥80% on 128 unique renders.
7. Ear narration ≥13.0/16, with UNKNOWN narration earning at most partial
   credit 0.5 (M1, owner-ruled tightening; prevents all-UNKNOWN narration
   gaming the ear pass).
8. Trace survival ≥85%; wrong-story demotion ≥80%; false demotion ≤15%.
9. Cross-surface kept ≥104/128 (tightened definition above); renames ≤24.
   Tightened run-8 baseline is ≤85/128 (85 included all-UNKNOWN groups,
   count unknown), so the true gap is **≥19 groups** (M7).
10. Ablation per admitted channel group (M2): cross-family permutation
    worsening ≥5 **and** drop-to-mean worsening ≥0 reported beside it, so
    out-of-distribution breakage alone cannot pass a decoration channel;
    weak-but-real channels (formant drop was 5, split 10 on admission)
    remain attainable under this rule.
11. Generator excluded ≤20/512, scored as misses.
12/13. Filter arms (if in gate): balance improvement ≥0.75 dB vs no-filter
    by corrected metric, bed shift ≤2.5 dB, story ≥ candidate −4,
    UNKNOWN ≤64/512; learned also ≤ classical −0.25 dB.
14. Connections admission per channel with corrected inseparable count.

Anti-gaming: no dilution (floors per family/surface/forbidden/legal), no
UNKNOWN retreat (total + per-family caps; all-UNKNOWN cross-surface group not
kept; UNKNOWN narration honesty does not earn story credit), no confidence
gaming (NLL-selected calibration, high-conf miss caps), no sentinel hiding
(balance coverage split), no comparator averaging, no denominator shrinking.

Attainability, honestly: bark needs +13/32 and bass +6/32 over run 8 — the
largest jumps; they depend on defining-evidence gates actually separating
one-body/two-body and bass/machine, which is unproven until admission probe.
Padded-codec needs +13/128. High-conf misses 86→≤10 depends on calibration
fix plus gates converting confident renames into UNKNOWN or correct — but
UNKNOWN cap (≤64, run 8 used 42) leaves only 22 slack, so abstention alone
cannot absorb 76 excess high-conf misses; most must become correct. That is
the hardest joint constraint and the probe must show it moving before holdout
is spent. If admission cannot show bark/bass/padded movement, stop unspent
rather than burn another holdout.

## Effort, failure meaning, rollback

Effort estimate (implementation + run, after owner confirms): arbiter/gates
and instrument fixes are programme-code scale, roughly 1–2 working sessions
of building plus manifest/stress cycle; machine run ~40 min at run-8 scale
inside the 4 h cap; ear ~30 min owner time. Estimate, not promise.
Failure would mean: defining-evidence accounting as designed still cannot
separate the hard pairs on synthetic extrapolation — then the honest next
step is bounding those families (UNKNOWN jurisdiction) or new sensor
connections, not another threshold round. Rollback: delete new run directory;
run-8 record, repo, and proof label unchanged.

## Owner decisions needed (separately)

D1. Arbiter: restore min-gate jurisdiction (recommended) vs trained arbiter
    + hard vetoes.
D2. Filters: fix as separate arm in gate (recommended) vs bound out of gate
    for one run, reported only.
D3. Instrument corrections listed in Fresh proof (ablation strata,
    cross-surface kept, filter metric, confidence objective, planted
    location) — approve as measurement repairs, bars unchanged.
D4. Confirm card / amend / stop. Seed is **not** requested now; it comes
    only after the new manifest hash is shown and approved.

## Owner rulings recorded

- D1 (2026-12-16): **restore min-gate jurisdiction.** Trained-arbiter
  alternative rejected for this fix.
- D2 (2026-12-16): **fix filters as separate arm in gate.** Classical and
  learned arms gated separately; neither rescues candidate or each other.
- D3 (2026-12-16): **instrument corrections + labelled tightenings
  approved**, bar values otherwise unchanged.
- D4 (2026-12-16): **card confirmed, implementation authorized** inside
  this card's scope only. Seed not yet requested: new manifest hash must
  be shown and approved first. No repo push, release, or CORA work.
