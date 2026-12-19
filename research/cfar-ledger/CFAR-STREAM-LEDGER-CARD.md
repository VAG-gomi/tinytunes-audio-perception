# TinyTunes — CFAR Stream/Event Ledger (shadow) card v2

Card only, 2026-12-18. No implementation, training, download, exam, or
CORA authorized by this card. Owner chose this card after the two
expanding-understanding research rounds. **v2 amends v1 after separate
stress test 27/60 DO NOT CONFIRM AS WRITTEN**
(CFAR-STREAM-LEDGER-CARD-STRESS-TEST.md); must-changes M1–M12 and
should-changes S1–S8 are folded below and supersede v1 text. Stress
findings are cited as F1–F15 / M1–M12.

## Why this organ

Texture blind exam: machine **28/160** (bar ≥128), every floor failed,
confidence inverted ([0.9,1.0] bin 2/31), rule-order stealing
(voice→percussive 18/20, sparse→percussive 14/20, pad→voice 10/20).
Owner calibration 8/8, scored semantic 5/5 answered, ear incomplete,
attempt burned (seed-draw-v9/VERDICT.md). Categories mix incompatible
dimensions — voice = production source, percussive = excitation,
sparse = density, pad = function — and `name_from_features`
(ministries/naming.py:560) is one ordered cascade over whole-clip
summaries, so early gates steal before voice/pad/tonal compete. This
card adds the missing unit layer — streams/events with stated
false-alarm budget, soft ownership, residual — in shadow, before any
naming change. No threshold retuning, no bigger classifier.

**Anti-weaseling test (binding):** Ledger earns its place only by
predicting what the cascade cannot state — stream count, event
boundaries, unexplained energy, invention rate in nothing, UNKNOWN
reasons — bars fixed here before implementation. Spraying all labels,
tuning on the exam, or fitting burned material fails the test (F2, F3).

## Connection blueprint + admitted new measurements (M1, M4)

Shadow law: shadow follows body, cannot move body; INFERRED labels;
gate/UNKNOWN wins; Ledger enters no gate until fresh blind proof.
Sub-tool reads TinyTunes ministries (owner correction 2026-12-16).

Stress proved two needed measurements do **not** exist in the body
(F4, F7), so v2 admits them honestly as **new measurement ministries**
(measurement, not naming; each with own validation in stage 0a/0b,
compute budget §Compute, and failure modes). The v1 claim "all
existing measurements, no re-measurement" is withdrawn.

| Asset | Status | Resolution | Ledger use |
|---|---|---|---|
| Picture rows (picture.py) | existing | 0.25 s × 64 log bins 50–8000 Hz (~1.4 semitone/bin, unwindowed Goertzel) | stream identity: harmonicity, shape, continuity. Bound: crossings within ~2 semitones below plane resolution → identity UNKNOWN there, not guessed (F6, S2) |
| Slice energies (bands.py) | existing | 31.25 ms broadband RMS | timing comparator only; **no frequency axis** — buried second at −12 dB adds 0.27 dB broadband, largely not in this measurement (F4) |
| **Per-band slice energies** | **NEW ministry** | 31.25 ms × 8 log bands 50–8000 Hz, power domain | CFAR detection plane (event timing + band) |
| Band shares, rhythm onsets | existing | 0.25 s / 31.25 ms | allocation accounting; onset comparator, never ground truth |
| **Formant-track + syllable-nucleus** | **NEW ministry** | per-stream F1/F2 trajectory + nucleus detector | linguistics voice/pad evidence (§6); Praat GPL oracle only, never shipped |
| Melody / lattice / fingerprint formant | existing | single pitch line; top-2 lattices; whole-clip loudest bin | evidence only; explicitly **not** per-stream formant track (F7) |
| Naming cascade output | existing | whole clip / 5 s | incumbent comparator only |

Above-core (>8 kHz) content is outside picture/core: Ledger emits
`core_bound` and HF stratum is exempt from representation floors,
reported separately (M3) — no spray incentive to invent HF streams.

