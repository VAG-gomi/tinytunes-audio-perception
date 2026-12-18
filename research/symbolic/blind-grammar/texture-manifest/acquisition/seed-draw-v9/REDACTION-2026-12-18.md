# Redaction 2026-12-18 — sealed-adjacent seed-draw files removed from backup branch

Audit found sealed-adjacent artefacts on `backup-2026-12-18` (introduced in
backup part 2/8, commit `3513786`, 2026-12-18 08:20 UTC) that could unblind
the pending texture ear test. Removed from branch HEAD; originals remain
local-only beside the sealed labels/prediction artefact. SHA-256 of each
removed file preserved here for post-reveal verification:

| Removed file | SHA-256 |
|---|---|
| draw-round1.json | ff1e02bb1097e8f774014f356a03ab01b4c05f86c9ad50076f27c769bcc2e6de |
| draw-round2.json | 4720a0f1662fb3684da752422ac36ac352e201881ed0cbc4f0c0ccfb24e094ce |
| final-draw.json | 9ec4604229dc5fcc351649edf7f96505f4ae3deced00826c7c58dbd7d5646a07 |
| predict-ear.log | 70a9c55d43b8332c454bec5b4c563f631c3d8dbb019081fccb03bd6b6fb18c92 |
| quarantine-round1-collisions.json | 84a91c38c0f469c9e471003c7321df85b6837ee19f9b447e055192b44377c879 |
| quarantine-state.json | 5067fdc9abda7134c754db1d58a25a3c9f8cee567db5e64774c9f173a935b062 |
| check-fingerprint_quarantine.json | 741edfd43c9ff3155109b5a7c3dedd9eb56c86fbfdea64c8ffd86d5166c12eae |
| feature-store/index.json | 5fd5a9ea6682e003b9db1f62268c8403dd090786fc4ee37320c816d3e79798be |
| landmark-store/index.json | 320134f1557f999f736db2a4b0e32614f14b892633c97b142acc7d383c352034 |

Why: draw files map stratum -> A/B/calibration clip IDs (sealed labels in
effect); predict-ear.log lists prediction names per anonymized clip;
collision/state/check files list drawn/excluded clip IDs; feature/landmark
indexes list pool clip IDs with fingerprint features matchable to ear audio.

Preserved on branch: REPORT.md, EXECUTION-PLAN.md, stage scripts, check-*.json
(hash/minima/pin records), ear-package instructions/loudness/package hash,
seed.json, and the hash chain — manifest v9
`a613b5d10e2bc9412db435b08b7722a027e54801b35ddd0c30b4e11656677216`,
pool-entry `fbaf47dc8997a4f7655dce2cbd533edb37add8d9f409ab595e5dc93437a9fd8c`,
anonymized-list `4a30e6d9124543ed5517691ee292e1175b0fb8b1a69c95dd87788e1629e1ea92`,
seed commitment `0e5f2602af890acbaf63136ac33c3b0dc79307e84ff50ec57529dc3685a3efd4`,
sealed-labels `a84031b0f18e648c4e5ef232eb59f057934186b4cb293202e9f05c7b12b71a07`,
prediction `956d96d7388c3373dc33c2215db56a4c8d7b28e83c3547291d31eeb9621e44da`,
ear-package `96e3e45cbe286d636b100aef32aeb814a272f688e5554d3937cb69139c7887a1`.

History bound: deletion removes files from branch HEAD only. They remain
fetchable from earlier branch commits (from `3513786`) until a history
rewrite / clean-branch replacement plus GitHub cache expiry. Public
exposure window opened 2026-12-18 08:20 UTC; owner ear naming had not
started, so blindness is procedurally intact only if nobody used the files.
