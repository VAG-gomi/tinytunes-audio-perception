# TinyTunes Output-Fields Sub-Card — connections/v1 fields 1–6

**Status:** v3 AMENDED (owner ruling: looser for completeness; §12 overrides §5/§9/§11 size-runtime-memory caps where they conflict; stress test 42/60, M1–M10 + S1–S5 in §11). DRAFT for owner confirmation. Card only — no code,
no repo edit, no commit, no release authorized by this card.
**Parent:** DISPLACEMENT-PROTOTYPE-TASK-CARD.md v8 §2D fields 1–6
(SHA-256 `6b2e10bd…`). Parent bars unchanged; this sub-card only
specifies how TinyTunes would emit the fields the sub-tool consumes.
**Baseline:** repo HEAD `fdf622f` (v0.28.2.0 published) with local
uncommitted FIX3 working tree (modified naming/evidence/Rust +
5 untracked). Implementation, if confirmed, starts from a declared
baseline snapshot; FIX3 state is never silently absorbed.

## 0. Modder v4 task card + three-ways check

- Target: TinyTunes repo output layer (Python ministries + Rust core).
- Requested behavior: emit six versioned connection fields so the
  displacement sub-tool reads TinyTunes outputs, never raw audio.
- Must remain unchanged: every existing JSON field byte-identical
  when connections are off; naming labels/confidence; proof_state
  semantics; NPC refusal of original audio; decoders.
- Risk: medium (additive output, but size/runtime/parity surface).
- Rollback: connections behind opt-in flag; revert = flag off /
  one commit; old JSON remains valid throughout.

**Meta-cognition.** Assumption: ministries already compute most of
this internally and only export is missing. Not received: whether
fingerprint/lattice/split internals retain per-frame values or only
summaries (fingerprint formant is one static peak today; lattice
assigned_fraction is file-mean; split emits WAVs). What would change
my mind: stage-0 audit showing per-frame retention needs new
measurement, not export — then scope re-carded, not smuggled.
Check: measurement ≠ export; card separates the two per field.

**Paradoxical-cognitive.** Truth A: sub-tool must not re-measure
raw audio (owner architecture correction). Truth B: fields don't
exist, so somebody must measure them inside TinyTunes. Mechanism
holding both: TinyTunes ministries measure/export; sub-tool only
consumes; the boundary is the JSON schema, audited at stage 0.
Missing info that dissolves it: per-field producer audit.

**Asymmetry.** Stored today: summaries (means, static peaks, WAV
paths). Discarded: per-frame trajectories — exactly the movement
the mouse idea needs. Judge asymmetry: candidate producer emitting
fields vs comparators A/B not emitting them could advantage the
candidate; therefore field presence is declared per producer in
parent manifest and absent = UNKNOWN ceiling, never candidate-only
evidence counted as comparator failure. Check: size asymmetry —
split_spectra + picture_phase dominate bytes; they carry explicit
size caps (§5).

## 1. Scope

In: six fields under one additive top-level key `connections`
(schema `tinytunes.connections/v1`), opt-in flag `--connections`
(Python CLI + Rust CLI + API parameter), UNKNOWN/coverage rules,
parity, tests/fixtures, size/runtime caps.
Out: naming changes, new ministries beyond export shims, learned
models, real-arm material, release/version bump (§8 separate gate),
sub-tool consumption logic (parent card), fields 7–9 (parent card).

## 2. Common schema rules

Every field object: `{schema:"tinytunes.connections/v1", t0_sec,
frame_sec, frames, coverage, unknown_spans:[{start_sec,end_sec,
reason}], ...}`. Rules:

- null = UNKNOWN, never zero; no interpolation; tail partial frame
  flagged in unknown_spans with reason `tail`.
- coverage = known frames / total frames, rounded 4 dp.
- Alignment: frame k covers `[t0 + k·frame_sec, t0+(k+1)·frame_sec)`;
  0.05 s fields aggregate to master 0.25 s window by declared rule
  per field (median unless stated); no resampling inventing movement.
- Duration disagreement vs picture >0.25 s = hard error, field
  emitted as `{error:"duration_mismatch"}` and coverage 0.
- Numbers rounded: Hz 1 dp, dB 2 dp, ratios/correlations 4 dp,
  phase 4 dp. Rounding is part of parity (§6).
