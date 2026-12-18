# TinyTunes L3 Displacement Layer — design

Owner choice 2026-12-16: design displacement layer from blueprint.
Design only. No code, no repo change, no tuning, no test run.

Basis: `CONNECTION-BLUEPRINT.md` / `connection-blueprint.json`
(repo HEAD `fdf622f` v0.28.2.0 published; local uncommitted FIX3
distinguished), and the actual ministry code/output schemas read
2026-12-16: `audio_perception.py`, `ministries/{core,picture,
peakiness,bands,melody,rhythm,texture,structure,split,partials,
partials_data,lattice,stereo,fingerprint,naming,measure,evidence,
confidence,proof_state,discards,decoder,eye,ml_export}.py`,
`tinytunes_npc.py`, `docs/ml-format.md`, `stack/DIAGNOSIS-CARD.md`.

## 0. The idea in one paragraph

Real mouse: desk → many snapshots → **what moved** → voice recovered.
TinyTunes has no desk; it has **pictures**. L2 already takes the
snapshots (picture rows, melody frames, partial peaks, slice RMS).
Nobody computes what moved between them. L3 displacement is that
missing connection: a sub-tool that **treats TinyTunes as another
tool**, reads only TinyTunes outputs (analysis JSON, `.ttp`,
`.ttml`, naming/evidence fields), and emits a movement trace —
appearance, disappearance, frequency shift, amplitude velocity,
partial-track motion, bed shake, onset displacement, formant-proxy
movement, independence movement, stereo movement — each with
uncertainty or explicit UNKNOWN. It never re-measures raw audio
and never copies a ministry outside TinyTunes; that copying is the
named failure cause of the external stack (162/832 vs weighted
196/832, real 3/17 vs 9/17; diagnosis card). L3 feeds L4 symbolic
story, is checked by L5 NPC reconstruction consistency, and is
judged by fresh material and the owner ear. Identity and words
stay UNKNOWN.

## 1. Laws (non-negotiable, from owner correction + diagnosis)

1. **Sub-tool, not copy.** Input is TinyTunes output only. If a
   needed trace is not in any output, L3 reports the missing
   connection and proposes a new TinyTunes output field; it does
   not recompute it from samples. (Exception that is not copying:
   running TinyTunes itself on NPC-rebuilt audio, §9 — the tool
   measures, L3 only compares traces.)
2. **Missing = UNKNOWN, never zero.** Absent field, null pitch,
   silent window, unrun ministry: coverage mask says so. A zero
   displacement and an unmeasured displacement are different facts.
3. **Required evidence gates, common evidence does not compensate.**
   Diagnosis lesson: weighted-average accounting let saturated
   common atoms (bed/sustain/pitched) replace absent defining
   atoms. L3 channels therefore carry *defining* vs *common*
   labels, and L4 (§8) must gate on defining channels.
4. **Jurisdiction before competition.** Each displacement channel
   declares where it may speak and abstains elsewhere. No global
   soup, no specialist boosts over all stories.
5. **Shared-sensor evidence counted once.** Picture-derived fields
   (timbre, separation, peakiness, bands) are one sensor family;
   agreement among them is not independent confirmation.
6. **Surface is reported, not subtracted by invention.** The desk
   estimate (§6) bounds interpretation; it never fabricates a
   cleaned trace. Hallucination signature (score up, consistency
   down) kills a channel.
7. **Nothing thrown away.** Every blueprint component keeps its
   role; L3 adds a layer, removes nothing. Removal only by fresh
   admission/ablation evidence or owner ruling.
8. **Proof ceiling inherited.** Displacement numbers are
   `measured`-from-TinyTunes-outputs at best; any story/name built
   on them stays `tuned-on-known` until a fresh blind protocol
   passes. Confidence is `calibrated-on-fixtures` until then.

## 2. Inputs — exact fields, time bases, availability

All field names below are as emitted by current code. Two input
tiers: **Tier A** analysis JSON alone (always available);
**Tier B** JSON + `.ttp` and/or `.ttml` (partial tracks; richer).
L3 must run on Tier A and degrade honestly, naming what Tier B
would add. Published vs local: naming/evidence/measure fields are
local uncommitted FIX3; L3 records which version produced its
input (`input_provenance`, §7) and never silently mixes versions.

