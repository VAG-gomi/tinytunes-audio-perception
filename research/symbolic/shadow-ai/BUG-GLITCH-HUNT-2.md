# TinyTunes bug + glitch hunt #2 — shadow connection + decision evidence

Date: 2026-12-16. Owner order: hunt first, then mini-AI card. **Hunt
only: no fixes, no repo/run9/shadow behaviour change, no seed/draw/
holdout, no CORA.** Probes: `hunt2/probe.py` + `hunt2/probe-results.json`
(evidence, not fixes), run on the same 24 known/burned B reconstructions
as shadow v0. Categories follow hunt #1
(`workspace/your_files/tinytunes-bug-glitch-hunt.md`).

Definitions as hunt #1: bug = deterministic wrong behaviour; glitch =
condition-dependent artefact that moves/vanishes when conditions shift.

## Verdict on owner's suspicion, again

**Glitches are again a root, and now they sit exactly where a mini AI
would learn.** The shadow's wrong answers are not mainly "model too
small": they are fed by reconstruction artefacts (tick/zizz/echo/balance
inversion the owner heard), aggregation seams (mean-over-patches hides
sparse truth, max invents Silence), gain sensitivity, padding that can
create a proposal, and a generic Music label absorbing 8/24. Training a
mini AI on today's decision evidence without fixing/bounding these
would teach glitches as truth — the owner's answers-before-learning law
applied to ourselves.

## Findings

| ID | Category | Sev | Evidence (OBSERVED unless marked) | Root / status | Poisons mini-AI training? | Scoped fix proposal (effort) + regression check |
|---|---|---|---|---|---|---|
| H2-01 | glitch-mechanism (reconstruction artefact) | high | Owner ear: tick/tap in ear02,04,05,06,09,10; echo ear06,07,08; zizz too strong ear13 → shadow Ratchet 0.668 hallucination; B too strong ear14 → Whistle 0.412. INFERRED: artefact→hallucination link is partial — mice2 owner heard 100% matched yet shadow Telephone 0.355, so artefact is not necessary for hallucination | NPC reconstruction artefacts are real sound to any waveform model; shadow cannot distinguish artefact from source | **Yes** — mini trained on B-derived features learns tick/zizz as family evidence | Artefact channel: tick/echo/zizz detectors from TinyTunes outputs as explicit negative-evidence inputs; train with artefact-augmented known cases (M). Regression: ear13/14-type cases must abstain or name story, not identity |
| H2-02 | wrong-name (generic absorption) | high | Music top-1 8/24 incl. bark ear5 0.670 and layered ear6 0.823 and bass ear12 0.835; hard pairs unseparated | AudioSet ontology has no synthetic-family labels; Music is nearest generic attractor for tonal synthetic B | **Yes** if Music score used as story feature raw | Label mapping table frozen pre-training: generic labels = resemblance only, never story vote; mini inputs use embedding + mapped groups, not raw Music (S). Regression: bark/layered/bass separation measured, Music-only proposal counts as abstain |
| H2-03 | glitch-mechanism (aggregation seam) | high | Mean-vs-max top-1 differ 11/24; max Silence =1.0 in ear7,11,15,16 (sparse/clap/mixed/dense); mean dilutes sparse events (ear3 Telephone max 0.999, mean 0.225 abstain) | Mean hides sparse truth; max invents silence/identity from one patch. Neither aggregation is decision-grade alone | **Yes** — whichever aggregation chosen becomes learned truth | Aggregation as declared feature set: mean+max+patch-fraction-above-threshold per label group, mini learns combination on calibration only (S). Regression: sparse/clap cases keep event evidence without Silence proposal |
| H2-04 | glitch-mechanism (patch churn) | medium | Distinct per-patch top-1 labels ≥5 in 10/24 cases, max 8 (ear7, ear9); stable 1-label cases are mostly Music-generic | B is non-stationary to shadow: movement/artefact changes identity per 0.975 s patch | Yes, if per-patch labels used as training targets | Never train on per-patch shadow labels; case-level truth only; churn itself as uncertainty feature (S). Regression: churn reported beside every proposal |
| H2-05 | wrong-number (uncalibrated confidence) | high | Ratchet wrong at 0.668; Music generic 0.974 mice5, 0.835 ear12; threshold grid descriptive: proposals 23/24 @0.20 → 13/24 @0.30 → 6/24 @0.70 (steep cliff at frozen 0.30; mice4 abstained 0.296) | YAMNet sigmoids uncalibrated (upstream warning); 0.30 is convention, not knowledge | **Yes** — raw scores as confidence teach false certainty | NLL calibration on calibration split only, single global temperature like run9; report calibration curve (S). Regression: high-confidence miss cap in mini bars |
| H2-06 | glitch-mechanism (gain seam) | medium | Probe ear16: halving gain changes top-1 4/16, doubling 6/16 (ear2 Music→Vehicle 0.161, ear10 Silence→Vehicle horn 0.415, ear14 Whistle→Alarm); dividing by 1.01 changes 0/16 labels | Model not gain-invariant; 101% law itself is innocent (0 label changes), but B loudness/balance errors (owner: B weak ear11,12; too strong ear14) move shadow | Yes — loudness becomes spurious family cue | Loudness-normalise shadow input to declared reference, keep original loudness as separate TinyTunes channel (S). Regression: ±6 dB probe label stability ≥ pre-stated bar |
| H2-07 | glitch-mechanism (padding seam) | medium | Appending 2 s silence changes top-1 2/24 and **creates proposals**: ear7 Vehicle horn 0.210 abstain → Silence 0.302 propose; ear16 Synthesizer 0.243 → Silence 0.371 propose. Zero-padded tail patch in runner | Duration/padding is evidence to mean aggregation; padded surface already a known confound in body | **Yes** — padding teaches Silence/sparse confusion | Trim/declare padding spans (run9 padding detector) before shadow; padded fraction as surface feature, never story (S). Regression: silence-append probe changes 0 proposals |
| H2-08 | format-spec (input seams) | medium | B files: MP3 44.1 kHz, ear stereo / mice mono, bitrates 54–319 kbps variable; runner ffmpeg mono downmix + resample to 16 kHz with unspecified filter; stereo movement evidence destroyed before shadow | Shadow input format is whatever ear package happened to be, not a declared contract | Yes — codec/channel becomes hidden cue | Declared shadow input contract: NPC wav (not ear MP3), sample rate, mono rule, resampler named+hashed (S). Regression: same case MP3-vs-wav proposal agreement reported |
| H2-09 | honesty-label (input assertion weak) | medium | `shadow.py` asserts filename endswith `B.mp3` only; a renamed original would pass. No hash check against sealed recon hashes in runner (hashes recorded after, not verified before) | Assertion is naming convention, not proof boundary | Indirect — provenance poison if violated | Verify recon SHA-256 against sealed manifest before scoring; refuse otherwise (S). Regression: renamed-A probe must refuse |
| H2-10 | format-spec (label alignment) | low | Class map read by row order; `index` column never validated; class-map hash not recorded in results JSON (model hash is) | Silent misalignment possible if CSV regenerated/reordered | Yes, catastrophically but unlikely | Validate index 0..520 contiguous; record class-map hash in every output (S). Regression: shuffled-map probe must fail loudly |
| H2-11 | wrong-name (voice identity) | high | Voice missed 3/3: ear9 Synthesizer 0.190 abstain, mice4 Vehicle 0.296, mice7 Ship 0.211; Speech label never top | Synthetic voice-glide/syllabic B is outside AudioSet speech distribution, or reconstruction stripped voice cues — UNKNOWN which | Yes if voice family trained from shadow features alone | Body formant/independence channels must carry voice jurisdiction; shadow voice proposal is supporting only (M). Regression: voice-glide family floor in mini bars |
| H2-12 | wrong-number (body evidence readiness) | high | Run9 stage report: gate thresholds calibration-derived (I9), filter story/UNKNOWN sub-bars unwired, surface estimator heuristic, balance v2 unproven until admission; run8 balance median error 2.63 dB, planted inversion 31% | Decision evidence mini would train on is repaired-but-unproven; some channels still glitch-fed | **Yes, core risk** | Train mini only on calibration split drawn under fresh manifest; admission locks before holdout; channels with coverage < bar excluded by rule, not by looking (M). Regression: run9 admission probe result gates mini training |
| H2-13 | honesty-label (identity definition) | medium | Hallucination count 4/24 depends on card definition; Whistle/Alarm are resemblance-true, identity-false; Music generic not counted hallucination though story-empty | Identity vs resemblance vs generic needs three-way accounting or mini optimises the wrong target | Yes — target definition poison | Three-way label accounting frozen in mini card: identity / resemblance / generic-abstain (S). Regression: confusion matrix by class type |
| H2-14 | performance | low | 7.44 s/24 cases CPU (~0.31 s/case); model 16 MB. No performance bug at v0 scale | — | No | Keep budget in mini card; embedding extraction cost declared |

