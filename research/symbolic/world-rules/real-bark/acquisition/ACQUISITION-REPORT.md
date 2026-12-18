# Real bark acquisition + ear-before package — report

Owner authorized acquisition + ear-before package 2026-12-17 under
manifest `2a2293e9…` RB-I1–RB-I12. Twin v4 governs / v5 shadow.
No training, seed, or machine programme. Stopped awaiting owner
ear-before verdicts.

## Pool (all minima PASS, bars never shrunk)

- Positives 48 (single 14, repeated 34,
  indoor 9, distant/noisy 19); rivals 36
  (layered 7, echo 4, clap/drum 8,
  imitation 4, knock 7, other 6).
- Uploaders pool 67, positives 38, rivals 30,
  before-ear 12, after-ear reserved 12.
- Licence 100% CC0/CC-BY per clip, counts include the 4 calibration
  quarantine clips (88 total = 84 admitted pool + 4 calibration):
  {'http://creativecommons.org/licenses/by/3.0/': 43, 'http://creativecommons.org/publicdomain/zero/1.0/': 43, 'http://creativecommons.org/licenses/by/4.0/': 2}. NC/Sampling+/SA/unknown admitted 0.
  Sampling+ imitation candidate and child-voice imitation rejected (licence/privacy).
- Calibration quarantine 4 outside denominators.
- Rejections by reason: {'privacy_text': 1, 'pos_speech_music_text': 6, 'pos_no_dog_text': 11, 'pos_bad_label': 17, 'duration': 57, 'near_duplicate': 3}; near-duplicate quarantined
  ['193843', '372530', '404550'].
- Disjointness: recording-disjoint all assignments; before vs after uploader-disjoint.
  Bounds: echo supplement pair 545440/545441 same uploader/session (Level C bound,
  not split across before/after); imitation 235913 evidence is listener comment +
  class context, named bound; calibration positive uploader also appears in after set
  (different recording).
- Audio route declared: FSD50K per-file clips via HF mirror of Zenodo FSD50K;
  Freesound-direct supplement (484297, 883801 imitation; 545440, 545441 echo)
  preview-codec surface, original fidelity not claimed. Audio local/private,
  never MIT repo; registry carries metadata/hashes/attribution only.
- Privacy text screen 100% admitted pass; 0 admitted flagged.

## Ear-before package

12 clips (6 positive + 6 rival, strata undisclosed), randomized by
predeclared hash order, playable MP3 loudness-normalized -16 LUFS
target, true peak <= -1 dBTP, no EQ. Calibration CalA bark example +
CalB rival example unscored, from quarantine. Acceptable sets
English+Bangla sealed before listening, SHA-256 in
`ear-before/PUBLIC-CLIP-LIST.json`; do not open sealed file before answering.
Bars all must pass: agreement >=9/12, positive >=5/6, rival >=4/6.
Fail = STOP, seed unspent. Owner burden ~18-24 min, one session <=45 min,
one counted replay per clip. After-ear 12 disjoint reserved, not packaged yet.

Files: `registry.json`, `rejection-log.json`, `ATTRIBUTION.md`,
`acquire.py`, `build_ear_before.py`, `ear-before/clips/Clip01-12.mp3`,
`ear-before/clips/CalA-bark-example.mp3`, `CalB-rival-example.mp3`,
`ear-before/LISTENING-INSTRUCTIONS.md`, `ear-before/PUBLIC-CLIP-LIST.json`,
`ear-before/SEALED-ACCEPTABLE-SETS.json` (sealed).

Proof stays `tuned-on-known / calibrated-on-fixtures`; repo v0.28.2.0
unchanged; CORA waits. Next: owner verdicts -> score against sealed sets
-> pass earns fresh seed gate only; fail STOP material correction.

## Writing correction 2026-12-17 (limitations audit H5/L2, pool count)

- Registry assertion-not-check: fields in `registry.json` asserting
  route/preview/burned-check/licence-evidence were written as hardcoded
  values in `acquire.py` (audit lines 259,261,265), not produced by
  checks the code performed. Read those fields as **assertions by the
  acquisition script's author, not verified checks**. In particular 4
  supplement clips are Freesound previews, which the registry wording
  contradicted; the preview surface declared above is the correct
  statement. The licence mix itself (CC0/CC-BY only) was verified
  separately in the audit. Code fix is a remaining code task, not done
  by this writing correction.
- Pool count reconciled: admitted pool is 84 clips (48 positives + 36
  rivals) plus 4 calibration quarantine = 88 registry clips. The
  `pool/` directory holding ~220 WAVs includes candidate/rejected
  material; candidate files are not admitted pool and fill no
  denominator.
- Uploader counts above are per-set counts; before/after ear sets are
  uploader-disjoint, other sets may share uploaders (calibration
  positive uploader also appears in after set, different recording).