- Silence/short/clipped inputs produce UNKNOWN spans with reasons
  (`silence`, `too_short`, `clipped`, `mono`, `decoder_fallback`),
  never fabricated values.
- proof_state: connections carry `producer` (version/commit/flag)
  and per-field `grade` (measured/proxy/unknown); emitting a field
  never upgrades proof_state or naming confidence.

## 3. Fields — exact schemas and ministry ownership

### 3.1 `formant_track` — fingerprint ministry (+measure if present)
`{frame_sec:0.05, peaks_hz[T][3] (float|null), strength[T][3]
(0..1|null), coverage}`. K fixed 3, null-padded, peaks sorted by
strength desc then Hz asc. Source: per-frame spectral-envelope peaks
in 200–4000 Hz from the same frames fingerprint uses; static
`formant_peak_hz` unchanged. UNKNOWN frame: no peak strength ≥
declared floor θ_formant (frozen in implementation manifest).
Jurisdiction (parent): voice-glide vs static-hum/machine.

### 3.2 `independence` — new export shim over partials/lattice
`{frame_sec:0.25, clusters[T] (int 0..8|null),
cluster_energy_share[T][8] (float|null, null-padded, sums ≤1),
decorrelation[T] (-1..1|null), birth_death_sync[T] (0..1|null),
grade:"measured"|"proxy", coverage}`. Algorithm frozen before
implementation in manifest: cluster definition from partial tracks
(frequency-ratio + onset-sync grouping), decorrelation = mean
pairwise envelope correlation of top clusters, sync = fraction of
cluster births/deaths co-occurring within 50 ms. If partials absent
(Tier A only run) grade=proxy from picture bands and parent ceiling
applies. Cap clusters at 8; overflow merged into smallest share,
declared. Jurisdiction: layered/mixed/single-dense/bark veto input.

### 3.3 `lattice_track` — lattice ministry
`{frame_sec:0.05, f0_hz[T][2] (float|null),
assigned_fraction[T][3], layer_energy_share[T][3],
identity_continuity[T] (0..1|null), coverage}`. Per-frame values
behind today's file-mean summary; f0 pair = top-2 lattice layers,
null when layer score below declared floor. identity_continuity =
fraction of partial energy retaining layer identity vs previous
frame; first frame null. Summary field unchanged.

### 3.4 `split_spectra` — split ministry + picture bins
`{frame_sec:0.25, holding_db[W][64], hitting_db[W][64],
holding_fraction[W] (0..1|null), coverage}` aligned to picture
bin frequencies (export bin Hz list once in field header).
Derived from HPSS masks already computed in split ministry,
aggregated to picture windows; WAV export unchanged and optional.
Silent window: holding_fraction null, dB rows at declared floor
value with unknown_span reason `silence` (floor ≠ measurement).

### 3.5 `picture_phase` — picture ministry (option b) / Tier B (a)
`{frame_sec:0.25, phase_rad[W][64] (float|null, wrapped (−π,π]),
coherence[W][64] (0..1), coverage}`. Phase of picture-bin
coefficients; coherence = magnitude-weighted phase consistency
within window. Consumer computes velocity only where coherence ≥
θ_phase (parent manifest). No unwrapping in export; wrap rule
declared so velocity computation is deterministic. 85.18% phase
bound vs 99% picture bar unchanged; field never claims phase truth
beyond coherence grade.

### 3.6 `stereo_fine` — stereo ministry
`{frame_sec:0.25, balance[W] (-1..1|null), correlation[W]
(-1..1|null), width_side_share[W] (0..1|null),
lr_track_asymmetry[W] (float|null), coverage}`. Same estimators as
today's 5 s stereo fields at 0.25 s; 5 s fields unchanged.
lr_track_asymmetry = difference of L/R onset-envelope rates,
declared formula in manifest. Mono input: all null, coverage 0,
reason `mono` — never centred-zero. Stereo-cancellation discard
propagates as unknown_reason on mono-derived fields.

## 4. Ministries touched (implementation, if confirmed)

