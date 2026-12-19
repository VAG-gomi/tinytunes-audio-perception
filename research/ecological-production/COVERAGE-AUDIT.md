# Ecological Production — coverage audit (card only, no implementation)

Date: 2026-12-19. Source card: `../RE-CARD-DIFFERENT-ORGAN.md` (v2,
stress-amended). Audit only: no implementation, training, exam, download,
gate entry, or CORA. Evidence labels: OBSERVED = counted/read in local
files this audit; INFERRED = auditor classification; UNKNOWN = not checked.

## Plain verdict

**Partial ear, below the card's ~70% line — call it that up front.**
The frozen action×excitation×body taxonomy fully fits only about half the
owner-relevant sounds and 37% of the frozen texture pool. The organ is
still worth its shadow experiment — the unit is genuinely new and the
identifiable core (strike/vocalize/drip on wood/metal/membrane/string/
vocal-tract/liquid) is real — but as frozen it cannot claim to hear
"sound in general": pluck/bow actions and plastic/glass/hands bodies are
missing, band is mix-only, and train/engine/synth are unidentifiable by
design. Material supply is the second bound: synthetic can be made at
card scale, licence-clean real stems cannot be shown at card scale for
scrape/roll/blow or for wood-vs-metal body truth, and the alt-synthesis
(recorded excitation × measured IR) material is not in hand locally.
Real-stem stratum at full bars = **NOT ESTABLISHED on supply evidence
today**; a smaller real-stem stratum or SYNTHETIC-ONLY verdict must be
predeclared, never synthetic-filled after the fact.

## 1. Coverage: owner-relevant sounds (INFERRED classification)

Rubric: **full** = one dominant action in the frozen list + body in the
frozen list + excitation assignable; **partial** = one field missing,
ambiguous, or many-event; **unidentifiable** = card's labelled stratum
where UNKNOWN is correct (counts as not covered by the identifiable ear).

| Sound | Action | Excitation | Body | Fit |
|---|---|---|---|---|
| dog (bark) | vocalize | transient/mixed | vocal tract | **full** |
| piano | strike (hammer) | transient→periodic decay | string (+wood soundboard, secondary) | **full** |
| voice | vocalize | periodic/noise/mixed | vocal tract | **full** |
| water | drip/splash only for drip/splash; rain/stream = many-event flow, no single action | noise | liquid/no-body | **partial** |
| train | roll is in list, but real train = roll + engine + brake scrape + horn; card itself names train-like unidentifiable | mixed/noise | metal (wheels/rail) + electronic/mechanical | **unidentifiable** (by card) |
| band | several simultaneous actions (strike/pluck/blow/vocalize…) | mixed | several bodies at once | **partial — mix-decomposition only**, never single-event |

**Owner coverage: 3/6 = 50% full; 58% counting water as half;
67% counting band-as-mix as half too. Below ~70% under every counting.**
Excitation is not the bottleneck (transient/periodic/noise/mixed fits
nearly everything); action and body vocabularies are.

## 2. Coverage: texture strata families (OBSERVED counts, INFERRED fit)

Denominator: frozen texture pool, 721 records in
`blind-grammar/texture-manifest/acquisition/pool-freeze.json`
(8 strata; families below). This pool is burned/seen material — used
here only as a census of what owner-relevant real families look like,
never as future confirm material.

| Family (n) | Production reading | Fit |
|---|---|---|
| Speech 85, Bark 38, Bird vocalization 67, choir 3 | vocalize / vocal tract | full (193) |
| Knock 58 (door; only 9 labelled Wood) | strike / wood (inferred, label-thin) | full (58) |
| Drum 16 | strike / membrane | full (16) |
| Guitar 96 | **pluck/strum — no such action** / string | partial |
| Typing 71 | strike / **plastic — no such body** | partial |
| Clapping 9 | strike / **hands — no such body** | partial |
| Cricket 29 | scrape (stridulation) / insect wing — no such body | partial |
| Rain 30, Stream 23 | many-drip/flow / liquid | partial |
| Wind 22 | blow / no-body (source is the environment, not an actor) | partial |
| Mechanical fan 13, Frying 8, organ 9 | blow/other, noise/liquid, blow-or-electronic | partial |
| Engine 96 | other / mechanical-electronic | unidentifiable |
| synth_pad 48 | other / electronic/no-body | unidentifiable |

