# CFAR Stream/Event Ledger card — adversarial stress test

2026-12-18. Target: `CFAR-STREAM-LEDGER-CARD.md`. Context:
`EXPANDING-UNDERSTANDING-DOMAINS-2-CARD.md`,
`blind-grammar/texture-manifest/acquisition/seed-draw-v9/VERDICT.md`
(machine 28/160, every floor failed, confidence inverted — top bin
2/31 — voice→percussive 18/20, sparse→percussive 14/20, pad→voice
10/20, owner ear incomplete at 5/24 answered, attempt burned).
Body code inspected: `ministries/picture.py`, `bands.py`, `rhythm.py`,
`melody.py`, `lattice.py`, `fingerprint.py`, `evidence.py` in
`~/workspace/tinytunes-audio-perception/`. Card itself not edited.

## Score: 27/60 — VERDICT: DO NOT CONFIRM AS WRITTEN

Amend must-changes M1–M12 first; then stage 0 shadow only is a
reasonable confirm. The diagnosis (mixed-dimension ontology + ordered
cascade stealing) is the strongest part and is OBSERVED, not
speculative. The machinery is named correctly. But as written the
card can pass stage 0 and stage 1 while understanding nothing
(spray + strawman baseline + tune-on-exam), one bar set is
arithmetically impossible jointly, the timing plane has no frequency
axis, the linguistics pack requires measurements the body does not
make, and every quantity that would bind at stage 2 is deferred to a
future manifest. That is exactly the weaseling shape the card's own
anti-weaseling test forbids — relocated from labels to bars.

| Axis | /10 | Why |
|---|---|---|
| Diagnosis / ontology | 8 | Stealing + mixed dimensions grounded in verdict; anti-weaseling test stated. Loses points: ontology vs segmentation vs channel split still UNKNOWN, card proceeds as if ontology is the binding constraint. |
| CFAR/track mechanics on this body | 4 | Slice plane is broadband-only; picture cells correlated, log-domain, sparse at high freq; CFAR distribution/geometry/confirmation unspecified; Pfa→false-track conversion missing. |
| Bars: attainable, consistent, powered | 3 | Abstention bar impossible at required accuracy; ECE bar at sampling-noise floor; N=40/50/60 sub-bars have ±15–20 pt CIs; denominators/tolerances/strata undefined; joint all-pass probability low even for a good organ. |
| Stage logic / leakage | 4 | Stage 0 is simultaneously tuning set, variant-selection set, and pass/fail exam. Stage 1 repeatable-look leak. Stage 2 (only claim-bearing stage) bars deferred + "owner-ruled successor" loophole. |
| Linguistics voice/pad measurability | 3 | No per-stream formant track, no syllable-nucleus measure, single-line melody, top-2 lattice, whole-clip formant peak. §6 is a new ministry wearing "existing measurements" clothing. |
| Uncertainty, anti-stealing, ear, compute | 5 | Inversion=FAIL and ear protocol genuinely good. But coverage gameable by width, permutation/ablation bars gameable or vacuous, compute budget deferred, owner test–retest dropped from domains-2. |

## Fatal / near-fatal findings

### F1. The abstention bar is arithmetically incompatible with the accuracy bars

"Abstaining least-confident 20% raises retained accuracy ≥15 points."
Retained accuracy ≤100%, so the raise ≤ (100 − overall accuracy).
If overall accuracy is 85% (the exact-count bar level), max raise is
15 points, attained only if retained = 100% **and** the abstained
20% are 25% accurate. At 90% overall (detection bar level), max raise
is 10 points — the bar is **impossible for a uniformly good organ**
and attainable only by an organ that is terrible on an identifiable
subset. Either the measurand for "accuracy" here is a different,
harder quantity than the other bars (card does not say which
prediction — count? existence? label? onset?), or the bar set cannot
jointly pass. A bar that punishes uniform competence and rewards a
confidently-identifiable failure pocket is a perverse incentive, and
it was inherited unexamined from the domains-2 card. Fix in M5.

### F2. Stage 0 is tuning set, selection set, and exam in one — bars prove nothing

