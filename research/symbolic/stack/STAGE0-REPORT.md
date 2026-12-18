# Stack stage 0 report — stopped at owner gate

Date: 2026-12-15. Design `STACK-DESIGN.md` SHA-256 `cc746d6e…` verified.
Stage 0 only: no implementation, generation, draw, download, seed, or
tuning. FIX3 (parallel) untouched; its manifest verified `f29caa1b…`.

## Files

- `MANIFEST.json` SHA-256
  `dae8dde7987f459e1fb24b28737133caf28aafa94ec157e1cdd580570f35f8f3`
- `GENERATOR-SPEC.md` SHA-256
  `517fe350991d0630f98c7af4c9051fb105444b515945c96dea8a8f30fae59979`

## Manifest summary (mechanically generated, assertions passed)

- Synthetic: 16 families × 8 = 128, sweep 64 + holdout 64, identical
  shape/duration multisets per half, forbidden-target cases 28,
  legal-neighbour 24, denominators fixed. Every mechanism range disjoint
  sweep/holdout AND disjoint from symbolic v2 sweep+holdout ranges —
  fresh material, v2 sweep burned and v2 holdout ranges not re-judged.
  Failure neighbourhoods pushed further: bark bursts 1.20–1.60 s,
  machine jitter 5.5–7.5 cents, padding 0.88–0.95, event bed −8…−4 dB,
  chirp 2.2–2.8 octaves, bass 145–180 Hz, independent rate ratio
  1.01–1.04, HF centre 7850–7950 Hz.
- Parts: sensors P8/P6/P4/P5; specialists S1 weighted (admitted),
  S2 hard-gate router (routing only), S3 machine-cycle (candidate),
  S4 bed; vetoes V1 one-body (admitted), V2 bed-taxonomy, V3 trajectory
  (candidates). Budget ≤6/≤4, used 4/3. Excluded parts named.
- Arbiter: jurisdiction → veto → specificity (grammar weights computed
  in manifest, correlation registry counts shared evidence once) →
  tied/UNKNOWN at margin 0.05 → L4 calibration. No voting soup.
- Bars pre-stated, synthetic and real separate, never averaged:
  synthetic holdout stack ≥ weighted+4 and ≥44/64, forbidden ≥22/28,
  legal ≥20/24, confidence gap ≥0.10 / ≤2 high-confidence misses / zero
  ≥0.90 / ECE ≤0.15, zero identity, UNKNOWN/tied ≤12/64; real stack
  ≥ weighted+3 and ≥9/17, zero identity, UNKNOWN/tied ≤4/17.
  Admission bars for S3/V2/V3 on sweep; ablation bar per member on
  holdout (jurisdiction worsens ≥2 cases, S1 overall ≥4) or part
  removed/bounded. Passing earns replacement-candidate card only;
  no naming claim, CORA waits.

## Real-arm feasibility (no owner burden)

- Chosen source: ESC-50 remaining eligible classes — all 17 undrawn
  classes, one seeded 5 s clip each, Muse downloads only those 17 files
  individually after seed. Owner collects nothing. Licence CC BY-NC,
  private testing, never in MIT repo.
- Honesty bound: NOT corpus-blind / NOT blind-tested. Pool, strata
  (noise 3, percussive 2, sparse 4, voice 5, tonal 3) and acceptable
  sets are owner-visible in the manifest; bass-rhythmic is exhausted
  (0/17); N=17, one clip per class, so per-part ablation is descriptive
  only and no calibration claim. Label earned at most
  `stack-real-arm-remaining-esc50`.
- Alternatives considered, not chosen: (a) new corpus (e.g. another
  labelled environmental corpus) — stronger freshness and bass coverage
  possible, but licence, label-mapping honesty, download size, and
  class-pool audit are UNKNOWN until a separate stage-0 audit; it would
  need its own rubric/manifest/seed protocol. (b) Owner clips — strongest
  truth, rejected for this test: collection burden owner already ruled
  too much at 12. Either can be a later protocol; neither is smuggled
  into this manifest.

## Comparator / FIX3 interaction — amendment mandatory before seed

Manifest names weighted comparator as uncommitted diff `c3793154…` on
HEAD `fdf622f`. At stage-0 close the repo diff already measured
`d0e1cbdd…` because FIX3 stage 2 is editing in parallel.
Therefore: if FIX3 lands or the comparator diff changes before the owner
seed — which it already has — the manifest must be amended naming the
landed commit (or final diff hash, with comparator snapshot archived),
re-hashed, and owner re-approved on the final hash before any seed.
Approving this stage-0 hash approves design/interpretations; it does
not by itself authorise a seed on a stale comparator. Neither test
tunes the other.

## Interpretations needing owner approval

I1 candidates S3/V2/V3 admission-tested from stage 0; I2 budget ≤6/≤4;
I3 real arm = 17 remaining ESC-50 classes with weaker label, new corpus
deferred; I4 one seed covers both arms (arm-separated derivation),
denominators 128 + 17 fixed.

## Gate

Owner: approve/amend manifest + I1–I4. Then, after comparator amendment
re-hash (FIX3 landed or comparator frozen/archived), owner re-approves
final hash and gives one seed. No seed = no draw, no download.

## Amendment v2 (2026-12-16) — supersedes comparator/gate above

Owner ruled Placement A (Mic-e-Mouse trace parts inside stack),
Comparator B (frozen FIX3 code), learned tier excluded first test,
real arm 17 ESC-50. Stage 0 amendment only: no implementation,
generation, draw, download, seed, tuning, or repo commit.

### Files (v2)

