# TinyTunes — 300-second limit removed (time-based sequence)
Date: 2026-12-09
Branch: `tinytunes-remove-300s-cap`, commit `fcb0938` (local only, NOT pushed)
Baseline: main `2825c37`, tree clean, 9/9 tests passed before the change
Patch: `workspace/tinytunes-work/tinytunes-remove-300s-cap.patch`
Full new Kun Faya Kun result: `workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json`
Old (first-300s only) result kept for comparison: `workspace/your_files/kun-faya-kun-tinytunes-analysis.json`

## Task card (Modder v3)
- **Target:** `VAG-gomi/tinytunes-audio-perception`, your private repo, at `2825c37`
- **Owner/permission:** you own it; you confirmed "remove the limit but keep the 0.25-second windows"
- **Requested behaviour:** remove the 300-second limit; analyse in time order, second by second in sequence
- **Must remain unchanged:** 0.25 s windows, Goertzel bass/mid/treble, onset/tempo logic, schema `tinytunes.audio-perception/v1`, 512 MB file guard, no upload
- **Risk:** medium — a naive removal would load a whole long file into memory at once
- **Rollback:** branch `tinytunes-remove-300s-cap`; main untouched at `2825c37`; `git checkout main` returns to baseline

## What changed (6 files, +123 / -33)
- `audio_perception.py` — the main change. `MAX_SECONDS = 300.0` is gone. `analyze_audio(max_seconds=None)` now means the whole file. Decoding is chunked: 60 seconds at a time, in time order, one chunk after another. 60 s is a multiple of 0.25 s, so no window is split across a chunk boundary. Only one chunk's samples are held in memory at a time. Passing `--max-seconds 120` (CLI, stdio, API) still limits to 120 s from the start, as before.
- `api_server.py` — no longer imports the removed cap; `/v1/capabilities` now reports `"max_seconds": null` (no cap).
- `client.py` — no longer rejects `max_seconds` above 300; it only requires at least 1. The tool schema no longer has maximum 300.
- `README.md` — says there is no duration cap, analysis is in time order in 60 s chunks, 512 MB file bound remains.
- `tests/test_audio_perception.py` — new test: a 301 s fixture is analysed in full (duration > 300, > 1200 windows), and `--max-seconds 1` on the same file still gives exactly 4 windows.
- `tests/test_client.py` — the old test that expected 301 to fail is updated: 301 now passes local validation and reaches the server; 0 is now the invalid case.

## Verification — all observed, not inferred
| Check | Result |
|---|---|
| Full test suite | **11/11 pass** (was 9/9; 2 new tests), 13.0 s |
| Kun Faya Kun, full file | **duration 470.516 s = probed 470.5161 s**, 1,882 windows, no gaps in the timeline (every window's end = next window's start, including at 60/120/180/240/300/360/420 s) |
| First 300 s vs baseline | **0 differences in rms/bands across all 1,200 windows** — chunking did not change the per-window measurements |
| Onsets | 202 total: 131 in the first 300 s (same as before) + **71 new onsets after 300 s** |
| Tempo | still 60 BPM |
| CLI `--max-seconds 120` | still works: duration 120.0 s, 480 windows |
| stdio, no limit given | works: `max_seconds: 120` in the test request gave 120 s; full-file default verified by CLI run |
| API capabilities | `max_seconds: null`, health ok |

### Kun Faya Kun, full-file summary (new)
Average -16.58 dB, peak -7.74 dB, dynamic range 8.85 dB, tempo 60 BPM, 202 onsets.
Minutes 5–7, which were never analysed before: minute 5 avg -16.3 dB, 29 onsets; minute 6 avg -13.3 dB, 30 onsets; minute 7 (last 50.5 s) avg -22.2 dB, 12 onsets — the song quiets at the end, though it still peaks at -7.7 dB.

### One honest side-effect to know
Energy labels (`quiet` / `steady` / `peak`) are set from quartiles over the *whole* analysed file. Because the full file has more loud material, 25 of the first 1,200 windows changed label (mostly `steady` → `quiet`). Their loudness and band numbers did not change at all. This is a consequence of analysing the full file, not a chunking error.

## Update — streaming decode (same day, your order)
The 60 s chunk version above was accurate but slow: Kun Faya Kun took 22.8 s, because each chunk re-decoded the file from the start up to that chunk (about 11 s of ffmpeg time). On your order I replaced it with a single streaming decode: one ffmpeg process, read one 0.25 s window at a time, in time order, only one window in memory.
- Commit `23541b6` on the same branch (patch file now covers both commits, 510 lines).
- **Kun Faya Kun now takes 10.2 s, down from 22.8 s.**
- **Result is identical:** 0 differing timeline entries, same summary (-16.58 dB avg, -7.74 dB peak, 202 onsets, 60 BPM), same onsets and sections as the chunked version.
- Tests still **11/11 pass**; a ResourceWarning from unclosed ffmpeg pipes found during verification was fixed (0 warnings after the fix).
- A bad file still fails loudly: CLI exits 1 with a clear ffmpeg error, stdio returns `ok: false`.
- The fast-seek alternative was tested and rejected: it shifts the first window of each chunk by up to 0.45 dB.

Remaining speed: about 7–8 s of the 10.2 s is the Goertzel band measurement, once per 0.25 s window. Making that faster would mean measuring bands less often (coarser output) — not done here, and not decided.

## What is NOT done
- **Nothing has been pushed to GitHub.** The commit exists only on this machine, on the branch above. Main is untouched.
- Tempo, sections, treble and dynamic-range items from the earlier feedback are NOT changed here — this step was only the limit removal, as you ordered.

## Update — Ideas 1+2 built (same day, your order)
Metric-maths repo scan, Ideas 1 and 2, built together. Commit `70caa1f` on the same branch (still local only, main untouched).
- Idea 1: the RMS sum is now accumulated inside the first Goertzel pass instead of a separate `sum(sample*sample ...)` walk over every window.
- Idea 2: the 12 Goertzel coefficients are precomputed once in `GOERTZEL_COEFFICIENTS` instead of per window per frequency.
- **Correction found by the new test — the scan's "bit-identical" claim was wrong.** CPython's `sum()` uses compensated summation, while the fused loop adds naively. Measured difference: ~5e-13 on a sum of ~245 (relative ~2e-15). That changes rms_db by far less than its 0.01 dB rounding, so every reported value is still identical — but the code comment and test now state the bound honestly instead of claiming bit-identical.
- **Verified:** 12/12 tests pass (new test checks the fused sum to 1e-12 relative and the coefficients exactly). Kun Faya Kun: **9.49–9.88 s across 3 runs, was 10.16 s** — a saving of about 0.5 s (~5%), not the ~2 s / 20% the scan estimated from profiled time (the profile overstated the RMS share). Timeline, summary, onsets and sections identical to the streaming version: **0 differing windows in 1,882**.
- Also fixed during verification: `/tmp` had filled up (512 MB tmpfs, 100% full) with the repo scan's clone directories in `/tmp/scan*` (~500 MB). Those scan clones were removed after the report was saved; `/tmp` is back to 1% used. The Kun run that hit "No space left on device" was that, not the tool.

## Next step — your decision
Say the word and I will push branch `tinytunes-remove-300s-cap` to your GitHub repo. Or say "merge it to main" and I will ask you to confirm that separately before merging.