Card: CA- vs OS-CFAR "one chosen by synthetic stage only"; reference
window/guard/Pfa "frozen in the manifest before stage 1; not tuned on
burned or fresh material" — i.e. tuned on stage 0, which is also
where detection ≥0.90, count ≥85%, ECE ≤0.10 etc. are scored.
Selecting variant + parameters on the same 200 clips that carry the
pass/fail bars makes stage-0 PASS a statement about fit to the
generator, with unknown optimism. Worse, the generator is built from
the designer's own model (harmonic tone complexes, formant sweeps,
source-filter voice renders): a detector assuming harmonic streams +
moving formants tested on harmonic streams + moving formants is
circular in the same way the synthetic-bark lesson already burned
(owner: "noise like made by an music software"). Synthetic-before-ear
is acknowledged; synthetic-*as*-exam is not. Needs a split: stage 0a
development (tune freely) → freeze → stage 0b confirmation on
freshly generated material with perturbed generator parameters and at
least one generator-mismatch family (e.g. mixes of isolated real
stems, different synthesis method, convolved reverb, codec round
trip). Bars bind only on 0b. (M2.)

### F3. Stage 1 can be passed by spraying — recall without precision

Stage-1 bars: per-stratum stream-evidence **recall** reported, no
stratum zero, voice and pad each ≥50% "correct stream
representation", residual/UNKNOWN reported, confidence non-inverted.
No precision, no false-stream rate, no stream-count plausibility, no
UNKNOWN cap. An organ emitting voice-stream + pad-stream +
percussive events + tonal stream on **every** clip scores voice
recall 20/20, pad 20/20, no zero stratum, residual ≈0 (everything
claimed), and passes stage 1 while understanding nothing — the
multi-label version of the exact stealing failure, now stealing in
all directions at once. Precision of spray-all-8 is 1/8; nothing in
stage 1 measures it. Also "correct stream representation" has no
scoring rule: the burned 160 carry texture stratum labels, not stream
ground truth (a "voice" clip may contain voice+band; a "pad" clip may
be voice-produced — the card's own ontology point). Who judges
representation, against what reference, blind to what? Undefined.
And 10/20 has Wilson 95% CI [30%, 70%] — as a gate it distinguishes
almost nothing. (M3.)

### F4. The timing plane has no frequency axis; the identity plane has no time axis; the join is hand-waved

OBSERVED in code: slice energies (`bands.py _BandFilters`) are
**broadband** sub-window RMS — differenced total sum-of-squares, not
per-band. CFAR on this plane detects *total-energy change only*. A
buried second event at −12 dB relative to tail adds
10·log10(1+10^−1.2) = **0.27 dB** to broadband energy if incoherent —
below slice-to-slice modulation of any real tail (vibrato, tremolo,
syllabic envelope, reverb beating). Detection ≥85% at −12 dB on this
plane is not a detector-design question; the information is largely
not there unless the second event occupies a distinct band — which
the plane cannot see. Similarly two streams crossing in pitch at
constant total energy, a quiet voice entering under a loud pad, a
stream offset masked by another's onset: invisible or ambiguous on
the slice plane. The picture plane (0.25 s × 64 bins) has the
frequency axis but 250 ms rows: a 150 ms syllable, a plosive, beatbox
bursts are smeared across/within rows, and picture CFAR reference
cells in time span seconds of nonstationary material. The card
acknowledges each plane's bound separately but never specifies the
**association join** (which slice-plane event belongs to which
picture-plane stream, at what tolerance, when they disagree) — yet
crossing identity ≥85%, per-stream evidence, and soft assignment all
live in that join. JPDA is named; the measurement model that JPDA
needs (detection → stream likelihood in a common space) does not
exist in the card. (M1, M4.)

### F5. CFAR statistics as stated are not CFAR

- **Domain unspecified.** Picture cells are dBFS (log). CA-CFAR
  averaging reference cells in dB and scaling by α is not the
  constant-false-alarm construction (which averages power under an
  exponential/square-law model). On RMS slices likewise. Card never
  says power vs dB vs RMS.
- **Distribution violated by construction.** Slice power averages 500
  samples (31.25 ms × 16 kHz): for stationary white noise its CV is
  √(2/500) ≈ 6.3% ≈ 0.27 dB sd. Real slice energies are dominated by
  deterministic modulation (syllables ~4 Hz, vibrato ~5–6 Hz,
  tremolo, beats) — reference and test cells are neither iid nor
  identically distributed, and are strongly correlated across the
  reference window. Pfa then controls nothing; it is a knob with a
  probability costume. The card half-knows this ("structured
  background") but still sells "states in advance how often it will
  invent an event in background" as the organ's headline previously-
  unstatable quantity. On structured backgrounds that statement is
  false until measured per background family.
- **Geometry unspecified.** Reference window shape (time-only?
  freq-only? 2-D?), guard width, OS rank k, causal vs centred
  (centred uses future — fine offline, but biases onset timing and
  lets a swell's future raise its own threshold), edge handling.
  These are the detector. Deferring them to a manifest while fixing
  bars in the card inverts the order: bars' attainability depends on
  them. E.g. CA-CFAR α for Pfa=5×10⁻⁴ is 12.7 (N=8) to 8.6 (N=32),
  i.e. threshold ≈9–11 dB above mean reference power; detection
  ≥0.90 at "SNR ≥0 dB" then depends entirely on what SNR means
  (per-slice? per-event? in-band? vs which background?) — undefined.
  A 0 dB broadband event raises total energy 3.0 dB, far under a
  9–11 dB CFAR threshold unless reference cells are much quieter
  than the local background the SNR is measured against. The two
  headline bars (Pfa-driven false tracks ≤1/min; detection ≥0.90 at
  0 dB) may be jointly unattainable on this plane; card shows no ROC
  arithmetic.
- **Cell Pfa ≠ false confirmed tracks.** ≤1/min is track-level.
  Slice plane: 1920 cells/min → raw Pfa must be ≲5×10⁻⁴ before
  confirmation logic; picture plane: 15,360 cells/min → ≲6.5×10⁻⁵.
  Confirmation (M-of-N, lifecycle) converts cell alarms to tracks,
  but M/N/coast/delete parameters are unspecified, so the conversion
  — the thing the bar measures — is a free function to be fitted on
  stage 0 (see F2). Multiple-testing/clustering of adjacent-cell
  alarms into one event also unspecified.
- **Self-masking.** Guard cells sized for what event duration? A
  sustained stream longer than guard+reference becomes its own
  background and CFAR deletes it; continuity-evidence rescue
  (≥1 s stable harmonic rows) then has to carry pads — but that
  rescue is a second, unbarred detector with its own thresholds
  (harmonicity? stability? ≥1 s why?) that can reintroduce stealing
  through the back door (any stable harmonic noise-bed becomes a
  "stream"). No bar isolates continuity-only streams' false rate.

### F6. Picture-plane resolution limits are worse than stated

Bins are log-spaced ratio 1.084 ≈ **1.40 semitones** apart, Goertzel
with **no window** (rectangular; sidelobes −13 dB) over 0.25 s
(mainlobe null-to-null ≈8 Hz). At low freq bin spacing ≈4 Hz ≈
resolution (bins correlated, CFAR reference cells not independent);
at high freq spacing is hundreds of Hz with gaps — a partial/formant
between bins reads low in both (scalloping), and spectral shape
between 4–8 kHz is sampled at ~7 points. Formant movement of a few
hundred Hz at 2–3 kHz can fall inside one bin spacing. "Stream
identity plane: harmonicity, spectral shape, continuity" overstates
a 1.4-semitone, leakage-correlated, 0.1 dB-rounded dB grid. Crossing
identity where two streams cross within ~1–2 semitones is below
plane resolution; identity there is carried by priors/timbre the
card doesn't specify. Also core bound: picture stops at 8 kHz =
Nyquist of the 16 kHz core; the HF stratum failed 1/20 in the exam,
yet stage 1 demands no stratum collapsed to zero including HF —
with what representation, if the energy is above core? Card says
say `core_bound`; stage-1 bar doesn't exempt it. Contradiction or
spray incentive (F3).

### F7. Linguistics pack (§6) is not measurable with existing ministries

OBSERVED: `fingerprint.py` formant = single loudest spectral bin in
300–3500 Hz over the **whole clip's** summed power — not a formant
track, no F1/F2, no movement. `melody.py` = one pitch line per 50 ms
frame (line-following; contested marking), F0 50–800 Hz. `lattice.py`
= top-**2** harmonic lattices, 4096-sample (256 ms) frames, 50 ms
hop, candidates 60–600 Hz, identity by nearest log-F0. There is no
per-stream formant trajectory, no syllabic-nucleus detector, no
phonation-periodicity-per-stream, no transient-without-nucleus
marker in the body; "melody/formant/lattice connections fields per
existing schema v2" could not be verified in the ministries code.
Therefore §6 bars (nucleus count exact ≥90%, voice/pad/percussive
representation ≥90%, F0-shift preserves / formant-shift changes
vowel-evidence ≥90%) require **new measurement code** — contradicting
"all existing body measurements, no new decoder, no re-measurement"
and shadow-reads-the-body. A new formant/nuclei ministry may be the
right move, but it is a new organ needing its own validation,
compute budget, and failure modes (formant tracking on polyphonic,
reverberant, codec'd, Bangla material is a research problem, not a
field read). Also: shift magnitudes unspecified — formant shift
smaller than picture bin spacing trivially "changes nothing" or
larger trivially changes everything; bar is vacuous until magnitudes
and the vowel-evidence measurand are fixed. Denominator for nucleus
exactness (clips? nuclei? continua steps?) unspecified. Synthetic
continua generated by the same source-filter assumptions the detector
encodes = F2 circularity again, at 90% bars.

### F8. Uncertainty bars: noise-floor ECE, width-gameable coverage, undefined measurands

- ECE ≤0.10 at N≥200: with 10 bins, bin n≈20, bin accuracy sd at
  p=0.8 is √(0.16/20)=0.089, expected |deviation| ≈0.07 **even if
  perfectly calibrated**. The bar sits at the sampling-noise floor:
  a calibrated organ fails by luck, a miscalibrated one passes by
  luck, and bin count/edges (unspecified) can be chosen to shrink
  ECE. Which prediction's ECE? Existence? Count? Label? Cherry-
  picking among quantities is open. Domains-2 demanded ECE ≤0.05 at
  N=200 — even further under the floor; card relaxed to 0.10 without
  showing the arithmetic. Honest fix: larger N, or ECE with
  confidence interval / proper scoring (Brier/log-loss vs base rate
  with CI) as the binding bar and ECE reported.
- Interval coverage 85–95% for nominal 90%: no **width/sharpness**
  bar. Count interval [0,4] and onset interval ±250 ms cover
  ~100%/trivially. Coverage without width is decoration.
- "Any confidence-bin inversion = FAIL": with small bins, adjacent-
  bin inversion by chance is likely even when monotone in truth;
  binning/min-n/monotonicity test unspecified. The spirit (inverted
  top bin as in 2/31) is right; as written it is either a luck gate
  or, with coarse bins, toothless. Needs pre-registered bins with
  minimum n and a stated test (e.g. top-bin accuracy ≥ overall −
  margin, quartile gap ≥ X with CI).
- Type A/Type B, traceability: named, no procedure. Owner-ear
  bistability (Type B) has no measurement plan in this card —
  domains-2's owner test–retest κ ≥40 repeats was dropped, yet
  stage-2 ear bars judge the machine against that same ear.

### F9. Anti-stealing / ablation bars are strawman or vacuous

- Macro-F1 ≥15 points above single-label cascade on synthetic
  multi-label stream evidence: the cascade is a whole-clip texture
  namer (28/160 = 17.5% on real); on synthetic stream-evidence F1 it
  is crippled by construction (it cannot emit multi-label). +15 over
  a strawman proves representation format, not understanding. Strong
  baselines missing: per-stream cascade, oracle-order cascade,
  rhythm-onsets + lattice-top2 heuristic, naming-features + simple
  multi-label logistic/threshold set fitted on stage 0a. Ledger must
  beat the best cheap thing, not the broken thing.
- Permutation ≤2 points: Ledger as designed has no ordered gates;
  posterior combination is commutative by construction, so
  permutation change ≈0 **by definition**. What exactly is permuted
  (organ order? evidence-pack order? track update order — JPDA is
  order-sensitive in implementation)? 2 points at N=200 is 4 clips,
  inside binomial sd (2.5 pts at p=0.85) — noise gate either way.
- Ablations ≥10 points worse: shuffled-stream (shuffle what —
  assignments? identities? time?) destroys information by
  construction; a drop proves the pipeline uses its inputs, not that
  streams are valid units. Single-stream ablation drop depends on
  the multi-stream fraction of the synthetic mix, which the designer
  controls. Both gameable by mix design. Need marginal-preserving
  sham (e.g. stream identities permuted across clips with matched
  count/energy) and pre-registered mix proportions.

### F10. Power / joint-pass arithmetic the card never does

Wilson 95% CIs at the bar values: exact count 170/200 → [79%, 89%];
crossing 43/50 → [74%, 93%]; buried-second 51/60 → [74%, 92%];
false-second 2/40 → [1%, 17%] (bar ≤5% cannot exclude a true 15%
rate: P(pass | true 15%) ≈ 5%, P(pass | true 10%) ≈ 22%);
stage-1 voice 10/20 → [30%, 70%]. Sub-bars at N=40–60 are
diagnostics, not gates. Conversely ~14 stage-0 bars must **all**
pass: even at 90% pass probability each (independent), joint ≈
0.9^14 ≈ 23%; at bar-value true performance each bar passes ~55%
(coin flip by construction — a bar set at the true value fails half
the time), joint ≈ 0.02%. So the card is simultaneously too weak
per-bar (wide CIs, sprayable) and too harsh jointly (all-bars-pass
over many noisy bars = luck gate), with no stated target true-
performance margin (bars should sit below expected performance by a
powered margin, with N chosen from that margin). Event-level
denominators (detection) are clustered within clips — effective N <
event count; no cluster correction. Count distribution 0–4
unspecified: if half the clips are 0/1-stream, exact-count ≥85% is
near-trivial; no per-count/per-SNR/per-difficulty floors. Detection
credit tolerance (onset window? freq overlap? stream match rule?)
unspecified — wide tolerance inflates detection and onset bars
together.

### F11. Stage logic leaks, and the claim-bearing stage is unwritten

- Stage 1 "one scored look… no tuning after; any parameter change
  returns to stage 0 and stage 1 material stays burned **for
  selection**" — but the loop stage0→stage1(fail)→redesign→stage0→
  stage1 is selection on burned material through accept/reject +
  per-stratum diagnosis, however many times it runs. Each look leaks
  more than a bit (full confusion structure). No cap on looks, no
  rule that stage 1 may be run once total per organ design, no
  alpha-spending. Architecture-level tuning on burned material is
  legitimate for *design*; it must not then be reported as
  *evidence*, and the winner's-curse across many candidate organs
  tried against the same 160 must be named.
- Stage 2 is the only stage that can support a claim, and its bars
  are "set in its own manifest, inheriting… precedent **or
  owner-ruled successor**". Every hard number in this card binds
  only synthetic/burned stages; the fresh-material bars can be
  softened later under deadline/burden pressure — precisely how
  28/160-style attempts get redefined. Card should fix stage-2 bar
  floors now (manifest may tighten, not loosen, without re-carding).
- Fresh pool: acquisition/licence/labelling burden unscoped (724-clip
  pool freeze last time; per-clip CC0/CC-BY; who labels stream ground
  truth on fresh real material — owner ear is the reference, but
  stream count/buried-second/percussive-voice judgements are harder
  than texture naming, where ear stopped at 5/24).

### F12. Missing falsifiers, shams, confounds

No sham/negative controls beyond no-target clips (background family
undefined — digital silence makes false-alarm trivial; structured
rain/pad/band as no-*event* background is the hard case and is
exactly where CFAR breaks). Missing: time-reversed audio (onsets↔
offsets; Ledger should change in stated ways), phase-scrambled
(same long-term spectrum, no events/streams), shuffled slices,
single harmonic complex = 1 stream not 10 partial-streams, octave-
related stream pair (lattice harmonic suppression merges them),
identical-timbre crossing (identity in principle unidentifiable —
correct output is UNKNOWN/identity-swap-uncertain, not 85% identity;
bar currently rewards generator-bookkeeping guessing where timbres
differ and punishes honesty where they don't), duplicate in-phase
stream (count 1 vs 2 unidentifiable), slow swell vs onset, clipping/
DC/loudness steps, stereo→mono cancellation, codec pre-echo
(MP3/AAC smears onsets at slice scale) and lowpass, reverb tail as
false stream/coda. Channel/codec strata absent from stage 0 yet
present in stage 1/2 real material — dataset shift was a named
unknown in the verdict; card defers channel ledger and adds no
channel strata, so stage-1 failure will again be unattributable
(ontology vs channel vs segmentation — the UNKNOWN the card started
with, preserved).

### F13. Owner burden and ear protocol gaps

Ear protocol is good (names first, own words, calibration separate,
≤25 min sessions, semantic scoring frozen). Gaps: total burden
(calibration clips + scored + after-hearing + residual check +
possible retest) unstated; distinctions demanded (stream count,
buried second, percussive voice, pad-vs-voice) are harder than
texture naming and unpiloted — calibration must first prove owner
can make each distinction reliably (test–retest), else machine is
judged against noise and attempt burns again on abandonment (5/24
precedent). Semantic-scoring adjudicator unnamed (Muse proxy scoring
owner words = conflict; owner confirms mapping or independent
scorer). Stopping/abandonment rule: what partial-ear outcome burns
vs pauses, stated before seed. Residual ear check from domains-2
(≥10/12 no missing named event) dropped without note.

### F14. Compute realism deferred

"Ledger must state runtime budget in manifest" — no cap in card, no
per-clip/per-song runtime bar, no hardware reference. Picture alone
~0.34 s/bin on full song (≈22 s/song for 64 bins, per picture.py
comment). JPDA/MHT association is combinatorial in events×tracks;
track-before-detect accumulation, phase picker, and any new
formant/nuclei ministry (F7) add unbounded cost; song-length scaling
(events grow, hypotheses explode) unaddressed. Fingerprint-v8
precedent (3.1 h/round projection, OOM restarts) is cited but no
number prevents repeating it. Stage 0 (200 short clips) will not
expose song-scale blowup.

### F15. Free-parameter inventory missing

Pfa, reference geometry, guard, OS rank, STA/LTA windows, AIC
settings, lifecycle confirm/coast/delete, association gates/priors,
continuity-evidence thresholds, harmonicity definition, posterior
priors, abstention threshold, evidence-pack thresholds… plausibly
30+ knobs against 200 synthetic clips (F2) and a 160-clip burned
diagnosis. No parameter budget, no freeze list in card, no
sensitivity requirement. This is the threshold-tuning failure mode
reincarnated with better vocabulary.

## What is genuinely strong (keep)

- Diagnosis grounded in verdict numbers; mixed-dimension ontology is
  the right frame; refusing whole-clip label is the right refusal.
- Shadow law, INFERRED labelling, no gate entry, proof stays
  tuned-on-known/calibrated-on-fixtures, producer confidence
  uncalibrated — all preserved.
- Confidence inversion = FAIL; residual/UNKNOWN with reasons;
  soft assignment summing ≤1 as an anti-double-claim *intent*
  (needs energy-accounting identity to bind, M6).
- Ear before+after, owner names first in own words, calibration/
  scored separation, semantic scoring frozen pre-listening.
- Risks section names CFAR-background violation, partial-splitting,
  reverb streams, dataset shift, compute precedent, licence. The
  failure is that bars do not yet measure several named risks.

## Must-changes (all before confirm; M1–M6 before any implementation)

- **M1. Specify the measurement model and join.** CFAR domain
  (power), reference geometry, guard, OS rank, causal/centred, edge
  rules; slice-event ↔ picture-stream association likelihood and
  disagreement rule; SNR definition; detection match tolerance;
  minimum event separation and buried-second delay range. Show ROC
  arithmetic that detection ≥0.90 at stated SNR and false tracks
  ≤1/min are jointly attainable on a broadband slice plane, or
  change the plane (per-band slice energies = new body measurement,
  admitted as such) / change bars.
- **M2. Split stage 0 into 0a develop / 0b confirm.** All tuning and
  CA-vs-OS selection on 0a; freeze; bars bind only on 0b generated
  after freeze with new seed, perturbed generator parameters, and
  ≥1 generator-mismatch family (real-stem mixes, alternate synthesis,
  reverb/codec strata). Synthetic fills no real denominator —
  unchanged.
- **M3. Make stage 1 unsprayable and scoreable.** Add precision /
  false-stream rate, stream-count distribution vs a stated reference,
  UNKNOWN cap, and a frozen representation-scoring rule with named
  blind judge and reference (not stratum label alone). Exempt or
  separately bar above-core HF. Cap stage-1 looks (once per frozen
  design; redesign = new design, looks counted and reported).
- **M4. Admit §6 needs new measurements or cut its bars.** Either
  card a formant-track + syllable-nucleus ministry (own validation,
  compute, Bangla scope, shift magnitudes, measurands) as part of
  this organ, or demote §6 to evidence-fields-only with no 90% bars
  until that ministry exists. Remove "all existing measurements"
  claim if new code is in scope.
- **M5. Repair uncertainty bars.** Fix abstention bar (state
  measurand; make it attainable at required accuracy, e.g. retained
  accuracy and abstained-subset accuracy reported with a gap bar
  powered at stated N); ECE replaced/supplemented by proper score
  vs base rate with CI at powered N, bins pre-registered; coverage
  paired with width caps; inversion test pre-registered with min-n.
- **M6. Energy-accounting identity.** Streams + residual = total
  energy within stated tolerance per clip/band, double-claiming
  partials counted as error; residual bar paired with false-stream/
  precision bar so claiming everything cannot pass.
- **M7. Power the bars.** State target true performance and margin
  per bar; choose N (per stratum: count value, SNR, difficulty,
  crossing type) from margin; per-count and per-SNR floors; cluster
  correction for event-level bars; report joint all-pass probability
  under target performance. Raise N or demote N=40–60 sub-bars to
  diagnostics.
- **M8. Strong baselines + honest ablations.** Best-cheap-thing
  baselines (per-stream cascade, oracle-order cascade, onsets+lattice
  heuristic, fitted multi-label thresholds from 0a); define
  permutation operationally or drop it; marginal-preserving sham
  ablation; pre-register synthetic mix proportions.
- **M9. Sham/falsifier suite in stage 0b.** Time-reverse, phase-
  scramble, shuffled slices, structured-background no-event clips,
  single harmonic complex, octave pair, identical-timbre crossing
  (UNKNOWN-identity required), in-phase duplicate, swell, clipping/
  DC, mono-cancellation, codec/reverb strata. Each with a stated
  expected Ledger behaviour before running.
- **M10. Fix stage-2 bar floors in this card.** Manifest may tighten,
  not loosen, without re-carding; remove "or owner-ruled successor"
  as a softening path (owner may rule, but ruling = new card).
  State fresh-pool acquisition/labelling scope and licence path.
- **M11. Ear burden + reliability gate.** Total owner minutes/clips
  capped in card; calibration pilots each demanded distinction with
  test–retest reliability bar before machine predictions are sealed;
  semantic-scoring adjudicator named (not Muse proxy alone);
  abandonment/pause rule pre-stated; residual ear check restored or
  explicitly dropped with reason.
- **M12. Compute + parameter budgets in card.** Runtime cap per
  clip-minute on named hardware incl. song-length scaling test;
  memory cap; full free-parameter inventory with freeze point and
  sensitivity check on 0b (perturb each frozen parameter ± stated
  amount, bars must not collapse — else organ is threshold-tuning).

## Should-changes

- **S1.** Report stage-0b/1 results with CIs beside every bar;
  bare pass/fail at N≤60 banned.
- **S2.** Crossing identity split by identifiability (timbre-distinct
  vs identical; pitch-crossing vs level-crossing); identical case
  scored on stated uncertainty, not identity guess.
- **S3.** Onset bars split by attack type (sharp/swell/syllabic);
  generator-onset vs audible-onset definition stated; AIC refinement
  claim limited to slice resolution unless sub-slice measurement is
  added.
- **S4.** Continuity-evidence stream detector barred separately
  (false-stream rate on stable noise beds, rain, band wash).
- **S5.** Naming-features comparator kept, but Ledger-vs-cascade
  reported on real burned material as diagnosis only, never as
  evidence of understanding.
- **S6.** Pre-register what stage-1 failure patterns would kill the
  organ vs send it back to 0a (kill criteria), so redesign loops
  terminate.
- **S7.** Stereo: state downmix policy and cancellation handling;
  polarization UNKNOWN-on-mono kept.
- **S8.** Include loudness-normalisation invariance check (gain
  ±12 dB must not change stream/event structure beyond stated
  tolerance) — CFAR claims level-invariance; test it.

## Bottom line

Confirming this card as written authorizes building an organ whose
stage-0 exam it can tune to, whose stage-1 gate it can spray
through, whose linguistics bars measure fields the body does not
produce, and whose real exam bars are not yet written. With M1–M12
amended, the same organ becomes a sharp, falsifiable shadow
experiment and stage 0a/0b is worth running. Score 27/60 reflects
card-as-written, not the underlying idea, which remains the best
diagnosis-led direction on the table.