### 2.1 Tier A — analysis JSON (`tinytunes.audio-perception/v1`)

| Field | Shape / time base | Displacement use |
|---|---|---|
| `source.duration_sec`, `source.sample_rate_hz` (16000), `source.channels` (1) | scalars | master clock length |
| `source.decoder`, `source.discards`, `source.decoder_report` | decoder id (`tinytunes-wav/flac/mp3/aac`, `ffmpeg`), discard entries `{kind, detail}` | surface/desk estimate (§6) |
| `timeline[]` | one frame / 0.25 s window (final partial window shorter): `start_sec`, `end_sec`, `rms_db`, `bands{bass,mid,treble}` shares, `onset` bool, `slice_rms_db[8]` (31.25 ms slices), `energy` section label | amplitude velocity, bed shake, onset displacement, band motion |
| `picture.frequencies_hz[64]` | log-spaced 50–8000 Hz, ~1 bin/semitone | snapshot coordinates |
| `picture.windows_db[W][64]` | dBFS per bin per 0.25 s window, floor −140, rounded 0.1 dB | **primary snapshots**: appearance/disappearance, optical-flow shift, velocity |
| `peakiness.windows[W][64]`, `peakiness.peak_position_windows[W][64]` | peak/median ratio; peak position −1..1 inside bin | inside-bin movement the picture discards; tonal-vs-noise motion |
| `melody.frame_sec` (0.05), `melody.pitch_hz[F]` (null = no pitch), `melody.source[F]` (`yin/ac/interp/none`), `melody.contested[F]` | 50 ms frames, 5 per picture window; centre-aligned 4096 lattice frame | pitch trajectory displacement; contested = rival-line evidence |
| `beats_sec[]`, `summary.estimated_tempo_bpm` (nullable), `summary.onset_count` | event times (31.25 ms slice resolution) | onset displacement, cycle stability |
| `separation.harmonic_fraction[W]`, `overall_harmonic_fraction` | per window, from picture medians | holding↔hitting movement |
| `timbre.centroid_hz[W]`, `flatness[W]`, `rolloff_hz[W]` (null when silent) | per window, from picture | brightness/tonality velocity |
| `sections[]` (`start_sec,end_sec,label,section_basis,naming_story,story`), `arc[]` (`mean_rms_db,peak_rms_db,bands,onset_count,change_db,bass_change,…`) | loudness sections | long-scale movement; section-boundary displacement |
| `unknowns[]`, `unknowns_timeline[]` | topic/what/evidence per span | inherited UNKNOWNs L3 must not override |
| `confidence{field:{confidence,level,basis,proof_state}}` | per-field | input quality weighting, stated not hidden |
| `naming` (optional): `name`, `evidence`, `unknown`, `confidence`, `features{…}`, `timeline{window_sec:5.0, windows[], segments[]}` | whole-file features + 5 s naming windows | comparator + bed/quiet scalars: `features.quiet_fraction`, `bed_level_db`, `onset_rate_per_sec`, `onset_regularity`, `pitch_movement_cents`, `vt_*` voice terms |
| `instrument_evidence`, `voice_presence` (optional) | families/scores, presence score, `fingerprint{formant_peak_hz,harmonics_rel,…}`, `naming_features` | static formant/body snapshot; story interface only |
| `fingerprint` (optional) | `pitch_hz`, `pitch_movement_cents_std`, `harmonics_rel[10]`, `odd_even_power_ratio`, `formant_peak_hz` (300–3500 Hz) | static body; **not a track** (gap, §5.8) |
| `stereo` (optional): `windows[]` per 5 s: `balance`, `correlation`, `width_side_share`, `treble_4_8k_share`, `above_8k_share`, `above_12k_share`, `centroid_full_hz`; `summary` medians | 5 s windows, 44.1 kHz | coarse stereo movement (§5.10) |
| `split` / `partials` / `lattice` (optional) | summary scalars + WAV paths only (`holding_energy_fraction`, `mean_partials`, `partial_energy_frac`, `assigned_fraction[3]`) | **summary only — layer/track data not exported** (gap, §3.3) |
| `eye` | HTML path; picture downsampled `windows_db[::2]` inside | human view; **never L3 input** (lossy copy) |

### 2.2 Tier B — stored traces

