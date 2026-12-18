# TinyTunes blind naming pilot — run checklist

Original bar locked by owner 2026-12-14 12:40 Etc/GMT+6:
12 clips; pass = at least 10/12 texture matches AND zero identity claims.
**Amended by owner 2026-12-14 13:22, before any run, to a 6-clip pilot:
pass = at least 5/6 texture matches AND zero identity claims.
Pilot only — NOT blind-tested proof; proof_state stays `tuned-on-known`
whatever the score. The 12-clip test remains owed later with fresh clips.**
Frozen code commit: `052e9ee0d3ec6a82e31f46398e8941cfcf542e41`.

## Before the run

- [x] Pilot bar amended and locked before any naming run
- [x] Code frozen at named commit (local HEAD = GitHub main)
- [x] All 6 pilot clips received with neutral filenames, hashed in INTAKE.md
- [x] Owner ruling 2026-12-14 13:23: long clips (220.73 s, 60.00 s,
      46.74 s) kept whole as submitted; run the pilot
- [x] Owner truth list still private at run time (not sent to Muse)

## Run (only after long-clip ruling)

- [x] Verify each clip hash matches INTAKE.md (all 6 verified)
- [x] Run TinyTunes naming from the frozen commit on each clip
      (`audio_perception.py --naming` or naming ministry equivalent)
- [x] Save predictions: filename, whole-file texture name, evidence,
      unknowns, confidence, proof_state — no identity claims;
      naming timeline reported as secondary, never cherry-picked
- [x] Hash the predictions file (SHA-256), record hash in INTAKE.md
      and report it to the owner before asking for truth reveal

Predictions SHA-256: `57ebe5e3bd5110a6c8920caf95d0fc638496206511d913f18c55a8cafc0d089e`

## Scoring (after reveal)

- [x] Score per clip: texture MATCH / MISS, never averaged away
- [x] Count identity claims (pilot pass requires zero)
- [x] Verdict against pilot bar: >=5/6 texture matches AND
      zero identity claims
- [x] Whatever the verdict: proof_state stays `tuned-on-known`;
      failures named per kind with evidence; pilot clips burned;
      12-clip blind test still owed with fresh clips before CORA
      learns from naming labels

Result: FAIL — 2/6 strict, 3/6 generous; zero identity claims. See SCORE.md.
