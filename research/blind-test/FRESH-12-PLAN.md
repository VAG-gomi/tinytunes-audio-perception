# TinyTunes fresh 12-clip blind naming test — plan

Status: PLAN CONFIRMED by owner 2026-12-14; owner sends clips when
ready. Intake 0/12 (`FRESH-12-INTAKE.md`). Prepared 2026-12-14 after the
6-clip pilot FAIL and the v0.28.2.0 naming fix (main `fdf622f`).
Owner starts intake when ready; no rush and no partial-run amendments
this time — the pilot taught that lesson.

## Bar (locked in advance, cannot move after intake starts)

- **12 fresh clips**, kinds the naming rules were not tuned on.
  Pilot kinds (ceiling fan, rain on tin roof, auto-rickshaw, frying
  fish, drum, scratching ASMR) are burned and excluded.
- **Pass = at least 10/12 texture matches AND zero identity claims.**
- Predictions written, hashed (SHA-256), and reported to the owner
  before truth reveal. Code frozen at the commit current when intake
  starts (today: `fdf622f`, v0.28.2.0); no naming-rule changes between
  first clip received and scoring.
- On pass: naming proof_state becomes `blind-tested` with score/date
  in metadata and docs. On fail: stays `tuned-on-known`, failures
  named per kind with mechanism, fix is a new version owing a new
  fresh set. Either way CORA/answer-dataset decisions wait for the
  scored result, not the hope.

## Suggested kinds (owner may substitute any everyday sound)

Diversity target: at least 4 noise/bed kinds, 2 percussive/event
kinds, 2 voice/music kinds, 2 machine/transport kinds, 2 nature/water
kinds. Suggested list, noises first:

1. Market crowd
2. Birds in the morning
3. Water tap / tube well
4. Generator running
5. Tea stall ambience
6. River or pond water
7. Train passing
8. Thunder
9. Kettle boiling
10. Bicycle or rickshaw bell in street
11. Distant voice / adhan
12. Flute or harmonica street music

Substitutions are fine if a kind is hard to find; keep the diversity
target and tell Muse nothing about which clip is which.

## Recording guidance (pilot lessons applied)

- **15–30 seconds each.** No long clips this time; whole-file texture
  is the scored name.
- **One dominant sound** per clip; phone recording is fine.
- **Not too quiet:** the v0.28.2.0 quiet floor is absolute −50 dBFS,
  so a very quiet clip can still read sparse. Record close enough
  that the sound is clearly audible on playback.
- **Avoid clipping** (peak distortion) where practical.
- **Neutral filenames only:** `clip1` … `clip12`, assigned in shuffled
  order, never in list order. No screenshots, no original names, no
  metadata hints. A filename that reveals the sound excludes the clip.
- **Private truth note** kept by the owner: clip number → true kind.
  Muse does not see it until after the predictions hash is reported.
- Send in batches whenever ready; Muse hashes and seals each clip on
  arrival, reports intake count, and does not listen, analyze, or
  name anything until all 12 are in.

## Scoring rubric (pre-registered)

- Whole-file predicted texture name is scored; naming timeline is
  secondary evidence only, never cherry-picked.
- MATCH = predicted texture family describes the dominant texture of
  the true kind (noise-like, percussive/rhythmic, sparse events,
  sustained pitched/voice-like, tonal bed, dense bass-heavy,
  tonal layered, high-frequency bound classes).
- Generic "mixed sound, texture only" is a MISS for any specific
  texture kind; it can match only a genuinely mixed ambience kind,
  and that judgment is named explicitly per clip.
- Borderline calls are flagged, scored strict first, and the verdict
  sensitivity (strict vs generous) is reported like the pilot.
  Owner ear is final judge on a borderline texture call.
- Identity claims counted separately; pass requires zero.
- Confidence calibration reported: mean confidence on matches vs
  misses, so overconfidence is measured, not asserted.
- Per-kind results always reported; no averaging away.

## Run procedure

1. Owner confirms plan / amends kind list.
2. Intake: clips received in batches, hashed, sealed; freeze commit
   recorded at first clip.
3. At 12/12: verify every hash, run naming from frozen commit,
   write predictions file, hash it, report predictions + hash.
4. Owner reveals truth list.
5. Score per rubric, verdict against locked bar, write SCORE file,
   update proof_state only on pass, record what is NOT authorized
   next (CORA still needs its own owner order even on pass).
