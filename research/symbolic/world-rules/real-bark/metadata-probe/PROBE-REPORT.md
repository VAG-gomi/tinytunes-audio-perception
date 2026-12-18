# Real bark metadata probe — report (metadata only)

Owner approved manifest `2a2293e9…` + RB-I1–RB-I12 and authorized
metadata probe only (2026-12-17). No audio download, acquisition,
ear package, training, draw, or seed. Twin v4 governs / v5 shadow.

## Route finding: no full archive needed

FSD50K metadata is a separate Zenodo file, not only inside the
multi-GB audio archive: `FSD50K.metadata.zip` 6,700,838 B sha256
`9a738e03…`, `FSD50K.ground_truth.zip` 334,701 B sha256
`db239626…` (record 4060432). RB-I4 archive STOP not triggered.
clips_info + ground truth both cover 51,197 clips. Reproducible
counts: `probe.py` -> `counts.json` in this directory.

## Bark counts by licence (OBSERVED)

- Bark-labelled: 536 (dev 414 / eval 122).
- CC0 131, CC-BY 115, CC-BY-NC 279, Sampling+ 11.
- Eligible CC0/CC-BY: **246 clips, 164 distinct uploaders**
  (minima: 48 positives, 16 positive uploaders — ample margin).
- Clean-combo subset (labels exactly Animal/Bark/Dog/Domestic):
  438 labelled, **171 eligible, 108 uploaders**. Even after
  description/privacy/duration screens, pool minima plausibly fill
  from FSD50K alone; attrition still unmeasured (duration not in
  clips_info; dataset range 0.3–30 s vs admitted 0.5–15 s).

## Positive strata, metadata-text estimate (eligible clean 171)

Text screen only, impression labels — not ear truth:
single 18 clips/10 uploaders (min 12, moderate margin);
repeated/bout 152/100 (min 12, ample);
distant/noisy 63/42 (min 8, ample);
indoor 9/9 (min 8, **thin** — text may undercount; acquisition
screening impression or Freesound supplement may be needed).
Flags inside eligible clean: imitation/synth text 12,
speech/music text 41 — description screen will reject/reclassify
some; margin absorbs this.

## Rival counts, eligible CC0/CC-BY (OBSERVED)

- Layered multi-dog text, bark-labelled: 25 clips / 19 uploaders
  (min 6, ample).
- Echo/reverb text, bark-labelled: **5 / 5** (min 4, **thin**;
  unison not separable in metadata; supplement/transform ruling
  may be needed at acquisition).
- Clapping label: 513 / 232. Drum labels: 1,519 / 292
  (clap/drum min 6, ample).
- Knock label: 335 / 162 (min 4, ample).
- Imitation text (`imitat*`, all classes): 46 / 20 (min 4, ample;
  per-clip description check still required — imitation of what
  must be dog-bark imitation to count).
- Cat/Bird/Shout labels: 2,150 / 805 (min 4, ample).

Uploader minima (>=24 pool, >=16 pos, >=12 rival, >=8/ear set)
are plausibly fillable from these counts; Level A/B disjointness
is a selection property, verified at acquisition, not here.

## Freesound direct supplement (bound)

API search requires an API key/token; owner never creates
account/key (RB-I5), and no key is available to Muse, so
supplement counts are NOT ESTABLISHED by API probe. Public sound
pages confirm CC0 dog-bark material exists with duration/licence
shown and preview surface; original download is login-gated.
Supplement is needed only if thin strata (indoor, echo/unison)
fail screens at acquisition; route then = public-page metadata +
declared preview surface, or STOP/report — never owner burden.

## Feasibility verdict

**Pool existence PLAUSIBLE from FSD50K CC0/CC-BY alone** for
48 positives + 36 rivals + uploader minima, with two thin strata
named (indoor 9 text vs min 8; echo/unison 5 text vs min 4) and
duration/privacy/description attrition unmeasured. This is
feasibility, not admission: every admitted clip still needs
per-clip licence re-verification, screens, hash-rank selection,
and ear-before pass. Bars unchanged; below minima at acquisition
= STOP NOT ESTABLISHED.

Next gate: separate owner authorization for acquisition
(selected-clip fetch + screens, est. 1.5–3.5 h machine) ->
ear-before gate -> fresh seed only after ear-before pass.
Proof stays `tuned-on-known`; repo v0.28.2.0 unchanged; CORA waits.