Python: `ministries/fingerprint.py`, `lattice.py`, `split.py`,
`stereo.py`, `picture.py`, new `ministries/connections.py` (schema
assembly/validation only, no measurement), coordinator/core wiring,
`evidence.py`/`proof_state.py` (producer/grade labelling only),
CLI flag, API parameter, eye page optional (not required).
Rust: `rust/tinytunes-core/src/lib.rs` (+ step modules as needed)
parity implementations or declared asymmetry (§6).
App/TS: type definitions additive; UI display optional, separate.
Tests: new `tests/test_connections.py` + Rust tests; fixtures §7.
Docs: `docs/connections-schema.md` single-source schema.
Not touched: decoders, naming routes/labels, NPC, ml_export
(.ttml unchanged; connections are JSON-only in v1).

## 5. Size / runtime caps

Estimated JSON size (rounded numbers): formant ~0.7 KB/s,
independence ~0.3, lattice ~1.4, split ~3.6, phase ~3.6,
stereo ~0.2 → ~9.8 KB/s; 470 s song ≈ 4.6 MB additive.
Caps (implementation manifest declares measured values):
- Connections off: zero size/runtime change (byte-identical JSON).
- On: runtime ≤ +50% vs same-file baseline per field set, measured
  on Kun 30 s + Weight 30 s + synthetic suite; split/phase reuse
  existing FFT/masks — recomputing a second STFT is a defect.
- Size: ≤20 KB/s total at declared rounding; completeness has
  priority — no truncation ever; exceeding cap = stop-and-report,
  whole-field omission only beyond cap with declared reason (§12).
- Memory: streaming per frame; no whole-file complex spectrogram
  retention beyond existing ministries' footprint +20%.

## 6. Python/Rust parity + backward compatibility

- Parity: exact equality after declared rounding on fixture suite
  for deterministic fields (stereo_fine, split_spectra,
  picture_phase, lattice_track, formant_track). independence:
  exact if algorithm is deterministic arithmetic; any float-order
  divergence must be declared asymmetry with tolerance ≤1e-3 on
  ratios and identical clusters/grade, recorded in proof metadata —
  silent asymmetry is a defect.
- Backward compat: additive key only; `--connections` off by
  default in v1; existing consumers ignoring unknown keys unaffected;
  strict-schema consumers get schema version string to gate on.
  No existing field renamed, retyped, or re-rounded.
- Candidate/comparator fairness: parent manifest declares per
  producer which fields exist; this sub-card does not retro-fit
  published A or frozen FIX3 B.

## 7. Tests / fixtures (known-answer, synthetic)

Per field positive/negative/boundary:
- formant: moving-formant glide (peak trajectory follows truth
  ±10%), static hum (velocity ~0), silence (all null), octave trap.
- independence: two independent trains (clusters=2, low sync),
  single dense body (clusters=1), bark-like one-body (no veto-grade
  independence), silence null.
- lattice: two-f0 mixture, single f0 (second null), noise (low
  assigned_fraction, continuity null/low).
- split: sustained pad (holding high), click train (hitting high),
  silence null fraction, bin alignment vs picture rows.
- phase: coherent chirp (coherence high, velocity sign correct),
  white noise (coherence low → consumer UNKNOWN), wrap boundary.
- stereo: hard pan L/R, centred mono-as-stereo (balance ~0,
  correlation ~1), true mono (all null), out-of-phase.
Cross-cutting: coverage arithmetic, unknown_spans reasons,
duration-mismatch hard error, rounding/parity suite, connections-off
byte-identical regression (Kun/Weight 30 s), size/runtime caps,
schema validator rejects malformed field objects.

## 8. Version / release gate (separate)

This card authorizes nothing released. If implemented and verified:
version bump, changelog, zip+SHA release (no APK asset per owner
ruling), CI green, local=remote verification — each needs its own
owner ruling naming version. Proof label stays `tuned-on-known`;
emitting fields earns no blind/real/CORA claim.

## 9. Acceptance bars (implementation)

1. All six fields schema-valid on fixture suite; UNKNOWN rules exact.
2. Connections-off JSON byte-identical to baseline on regression set.
3. Parity exact (or declared independence asymmetry within tolerance).
4. Size ≤20 KB/s, runtime ≤+50% aggregate (single field >+30%
   returns for re-card), memory ≤+20% — actuals measured/reported
   per field and total, never only cap compliance.