- **`.ttml`** (`docs/ml-format.md` v2): `picture_db` F16 [W,64],
  `melody_pitch_hz` [F] (0 = no pitch; contested not a tensor),
  `timeline` [W,4], `naming_label_ids` [W], `confidence`,
  `stereo` [W,4], `fingerprint_harmonics` [10]; construction:
  per frame (2048 Hann, hop 512 @44.1 kHz ≈ 11.6 ms) per channel
  top-16 peaks `partial_bin/partial_amp_q/partial_phase_q/
  partial_neigh_q`, `residual_band_q` [frames,2,24]. Metadata
  carries proof states per tensor.
- **`.ttp`** (`partials_data.py` v2): JSON header (sample_rate
  44100, n, seed, gain, per-1 s-block frame choice long
  4096/hop1024/top-128 or short 1024/hop256/top-64, peak counts)
  + zlib body: per channel/frame peak bins with complex values
  (peak−1..peak+1, quantized) and 48 residual band RMS levels.
  Decoding regenerates residual as seeded shaped noise — residual
  fine spectrum/phase is **not** stored and must not be treated
  as measured movement.

Tier B partial peaks are the closest thing to mouse camera
points: discrete bright spots on the desk, frame to frame.

### 2.3 What is *not* available (missing connections, named)

1. **Lattice layer tracks**: `lattice.py` computes per-frame
   (4096/16 kHz, hop 800 = 50 ms) top-2 harmonic lattices with
   identity continuity, but exports only layer WAVs +
   `assigned_fraction`. F0-per-frame and assignment are lost.
2. **Split layer spectra**: holding/hitting WAVs + one energy
   fraction; no per-frame layer picture.
3. **Formant track**: only static `formant_peak_hz` +
   whole-file `vt_formant`. No formant-over-time field exists.
4. **Independence over time**: no TinyTunes field; external
   symbolic sensors were real but outside the tool.
5. **Phase in picture**: magnitude dB only (phase bound 85.18%
   vs held 99% picture bar). Partial phase exists in Tier B,
   quantized 8-bit in `.ttml`.
6. **Stereo at fine time base**: 5 s windows only in JSON;
   finer only via Tier B L/R partials.
7. **Naming features over time**: whole-file scalars + 5 s
   timeline names; `quiet_fraction`/`bed_level_db` not per window.

For each, L3 design below either (a) derives a labelled proxy
from existing outputs, or (b) specifies the exact new TinyTunes
output field to request — never a copied re-measurement.

## 3. Alignment contract (time bases)

Master clock = picture window index `w`, window
`[w·0.25, (w+1)·0.25)` s, final window possibly partial
(`timeline[w].end_sec` is truth; never assume 0.25 for the tail).

| Stream | Native base | Alignment to master |
|---|---|---|
| picture / peakiness / separation / timbre / timeline | 0.25 s window `w` | identity |
| `slice_rms_db` | 8 × 31.25 ms inside window `w` | slice `s` centre `w·0.25+(s+0.5)·0.03125` |
| melody | 50 ms hop, centre-aligned 4096 frame (256 ms span) | frame `f` centre ≈ `f·0.05`; frames `5w..5w+4` belong to window `w`; span overlap declared, pitch is a centred observation not an instant |
| beats/onsets | event times, 31.25 ms resolution | assigned to containing window + slice offset |
| naming timeline / stereo | 5 s windows | coarse context only; never interpolated down to 0.25 s |
| `.ttml` partial frames | hop 512/44100 ≈ 11.61 ms, frame 2048 | frame centre `(start+1024)/44100`; aggregated per master window for story, kept native for track linking |
| `.ttp` partial frames | long hop 1024 (≈23.2 ms) or short hop 256 (≈5.8 ms), choice per 1 s block | as `.ttml`; frame-size switch is a surface event, tracks crossing a switch are marked `frame_switch` and velocity across it is UNKNOWN |
| sections/arc | variable spans | boundary events on master clock |

Rules: no interpolation invents movement; resampling is
aggregation with coverage counts (`n_observed/n_expected`);
every L3 value carries its native base and the master windows it
covers; tail partial window displacement is flagged
`partial_window` and excluded from velocity denominators it
would distort. Duration disagreement between streams
(JSON vs `.ttp` n/44100 vs `.ttml` duration_sec) > 0.25 s is a
hard input error reported, not silently trimmed.

