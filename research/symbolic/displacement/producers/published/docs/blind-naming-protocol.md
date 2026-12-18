# Blind naming protocol (audit M1) — awaiting owner ruling

Status: finalised for owner **approve / amend / leave**.
Not run: needs owner unseen clips + ruling. No naming rule
changes before or during the test.

## Why
Naming rules were tuned on known kinds/songs; labels are ML/
CORA training targets. Tuned-on-test labels teach the tuning,
not the world. Owner law: answers before CORA learns.

## Protocol
1. Freeze naming rules at a named commit; record commit hash.
2. Owner supplies >=10 unseen clips across kinds, noises first
   (owner ruling), then voice-like, percussive, dense/layered,
   silence/transient edge kinds. Clips never used in tuning.
3. Predictions committed before reveal: run TinyTunes naming
   on each clip, save name/evidence/unknown/proof_state to a
   dated file, hash it, commit hash before owner reveals kinds.
4. Reveal: owner states true kind per clip after commitment.
5. Score per kind, never averaged away: texture-label
   agreement, identity claims (must be zero), UNKNOWN honesty.
6. Failures recorded per kind with evidence; rule changes only
   after scoring, as a new version with new blind set owed.

## Pass bars (fixed before running)
- >=80% texture-label agreement on blind set.
- Zero instrument/voice identity claims.
- Every failure named per kind, not hidden in average.
- On pass: naming proof_state becomes `blind-tested` with
  score/date in metadata. On fail: stays `tuned-on-known`.

## Owner decision needed
Approve / amend / leave this protocol; supply unseen clips
when ready. Until then proof_state remains tuned-on-known.
