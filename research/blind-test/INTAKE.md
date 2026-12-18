# TinyTunes blind naming test — intake log

Status: INTAKE ONLY. No clip has been listened to, analyzed, or named by Muse.
Original bar: **LOCKED by owner 2026-12-14 12:40 Etc/GMT+6 — 12 clips
total; pass = at least 10/12 texture matches AND zero identity claims.**
Amendment: **owner amended 2026-12-14 13:22 Etc/GMT+6, before any run,
to a 6-clip pilot using the 6 sealed clips: pass = at least 5/6 texture
matches AND zero identity claims. This pilot is NOT blind-tested proof;
naming proof_state stays `tuned-on-known` whatever the pilot score, and
the 12-clip blind test remains owed later with fresh clips (pilot clips
are burned after reveal).**
Frozen code commit: `052e9ee0d3ec6a82e31f46398e8941cfcf542e41`
(local HEAD = GitHub main, verified 2026-12-14; tree clean).
Intake: 6/6 pilot clips received. Owner ruled long clips kept whole
and ordered the run 2026-12-14 13:23. Pilot run completed 2026-12-14
(frozen commit, all clip hashes verified before naming). Predictions
written to `PREDICTIONS.json` / `PREDICTIONS.md` before reveal;
PREDICTIONS.json SHA-256:
`57ebe5e3bd5110a6c8920caf95d0fc638496206511d913f18c55a8cafc0d089e`.
Status: SCORED 2026-12-14 after owner reveal — pilot FAIL
(2/6 strict, 3/6 generous texture matches; zero identity claims;
bar was >=5/6). See `SCORE.md`. Pilot clips burned; 12-clip blind
test still owed with fresh clips.
Protocol reference: `docs/blind-naming-protocol.md` in the TinyTunes repo
(at least 10 unseen clips, noises first, predictions written and hashed
before truth reveal, at least 80% texture agreement, zero identity claims).

## Received clips

| # | Submitted filename | Received (owner local) | Duration | Format | SHA-256 | State |
|---|---|---|---|---|---|---|
| 1 | `clip_2_0_26d1.wav` | 2026-12-14 12:10 Etc/GMT+6 | 28.29 s | WAV, stereo, 44.1 kHz, 16-bit, 4,990,482 bytes | `dbfb445687288905d0b848b9605b380c8a228cb75ed1656aecf25b0f814d75bc` | sealed, not analyzed |
| 2 | `clip_1_0_h73b.wav` | 2026-12-14 13:07 Etc/GMT+6 | 30.84 s | WAV, stereo, 44.1 kHz, 24-bit, 8,204,314 bytes | `2618866c50b793af4a5ce0da93565a175966d97402b988a9571460ebd09f2cb3` | sealed, not analyzed |
| 3 | `clip_3_1_suc7.wav` | 2026-12-14 13:07 Etc/GMT+6 | 220.73 s | WAV, stereo, 44.1 kHz, 16-bit, 38,937,428 bytes | `ba3caf0dd93c8be8f7abfed0e49b9cdb4ec8b21c9172230fd5be08fde2e16f19` | sealed, not analyzed; LONG — owner decision pending: keep whole or replace with 10–30 s excerpt |
| 4 | `clip_4_2_7wu7.wav` | 2026-12-14 13:07 Etc/GMT+6 | 60.00 s | WAV extensible float32, mono, 192 kHz, 46,080,228 bytes | `fdd3312da6aac1ec1ffabad1e4d8a52b7898fd53afcc1c293feee3d00086b55f` | sealed, not analyzed; LONG — owner decision pending: keep whole or replace with 10–30 s excerpt |
| 5 | `clip_5_0_ij96.mp3` | 2026-12-14 13:21 Etc/GMT+6 | 11.52 s | MP3, 44.1 kHz, 192 kbps first frame, 276,538 bytes | `a9d2eaf84cd3b3bbb3e927e10091ba502294ce674bef67a9bb2965be6ad3bd27` | sealed, not analyzed |
| 6 | `clip_6_1_d5zw.wav` | 2026-12-14 13:21 Etc/GMT+6 | 46.74 s | WAV float32, stereo, 44.1 kHz, 16,490,364 bytes | `7c716056386d3f95bf5aed9d7c6fb203754c90574a2c68bc17f70fb157005c4c` | sealed, not analyzed; LONG — owner decision pending: keep whole or replace with 10–30 s excerpt |

Original upload paths: `workspace/user/files/` + submitted filename.
Decoder check (code only, no clip run): frozen decoder owns PCM
8/16/24/32-bit and float32/64 WAV including WAVE_FORMAT_EXTENSIBLE,
so all four received formats are decodable in principle.

## Rules held during intake

- Owner keeps the private truth list; Muse does not ask for it until
  predictions are written, hashed, and committed.
- Filenames must not reveal the sound. A previous clip whose filename
  revealed its sound was excluded from blind evidence.
- No naming run until: bar locked by owner, full shuffled set received,
  code frozen at a stated commit.