## 4. Displacement channels — definitions

Notation: `P[w][b]` picture dB, bin centre freq `F[b]`,
peakiness `K[w][b]`, peak position `Q[w][b] ∈ [-1,1]`.
Parameters named `θ_*` are design constants to be frozen in a
manifest before any fresh test (§10); values are **not** tuned
here and no burned material may set them. Each channel emits:
value, unit, coverage, uncertainty grade
(`CONFIRMED/PROBABLE/UNCERTAIN/UNKNOWN`), jurisdiction, and
defining-vs-common label.

### 5.1 Appearance / disappearance (picture bins)
Bin state per window with hysteresis against a local floor:
floor estimate `floor[b]` = low percentile of `P[*][b]` over the
file (bed-aware, §6), active if `P[w][b] > floor[b] + θ_on` and
`P[w][b] > θ_abs` (above silence −140 and naming quiet gate
−60 dB region handled by surface flags). Events: `birth[w][b]`,
`death[w][b]` on state transitions with minimum dwell
`θ_dwell` windows (single-window flicker = `flicker`, counted
separately, not a birth). Outputs per window: birth/death counts,
birth/death energy share, longest-lived active bin runs
(sustain trace), active-bin count. Defining for: sparse events,
percussive hits, stepped tones. Common/saturated risk: bed bins
always active — births are counted **above floor**, never raw
active counts (diagnosis saturation lesson).

### 5.2 Frequency shift — optical-flow-like bin movement
Per window pair (w→w+1), estimate bulk spectral translation:
shift `δ ∈ {-2,-1,0,+1,+2}` bins maximising correlation of
linear-power rows `10^(P/10)` (floor-clipped) between
`P[w][b]` and `P[w+1][b+δ]`, restricted to bins active in either
window. Outputs: `flow_bins[w]` (best δ, refined by parabolic
interpolation → fractional bins ≈ semitones), `flow_conf[w]`
(best-vs-second correlation margin), `flow_residual[w]`
(unexplained power share after shift). Per-band flow (bass/mid/
treble bin ranges) reported separately; disagreement between
bands is itself a channel (`flow_split`). Inside-bin refinement:
`Q[w][b]` peak-position change for high-peakiness bins gives
sub-bin movement `subbin_velocity`. Defining for: swept/chirp,
stepped, pitch glide vs static pad. UNKNOWN when active power
too low or correlation margin < `θ_flow`.

### 5.3 Amplitude velocity
`vel[w][b] = P[w+1][b] − P[w][b]` dB/window; summaries:
median |vel| over active bins, attack share (bins with
vel > `θ_attack`), decay share, `rms_velocity` from
`timeline.rms_db`, slice-level attack slope from `slice_rms_db`
(max slice-to-slice rise inside window). Decay-shape channel:
after a birth/onset window, fit-free decay descriptor = windows
until bin power falls `θ_decay` dB (strike-decay vs sustain).
Defining for: percussive vs sustained, sparse, machine cycle
(repeated attack-decay). 

### 5.4 Partial-track displacement (Tier B; Tier A = UNKNOWN)
Link peaks frame-to-frame (native hop): assignment gate
`|Δcents| ≤ θ_link_cents` and amplitude ratio within
`θ_link_db`, greedy/optimal matching per channel, unmatched =
birth/death. Track outputs: lifetime, mean frequency,
`cents_velocity` (median Δcents/s), amplitude velocity,
phase-advance residual where phase stored (`.ttml`
`partial_phase_q`, `.ttp` complex values): expected advance
`2πf·hop/sr` vs measured, wrapped — a coherence/steadiness
trace, quantization uncertainty declared. Aggregates per master
window: live track count, median |cents velocity|, birth/death
rate, long-track share (≥ `θ_long` s), residual band movement
(`residual_band_q` / `.ttp` band RMS diff — labelled
*level* movement only, residual phase is regenerated noise).
Defining for: one-body vs many, voice glide, machine stability,
layered independence (§5.9). Tier A: channel UNKNOWN with
reason `no_partial_trace`, never proxied from picture peaks
(that would be copied measurement by another name — picture
bins are 1-semitone coarse; §5.2 is the honest Tier A motion).

