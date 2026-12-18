# Texture blind exam — VERDICT: FAIL (machine), ear INCOMPLETE

2026-12-18. Manifest v9 `a613b5d1…`, prediction hash
`956d96d7388c3373dc33c2215db56a4c8d7b28e83c3547291d31eeb9621e44da`
owner-shown before ear. Frozen score.py/ear.py used.

## Machine naming 160: FAIL, no rescue

**28/160 hits** (bar ≥128), unknown/non-specific 11/160 (bar ≤24
PASS), identity claims 0 (PASS). Every per-stratum floor ≥14/20
FAILED: sparse 1/20, high-frequency 1/20, noise 10/20,
percussive 5/20, voice-like 0/20, pad 0/20, dense bass 8/20,
tonal layered 3/20.

Confidence SCREEN_FAIL: null 1, invalid 0, high-confidence
(≥0.9) misses 29 (bar ≤2). Bins: [0.75,0.85) 19/92 hits,
[0.9,1.0] 2/31 hits — confidence inverted at top.

Confusion roots: voice→percussive 18/20; sparse→percussive
14/20; percussive→noise 12/20; tonal→percussive 11/20;
pad→voice-like 10/20; HF→noise 9/20. Rule order steals:
percussive/noise gates fire before voice/sparse/tonal identity.

## Owner ear: INCOMPLETE, cannot PASS

Calibration 8/8 textures matched in owner own words.
Scored answered 5/24 then owner stopped ("that's enough"):
Clip01 instrument, Clip02 jungle animals, Clip03 dog barking,
Clip04 fast typewriting, Clip05 raining/birds/baby.
Frozen exact-phrase ear: owner_vs_sealed 1/24, owner_vs_machine
0/24, answered 5, pass=false. Semantic reading: owner 5/5
answered clips match sealed texture (tonal/HF/sparse/percussive/
HF) — exact-phrase list rejected 4 correct own-words names.
Ear bars ≥18/24 + ≥15/24 NOT ESTABLISHED (incomplete), and
abandonment after prediction hash consumes attempt: A burned,
no rescore/reseed under v9.

## Muse proxy diagnostic (not owner ear)

Proxy names Clip06–24 recorded before reveal
(PROXY-NAMING.md sha256 2327a1b8…), spectrogram/statistics
only. Frozen exact-phrase: 1/24 sealed (phrase-list bound).
Semantic texture reading ≈15/24. Proxy cannot replace owner
ear; diagnostic only.

## Bounds / next

- Texture naming PASS not earned; proof stays
  tuned-on-known / calibrated-on-fixtures, producer confidence
  uncalibrated. CORA waits. Published v0.28.2.0 unchanged.
- Public-blind bound: sealed-adjacent files were briefly on
  public backup branch 08:20–08:55 UTC, removed, clean branch
  created; owner ear had not started, no evidence of use.
- Next is diagnosis card (rule-order stealing) before any new
  candidate/exam; fresh manifest+seed required for retest.
