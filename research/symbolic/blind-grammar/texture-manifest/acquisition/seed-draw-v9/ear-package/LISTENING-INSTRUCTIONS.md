# Texture ear package — listening instructions

Prediction hash is shown in the report before listening. Stop before
reveal/score: you name first, in your own words.

## Session 1 — calibration (separate session, 8 clips)

Listen to `calibration/Clip01.mp3` … `Clip08.mp3` one by one.
For each clip, before moving to the next:

1. Say the clip number back (identity echo-back): "Clip03 is …"
2. Name what you hear in your own words (English or Bangla) —
   the sound/material/texture, as you would describe it to someone
   who cannot hear it.
3. Only after you name it will the category be shown to you.
   Calibration is learning the distinctions; it is not scored.

Do not use "the rest are X". Every clip gets its own name.
Replay is allowed. If unsure, say unsure plus your best name.

## Session 2 — scored ear (24 clips, separate session)

Listen to `scored/Clip01.mp3` … `Clip24.mp3` one by one, same way:
clip number echo-back + your own-words name for every clip.
No category, machine name, or answer is shown during this session.
Replay allowed. Unsure + best name is a valid answer; silence /
no name counts as disagreement.

## Burden and breaks

Calibration 8 + scored 24 clips, honestly ~45–70 minutes total.
Split into sessions of at most ~25 minutes; calibration and scored
must be separate sessions. Zero collection burden.

## Loudness

Clips are gain-only adjusted toward −16 LUFS, true peak ≤ −1 dBTP,
no limiter, no EQ. Achieved loudness per clip is recorded in
`LOUDNESS.json`. Keep your playback volume steady across clips;
if a clip is too quiet/loud to judge, say so with its clip number
instead of guessing.

Loudness v2 note: gain-only could not reach −16 LUFS on peak-capped
clips (worst −37 LUFS, inaudible). Those clips use a limiter only to
reach audible loudness (21/32 clips, recorded per clip in
LOUDNESS.json); no EQ. Delivered: 30/32 within ±1 LU of −16.