5. Existing Python/Rust suites green, no test weakened.
6. Stage-0 audit table (parent §6) fillable from emitted metadata.
Any bar missed = FAIL as written; fields may ship individually only
if owner rules partial scope — no silent partial claim.

## 10. Owner decisions before implementation

1. Confirm sub-card scope (all six fields, opt-in flag).
2. Baseline: implement on published `fdf622f` clean tree or on
   local FIX3 tree (declared, snapshot first)?
3. Rust parity exact for all six, or declared asymmetry allowed
   for independence only?
4. Release after verification, or workspace-only until parent
   prototype verdict?


## 11. Amendments v2 (stress-test must/should-changes, normative)

- **M1 Algorithm freeze:** independence clustering/decorrelation/
  sync/grade thresholds, θ_formant, lattice f0 floor, coherence
  estimator, lr_track_asymmetry formula — numeric spec hashed in
  implementation manifest BEFORE code; changing any = re-card.
  Independence is new measurement, labelled as such, not "export".
- **M2 Exact shapes:** error objects still carry
  `{schema, frames:0, coverage:0, unknown_spans, error}`; bin Hz
  header is `bin_hz[64]` in split_spectra/picture_phase; validator
  generated from docs/connections-schema.md spec (S5).
- **M3 Phase:** coherence = |mean unit phasors weighted by bin
  magnitude| within window, null below declared magnitude floor;
  fixture loud-static + quiet-chirp must not produce coherent
  velocity on quiet bins.
- **M4 Silence rows null:** split_spectra silent windows emit null
  dB rows (not floor values); floor declared in header only.
- **M5 Size enforcement:** per-field sub-flags
  (`--connections=formant,independence,lattice,split,phase,stereo`
  or `all`); cap breach beyond 20 KB/s ⇒ whole field omitted with
  `unknown_reason:"size_cap"`, coverage 0; never truncated frames;
  completeness priority (§12).
  App/API payload limit declared in manifest.
- **M6 Parity boundary rule:** exact after rounding, except values
  within 0.5 ulp of a rounding boundary; boundary flips counted,
  ≤0.1% of values per field else FAIL; independence clusters/grade
  identical, ratios ≤1e-3.
- **M7 Baseline:** default clean branch from `fdf622f`; implementing
  on FIX3 tree only with full-tree snapshot hash (tracked diff + all
  untracked) declared as producer identity.
- **M8 Producer identity** includes flag state and field subset;
  stage-0 audit records it per producer (candidate/comparators).
- **M9 Partial ship** = new owner scope ruling + parent-card
  amendment bounding missing connections; never implementer choice.
  Acceptance bar 1 stands for full scope.
- **M10 Per-field runtime** table required; any single field
  >+30% runtime alone returns for re-card, aggregate ≤+50% stands.
- **S1** unknown_spans sorted, non-overlapping, adjacent same-reason
  merged; validator tests it.
- **S2** Partial tail frame emitted with nulls + `tail` span and
  counted in frames/coverage denominator.
- **S3** Formant peaks tracked across frames by nearest-Hz identity
  before strength sort within frame; crossing-formant fixture;
  identity swap rate reported.
- **S4** stereo_fine null below declared energy floor, reason
  `low_energy`; balance noise never emitted as movement.

## 12. Amendment v3 — owner ruling: looser for completeness (normative)

- Size cap **20 KB/s** total at declared rounding (was 12).
- Runtime **≤+50% aggregate** vs same-file baseline (was +25%);
  any single field **>+30%** alone returns for re-card (was +15%).
- Memory **≤+20%** beyond existing ministries' footprint (was +10%).
- **Completeness priority:** within caps, emit complete fields at
  declared frame rates/rounding; never truncate frames, thin
  sampling, coarsen rounding, or drop sub-values to fit a tighter
  budget. Whole-field omission only when the 20 KB/s cap would be
  exceeded, with `unknown_reason:"size_cap"`, coverage 0, and the
  omitted field named in the report — never silent, never partial.
- **Report actuals:** measured size KB/s, runtime %, memory % per
  field and total on Kun 30 s + Weight 30 s + synthetic suite,
  alongside caps; cap compliance alone is not the report.
- Connections-off byte-identical bar unchanged. All other v2
  amendments stand.