- `MANIFEST.json` SHA-256
  `109a68b89a9960e7fa07f327544c6d3a12565a0bd04e8a52ffca5c599527f021`
- `GENERATOR-SPEC.md` SHA-256
  `c2e3bc00f607299a8547092769e72bc9ba0a8efad6feb045667709d3ea130834`
- `comparator-b-fix3-frozen/SNAPSHOT.json` SHA-256
  `454c4d715469a482dd5be43c66185613650788b5d5b201801465b13d3b93f45f`
- `comparator-b-fix3-frozen/tracked.diff` SHA-256
  `d0e1cbdddaf9a99f0ad36806b572ac899c6478ae9902a762904853ebe0d312db`
- Design `../MICEMOUSE-DESIGN.md` SHA-256 `ac878972…`

### Comparator B frozen and restore-verified

Base HEAD `fdf622f2e932dc28dabbce9f97eae14b2b4645d7`. Tracked diff:
6 files (README.md, ministries/evidence.py, ministries/naming.py,
rust/tinytunes-core/src/dec_wav_flac.rs, rust/tinytunes-core/src/lib.rs,
rust/tinytunes-core/src/step6.rs). Untracked (path, SHA-256, bytes):
docs/naming-routing.md `24b31c72…` 13284; ministries/measure.py
`362f3243…` 18502; research/tools/naming_route_fixtures.py `ae0b9e55…`
17727; research/tools/naming_route_sweep.py `a586d675…` 4683;
tests/test_naming_routes.py `61cb53bd…` 8673. Full hashes in
SNAPSHOT.json and manifest. Verification: clean clone at base HEAD +
`git apply tracked.diff` + untracked copied preserving paths reproduced
diff SHA-256 `d0e1cbdd…`, all 5 untracked hashes, and identical git
status. Weighted-alone must run from restored snapshot, never live tree.

### Trace parts inside budget

TR1 virtual surface + transfer calibration, TR2 classical Wiener-style
denoise (learned tier excluded), TR3 reconstruction-gated naming +
trace-consistency check. ≤3 trace stages beyond ministries/NPC;
specialists 4/6 and vetoes 3/4 unchanged. Admission on sweep; ablation
per stage including naming-from-original and no-consistency; shared
evidence once. Surfaces clean / room-coloured / padded-codec as
synthetic dimension, slot-assigned identical both halves; real surface
TR1-estimated, unlabelled.

### Bars

Original preserved unchanged: synthetic stack ≥ weighted+4 and ≥44/64,
real ≥ weighted+3 and ≥9/17, zero identity both, forbidden/legal/
confidence/UNKNOWN bars as v1. Named additions only: reconstruction
band/loudness agreement ≥80% with confidence cap ≤0.60 on missed cases
(cap scored); planted wrong-name consistency demotion ≥75%, false
demotion ≤20%; per-surface within 25 points of clean or bound named;
residue sign reported, never evidence. Hallucination falsification:
score up + consistency down vs no-trace ablation kills/bounds trace
parts regardless of headline.

### Interpretations owner approves with v2 hash

I1 S3/V2/V3 admission-tested; I2 budget 4/6, 3/4 + ≤3 trace stages;
I3 real 17 ESC-50 weaker label; I4 one seed, denominators 128+17;
I5 Placement A, learned excluded; I6 Comparator B frozen snapshot is
the opponent; I7 3 surfaces slot-assigned; I8 added trace bars above,
original bars unchanged.

### Gate (v2)

Owner approves/amends manifest v2 hash `109a68b8…` + I1–I8, then gives
one seed. Seed wording: "Manifest v2 hash approved. My seed is ___.
One seed, no redraw: it draws synthetic sweep/holdout and the 17 real
clips by the hashed derivation; holdout scored once, no tuning after."
No seed = no generation, draw, or download.

## Amendment v3 (2026-12-16) — multi-seed programme, supersedes v2 gate

Owner ordered all seeds one by one in one programme because single-seed
rounds delay time. Seeds exact order: 3, 6, 9, 36, 39, 33, 69, 63, 66,
93, 96, 99, 1. Amendment only: no implementation, generation, draw,
download, or tuning yet.

- `MANIFEST.json` v3 SHA-256
  `8179ba0a3db9b215a7ce421d1770bdc106572b7e80ff0fcdf258b63b766e11b3`
- Denominators: synthetic 13×128=1664 (sweep 832 pooled admission/
  calibration, holdout 832 scored once per seed), real 17 one draw.
- Real derivation uses whole seed sequence string in the hash, so no
  single seed is privileged; real bars unchanged (+3, ≥9/17).
- Aggregate synthetic bars exact translations: margin +52, floor
  572/832, forbidden 286/364, legal 260/312, UNKNOWN ≤156/832,
  high-confidence misses ≤26, zero ≥0.90/identity. Ablation/trace bars
  pooled (≥26 jurisdiction, S1 ≥52; reconstruction ≥80%; consistency
  ≥75%/≤20%). Per-seed results all reported descriptively, worst named;
  verdict aggregate only — 13 robustness replicates, not 13 chances.
- Sequence saves time: implement once, code frozen+hashed before first
  draw, pooled sweeps, freeze admission/calibration, then holdouts
  sequentially seed by seed, no change between seeds. Stop only
  mechanical failure; bad score never stops.

### Gate (v3)

Owner approval wording: "Manifest v3 hash 8179ba0a approved with I1–I9.
Seeds locked in order 3,6,9,36,39,33,69,63,66,93,96,99,1 — all run one
by one in one programme, aggregate verdict, no picking best, no redraw."
On approval: implementation begins; no further seed asked.