### 5.5 Bed shake
Bed = what the desk does between events. Per window:
`bed_level[w]` = low percentile (θ_bed_pct) of `P[w][*]` over
bins and of slice RMS quiet slices; `bed_shake[w]` =
|bed_level[w+1] − bed_level[w]| plus bed spectral tilt change
(low-bin bed minus high-bin bed diff). Whole-file anchors from
naming features when present: `bed_level_db`, `quiet_fraction`
(10 ms envelope < −50 dBFS share). Channels: bed presence
(continuous vs true quiet), bed stability (room tone vs event
bed), bed-event coupling (births rising from bed vs from
silence). Defining for: sparse-in-silence vs sparse-padded vs
event-bed — the exact families the stack taxonomy won/lost on.
Absolute-level caution: quiet floor is absolute dBFS
(−50 dBFS envelope, −60 dB gates); padded/quiet recordings are
surface-flagged (§6), bed claims carry that bound.

### 5.6 Onset displacement
For each `beats_sec` event: containing window/slice, pre/post
picture change vector summary (birth count, flow, velocity,
centroid jump `timbre.centroid_hz` diff, harmonic-fraction
diff), slice attack slope, inter-onset interval and its
stability (IOI coefficient of variation over sliding spans).
Cycle channel: IOI regularity + repeated onset-displacement
signature similarity (cosine of change vectors) =
`cycle_stability` — the defining atom that fired at only 0.14
mean in the failed stack, here built from real TinyTunes onset
+ picture outputs. Defining for: machine-cycle, percussive,
rhythmic layered. Tempo null stays null; cycle evidence is
reported even when tempo is UNKNOWN, labelled as such.

### 5.7 Melody / pitch displacement
From `melody.pitch_hz/source/contested` at 50 ms: cents
velocity between consecutive non-null frames (interp frames
flagged, velocity across `none` gaps UNKNOWN), phrase
segmentation by null gaps, vibrato-band oscillation descriptor
(sign-change rate of velocity within phrase — descriptor only,
no identity claim), contested share per window, pitch-range
excursion per section. Cross-check with §5.2 flow sign
(agreement = one sensor family? No — melody lattice vs picture
Goertzel are distinct measurements of same samples; registry
marks them *correlated*, §8). Defining for: voice-like glide,
stepped melody, static hum vs moving line.

### 5.8 Formant movement (proxy + missing connection)
Available: static `fingerprint.formant_peak_hz`,
`voice_presence.formant_peak_hz`, whole-file `vt_formant`.
Proxy channel (labelled `formant_proxy`, UNCERTAIN ceiling):
per window, spectral-envelope peak of picture row smoothed over
bins within 300–3500 Hz, weighted by peakiness; movement =
peak-bin trajectory velocity + dwell. This is arithmetic on
TinyTunes picture output, allowed; it is **not** a formant
track and must not be named one. Requested TinyTunes field
(missing connection): per-frame formant candidates from the
fingerprint/measure ministries (they already compute spectra
internally at 44.1 kHz) exported as
`formant_track{frame_sec, peaks_hz[][], strength[][]}` — owner
ruling required before any repo change; until then voice-story
required evidence (§8) treats formant movement as
proxy-or-UNKNOWN. Defining (when real) for: voice vs static
hum/machine; proxy alone can never satisfy a required gate.

### 5.9 Independence movement
Question: do parts move together (one body) or separately
(many)? Tier B: cluster live partial tracks by cents-velocity
and amplitude-velocity correlation over spans; outputs
`motion_clusters`, inter-cluster velocity decorrelation,
birth/death synchrony. Tier A proxy (labelled, UNCERTAIN
ceiling): band-flow disagreement (§5.2 `flow_split`),
melody contested share, separation harmonic-fraction movement
vs onset displacement decoupling. Lattice identity continuity
would be the natural source but is not exported (§2.3) —
requested field: `lattice_track{frame_sec:0.05, f0_hz[2],
assigned_fraction[3] per frame}`. Defining for: layered vs
single bark/body (one-body-one-resonance veto input), two
bodies. Proxy alone cannot fire a veto; it can only abstain
or support.

