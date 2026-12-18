# Stack fresh test — generator + real-arm spec (stage 0)

Status: SPEC ONLY. No implementation, generation, draw, download, seed, or
tuning. Manifest: `MANIFEST.json` (hash in STAGE0-REPORT.md). Design:
`../STACK-DESIGN.md` SHA-256 `cc746d6e…`.

## Synthetic arm (128 = sweep 64 + holdout 64)

- 16 families × 8, 4 slots per family per half, shape roster and duration
  multiset [6,8,10,12] s identical per family per half (manifest lists
  shapes, expected label, forbidden targets, legal neighbour, jurisdiction).
- Mechanism value uniform in the half's manifest range; secondary
  parameters uniform in the symbolic-v2 generator-spec ranges for the same
  shape unless the mechanism dimension overrides them. Ranges are disjoint
  sweep/holdout and disjoint from symbolic v2 sweep AND holdout ranges
  (asserted mechanically at stage 0), so no v2 sweep case, range, or
  unspent v2 holdout range is re-judged.
- Seed derivation: `sha256(manifest_sha256 || owner_seed || arm ||
  family || half || slot || draw_index)`. Owner seed only after final
  manifest hash approved. No seed = no generation. No redraw ever.
- Exclusions (technical only, pre-registered in manifest): clipping,
  duration mismatch, silent non-padding fixture, generator exception/NaN.
  Replacement = next draw same slot; second exclusion = miss, denominator
  kept (128/64/8/4 fixed).
- Sweep: admission tests for candidates S3/V2/V3, calibration fitting,
  ablation rehearsal. Holdout: generated and scored exactly once, no
  tuning after. Predictions, vetoes fired, tied/UNKNOWN, confidence sealed
  by hash before truth comparison each stage.
- Weighted-alone comparator runs on identical material, same acceptable
  sets, sealed the same way. Comparator identity + FIX3 amendment rule:
  manifest `weighted_comparator`.

## Real arm (17, judged separately, never averaged with synthetic)

- Source: ESC-50 remaining eligible classes — all 17 not drawn in the
  corpus-blind run, no class selection: noise-bed 3, percussive 2,
  sparse 4, voice-pitched 5, tonal-high 3, bass-rhythmic 0 (exhausted).
  Classes, strata, acceptable labels are owner-visible in the manifest.
- Draw: seeded file index uniform 0..39 per class over its sorted
  manifest; neutral names `real01..real17.wav`, order shuffled by the same
  derivation; only the 17 selected files downloaded individually after
  seed; truth sealed by hash, predictions (stack + weighted-alone) sealed
  by hash before truth opened; truth opened once.
- Licence: ESC-50 CC BY-NC (ESC-10 subset CC BY) — private testing with
  attribution only; clips never enter the MIT repo, never redistributed.
- Replacement: download failure/corrupt/short → next index same class
  (index+1 mod 40), max 3 attempts, logged, no class substitution; third
  failure = miss, denominator 17 kept.
- Scoring: strict acceptable-set match; generic mixed = miss for every
  class; zero identity claims; UNKNOWN/tied counted and capped by bar;
  per-stratum reporting with bass-rhythmic absence named.
- Honesty bound: this arm is NOT corpus-blind and NOT blind-tested (pool,
  strata, acceptable sets visible here; one clip per class; N=17). It
  earns at most the label in the manifest. Its job is paired
  stack-vs-weighted evidence on real field recordings with zero owner
  collection burden — the synthetic/real gap (85/96 vs 5/24) is exactly
  what it must not hide.

## Parts, arbiter, ablation (contract summary; manifest is normative)

- Sensors P8/P6/P4/P5 → specialists S1 weighted, S2 hard-gate router,
  S3 machine-cycle (candidate), S4 bed → vetoes V1 one-body (admitted),
  V2 bed-taxonomy, V3 trajectory (candidates) → arbiter jurisdiction →
  veto → specificity (manifest grammar weights, shared evidence once per
  correlation registry) → tied/UNKNOWN (margin 0.05) → L4 calibration →
  proof_state/explanation labelled narration.
- Budget ≤6 specialists / ≤4 vetoes (used 4/3); new part only by admission
  test + named replacement/merge.
- Admission (sweep) and ablation (holdout, per member, jurisdiction bars)
  exactly as manifest `bars`. A part failing ablation is removed/bounded
  in the verdict — a result, not a test failure. Real-arm ablation is
  descriptive only (N=17).

## Amendment v2 (2026-12-16): Placement A trace parts + Comparator B

Owner ruled: Mic-e-Mouse trace parts inside the stack (Placement A),
Comparator B frozen FIX3 code, learned inversion tier excluded from the
first test, real arm = 17 remaining ESC-50 classes. Design:
`../MICEMOUSE-DESIGN.md` SHA-256 `ac878972…`. Manifest v2 is normative.

### Comparator B snapshot

Weighted-alone runs ONLY from `comparator-b-fix3-frozen/` restored onto
base HEAD `fdf622f2e932dc28dabbce9f97eae14b2b4645d7`: `git apply
tracked.diff` (SHA-256 `d0e1cbdd…`, 6 tracked files) plus the 5 untracked
files copied preserving paths (each SHA-256 in `SNAPSHOT.json`).
Restore verified 2026-12-16 in a clean clone: diff hash, all untracked
hashes, and git status reproduced exactly. Live repo tree is never the
comparator; later edits do not move it.