Output (shadow JSON, schema-versioned, INFERRED): stream list (id,
onset/offset + uncertainty interval, freq extent, harmonicity,
modulation coherence, existence probability, lifecycle state), event
list (onset/offset, soft assignment over streams + RESIDUAL summing
≤1), scene summary (count distribution, residual share, UNKNOWN
reasons), per-stream evidence packs. **No whole-clip texture name.**
Energy-accounting identity (M6): allocated stream energy + residual =
total energy within ±5% per clip and per band; double-claimed partial
energy counts as error; residual bar is always paired with precision
so claiming everything cannot pass.

## Measurement model (M1) — specified, not deferred

- **CFAR plane/domain:** per-band slice power (linear power, never dB
  averaging). Reference geometry: time-only within band, 16 reference
  cells each side, guard 2 cells each side, centred (offline; onset
  timing bias measured in 0a and stated). OS-CFAR rank k=24/32 as
  primary (robust to other events in reference), CA-CFAR comparator;
  variant selection on stage 0a only, frozen before 0b (M2).
- **Pfa arithmetic:** cells/min = 8 bands × 1920 slices = 15,360.
  Pre-chosen cell Pfa = 1×10⁻⁴ → ~1.5 raw alarms/min before
  confirmation; confirmation = M-of-N (3-of-5 slices in-band or
  cross-band coincidence) + lifecycle, conversion measured on
  no-target material, bar is track-level ≤1 false confirmed/min.
  Pfa on structured backgrounds controls nothing by itself (F5):
  false-alarm rate is **measured per background family** (silence,
  rain/noise bed, pad, band wash, speech babble) and reported per
  family; the headline claim is the measured rate, not the nominal
  Pfa.
- **SNR defined:** in-band event power vs local reference power in
  same band, per event. Detection bar at in-band SNR ≥6 dB (CFAR
  threshold ≈9–11 dB above mean reference at these Pfa/N makes
  0 dB broadband detection jointly unattainable with the false-track
  bar — F5 ROC point; 0 dB bar withdrawn). ROC curve reported 0a;
  0b bars at SNR strata 6/10/15 dB with per-stratum floors (M7).
- **Match tolerance:** detection credited iff onset within ±125 ms
  and band overlap ≥50% with ground-truth event; stream match iff
  temporal IoU ≥0.5. Minimum event separation in generator: 150 ms;
  buried-second delay range 200–800 ms into tail, level −6/−12 dB
  strata reported separately.
- **Event↔stream join:** slice-plane events associate to
  picture-plane streams by soft likelihood over (time overlap,
  band↔bin freq overlap, harmonicity consistency, modulation
  coherence); disagreement (event with no stream, stream with no
  events) is a first-class output state with UNKNOWN reason, never
  silently forced. Continuity-evidence streams (sustained pad) are a
  second detector, barred separately (S4): false-stream rate on
  stable noise beds/rain/band wash measured in 0b sham suite.
- **Phase/coda picker:** STA/LTA coarse + AIC refinement on per-band
  slices; arrival/body/secondary/coda decomposition; boundary
  uncertainty interval width capped in bars (M5). Stereo polarization
  only with stereo; mono → UNKNOWN 100%. Downmix policy stated in
  manifest; mono-cancellation sham in suite (S7).

## Soft tracks, arbiter, uncertainty (M5, M6)

JPDA-style soft association; assignment probabilities + RESIDUAL ≤1;
lifecycle tentative→confirmed→coasted→deleted with frozen rules;
track-before-detect accumulation for quiet sustained streams.
Identity through crossings scored split by identifiability (S2):
timbre-distinct crossings scored on identity; identical-timbre
crossing and in-phase duplicate are unidentifiable in principle —
correct output is identity-UNKNOWN, and guessing is scored wrong.