### 5.10 Stereo movement
JSON tier: per 5 s window diffs of `balance`, `correlation`,
`width_side_share`, `above_8k_share` — coarse drift only,
labelled `stereo_coarse`. Tier B: L/R partial-track asymmetry
(track count/energy balance per master window, matched-track
balance velocity). Antiphase bound: `stereo-cancellation`
discard ⇒ mono channels UNKNOWN-content, stereo movement is
the only honest channel; naming already surfaces this and L3
inherits it. Defining for: spatial movement stories; absent
stereo input = UNKNOWN, mono is not "centred movement = 0".

### 5.11 Long-scale movement
Section-boundary displacement (arc `change_db`, band change,
picture-row distance across boundary), section-internal motion
summaries (median flow/velocity/birth rate per section),
naming-timeline segment transitions vs displacement change
agreement. Defining for: structure stories; loudness-section
basis declared (sections are loudness, not musical structure).

## 6. Surface / desk estimate

Assembled only from TinyTunes records, never from re-measurement:

- **Decoder truth**: `source.decoder`, `decoder_report.exactness`,
  discard kinds via `discards.py` bounds: `lossless`
  (wav/flac), `encoder-bandwidth` (Hz ceiling), `bitrate`,
  `joint-stereo` (mid/side share), `owned-decoder-fallback`,
  `ffmpeg-discards-unknown`, `stereo-cancellation`,
  sample-sanitisation counts.
- **Bed/quiet**: `bed_level_db`, `quiet_fraction` (naming
  features), timeline slice-RMS floor, picture floor occupancy
  (share of bins at −140).
- **Band edges**: `stereo.above_8k_share/above_12k_share`,
  naming `ultrasonic_share`, `above_core_share`, `dc_share` —
  content the 16 kHz core picture cannot see is a desk edge,
  named as bound on every picture channel.
- **Padding suspicion**: leading/trailing near-silent windows
  share + bed present only under events → `padded_suspected`
  flag with evidence, not a verdict.

Output `surface{}`: class candidates
(`lossless-clean / lossy-codec / bandwidth-limited /
joint-stereo / ffmpeg-unknown / antiphase / padded-suspected /
quiet-absolute-level`) each with evidence list and grade;
`surface_unknowns[]`. Law: surface flags **bound** channel
interpretation (e.g. flow above encoder bandwidth is UNKNOWN;
bed claims under padded-suspected are UNCERTAIN) and are
reported beside every story. No surface subtraction, no
denoised trace fabrication in L3 v1. A future classical
correction would be a separate candidate part under admission/
ablation, with the hallucination signature as kill rule.

## 7. Output schema (`tinytunes.displacement/v1`, proposed)

```json
{
  "schema_version": "tinytunes.displacement/v1",
  "input_provenance": {
    "analysis_schema": "tinytunes.audio-perception/v1",
    "tinytunes_version_or_commit": "fdf622f | local-fix3 | unknown",
    "inputs_used": ["analysis_json", "ttml", "ttp"],
    "inputs_missing": ["lattice_track", "formant_track"],
    "duration_sec": 0.0, "master_window_sec": 0.25, "windows": 0
  },
  "surface": {"classes": [], "evidence": [], "unknowns": [],
              "proof_state": "measured"},
  "channels": {
    "appearance": {"per_window": [], "events": [],
                   "coverage": 0.0, "grade": "PROBABLE",
                   "jurisdiction": ["sparse","percussive","stepped"],
                   "evidence_kind": "defining", "sensor_family": "picture"},
    "flow": {}, "velocity": {}, "partial_tracks": {},
    "bed": {}, "onset": {}, "melody_motion": {},
    "formant_proxy": {}, "independence": {}, "stereo_motion": {},
    "long_scale": {}
  },
  "unknowns": [{"topic": "", "what": "", "evidence": ""}],
  "proof_state": "measured",
  "proof_detail": "displacement arithmetic on TinyTunes outputs only; story/name proof ceiling unchanged (tuned-on-known until blind protocol passes)"
}
```

Per-window arrays align to master windows; native-resolution
event/track lists carry their own times. Every channel block
must include coverage and grade even when UNKNOWN (empty arrays
+ reason). Size discipline: per-window summaries by default;
full bin-level velocity/flow fields only behind an explicit
`--full` flag (picture already costs size; L3 must not double
it silently).

## 8. Symbolic story interface (L4 contract)