**Totals: full 267/721 = 37.0%; partial 310/721 = 43.0%;
unidentifiable 144/721 = 20.0%.** Full+partial = 80%, but partial means
at least one scored field has no correct frozen value, so 37% is the
honest identifiable-coverage number and 80% is only an upper bound if
every partial were resolved in the organ's favour.

Sensitivity (what taxonomy amendments would buy, INFERRED): adding
**pluck** (guitar full) → 50.3%; + **plastic/hands** bodies (typing,
clapping full) → 61.4%; + rain/stream as full drip/flow → 68.8%;
+ cricket body → 72.8%. I.e. the ~70% line is reachable only by
amending the frozen taxonomy **before** bars/manifest (pluck/bow action;
plastic/glass/hands body; flow action or explicit many-drip rule) —
each amendment widens floors and N (see §4), so it is a card decision
for the owner, not a silent fix. Glass matters beyond this pool:
FSD50K has 1,241 Glass-labelled clips (OBSERVED, §3) and no glass body.

## 3. Material supply

### 3a. Licence-clean real stems (OBSERVED metadata, upper bounds)

Local FSD50K metadata+ground-truth zips (51,197 clips) at
`world-rules/real-bark/metadata-probe/raw/`; per-clip CC0/CC-BY =
43,379 clips (CC0 19,873 + CC-BY 23,506). Counts below are
licence-clean clips carrying the label — an **upper bound**, before
Tier-A family purity, duration/isolation screens, burned-ID/uploader
exclusion, uploader caps, and any check that the clip is an isolated
event rather than a performance/scene. Music labels carry ontology
ancestors (Music/Musical_instrument/…), so "few labels" does not
measure isolation for instruments.

