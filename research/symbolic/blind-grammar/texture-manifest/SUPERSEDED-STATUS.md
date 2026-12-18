# Superseded status strings in the texture manifest

`MANIFEST.json` v9 (`a613b5d1…`) is hash-frozen and must not be
edited. Its internal status strings
`V9_OWNER_ACCEPTED_V8_BOUND_POWER_GATE_AMENDED_POOL_FREEZE_STOP_SEED`
and `POOL_FREEZE_V9_QUARANTINE_V8_AUTHORIZED_STOP_SEED` describe the
moment of freezing and are **superseded by events**: owner then
approved seed generation; seed/draw/quarantine/prediction/ear
package completed 2026-12-18, STOP before reveal. Current state:
`../../../../CURRENT.md`; execution record:
`acquisition/seed-draw-v9/REPORT.md`; dated log: `STATUS.md`
(last entry wins over earlier "seed blocked" entries, which are
history). Earlier manifest versions (f188ab50, b5f7a8b2, 21d703a5,
04877a75, e88d1ab6, 938ddeb5, d727b19c, 6f1c22d0) are superseded
design history; v9 is the only live manifest.