L4 reads L2+L3; L3 design fixes the accounting L4 must use,
from diagnosis lessons:

- **Story = required defining channels + permitted common
  channels + forbidden patterns.** Score is gated:
  `story_score = min over required channels of evidence`
  (or product with hard floor), never weighted average.
  Missing/UNKNOWN required channel ⇒ story abstains
  (UNKNOWN), however strong common evidence is. This directly
  repairs machine-cycle 0.376-vs-pad 0.815 collapse: pad's
  common sustain cannot outvote absent cycle evidence, and
  machine cannot win without `cycle_stability`.
- **Negative evidence priced**: forbidden displacement
  (e.g. independent motion clusters under one-body story)
  subtracts/vetoes; contradiction is named in output.
- **Complexity price**: layered/two-body stories pay for extra
  bodies; independence evidence must be positive, not
  co-occurrence.
- **Jurisdiction**: each story specialist declares channels and
  spans it may judge; outside ⇒ abstain. Arbiter order:
  jurisdiction → veto (forbidden patterns, one-body-one-
  resonance when independence is CONFIRMED-grade) → gated
  score → tie/UNKNOWN. No boosts, no global competition.
- **Sensor-family registry**: picture family (picture,
  peakiness, timbre, separation, bands, flow, appearance,
  velocity, bed-from-picture), melody family, onset/slice
  family, partial family (Tier B), stereo family, naming-
  feature family. Correlated families counted once in any
  evidence sum; registry shipped in output.
- **Calibration**: confidence fitted on sweep only, frozen,
  or withdrawn; high-confidence miss budget pre-stated (§10).
- Story output keeps TinyTunes honesty shape:
  `name/name_label INFERRED`, `evidence/evidence_label
  OBSERVED`, `unknown/unknown_label UNKNOWN`, `proof_state`.

## 9. NPC consistency interface (L5)

Trace-first check, connected this time: story must predict the
trace, and the trace must survive reconstruction.

1. NPC rebuilds from `.ttp`/JSON only (existing proof boundary;
   original audio refused).
2. TinyTunes itself analyses the rebuilt WAV (tool measures;
   L3 does not copy measurement).
3. L3 computes displacement on original outputs and on rebuilt
   outputs; `trace_distance` per channel (flow sign agreement,
   birth/death overlap, cycle stability delta, bed delta,
   track lifetime ratio Tier B).
4. Story confidence is **capped** by trace survival: channel
   that does not survive reconstruction cannot be required
   evidence at full grade. Mismatch named per channel, never
   averaged away.
5. Planted wrong-story test: a deliberately wrong story's
   predicted displacement must be demoted by trace distance at
   pre-stated rate (§10) — the consistency check that scored
   2.8% demotion in the failed stack must now be built on real
   traces or be removed by ablation.

## 10. Owner listening interface

- Eye-page companion (new page or overlay, design only):
  picture canvas + displacement arrows per window (flow
  direction/magnitude), birth/death markers, bed line,
  onset markers, section boundaries; channel grades shown,
  UNKNOWN spans hatched, never blank-as-zero.