### Trace stages (probationary, ≤3 beyond ministries/NPC)

- TR1 virtual surface + transfer calibration: estimate bed/room/codec/
  padding profile with uncertainty; correct trace, log corrections,
  unrecoverable bands = UNKNOWN; never names content.
- TR2 classical Wiener-style denoise against TR1 profile + hop
  correction. Deterministic only; learned tier excluded first test.
- TR3 reconstruction-gated naming: NPC rebuilds from calibrated trace
  only (refuses original); specialists name the reconstruction; winning
  name must predict the observed trace or demote to tied/UNKNOWN;
  reconstruction quality mechanically caps confidence (≤0.60 when the
  reconstruction bar is missed on that case).
- Budget unchanged: specialists 4/6, vetoes 3/4. Admission on sweep,
  ablation per stage including naming-from-original (the order itself)
  and no-consistency-check; a stage whose removal worsens nothing
  leaves. Shared evidence counted once (manifest correlation registry).

### Surfaces as test dimension (synthetic)

Same scene rendered through 3 surfaces, expected label unchanged:
slot k surface = [clean, room-coloured, padded/codec-degraded][k mod 3],
identical assignment both halves (slot 3 = clean), so shape/duration/
surface multisets match per family per half. Surface parameter ranges
(numeric draws disjoint sweep/holdout): room-coloured = one-pole tilt
−6…−3 dB at 4 kHz sweep / −12…−9 dB holdout plus bed −48…−42 dBFS
sweep / −34…−28 holdout; padded/codec = padding fraction 0.15–0.30
sweep / 0.55–0.75 holdout plus bandlimit 6.5–7.5 kHz sweep /
4.0–5.0 kHz holdout. Padded-surface rendering never changes the family
expected label; families whose mechanism is padding/bed keep their
manifest mechanism ranges as the scene parameter, surface is rendering
only. Real arm: surface unknown, TR1-estimated with uncertainty, no
surface label claimed.

### Added bars (original bars preserved unchanged)

Synthetic stack ≥ weighted+4 and ≥44/64; real ≥ weighted+3 and ≥9/17;
zero identity both arms — unchanged. Added: reconstruction band shares
within 0.05 and loudness within 0.5 dB on ≥80% synthetic holdout, with
confidence-cap behaviour scored; planted forced-wrong-name consistency
probe demotes ≥75%, false demotion ≤20%; per-surface naming reported,
room/padded-codec within 25 points of clean or surface bound named;
residue-vs-error sign reported, residue never naming evidence.
Hallucination falsification: naming improves while trace-consistency
worsens vs no-trace ablation = trace parts killed/bounded regardless of
headline score. Naming-from-original matching reconstruction naming
also falsifies the reversal.

## Amendment v3 (2026-12-16): multi-seed robustness programme

Owner: all seeds one by one in one programme; single-seed rounds delay
time. Seeds locked exact order: **3, 6, 9, 36, 39, 33, 69, 63, 66, 93,
96, 99, 1**. Manifest v3 SHA-256
`8179ba0a3db9b215a7ce421d1770bdc106572b7e80ff0fcdf258b63b766e11b3`
is normative. No draw/implementation/download yet — owner approval of
v3 hash + I1–I9 first; seed list is already given and locks on approval.

Time-saving sequence: implement once → code frozen + hashed before first
draw → all 13 sweeps generated (832) → admission (S3/V2/V3/TR1/TR2/TR3)
and L4 calibration by pre-stated rules on pooled sweeps, mechanically,
no code change → admission/calibration frozen + hashed → holdouts run
sequentially in owner seed order, 64 each, stack + frozen Comparator B +
ablations identical material, each scored once, sealed, next seed. No
tuning/code/threshold/part change between seeds. Stop only on mechanical
failure; bad score never stops; mechanical stop = incomplete/UNKNOWN,
owner ruling before resume, completed seeds burned and reported.

Derivation synthetic per seed: `sha256(manifest_v3_sha256 || seed ||
synthetic || family || half || slot || draw_index)`. Real arm ONE draw:
`sha256(manifest_v3_sha256 || "3,6,9,36,39,33,69,63,66,93,96,99,1" ||
real || class || draw_index)` — whole sequence contributes, no seed
privileged, 17 clips, v2 real bars unchanged (+3, ≥9/17, zero identity).

Aggregate bars (exact 13× translations, verdict aggregate only, all
13 per-seed results reported, worst named, none dropped/re-run/picked):
stack ≥ weighted+52 and ≥572/832; forbidden ≥286/364 (per veto group
≥39/52); legal ≥260/312; UNKNOWN/tied ≤156/832; pooled confidence gap
≥0.10, ECE ≤0.15, high-confidence misses ≤26, zero ≥0.90 and zero
identity every seed. Ablation pooled: jurisdiction worsens ≥26 (S1
≥52) or part leaves. Trace pooled: reconstruction ≥80% of 832 with cap
scored; consistency demote ≥75% / false ≤20%; per-surface within 25
points pooled or bound named; hallucination signature pooled kills
trace parts regardless headline.
