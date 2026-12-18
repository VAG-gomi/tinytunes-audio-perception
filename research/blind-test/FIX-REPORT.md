# TinyTunes blind-pilot naming fix — completion report

Plain English: the pilot failed because TinyTunes could not tell
"pops over a sounding bed" from "events in silence", and drum /
scratching fell into the generic bucket. The fix adds the missing
measurement (how much of the time is actually quiet), repairs the
noise/percussive routes, makes confidence respect boundary
distance, and renames the misleading "ensemble" labels. Pilot
clips now read 6/6 as known regression — tuned-on-known, not
blind proof. The fresh 12-clip blind test is still owed and CORA
still waits.

GitHub: main `fdf622f2e932dc28dabbce9f97eae14b2b4645d7`
(local HEAD = remote main, verified after push). Release
v0.28.2.0 zip + SHA only, no APK. CI: see final section.

## Skipped / not doable / deviations FIRST

- Nothing in the confirmed card was skipped.
- Deviation 1 (versioning): package version stays 0.29.0, following
  the v0.28.1.0 fixes-line convention (fixes applied on main after
  v0.29.0, history/tags not rewritten). The fixes version is the
  release/tag v0.28.2.0.
- Deviation 2 (gate harness): rust/gate_step6.py NPC-refusal check
  was stale against the refusal contract changed in the bug/glitch
  job (structured JSON on stdout, exit 1; gate expected exit 2 +
  stderr). Gate check updated; no product behaviour changed. The
  naming parity cases passed before and after.
- Deviation 3 (confidence): Kun whole-file naming confidence moved
  0.75 -> 0.67 under margin-aware confidence (bass share 0.398 sits
  near the 0.35 gate). Name unchanged apart from the label rename.
  Weight 0.75 -> 0.76. Reported, mechanism stated.
- Bound: quiet_fraction uses an absolute -50 dBFS envelope floor,
  so a very quiet recording of eventful noise could still read
  sparse. Stated in code/docs; the fresh blind test is the judge.

## Acceptance bars — per-bar verdicts

| Bar | Verdict | Numbers |
|---|---|---|
| Pilot known-regression >=5/6, zero identity | PASS | 6/6 texture, 0 identity (Python oracle and Rust identical) |
| Synthetic fixture suite >=90%, per-kind | PASS | 28/28 = 100%; rain 4/4, frying 4/4, drum 4/4, scratch 4/4, sparse 4/4, fan 4/4, rumble 4/4 |
| Existing suites green, none weakened | PASS | Python 147 tests OK (145 baseline + 2 new); Rust 32/32 (31 + 1 new) |
| Kun + Weight naming unchanged or deviation reported | PASS with deviation 3 | Both whole-file "dense bass-heavy sound" (rename only); Kun confidence 0.75->0.67 margin, Weight 0.75->0.76 |
| Python-Rust naming parity exact on gate cases | PASS | gate_step6 GATE PASS (tone/noise/clicks/kun15 labels+evidence exact); app gate PASS naming matches CLI exactly; API naming covered in Python suite |
| No sparse/mixed >0.75 without duty-cycle evidence | PASS | Sparse confidence earned by quiet-fraction margin, evidence carries quiet fraction + bed level; mixed fixed 0.50; fixture test asserts the rule |
| Release zip+SHA only, no APK, CI green, local=remote | See final section | zip 849,087 B, sha256 59851e59…0cf8b |
| Proof state honest | PASS | tuned-on-known / calibrated-on-fixtures everywhere; no blind-tested claim |

## Pilot regression per clip (burned clips, known truth)

| Clip | Truth | Before | After | Conf | Quiet frac | Bed dBFS |
|---|---|---|---|---|---|---|
| clip_1 | ceiling fan | noise-like | noise-like | 0.72 | 0.000 | -30.14 |
| clip_2 | rain on tin roof | sparse events (0.9) | noise-like | 0.77 | 0.014 | -35.29 |
| clip_3 | auto-rickshaw road | dense bass-heavy ensemble | dense bass-heavy sound | 0.85 | 0.000 | -30.79 |
| clip_4 | frying fish | sparse events (0.9) | noise-like | 0.84 | 0.015 | -48.79 |
| clip_5 | drum play | mixed (0.5) | percussive / rhythmic hits | 0.69 | 0.075 | -25.67 |
| clip_6 | scratching ASMR | mixed (0.5) | percussive / rhythmic hits | 0.73 | 0.024 | -31.15 |

Python oracle whole-file run and Rust mirror agree exactly on
name, confidence, quiet fraction, and bed level for all six.

## What changed

- `ministries/naming.py` + Rust `step6.rs`: quiet_fraction /
  bed_level_db features; sparse requires quiet_fraction >= 0.5,
  onset <= 3/s, env_cv >= 1.0; noise route widened (flatness
  >= 0.30, pitch confidence <= 0.75) before percussive;
  percussive fast-onset leg (onset >= 4/s, env_cv >= 0.62);
  margin-aware confidence with stated margin in basis; label
  renames. Gates preserved: audibility/DC/ultrasonic/core-bound/
  antiphase untouched in order and thresholds.
- Thresholds swept, not fitted to pilot alone:
  research/tools/naming_fixture_sweep.py over fixture families in
  research/tools/naming_fixtures.py (4 variants per kind). First
  sweep exposed sparse fixtures crest 4.4-6.9 (crest was never the
  sparse signal) and fan hum pitch confidence up to 0.746; final
  point sits inside a 100% region, with rickshaw env_cv 0.596 and
  Kun/Weight onset 2.26/s as named guards.
- Eye colours, tests, README, blind protocol wording, confidence
  calibration doc, CHANGELOG (label break noted), STATUS.md.
  ML naming vocabulary is dynamic from labels, so .ttml vocab
  follows the rename; old .ttml keeps stored vocabulary.

## Still owed

Fresh 12-clip blind test (pass >=10/12, zero identity claims,
predictions hashed before reveal) before any blind-tested claim.
CORA section, answer dataset, and ML learning from naming labels
still wait for that blind truth.

## Final section — CI and release

CI run 49381801517 on head `fdf622f`: completed, success.
Release: https://github.com/VAG-gomi/tinytunes-audio-perception/releases/tag/v0.28.2.0
Assets verified present: `tinytunes-v0.28.2.0.zip` (849,087 B) and
`tinytunes-v0.28.2.0.zip.sha256` (90 B). No APK asset.
Remote main and tag v0.28.2.0 both at
`fdf622f2e932dc28dabbce9f97eae14b2b4645d7` = local HEAD; tree clean.
A visitor sees the new commit on main, STATUS.md at repo root, and
the v0.28.2.0 release as Latest with zip + SHA downloads.
