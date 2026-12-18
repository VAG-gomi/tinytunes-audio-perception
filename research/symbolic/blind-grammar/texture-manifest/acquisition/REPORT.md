# Texture v6 acquisition — STOP: fingerprint controls FAIL (no freeze, no seed)

Manifest `938ddeb57fabca151544e2aea156a59eba3d0da8d0ba322403391276ff9616f8`, owner-approved v6 + burn risk + acquisition. Twin: Modder v4 governs safety/verification, v5 crucible shadow. Stopped before seed/draw/prediction/ear. **Pool is NOT frozen**: fresh fingerprint controls failed their pinned bar, so no seed procedure may start under v6.

## Verdict first

- Acquisition executed: 738 capped + 24 burned-missing GET clean; controls selected licence-clean skip-in-hash-order (48); reserve backfill for duration failures.
- Cumulative GET bytes **839,285,989 B** of hard cap 10,605,168,000 B (includes ESC csv, Zenodo central directories, backfill/control skips downloaded before duration rejection).
- Pool minima after duration + same-uploader quarantine: **all 8 strata pass** (≥41 cap2-selectable, ≥21 uploaders). Diagnostic pool-entry hash computed but **not a freeze**.
- **Fingerprint controls FAIL**: pad within-texture distinct false-fires **8/120** (bar 0). Transforms 288/288 fire; noise/sparse distinct 0/120 each; cross-texture 0/768. Threshold 0.10 never refit. Generic sustained-chord landmark collision, the exact pad risk named in X5.
- Therefore: STOP under v6. No pool freeze, no seed, no draw, no prediction, no ear. Next step needs owner ruling on amended fingerprint/control design (fresh hash), not a seed.

## Pool counts (diagnostic, post-screen/quarantine)

| Stratum | Clips | Uploaders | Cap2-selectable |
|---|---:|---:|---:|
| sustained_tonal_bed_pad | 60 | 33 | 45 |
| sparse_events | 96 | 96 | 96 |
| dense_bass_heavy | 96 | 96 | 96 |
| noise_like_no_stable_pitch | 96 | 96 | 96 |
| high_frequency_above_core | 96 | 96 | 96 |
| tonal_layered_rhythmic | 96 | 96 | 96 |
| sustained_pitched_voice_like | 85 | 72 | 85 |
| percussive_rhythmic_hits | 96 | 96 | 96 |

Total diagnostic pool records 721. Diagnostic pool-entry hash `9d9416d9a9516c93efcfdb24f6378096670eb48455404dbc9871e2f37c8f5199`; anonymized-list hash `66349f6ba20b74392e5f3386d18ca5159518fd314cb5cc1c5584d4b23333712c`. Neither is owner-shown freeze evidence while controls fail.

Duration screen: capped survivors 620/738, excluded 118 (pad1 sparse30 bass1 noise6 HF3 layered13 voice35 percussive29). Backfill 108 reserve clips restored all strata to 96 except pad 65/66 (no reserve) and voice 87/96 (reserve exhausted; minima still pass, reallocation release not needed). Same-uploader pairs 88, collisions 4, quarantined 7 clips (pad 5, voice 2) → final counts above. `screen_record` failures 0. Burned decoded 115/115 (91 local + 24 acquired).

## Route execution interpretations (deviations recorded)

Manifest wording did not pin BSD per-ID rendition/URL, burned-missing route, HEAD content-type literal, or control licence/duration skip timing (see ROUTE-PROBE.md). Executed under owner acquisition approval + hold-everything delegation, preserving counted renditions:

1. FSD50K per-file HF mirror, HEAD 302→200 follow, `audio/*` accepted (counts-file `audio/octet-stream` literal would fail every route).
2. BSD pad per-ID via Zenodo HTTP-range central-directory + per-member bytes only, never whole archive; exact BSD cropped WAV rendition, CRC verified. Archive HEAD size exceeds per-file cap by construction; member compressed sizes verified from CD ≤ cap.
3. Burned-missing: 6 FSD50K-routed, 18 ESC-50 excerpt per-file (the actually-burned rendition; comparison only, never pool; ESC distribution licence bound named).
4. Controls: licence-not-exact skipped before selection (CC0/CC-BY law), then HEAD/oversize and crop-invalid duration (<1.4286 s, pinned crop minimum) skipped in hash order. Pad controls reached exactly 16; under a 2–30 s control rule pad would be 11/16 STOP — control duration rule was not pinned, crop-validity is the pinned invalidity definition.
5. HEAD header-case parser bug caught before FSD GET (lengths None), run killed, HEAD redone; 2 BSD pad clips already GET retained. Signed URLs stripped of query in state.

Licence/privacy: pool/control clips CC0/CC-BY exact only; attribution in ATTRIBUTION.md (local only, uploader/title — do not publish). plan.json/pool-freeze.json local only. No audio in repo, no manual listening/selection, no candidate run on pool.

## Failures / bounds

- **Controls FAIL is the stopping failure.** Pad distinct false-fire 8/120 means fp-landmark-v1 at 0.10 cannot distinguish distinct sustained chords; drawn-vs-burned/within-drawn quarantine would false-quarantine at unknown rate. No refit on pool/controls.
- Voice pool 85 not 96, pad 60 not 66: minima pass, capped target not a bar.
- Cross-uploader near-duplicates outside drawn set remain residual bound (drawn rounds never reached).
- Privacy audio screen mechanical only; residual speech-content risk named in manifest.

## Next seed procedure (blocked)

No seed now. If owner approves an amended fingerprint/control design under a fresh manifest hash and controls pass, then: owner-shown pool + anonymized-list hashes first; owner seed CSPRNG 16 bytes → 32 hex (or 8 CSPRNG/dice words), weak/repeated/favourite seeds rejected; seed commitment, frozen draw A/B/calibration/ear, quarantine rounds, prediction hash before ear/reveal. Seed must not be given against the diagnostic hash above.

Files: plan.json `0ded3231…`, PLAN-REPORT.md, ROUTE-PROBE.md, acquire.py, stage2.py, stage2.log, pool-freeze.json `d494e892…` (diagnostic), ATTRIBUTION.md, acquisition-state.json. Audio/decoded local under acquisition/audio, decoded16k.
