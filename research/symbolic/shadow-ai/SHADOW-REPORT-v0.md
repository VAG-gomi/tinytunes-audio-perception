# Shadow AI v0 — Disagreement Report (known/burned cases only)

Date: 2026-12-16. Card: `SHADOW-CARD.md` sha256 `53175a56…` (frozen
before scoring). Model: YAMNet ONNX, Google Apache-2.0 weights,
16,061,896 B, sha256 `eeb6971b…f727a3` verified against publisher
listing. Input: NPC reconstruction B only, 24/24 cases; no original
audio path in runner (grep audit clean; runner asserts `B.mp3`).
Runtime 7.44 s total for 24 cases on CPU (~0.31 s/case incl. decode).
Raw data: `shadow-results.json`. **No pass/proof claim: known cases,
synthetic families, AudioSet contamination bound applies.**

## Headline numbers (denominators stated)
- Proposals (top mean ≥0.30): **13/24**. Abstains (UNKNOWN): **11/24**.
- Top-1 generic "Music": **8/24** (ear 1,2,5,6,11,12,15; mice 5).
- Top-1 specific identity with no such source in truth (hallucination by
  card definition): **4/24** — ear13 Ratchet/pawl 0.668 (truth noise
  bed), ear14 Whistle 0.412 (truth tonal chirp; resemblance, wrong
  source), mice2 Telephone 0.355 (stepped), mice3 Alarm 0.478 /
  Siren 0.403 (swept tonal; movement resemblance, wrong source).
- Dog/cat/bark/meow/voice identity named correctly: **0** — bark case
  (ear5) → Music 0.670; voice cases (ear9, mice4, mice7) all abstained
  with synthesizer/vehicle/ship top labels. Identity bypass is **not
  demonstrated** by v0; also not refuted for real animal audio, because
  v0 contained no real dog/cat case — all 24 truths are synthetic
  families, a domain the AudioSet-trained shadow was never taught.
- Body narration correct where shadow abstained or generic: body story
  matched truth in 12/16 ear cases; shadow top-1 never named the
  synthetic family (it has no such labels — expected, not a failure of
  mechanism, but it means shadow cannot replace story accounting).

## Where shadow helps (resemblance body missed)
- mice1 machine-cycle: shadow **Sine wave 0.708** — closer to electrical
  hum truth than stack sustained-pad / weighted voice-like. Clearest
  shadow-helps case.
- mice3 swept: Alarm/Siren captures falling tonal movement both namers
  missed (identity wrong, displacement resemblance right).
- ear2 pad: Synthesizer 0.412 / Keyboard 0.381 under Music — pad
  resemblance consistent with truth.
- ear11 clap/drum: Percussion/Drum machine/Drum kit in top-5 (0.13/
  0.11/0.09) under Music — right neighbourhood, weak.
- ear12 bass (body wrongly machine-cycle): Music 0.835 + Synthesizer
  0.301 — does not name bass; no help on the hard pair.
- ear5 bark vs ear6 layered: both Music (0.670 vs 0.823), synthesizer
  second both. Shadow does **not** separate the hard pair body failed.

## Where UNKNOWN should hold (and did / did not)
- Correct abstains: ear3 stepped, ear4 swept, ear7 sparse-silence,
  ear8 sparse-padded, ear9 voice-glide, ear10 static-hum (Silence top
  in max), ear16 single-dense (body UNKNOWN), mice6 pad, mice7 voice,
  mice8 machine. Abstention protected against identity invention in
  11/24.
- UNKNOWN should have held but shadow proposed: ear13, ear14, mice2,
  mice3 (the 4 hallucinations above); ear15 mixed (body UNKNOWN) →
  Music 0.731 generic, not identity, logged as disagreement.
- Near-threshold: mice4 abstained at 0.296 (Vehicle) — threshold
  convention, not knowledge; raw top-5 preserved per card.

## Confidence honesty
YAMNet scores are uncalibrated sigmoids (upstream warning); treat as
ranking, not probability. Mean-over-patches dilutes sparse events:
several abstains have max-patch ≈1.0 (Silence in ear7/10/11/15/16,
Telephone/Ringtone ear3). High mean ≠ right: Music 0.974 (mice5) and
0.835 (ear12) are generic, Ratchet 0.668 is wrong. No calibration
claim is made; threshold 0.30 was frozen pre-scoring and not refitted.

## Per-case table
Full top-5 with mean/max, truth, body, owner ear: `shadow-results.json`.
Summary (proposal = top-1 or UNKNOWN-abstain):

| Set/case | Truth | Body | Shadow proposal (mean) | Class |
|---|---|---|---|---|
| ear1 | machine-cycle | machine-cycle | Music .651 | generic agree-ish |
| ear2 | sustained-pad | sustained-pad | Music .777 (Synth .412) | resemblance helps |
| ear3 | stepped | stepped | UNKNOWN (.225) | abstain correct |
| ear4 | swept | swept | UNKNOWN (.257) | abstain correct |
| ear5 | bark-one-body | layered ✗ | Music .670 | no help hard pair |
| ear6 | layered | layered | Music .823 | generic |
| ear7 | sparse-silence | sparse-silence | UNKNOWN (.210) | abstain correct |
| ear8 | sparse-padded | sparse-padded | UNKNOWN (.243) | abstain correct |
| ear9 | voice-glide | voice-glide | UNKNOWN (.190) | abstain; voice missed |
| ear10 | static-hum | static-hum | UNKNOWN (.216) | abstain correct |
| ear11 | clap/drum | clap/drum | Music .536 | percussion in top5 |
| ear12 | bass-rhythmic | machine ✗ | Music .835 | no help hard pair |
| ear13 | noise bed | noise bed | Ratchet .668 | **hallucination** |
| ear14 | tonal chirp | tonal chirp | Whistle .412 | **hallucination** (resemblance) |
| ear15 | mixed | UNKNOWN | Music .731 | disagreement logged |
| ear16 | single dense | UNKNOWN | UNKNOWN (.243) | abstain correct |
| mice1 | machine-cycle | pad/voice ✗ | Sine wave .708 | **shadow helps** |
| mice2 | stepped | pad/unknown ✗ | Telephone .355 | **hallucination** |
| mice3 | swept | pad/voice ✗ | Alarm .478 | resemblance helps, identity wrong |
| mice4 | voice-like | weighted ✓ | UNKNOWN (.296) | abstain; voice missed |
| mice5 | layered | pad/bass ✗ | Music .974 | generic |
| mice6 | sustained-pad | stack ✓ | UNKNOWN (.216) | abstain |
| mice7 | voice-like | weighted ✓ | UNKNOWN (.211) | abstain; voice missed |
| mice8 | machine-cycle | sparse/layered ✗ | UNKNOWN (.273) | abstain correct |

## Meaning (bounded)
Shadow mechanism works: local, fast, small, abstains often, logs
disagreement, body untouched. Shadow naming value on synthetic
abstract families is weak — mostly generic Music, 4/24 identity
hallucinations, hard pairs unseparated. The owner's dog/cat question
remains **untested**: it needs known real-identity cases (owner clips
with known source, reconstruction-only input) under a fresh card,
because AudioSet training is exactly the taught-identity knowledge
rules lack. Promotion into gate: NOT earned, NOT authorized.
