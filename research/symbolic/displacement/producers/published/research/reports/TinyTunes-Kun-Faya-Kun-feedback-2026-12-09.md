# TinyTunes — first real-song test: Kun Faya Kun
Date: 2026-12-09
File tested: `Kun_Faya_Kun_0_28d8.mp3` (18.8 MB)
Tool: `tinytunes-audio-perception`, CLI, `audio_perception.py` (no code changed)
Full JSON output: `kun-faya-kun-tinytunes-analysis.json` (same folder)

## Verdict in one line
It works on a real song — it did not crash, it produced a full structured result, and it correctly heard the song building up over time. But the real song exposed three limits the synthetic tests did not: it stops at 5 minutes, its tempo is fragile on a slow sparse song, and its "sections" are too fragmented to use.

## What it found (first 5 minutes only — see Limit 1)

| | Value |
|---|---|
| File length (probed) | 470.5 sec (~7 min 51 sec) |
| Length actually analysed | 300.0 sec (5 min 0 sec) |
| Sample rate / channels used | 16,000 Hz, mono (downsampled from the MP3) |
| Average loudness | -16.19 dB RMS |
| Peak loudness | -7.86 dB RMS |
| Reported dynamic range | 8.33 dB (peak minus average — see Limit 5) |
| Onsets found | 131 in 300 sec (~1 every 2.3 sec) |
| Estimated tempo | 60 BPM |
| Band balance (average over 5 min) | bass 0.42, mid 0.58, treble 0.006 |

### How the song builds — per minute
| Minute | Avg loudness | Peak | Onsets | Bass | Mid | Treble |
|---|---|---|---|---|---|---|
| 0:00–1:00 | -23.3 dB | -13.9 dB | 29 | 0.17 | 0.81 | 0.014 |
| 1:00–2:00 | -17.4 dB | -9.6 dB | 33 | 0.46 | 0.54 | 0.003 |
| 2:00–3:00 | -14.0 dB | -9.4 dB | 28 | 0.50 | 0.49 | 0.005 |
| 3:00–4:00 | -12.5 dB | -8.5 dB | 22 | 0.48 | 0.51 | 0.004 |
| 4:00–5:00 | -12.8 dB | -7.9 dB | 19 | 0.48 | 0.52 | 0.004 |

Reading: quiet, voice-led opening (mostly mid, little bass), then bass joins and the level rises about 10 dB from minute 0 to minute 3, then stays loud and steady. The loudest single 0.25-sec window was at 288.75 sec (-7.86 dB). That build-up is real and the tool caught it.

## What it got right
1. **It ran end-to-end on a real MP3** — decode, 1,200 windows of 0.25 sec, JSON out, exit 0. No crash on a long, real file.
2. **The loudness build-up is correct in shape** — minute 0 is clearly quieter than minutes 3–4, which matches a slow song opening and then filling in.
3. **Onset sparseness fits the song** — 131 onsets in 5 minutes is sparse, as expected for Kun Faya Kun, not a fast beat track. It did not invent a dense beat grid.
4. **It stayed inside its own claims** — the output itself lists its limitations (signal only; no lyrics, genre, or emotion; tempo is an estimate).

## What the real song exposed — honest limits

### 1. It only analysed the first 5 minutes (biggest finding)
The song is 470.5 sec long. The tool's `MAX_SECONDS = 300.0` cap cut it off, so the last ~2 min 51 sec were never analysed and nothing in the headline summary says "incomplete" — you have to compare `duration_sec: 300.0` with `probed_duration_sec: 470.5` to notice. For a first test this is fine, but for real use the summary should warn clearly, or the cap should be raised / made chunked.

### 2. Tempo 60 BPM is fragile here
The code keeps only onset gaps between 0.27 and 1.5 sec (61 of 130 gaps), takes their median (exactly 1.0 sec), and reports 60 / 1.0 = 60 BPM. The median gap over *all* onsets is 1.75 sec. So 60 BPM is the median of the short gaps only, after throwing away the longer, sparser gaps that are characteristic of this song. Treat it as "slow, roughly one beat a second in the denser parts", not as a verified tempo.

### 3. Treble ~0.006 does not mean the song has no treble
The tool downsamples to 16 kHz mono and only measures up to 4,500 Hz, with "treble" defined as 2,000–4,500 Hz — a very narrow slice. A near-zero treble number is mostly an artifact of that narrow band and the downsampling, not a fact about the recording. Same caution for the bass/mid split: it is coarse, as the synthetic tests already showed.

### 4. "Sections": 387 fragments, not song structure
The output lists 387 sections, flipping between quiet / steady / peak every 0.25–1 sec in the early minutes. That is just the per-window energy label changing, not intro / verse / chorus structure. An agent reading `sections` as structure would be misled.

### 5. "Dynamic range 8.33 dB" understates the real range
It is defined as peak minus *average* (-7.86 minus -16.19). The quietest non-silent windows reach about -41 dB, so the heard range from quietest to loudest is roughly 33 dB. The 8.33 dB number is a peak-vs-average figure, not the full range — the label should say so.

## What I did NOT test this time
- No lyrics, genre, emotion, or singer identification — the tool does not claim those, and I did not ask it to.
- No stdio / HTTP API run on this file — the CLI run above is the test; the API was already verified live on synthetic files earlier today.
- Nothing after 5:00 in the song — unanalysed, see Limit 1.

## Suggested next steps (proposals only — nothing changed)
1. Make the 300-sec truncation loud in the summary (e.g. `truncated: true`, analysed vs probed duration), or analyse in chunks.
2. Report tempo with its evidence (median gap, how many gaps were kept vs dropped), or mark it low-confidence on sparse audio.
3. Merge the 387 micro-sections into longer stable sections before calling them sections.
4. Rename / clarify dynamic range, and widen or label the treble band honestly.

No code was changed for this test. The next move is yours: say which of 1–4 (if any) you want built first, and I will propose that change before acting on it.
