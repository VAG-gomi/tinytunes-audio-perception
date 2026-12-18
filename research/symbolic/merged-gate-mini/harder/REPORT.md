# Harder exam seed 62 report

> **Writing correction 2026-12-17 (limitations audit H1):** the original
> label "music-identity-rendered: PASS stage1" overstated the scored
> evidence. Manifest holdout bars also included mixture per-class F1,
> ECE, confidence gap, high-confidence wrong, shadow margin and
> stability; frozen code scored a subset only
> (`programme.py:1237-1243`), and no music ear package was generated.
> Corrected label everywhere below: **PASS on scored subset only,
> ear/bars incomplete**. Numbers unchanged; overall NOT PASS stands.

Manifest `051e58a61a445ef5c41bd4168a0b2750f7b5c167f59b00e9e82dd1d5f3d2a82d` seed 62 owner-given after hash.
Overall: NOT PASS (real tracks NOT ESTABLISHED; stage1 synthetic/rendered verdicts separate, no rescue)

## Verdict vector (no rescue)
- story: STOP calibration self-check; holdout unspent
- music-identity-rendered: PASS on scored subset only (rendered/synthetic; ear/bars incomplete — see correction above)
- music-identity-real-solo: NOT ESTABLISHED
- music-identity-mixture: NOT ESTABLISHED real; rendered in music
- song-words-synthetic: {'english': 'STOP at admission locks; holdout unspent', 'bangla': 'STOP at admission locks; holdout unspent'}
- song-words-real-sung-solo: NOT ESTABLISHED
- song-words-accompanied: NOT ESTABLISHED

## Story
- self-check {'score': 36, 'denominator': 128, 'lock': 72, 'pass_': False}
- admission candidate None/256 ensemble None
- admission locks None
- holdout None
- holdout bars None
- ear None

## music
- verdict PASS on scored subset only (rendered/synthetic; ear/bars incomplete)
- admission {'solo_macro_rendered': 0.984375, 'per_class': {'piano': 1.0, 'guitar': 1.0, 'violin': 1.0, 'flute': 1.0, 'drums-percussion': 1.0, 'bass': 1.0, 'synth-keyboard': 1.0, 'human-singing-voice': 0.875}, 'oov_false_accept': 0.0, 'unknown_solo': 0.0, 'mixture_macro_f1_rendered': 0.6998624431351808, 'solo_n': 64, 'oov_n': 64, 'mixture_n': 64, 'bars': {'solo_macro_rendered>=70%': True, 'per_class>=50%': True, 'mixture_f1>=0.55': True, 'oov_fa<=10%': True, 'unknown<=30%': True}}
- locks {'solo_macro>=60%': True, 'per_class>=40%': True, 'mixture_f1>=0.45': True, 'oov_fa<=15%': True, 'unknown<=35%': True, 'shadow_direction_beaten': True}
- holdout {'solo_macro_rendered': 1.0, 'per_class': {'piano': 1.0, 'guitar': 1.0, 'violin': 1.0, 'flute': 1.0, 'drums-percussion': 1.0, 'bass': 1.0, 'synth-keyboard': 1.0, 'human-singing-voice': 1.0}, 'oov_false_accept': 0.0, 'unknown_solo': 0.0, 'mixture_macro_f1_rendered': 0.6427970270726842, 'solo_n': 64, 'oov_n': 64, 'mixture_n': 64, 'locks': {'solo_macro>=60%': True, 'per_class>=40%': True, 'mixture_f1>=0.45': True, 'oov_fa<=15%': True, 'unknown<=35%': True}}
- holdout bars {'solo_macro_rendered>=70%': True, 'per_class>=50%': True, 'mixture_f1>=0.55': True, 'oov_fa<=10%': True, 'unknown<=30%': True}

## words-english
- verdict STOP at admission locks; holdout unspent
- admission {'synthetic_macro': 0.125, 'per_word': {'love': 0.125, 'night': 0.25, 'heart': 0.0, 'light': 0.25, 'home': 0.0, 'river': 0.0, 'sky': 0.125, 'dream': 0.125, 'song': 0.125, 'forever': 0.25}, 'oov_false_accept': 0.05, 'unknown_solo': 0.0, 'spoken_diagnostic': 0.1625, 'solo_n': 80, 'oov_n': 80, 'bars': {'synthetic>=70%': False, 'per_word>=45%': False, 'oov_fa<=10%': True, 'unknown<=35%': True}}
- locks {'sung_solo>=55%': False, 'per_word>=35%': False, 'oov_fa<=15%': True, 'unknown<=40%': True, 'asr_direction_beaten': False}
- holdout unspent (admission STOP)
- holdout bars None

## words-bangla
- verdict STOP at admission locks; holdout unspent
- admission {'synthetic_macro': 0.125, 'per_word': {'bhalobasa': 0.0, 'raat': 0.0, 'hridoy': 0.0, 'alo': 0.125, 'ghar': 0.0, 'nodi': 0.125, 'akash': 0.125, 'shopno': 0.125, 'gaan': 0.25, 'chirodin': 0.5}, 'oov_false_accept': 0.05, 'unknown_solo': 0.0, 'spoken_diagnostic': 0.1, 'solo_n': 80, 'oov_n': 80, 'bars': {'synthetic>=70%': False, 'per_word>=45%': False, 'oov_fa<=10%': True, 'unknown<=35%': True}}
- locks {'sung_solo>=55%': False, 'per_word>=35%': False, 'oov_fa<=15%': True, 'unknown<=40%': True, 'asr_direction_beaten': False}
- holdout unspent (admission STOP)
- holdout bars None

Proof stays tuned-on-known / calibrated-on-fixtures. No blind/real/open-identity/CORA claim. Repo unchanged.

## Execution deviations (appended post-run, no scoring change)
- Runtime/VM restart killed programme twice (during story-train bundle, then after calibration self-check). Resumed same frozen code (programme.py sha256 624788e3...) and seed 62 with checkpoint reuse; non-checkpoint cases regenerated deterministically from same subseeds. No redraw, reseed, or tuning. Self-check reproduced exactly 36/128 on resume.
- Bundle binary (native-CPU build 1102e0a4...) raised illegal instruction after VM restart on different CPU. Rebuilt from unchanged source with RUSTFLAGS target-cpu=x86-64-v2, new sha256 8824a252...; producer semantics unchanged, floating-point may differ negligibly.
- Story stopped at calibration self-check lock (36/128 < 72) before admission: story admission and holdout both unspent, no ear package.
- Music passed the scored admission+holdout subset but no music ear package was generated by frozen code (ear implemented story-only): deviation from manifest ear intent, recorded, not retrofilled.
- REPORT.json timing covers final resume segment only (checkpoint splits excluded).
