# Symbolic sound world shadow prototype — report v1

Date: 2026-12-15. Owner confirmed world bible and ordered shadow prototype.
Proposal `tinytunes-symbolic-sound-world-v0.1.md` sha256 `5a3981e9…`.

## Verdict first: FAIL falsification (a) — v1 bounded, not earned

Rules were written and hashed before per-case inspection:
`RULES-v1.md` sha256
`50d40d029cf060c97e9ce313cfa045c118dd9e84d856e80c08332497f385f2f3`.
No tuning after results, no per-case exceptions, repo/product code and
weighted namer untouched, FIX3 manifest unchanged (`f29caa1b…`).
Prototype: `symbolic.py`, tests `test_symbolic.py` (7 law tests pass),
runner `run_shadow.py`, per-case output `shadow-results.json`
(sha256 `66e7dab0…`): ranked legal stories, forbidden stories by named law,
UNKNOWN residue, confidence from consistency, zero identity claims.

The symbolic layer forbade bark→layered, but failed to forbid
washing-machine→voice, most padded-noise→sparse, and chirp→percussive.
Under the pre-stated falsification, that bounds/kills v1 as written.
It earns no naming claim and no fresh-holdout right yet. FIX3 and CORA
are unchanged.

## Per-set numbers (burned sets, known truth)

| Set | Symbolic texture | Weighted texture | Symbolic residue | Weighted residue | Symbolic mixed | Weighted mixed |
|---|---:|---:|---:|---:|---:|---:|
| corpus24 | 8/24 | 18/24 | 0.2152 | 0.4899 | 1 | 0 |
| pilot6 | 3/6 | 6/6 | 0.2460 | 0.5079 | 0 | 0 |
| fresh96 | 42/96 | 85/96 | 0.2277 | 0.4137 | 2 | 0 |

Weighted aggregates reproduce published FIX2 results exactly
(18/24, 6/6, 85/96), so comparison harness is sound.
Mean confidence: symbolic 0.843 / 0.835 / 0.834 vs weighted
0.731 / 0.813 / 0.825 — symbolic confidence is high while wrong often;
law-strain confidence in v1 is not calibrated.

Residue caution (OBSERVED + INFERRED): symbolic residue is lower on every
set, passing falsification (b) as operationalised, but the metric is weak:
story templates explain broad atom sets and ranking maximises explained
atoms, so voice/layered overfire (corpus voice 14/24; fresh voice 30/96,
layered 20/96) while texture matches collapse. Lower residue here means
“a broad story can absorb the atoms”, not “the right cause was found”.
Residue v1 must not be quoted as evidence of understanding.

## Named impossible stories

| Target | Result | Detail |
|---|---|---|
| bark → layered | **Forbidden, legal kept** | Both fresh bark cases: layered forbidden by L3; symbolic voice (sweep conf 0.95, holdout 0.86) where weighted layered 0.74/0.93 missed. This law worked. |
| washing machine → voice | **FAIL** | Corpus clip10: voice/voice_range not forbidden (`stable_machine` atom inactive); symbolic pad 0.86, weighted bass match. Legal story kept, impossible story not refused. |
| padded silence → sparse | **FAIL as family** | Corpus pouring_water + car_horn: sparse forbidden by L5, legal noise/pad kept. But fresh padded_noise 8 cases: sparse forbidden in only 1/8 (others had continuous bed, no digital_padding atom); symbolic noise/bass, never sparse in output, yet refusal obligation unmet. |
| core-band chirp → percussive | **FAIL** | Both fresh chirp_train cases: percussive not forbidden (continuous_bed inactive; sweep atom inactive in sweep case); symbolic voice 0.75/0.77, weighted percussive 0.62 miss. Legal story kept, refusal failed. |

Falsification: (a) FAIL, (b) PASS on stated residue metric with caution
above, (c) PASS (no exceptions used; needing them to pass would fail).
Overall: **bounded/killed v1**.

## Diagnosis (mechanisms, not excuses)

1. **Atoms too coarse.** Boolean obligations lose graded/temporal structure:
   stable-machine and sweep/continuous conditions that hold in synthetic
   law tests do not fire on the real burned cases they were meant for.
2. **Voice story explains too much.** Pitched+formant/syllabic/event atoms
   let voice absorb percussive, sparse, noise and tonal cases. A story that
   explains everything forbids nothing — narration believed as world.
3. **Layered legality too easy.** Tonal + bass/repeater + continuous bed
   co-occur in drums, motors, rickshaw; independent-cause evidence needs
   independence measurement (separation/band/time), not co-occurrence.
4. **SPACE/L8 unmeasured.** Whole-file features cannot stage scenes over
   time; continuity and space laws were UNKNOWN by design and stayed so.
5. What held: L3 bark refusal, zero identity, UNKNOWN residue reported,
   weighted comparison reproduced, rules-before-cases discipline.

## Deviations

- Weighted labels recomputed read-only from existing features with current
  uncommitted namer; aggregates match published results exactly.
- Fresh96 = stage1 sweep rows + stage4 holdout rows (features/expected);
  ESC-50 clips were not copied; only existing feature artifact used.
- No deviation from frozen rules; no rule change after inspection.

## What this means / next

Passing would have earned only fresh-holdout design under owner seed.
Failing means v1 symbolic layer is bounded: do not replace or blend into
namer, do not tune v1 on these burned cases and re-claim. A v2 would be a
new bible version designed from mechanisms (graded obligations, story
specificity costs, independence evidence, temporal staging), then judged
on fresh material under owner seed — or the symbolic path stops here.
FIX3 seed gate and CORA answers-before-learning remain exactly as before.