Uncertainty bars repaired (F1, F8): abstention measurand = stream-
count correctness; bar is **gap**: accuracy on retained 80% minus
accuracy on abstained 20% ≥25 points **and** retained accuracy
reported with coverage (attainable at high overall accuracy, unlike
v1's impossible raise bar). Proper score binding: Brier ≥20% better
than base rate with 95% CI excluding 0 improvement, at powered N;
ECE reported with pre-registered 5 bins, min bin n=40, not a lone
gate. Interval coverage 85–95% **paired with width caps**: count
interval width ≤2, onset interval width ≤250 ms. Inversion test
pre-registered: top-confidence bin (min n=40) accuracy ≥ overall
accuracy −5 points and quartile gap ≥15 points; failure = FAIL.
Type A/Type B uncertainty and traceability (synthetic → Ledger →
owner ear) reported; owner test–retest reliability measured before
machine is judged against ear (M11).

## Linguistics voice/pad pack (M4) — new ministry, bounded bars

Formant-track + nucleus ministry admitted above. Evidence fields per
stream: formant movement, nucleus count/positions, phonation
periodicity, transient-without-nucleus marker. Percussive voice must
represent as voice-stream + percussive events simultaneously.
Measurands fixed: F0 shift ±4 semitones (formants held) must preserve
vowel-evidence; formant scale 0.8×/1.25× (F0 held) must change it.
Bars bind on stage 0b only, denominators stated (clips and nuclei):
nucleus count exact ≥90% of clips on synthetic continua **and**
≥80% on generator-mismatch family (real-stem speech mixes);
representation (voice/pad/percussive-event) ≥90% synthetic, ≥80%
mismatch; transformation identity ≥90% both directions at stated
magnitudes. Bangla speech in scope; English phoneme categories not
assumed; no rented recogniser. If ministry validation fails, pack is
demoted to evidence-only and voice/pad bars are removed by re-card,
not silently kept.

## Experiment stages (M2, M3) — tune / confirm / diagnose separated

- **Stage 0a develop:** synthetic generator A; tune freely, select
  CFAR variant, freeze **all** parameters (inventory §Compute).
  No bars bind; results are development record.
- **Stage 0b confirm:** generated **after freeze**, new seed,
  perturbed generator parameters, plus generator-mismatch families:
  real-stem mixes (isolated licensed stems), alternate synthesis,
  reverb/codec strata, channel strata (EQ, gain ±12 dB invariance
  S8, lowpass, MP3/AAC round trip). All stage-0 bars bind here only.
  Synthetic fills no real denominator.
- **Stage 1 burned-real diagnosis:** texture A 160 + calibration 8,
  parameters frozen, **one look per frozen design; looks counted and
  reported; redesign = new design** (M3). Unsprayable bars below.
  Stage-1 outcome is diagnosis, never evidence of understanding;
  winner's-curse across designs tried on same 160 named in report.
  Kill criteria pre-registered (S6): e.g. voice or pad precision
  <30% or false-stream rate >2/clip median → organ killed, not
  looped; representation exists but precision weak → back to 0a once.
- **Stage 2 fresh sealed:** only on owner confirm + manifest; bar
  floors fixed in this card (M10), manifest may tighten, never
  loosen without re-card. Fresh pool scope stated now: ≤400 clips,
  per-clip CC0/CC-BY, stream ground truth = owner ear reference
  (count/buried-second/percussive-voice judgements piloted for
  reliability first, M11), prediction hash owner-shown before ear,
  calibration/scored separate sessions, owner names first.

## Bars — powered, all must pass (M7)

Stage 0b: N≥400 clips (≥80 no-target across background families,
≥100 crossings split identifiability, ≥100 buried-second, ≥80 coda
controls, count strata 0/1/2/3/4 each ≥60, SNR strata floors).
Target true performance stated per bar with margin; CIs reported
beside every bar (S1); event-level bars cluster-corrected by clip;
joint all-pass probability under target performance computed in
manifest before running — if joint <50% at target, N or margins
change before running, not bars after.

- Detection ≥0.90 at in-band SNR ≥6 dB, per-SNR floors ≥0.80/0.90/
  0.95 at 6/10/15 dB; false confirmed ≤1/min per background family.
- Exact count ≥85% overall, per-count floors ≥75%; error >1 ≤5%.
- Onset median ≤62.5 ms, p90 ≤125 ms, split by attack type (S3);
  buried-second ≥85% at −6 dB, ≥70% at −12 dB; false second ≤5%
  (N≥100 controls so CI excludes 15%).
- Crossing identity ≥85% timbre-distinct; identical-timbre
  identity-UNKNOWN ≥90%.
- Residual ≤10% target energy median **and** precision ≥80%
  (M6 pairing); energy identity ±5%.
- Uncertainty bars as §Uncertainty.
- Anti-stealing vs **strong baselines** (M8): best of {per-stream
  cascade, oracle-order cascade, onsets+lattice heuristic, fitted
  multi-label thresholds from 0a}; Ledger macro-F1 ≥10 points above
  best baseline (not strawman cascade); marginal-preserving sham
  ablation (stream identities permuted across clips, matched
  count/energy) drops ≥10 points; mix proportions pre-registered.
  Permutation bar dropped as vacuous (F9) — replaced by organ-order
  implementation check reported, not gated.
- Linguistics bars as §6.
- Sham/falsifier suite (M9), each with expected behaviour stated
  before running: time-reverse, phase-scramble, shuffled slices,
  structured-background no-event, single harmonic complex =1 stream,
  octave pair, identical-timbre crossing, in-phase duplicate, swell
  (no invented onsets), clipping/DC, mono cancellation, codec/reverb
  strata, gain ±12 dB invariance.

Stage 1 (diagnosis gate, unsprayable M3): per-stratum precision
**and** recall for stream representation, frozen scoring rule with
named blind judge (owner-confirmed mapping of existing owner names +
stratum reference; judge blind to Ledger output identity), false-
stream rate ≤1/clip median, UNKNOWN ≤40%, count distribution vs
reference reported, voice and pad precision ≥50% and recall ≥50%
(HF exempt, core_bound), confidence direction non-inverted per
pre-registered test. PASS authorizes only proposing stage 2.

Stage 2 floors fixed now (M10): headline ≥80% strict, per-class
floors ≥70%, UNKNOWN ≤15%, identity claims 0, ear owner-vs-sealed
≥18/24 and owner-vs-machine ≥15/24, confidence non-inverted,
residual/precision pairing as 0b. Manifest may tighten only.

Comparators always beside Ledger: incumbent cascade, best-cheap
baseline, rhythm onsets alone, single-stream ablation, sham ablation.
Stream-only verdict beside any bundle verdict.

## Ear protocol + burden cap (M11)

Total owner burden capped: ≤90 minutes across calibration, scored,
after-hearing, residual check (≥10/12 no missing named event,
restored), split ≤25 min sessions. Calibration pilots each demanded
distinction (count, buried second, percussive voice, pad-vs-voice)
with test–retest reliability bar κ≥0.70 on repeats **before**
predictions sealed; distinction owner cannot make reliably is
removed from machine bars by re-card, machine not judged against
noise. Owner names first in own words, identity echo-back, no
rest-default, replay allowed, unsure+best valid. Semantic scoring
frozen pre-listening; adjudicator = owner confirms mapping of his
words (Muse proxy alone never scores owner). Abandonment rule
pre-stated: pause preserves attempt if scored naming not started;
stopping after scored start = incomplete, attempt consumed, stated
before seed — 5/24 precedent not repeated by surprise.

## Compute + parameter budgets (M12)

Runtime cap: ≤2× real-time per clip-minute on this VM class
(1.5 CPU / 6 GB) including new ministries, song-length (≥3 min)
scaling test in 0b, memory ≤2 GB, checkpointed track computation.
Free-parameter inventory frozen at 0a→0b boundary: Pfa, reference/
guard/OS rank, confirmation M-of-N, lifecycle thresholds, association
gates/priors, continuity thresholds, harmonicity definition, STA/LTA
+AIC settings, posterior priors, abstention threshold, evidence-pack
thresholds — enumerated in manifest with values; sensitivity check
on 0b: perturb each ±20% (or stated step), no bar may collapse
>10 points, else organ is threshold-tuning with better vocabulary.

## Risks / bounds

CFAR background violation, partial-splitting, reverb streams, similar-
voice merge, dataset shift, formant tracking on polyphonic/Bangla/
codec material, compute blowup — each now has a measuring bar or
sham above; unmeasured risk = named UNKNOWN in report.
Card only: no implementation/training/download/seed/exam/merge/
release/CORA authorized. Proof tuned-on-known/calibrated-on-fixtures,
producer confidence uncalibrated, texture PASS not earned, ear
incomplete, published v0.28.2.0 unchanged. UNKNOWN split of 28/160
(ontology/segmentation/channel/features/ambiguity/shift) until
0b/1 run.

## Decisions for owner at confirm

1. Confirm v2 → implement stage 0a/0b shadow only (incl. two new
   measurement ministries), stop at 0b verdict.
2. Amend first.
3. Stop — different organ first.