- Listening package format continues the 8-case pattern:
  A original / B NPC reconstruction, volume 101% + limiter,
  no EQ, neutral names, sealed key; per case L3 adds a
  one-paragraph movement narration ("what moved, when, how
  sure") revealed **after** owner verdict, so ear judges
  before narration anchors.
- Owner verdict fields: what heard, one body or many,
  surface/desk effect, reconstruction loss, name in own
  words, narration agreement (agree/disagree/partial).
  Disagreements are training-grade evidence, recorded
  verbatim, bounded to the case.

## 11. Fresh test protocol (pre-registration sketch)

No test is authorized by this design; protocol for owner ruling.

- **Material**: fresh synthetic families (forbidden/legal
  neighbour pairs: machine vs pad, stepped vs swept, bark
  one-body vs layered, sparse-silence vs sparse-padded vs
  event-bed, voice-glide vs static hum, chirp vs percussive)
  generated by a spec hashed before owner seed; surfaces
  (clean / room / padded-codec / lossy) **crossed** with
  family, never confounded with slot (diagnosis lesson);
  exclusions pre-defined, counted, denominator fixed.
  Real arm: fresh corpus or owner clips under blind protocol;
  burned material excluded absolutely — corpus-blind seed 7
  draw, FIX2/FIX3 holdouts, symbolic v1/v2 sweeps, stack
  13-seed synthetic + 17 ESC-50 real clips, pilot clips.
  ESC-50 remaining classes are burned; a new corpus/rubric
  or owner material is required for real-arm claims.
- **Arms**: weighted-alone (named version: published
  v0.28.2.0 or frozen FIX3 — owner rules which), L3+L4
  Tier A, L3+L4 Tier B, each channel ablated one at a time.
- **Bars (to freeze in manifest, examples of shape)**:
  story accuracy ≥ weighted + named margin and ≥ absolute
  floor; forbidden-target and legal-neighbour sub-bars;
  UNKNOWN rate cap; zero identity claims; high-confidence
  misses ≤ named count, zero ≥0.90 misses; confidence gap
  ≥0.10; reconstruction trace-survival ≥ named % with cap
  applied; planted wrong-story demotion ≥75%, false
  demotion ≤20%; per-surface accuracy bound (no surface
  collapses); ablation: channel whose removal does not
  worsen its jurisdiction families leaves.
- **Discipline**: manifest + generator spec hashed before
  owner seed(s); multi-seed only as pre-registered robustness
  replicates, aggregate verdict, all seeds reported, worst
  named; sweep for calibration/admission, holdout scored
  once, sealed predictions before truth; no tuning between
  seeds or after scoring; deviations reported first.
- **Failure meaning**: channel failure bounds that channel;
  L3 failure with channels surviving returns parts to
  candidate; weighted stands; CORA still waits. Pass earns
  only a replacement-candidate card, not a category claim.

## 12. Placement options (keep all files)

- **Option A — sub-tool package (recommended first).**
  New package outside ministries (workspace first, repo
  `tools/displacement/` or `subtools/` only on owner ruling)
  reading JSON/`.ttp`/`.ttml` files. Pros: honours
  sub-tool law literally, zero risk to published tool,
  parity burden none, failure isolated. Cons: extra run
  step; app/APK integration later.
- **Option B — ministry inside repo.** `ministries/
  displacement.py` consuming coordinator outputs in-process,
  CLI `--displacement`, Rust port for parity. Pros: one
  command, app stages can show it. Cons: touches published
  surface, parity cost, temptation to reach into samples
  (must be contract-forbidden), only justified after
  Option A proves channels on fresh material.
- **Option C — requested output fields first.** TinyTunes
  exports `lattice_track` / `formant_track` / per-window
  bed-quiet (small ministry output additions), L3 stays
  sub-tool. Pros: closes missing connections at source.
  Cons: repo change needs its own card/tests/parity ruling.
  Recommended sequence: A now (design→manifest→fresh test),
  C fields as separate owner-ruled cards when a channel's
  proxy ceiling blocks a required gate, B only after proof.

## 13. Risks and unknowns explicit

- Picture time base 0.25 s is coarse: fast movement aliases;
  slice/melody/partial channels mitigate, bounds stated.
- Picture magnitude-only: displacement of phase invisible
  Tier A; Tier B phase quantized.
- Absolute dBFS floors: quiet/padded material bed claims
  bounded; surface flags carry this.
- Proxy ceilings: formant proxy and Tier A independence can
  support/abstain, never satisfy required gates or vetoes.
- Naming-feature inputs are local FIX3, unpublished; version
  provenance mandatory, published-input mode must work.
- `.ttp` residual is regenerated noise: residual movement
  is level-only evidence.
- Story taxonomy itself may be wrong (six stack families
  scored zero for both systems); L4 taxonomy needs owner
  ruling with listening verdicts, not silent inheritance.
- Listening package verdict still pending; displacement
  narration design should be checked against owner ear
  language before manifest freeze.

## 14. Owner decisions next

1. Placement: A sub-tool first (recommended) / B ministry /
   C output-fields first.
2. Tier scope for first test: Tier A only, or A+B arms.
3. Requested fields (`lattice_track`, `formant_track`,
   per-window bed/quiet): card now or after proxy evidence.
4. Story taxonomy: inherit families, or rebuild from
   listening verdicts first.
5. Fresh material path: synthetic spec + new real corpus /
   owner clips; seed discipline as before.