## Hunted and clean (negative evidence)

- Determinism: probe reran all 24, scores byte-identical 24/24.
- 101% volume law: dividing B by 1.01 changed 0/16 top-1 labels —
  owner's loudness law is not the shadow problem; B balance is.
- Label inventory: Dog/Bark/Cat/Meow/Speech/Music/Silence present in
  521 labels; dog/cat failure in v0 is domain absence, not missing label.
- Input audit: no A-file path in runner code (grep clean, v0); weakness
  is assertion strength (H2-09), not an observed leak.
- Licence/provenance records: model hash verified vs publisher,
  Apache-2.0, AudioSet contamination bound stated in card/report.
- Crash class: none observed in 24 cases + probes. Empty/corrupt B not
  probed — named gap, not clean claim.

## Counts by category

Findings 14: glitch-mechanism 5 (H2-01,03,04,06,07), wrong-name 2
(H2-02,11), wrong-number 2 (H2-05,12), format-spec 2 (H2-08,10),
honesty-label 2 (H2-09,13), performance 1 (H2-14), crash 0.
Severity: high 6, medium 7, low 1.
Training-poison: yes 11/14, indirect 1, no 2 (H2-04 targets-only, H2-14).

## Must-fix / must-bound before mini AI learns (feeds MINI-AI-CARD.md)

1. H2-01 artefact negative-evidence channel + augmentation, or bound:
   mini never trains on B-waveform features alone.
2. H2-02/H2-13 label mapping + three-way accounting frozen pre-training.
3. H2-03 aggregation feature set declared; no mean-only or max-only.
4. H2-05 NLL calibration; raw sigmoid never confidence.
5. H2-06 loudness normalisation + H2-07 padding declaration.
6. H2-08 declared input contract (NPC wav, named resampler).
7. H2-09/H2-10 hash-verified inputs, validated label map.
8. H2-12 training only under fresh manifest calibration/admission
   separation; run9 admission evidence gates channel admission.