| Production cell | FSD50K label(s) | CC-clean clips / uploaders | Supply reading |
|---|---|---|---|
| strike × wood | Knock; Wood | 335/162; 388/197 | plausible; body truth label-thin (door≠proven wood) |
| strike × membrane | Drum (Snare 836, Bass 282) | 1,313/253 | plausible count; clips are kits/loops, isolation unproven |
| strike × metal | Bell 981/406, Cymbal 819/136, Gong 254/60, Chime 190/105 | — | plausible; **no "Metal" label exists** — body inferred from instrument |
| strike × string | Piano | 725/141 | plausible count; performances, many notes/clip |
| pluck × string (not in taxonomy) | Guitar | 1,807/290 | abundant but action missing (§2) |
| vocalize × vocal tract | Speech 1,890/529, Singing 491/184, Bark 246/164, Bird 789/369 | — | strongest supply; bark thinnest after burned exclusion (prior probe: 67 left) |
| drip/splash × liquid | Drip 286/162, Splash 470/197, Rain 621/336 | — | plausible for drip/splash; rain is many-event |
| blow × metal/tube | Trumpet 623/**30 uploaders**, Harmonica 198/35, Wind-instrument family 2,653 labelled | — | count OK, uploader concentration + performance clips; no Flute/Saxophone label |
| scrape × any | **no Scrape label**; Scratching (DJ technique) 281/56 is a different action | — | **gap: no real-stem family** |
| roll × metal | Train 323/163, Rail transport 574/235; **no Rolling label** | — | **gap: only train, which the card puts in unidentifiable** |
| other/electronic (unidentifiable) | Engine 1,192/553; synth pad via BSD (pool had 48) | — | ample for the UNKNOWN stratum |

Structural supply limits (all OBSERVED from metadata shape):
no body-instance ID, no room ID, no excitation-token ID in FSD50K —
the card's leakage splits (token/instance/room/engine) can only be
proxied by uploader for real stems, which must be stated as a bound.
Already-local audio: texture acquisition holds 974 files (897 FSD50K,
49 BSD35k-CS, 4 BSD10k, 24 burned) / 721 pool records, all CC0/CC-BY
per `ATTRIBUTION.md` — but burned/seen, texture-labelled, not
production-labelled: dev/sensor-check use at most, never confirm.
ESC-50 csv is present locally but burned excerpts are fingerprint
comparison only per attribution file; not supply.

### 3b. Synthetic + alt-synthesis feasibility (INFERRED)

- **Synthetic known-answer: feasible at scale.** Modal/physical
  synthesis covers strike×{wood,metal,membrane,string} and drip with
  exact decay/Q + modal ground truth (the only place those bars can
  be scored, per card). Scrape/blow/vocalize need noise/periodic
  excitation through a resonator/source-filter — CFAR's generator
  already proves the pattern locally (additive harmonic voice/pad/
  tonal, membrane percussive, plus alt-synthesis filtered-saw voice,
  FM tonal, detuned-saw pad; channel strata reverb/EQ/codec/gain).
  Roll = periodic transient train + noise, synthesisable; its real
  counterpart is the gap, not the synthetic.
- **Alt-synthesis (recorded excitation × measured IR): feasible in
  principle, material NOT in hand.** Bounded local check found no
  measured-IR library in cfar-ledger / texture-manifest /
  connections-clean ministries (UNKNOWN beyond those dirs). It needs
  either licence-clean IR acquisition (download authorization not in
  this audit's scope), owner measurement (burden/equipment), or IRs
  extracted from real strikes (deconvolution is ill-posed and bakes
  in the room — exactly the card's "room imitates body" risk; if
  used, room must be a split variable, not hidden). Recorded
  excitation tokens (hammer/fingertip/bow-noise/breath) are a second
  supply need with the same licence question. Until one route is
  ruled, alt-synthesis is a plan, not supply; a second modal model
  does **not** satisfy the card's different-principle requirement.

### 3c. N needed (arithmetic from card bars)

Card: ≥130/action and /body, ≥200 unseen-combination, per stage
(0a develop / 0b confirm, same bars, independent material).
6 identifiable actions × 130 = 780; 7 bodies × 130 = 910 →
**≥910 isolated identifiable clips per stage** if perfectly balanced
(unseen ≥200 can be a designed subset of these), **≥1,820 across
0a+0b**, before: 2–3-event mixes (own denominator; per-event floors
imply a similar order, ~hundreds/stage), unidentifiable stratum,
sham/silence-wash (≥10 min), and paired invariance variants (same
clips, no new N). Counting other/UNKNOWN as scored classes raises
the floor to ~1,040/stage. Amendments from §2 (pluck, plastic/glass)
raise it further (~+130/action or /body each). Against §3a: synthetic
can meet this; real stems demonstrably cannot for scrape/roll, and
are unproven (isolation + instance splits) for most other cells —
so the manifest must predeclare per-cell real N and let thin cells
land NOT ESTABLISHED / SYNTHETIC-ONLY, exactly as the card's verdict
set allows. Joint all-pass ≥50% bootstrap on dev remains required;
with this many floors it, not any single bar, sizes the design.

## 4. Existing TinyTunes measurements reusable as sensors

Reusable = measurement code exists; none of it is production truth,
and texture naming (FAIL 28/160) must not be reused as a label source.

| Production need | Existing measurement (OBSERVED in code) | Bound |
|---|---|---|
| Event segmentation, count, density | CFAR ledger events/streams, OS-CFAR alarms, transient detector, residual events (`cfar-ledger/cfar_ledger/ledger.py`); rhythm onsets (`ministries/rhythm.py`) | CFAR dev FAIL kept; dense-scene weakness is the known risk, mixes bar will test it |
| Excitation: transient vs periodic vs noise | HPSS holding/hitting split (`split.py`, `texture.py` separation), peakiness/flatness (`peakiness.py`), periodicity track + phase coherence (cfar `ministries.py`, `ledger.py`) | whole-clip texture versions failed; per-event use is new |
| Body modes: string/metal/wood resonance | partials top-128 + residual (`partials.py`), harmonic lattice (`lattice.py`), melody pitch track (`melody.py`), fingerprint H1–H10 (`evidence.py`) | no modal damping/Q estimator exists — decay/Q bar needs a new sensor |
| Vocal tract: formants, syllable nuclei | CFAR formant track/fit, LPC formant sequence, nucleus candidates (`cfar_ledger/ministries.py`); connections formant field | voice-vs-pad separation unproven; linguistics dependency stands |
| Spectral shape per event | picture rows 64 log bins, bands (Butterworth bass/mid/treble), per-band slice energies (31.25 ms), stereo width/centroid | picture is 0.25 s grain — too coarse alone for attack/decay; slice plane is the finer sensor |
| Attack/decay envelope | ledger window features incl. onset width fields; structure sections/dynamic range | no fitted decay-time/Q measurement; attack-time classification unbuilt |
| UNKNOWN/confidence discipline | confidence ministry, discards/UNKNOWN reasons, proof_state, connections grade law (measured vs estimated) | producer confidence uncalibrated (standing bound) |
| Baselines + scoring | CFAR baselines (cascades, onsets+lattice), metrics (Wilson CI, bootstrap, event matching) | card's log-mel classifier baseline does not exist yet — new build |
| Synthesis/channel/sham machinery | CFAR generator + alt-synthesis + channel strata (reverb/EQ/codec/gain), dataset builder | families are voice/pad/tonal/percussive, not action×body cells — generator extension, not reuse as-is |
| Decoders | own WAV/FLAC/MP3/AAC+MP4 ministries | codec-invariance variants can reuse codec roundtrip in generator |

Missing sensors (new work if card proceeds): per-event decay/Q and
modal-frequency/damping estimation; scrape/roll texture periodicity
at event grain; body-material discrimination features beyond
instrument-family evidence templates (`evidence.py` scores are
resemblance, not material truth); log-mel baseline.

## 5. Bounds and what this audit does not establish

- Coverage % are classification audits (INFERRED rubric above), not
  measurements of any built organ; a different rubric moves them —
  the rubric is stated so the owner can rule on it.
- FSD50K counts are metadata upper bounds; isolation, duration,
  privacy, and burned-overlap attrition are unmeasured for production
  cells (prior texture/bark probes showed heavy attrition).
- No download, acquisition, or licence ruling was made; CC-BY
  attribution duties (per-clip, as in existing ATTRIBUTION.md) apply
  to any future pool. BSD35k-CS/BSD10k pad supply exists locally
  (42+2 pool clips) for the electronic stratum only.
- Proof stays tuned-on-known / calibrated-on-fixtures; texture FAIL
  28/160 and CFAR dev FAIL stand; published v0.28.2.0 unchanged;
  CORA waits. Shadow only; no gate entry.

## Recommendation (for owner ruling, not acted on)

1. Name it a **partial ear** in the card now (50% owner / 37% pool
   full-fit), or amend taxonomy first (pluck/bow; plastic/glass/hands;
   flow/many-drip rule) and re-audit — do not freeze bars on the
   current vocabulary while implying general coverage.
2. Predeclare material verdicts per cell: synthetic full-scale;
   real stems only where supply is shown (vocalize, strike, drip),
   scrape/roll real = NOT ESTABLISHED unless a supply route is ruled;
   alt-synthesis blocked on an IR/excitation supply ruling.
3. Manifest N from §3c (≥910 isolated/stage + mixes + strata) with
   joint-pass bootstrap before freeze, per card.
