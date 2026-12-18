# Texture seed/draw/quarantine/prediction/ear — STOP before reveal

Owner 2026-12-18 approved generate seed, draw, prediction hash, ear
package. Stop before reveal/score; owner names first.

## Hash chain (owner-shown)

- Manifest v9: `a613b5d10e2bc9412db435b08b7722a027e54801b35ddd0c30b4e11656677216`
- Pool-entry: `fbaf47dc8997a4f7655dce2cbd533edb37add8d9f409ab595e5dc93437a9fd8c` (recomputed match)
- Anonymized-list: `4a30e6d9124543ed5517691ee292e1175b0fb8b1a69c95dd87788e1629e1ea92` (recomputed, list equal)
- Seed (CSPRNG once, secrets.token_bytes(16)): `ef137c215d1c3995ce86aa9f6721c788`
- Seed commitment: `0e5f2602af890acbaf63136ac33c3b0dc79307e84ff50ec57529dc3685a3efd4`
- Sealed labels: `a84031b0f18e648c4e5ef232eb59f057934186b4cb293202e9f05c7b12b71a07`
- **Prediction entry hash: `956d96d7388c3373dc33c2215db56a4c8d7b28e83c3547291d31eeb9621e44da`**
- Ear package hash v2: `96e3e45cbe286d636b100aef32aeb814a272f688e5554d3937cb69139c7887a1`

Frozen scripts, candidate pinned files, 39 dirty files hash-verified;
runtime Python 3.12.3 / numpy 1.26.4 / FFmpeg 8.1.2 matches baseline.

## Draw + quarantine

Frozen draw A160/B160/calibration8 (20/20/1 per stratum, cap2).
Quarantine fp-waveform-v3, 91,348 pairs/round (within-drawn 53,628 +
vs burned 37,720), fast-verify-v1 equivalence 88/88 verdicts vs frozen,
guard+collision rows recomputed with frozen verify, IDF corpus 843.
Round 1: verified 1, suspect 5, collisions 6, quarantined 11 drawn,
hub 1. Redraw same seed pool-minus-11 (minima pass), exact pair-cache
reuse 86,541 identical pairs, 4,807 new pairs computed.
Round 2: verified 0, suspect 0, distinct 91,348 — **quarantine PASS**.

## Prediction

Candidate naming_audio_file whole-file on anonymized A160 copies,
pool-order anonymized list, records {anon_id,name,token,raw,
content_confidence,evidence}; chain artefact verified with frozen
predict.verify_chain_artefact. No scoring/reveal run.

## Ear package

Calibration 8 (1/stratum, separate session, category revealed only
after owner naming; sealed map local for parent) + scored 24
(3/stratum from A, ear_order from prediction hash). Instructions in
ear-package/LISTENING-INSTRUCTIONS.md: identity echo-back, own-words
name per clip, no rest-default, replay allowed, unsure+best name.
Burden ~45–70 min total split ≤25 min sessions, zero collection.
Loudness: gain-only v1 reached −16±1 LUFS on 13/32 (worst −37.25,
inaudible peak-cap confound); v2 limiter exception only on
peak-capped clips (21/32, per-clip recorded, no EQ) delivers
30/32 within ±1 LU, remaining −17.68/−17.10 LUFS. Package hash v2
above; v1 hash/loudness archived in package.

Next: owner calibration session, then scored ear session; only then
reveal/score. Proof stays tuned-on-known/calibrated-on-fixtures;
published v0.28.2.0 unchanged; CORA waits.
