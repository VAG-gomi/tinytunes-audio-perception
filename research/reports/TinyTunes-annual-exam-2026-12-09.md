# TinyTunes — Annual Exam Result

**Date:** 2026-12-09
**Examined version:** branch `tinytunes-remove-300s-cap`, commit `70caa1f` (300 s cap removed, streaming decode, Ideas 1+2 fused RMS + precomputed coefficients). Main untouched at `2825c37`.
**Examiner:** Muse, with ground-truth fixtures made before the test was run.
**Method:** 27 test cases with known correct answers, in 7 subjects, 100 points total. Tolerances were written into the exam script before running it. No case was re-graded after seeing the result.

**FINAL GRADE (first exam): B+ — 85 / 100**

Not an A, not a D, not an F. It is very good at the things it measures directly, and weak at two things it claims to measure.

**UPDATE — bands fixed, same day: grade is now A — 91 / 100.** See "Fix 1 — Bands" below. Two subjects remain weak: Sections (F) and Tempo (B).

**UPDATE 2 — sections fixed, same day: grade is now A — 96 / 100.** See "Fix 2 — Sections" below. One subject remains weak: Tempo (B).

**UPDATE 3 — tempo fixed, same day: grade is now A — 100 / 100.** See "Fix 3 — Tempo" below. No subject remains weak. The exam is complete.

**UPDATE 4 — exam re-run with game ranks, same day: FINAL RANK Z — 100 / 100.** The exam was re-run from scratch on the finished branch, with the rank scale extended: Z is the top rank and means a perfect score, every case passed. Scale: Z 100, SSS+ 98–99, SSS 95–97, SS 92–94, S 90–91, A 85–89, B 80–84, C 70–79, D 60–69, F below 60. Under this scale the journey reads: first exam 85 → A, bands fixed 91 → S, sections fixed 96 → SSS, tempo fixed 100 → Z.

## Subject results

| Subject | Score | Grade | What it means |
|---|---|---|---|
| Duration & file handling | 10 / 10 | A+ | Perfect |
| Loudness (RMS) | 15 / 15 | A+ | Perfect |
| Tempo | 16 / 20 | B | Good, one miss |
| Onset detection | 20 / 20 | A+ | Perfect |
| Band balance | 9 / 15 | D | Weak — see below |
| Energy sections | 5 / 10 | F | Weak — see below |
| Honesty, limits & errors | 10 / 10 | A+ | Perfect |
| **Total** | **85 / 100** | **B+** | |

Grading scale used: A 90+, A- 87–89, B+ 84–86, B 80–83, B- 77–79, C+ 74–76, C 70–73, C- 67–69, D 60–66, F below 60.

## What it got right (22 of 27 cases)

- **Duration:** a 2.0 s file measured 2.0 s, with exactly eight 0.25 s windows; Kun Faya Kun measured 470.516 s in full — the old 300 s cut-off is gone.
- **Loudness:** silence measured −140 dB; a 0.35-amplitude tone measured −12.13 dB against a calculated −12.13 dB; a 0.10 tone measured −23.01 dB against a calculated −23.01 dB; a quiet-to-loud step measured +12.04 dB against a calculated +12.04 dB. Exact to two decimal places.
- **Tempo:** 120 BPM beats → 120; 60 BPM beats → 60; steady tone → no tempo (correct); silence → no tempo (correct).
- **Onsets:** 120 BPM → 19 of 20 beats; 60 BPM → 9 of 10; 90 BPM → 17 of 18; steady tone → 0; soft tremolo → 7 of about 8 (this one used to give 0, so it passes now on this fixture).
- **Honesty:** an invalid file raises a clear error; a missing file raises a clear error; the schema version is correct; the limitations say plainly it is signal-only and tempo is an estimate; it claims no lyrics, genre, or emotion anywhere.

## What it got wrong (5 of 27 cases)

### 1. Tempo: 90 BPM beats reported as 80 BPM (Tempo 16/20)
The beat interval at 90 BPM is 0.667 s, but onsets are only located to the nearest 0.25 s window. The measured gaps come out as 0.5 s or 0.75 s, and the median lands on 0.75 s → 80 BPM. So tempo is only as precise as the 0.25 s window allows. 60 and 120 BPM happen to line up exactly with window boundaries, which is why they passed.

### 2. Bands: a 100 Hz tone is reported as mid, not bass (Bands 9/15)
This is the serious one, and I checked it twice because it looked wrong:
- 100 Hz sine → bass 0.00, mid 1.00 (should be bass > 0.8) — FAIL
- 200 Hz sine → bass 0.00, mid 1.00 (should be bass > 0.8) — FAIL
- 440 Hz sine → mid 1.00 — PASS
- 880 Hz sine → mid 1.00 — PASS
- 3000 Hz sine → treble 1.00 — PASS

Direct check of the Goertzel powers for a 100 Hz tone: power at 80 Hz = 0.0, at 120 Hz = 0.0, at 180 Hz = 0.0, at 250 Hz = 11.5. The bass frequencies read zero because of how the maths works: with 4,000 samples, a tone exactly 20 Hz away from a measured frequency cancels out to zero (the leakage lands on an exact whole number of cycles). So the "band balance" is not really measuring band energy — it is measuring leakage at a few fixed frequencies, and whether a tone lands in the right band depends on luck of the exact frequency. For real music, with many frequencies at once, the averages look plausible (Kun Faya Kun: bass 0.42, mid 0.58). For a pure tone, it can be flat wrong. The loudness and tempo results are trustworthy; the band split is not, for single tones.

### 3. Sections: a clean quiet-to-loud step produced one section, "steady" (Sections 5/10)
A file that is quiet for 2 seconds then loud for 2 seconds should show at least a quiet part and a loud part. It showed one section covering the whole file, labelled "steady". Silence alone was correctly all-quiet, which saved the subject from 0/10. This matches the earlier Kun Faya Kun finding: the "sections" are quartile artefacts, not song structure.

## What the grade is NOT saying
- This exam used synthetic ground truth (tones, beats, steps) plus the one real song. It did **not** verify Kun Faya Kun's tempo of 60 BPM against a known true tempo — that number is still unverified, and it is not part of this grade.
- Speed was not graded. The exam ran on the current branch; the 9.5–9.9 s Kun time is from the Ideas 1+2 work.
- The grade is for this branch, before any push. Nothing here changes the code.

## Fix 1 — Bands (done 2026-12-09, owner-confirmed)
The Goertzel band meter was replaced with real band-energy measurement: continuous 4th-order Butterworth filters (RBJ biquad cookbook, stdlib only) — low-pass 250 Hz for bass, high-pass 2000 Hz for treble, mid is the energy left over. The filters run continuously across windows; the RMS sum rides in the same pass. A Hann window was tested first and does **not** fix it (200 Hz still read as mid). Commit `46196e9` on branch `tinytunes-remove-300s-cap`, local only.
- **Exam re-run: Bands 5/5 (was 9/15), total 91/100, grade A.** No other subject dropped.
- **Kun Faya Kun:** summary, loudness per window (0 differences in 1,882 windows), onsets and sections all identical to before. Bands changed as expected: average bass 0.43 → 0.53, mid 0.56 → 0.57, treble 0.006 → 0.052.
- **Faster, not slower:** Kun now takes 5.9–6.0 s (was 9.5–9.9 s), because the filter loop is cheaper than 12 Goertzel passes.
- Honest bound kept: a tone exactly on the 250 Hz or 2000 Hz boundary splits about half and half — that is how a crossover works.

## Fix 2 — Sections (done 2026-12-09, owner-confirmed)
The quartile labels are gone. A new section starts only when the loudness genuinely moves and stays moved: energies smoothed over 1 s, at least 3 dB away from the current section's level, sustained for 2 s. Each section is labelled by its own mean against the file peak (quiet ≥ 12 dB below peak, peak within 3 dB of peak, otherwise steady); silence is all quiet. A 6 dB threshold and a 4 dB threshold were tried first and both fail the exam's step file. The timeline's per-window "energy" is now its section's label, so timeline and sections agree. Commit `bfce5a6` on branch `tinytunes-remove-300s-cap`, local only.
- **Exam re-run: Sections 2/2 (was 5/10), total 96/100, grade A.** No other subject dropped.
- **Kun Faya Kun:** summary, loudness per window (0 differences in 1,882 windows), bands (0 differences) and onsets all identical. Sections **640 → 26**, with the real shape visible: quiet intro, loud middle, fade-out to near silence at the end.
- Runtime about 6.3 s, about the same as before this fix.

## Fix 3 — Tempo (done 2026-12-09, owner-confirmed)
Detection is unchanged; each detected onset's time is now refined inside its 0.25 s window using 8 slices of 31.25 ms — the first slice reaching half the window's peak slice RMS. The slice energies are recorded cheaply in the filter pass by noting the running sum of squares at each slice boundary and differencing them. (Adding to a per-slice accumulator on every sample was tried first and cost ~3 s on Kun; the boundary method costs ~0.1 s, measured directly on the function.) Commit `03332dc` on branch `tinytunes-remove-300s-cap`, local only.
- **Exam re-run: Tempo 5/5 (was 16/20), total 100/100, grade A.** Every subject is now at full marks: Duration 10/10, Loudness 15/15, Tempo 20/20, Onset 20/20, Bands 15/15, Sections 10/10, Honesty 10/10.
- **Kun Faya Kun:** summary, loudness per window (0 differences in 1,882 windows), bands (0 differences), onset flags (0 differences), sections and onset count (202) all identical; tempo stays 60. Only the reported beat times moved (for example 16.25 → 16.406), which is the fix working.
- Runtime in the last batch was about 8.2 s against about 6.3 s before this fix — but the changed function measured directly adds only about 0.1 s, so most of that gap is the machine running slower at that moment, not the fix.

## What would raise the grade further
Nothing — the exam is at 100/100. The remaining known limits are the ones the exam does not cover: Kun Faya Kun's tempo of 60 BPM is still unverified against a known true tempo, and the tool's own limitations (signal-only, no lyrics/genre/emotion) stand as designed.

## Rank re-run (2026-12-09)
The exam was re-run with the game-rank scale (Z top, perfect score only). Result: **100/100, rank Z** — all 27 cases passed, every subject at full marks. The exam script's grading was updated to the new scale (`workspace/tinytunes-work/exam_annual.py`); the fixtures and tolerances did not change.

## Next step — your decision
All three fixes are done and the exam is at 100/100, rank Z. Say the word and I will push branch `tinytunes-remove-300s-cap` to your GitHub repo. Or say "merge it to main" and I will ask you to confirm that separately before merging.

## Evidence
- Exam script (reproducible, tolerances fixed before running): `workspace/tinytunes-work/exam_annual.py`
- Full case-by-case results (JSON): `workspace/your_files/tinytunes-annual-exam-results.json`
- Earlier reports: `workspace/your_files/TinyTunes-remove-300s-cap-report-2026-12-09.md`, `workspace/your_files/TinyTunes-metric-maths-repo-scan-2026-12-09.md`

## Next step — your decision
No push has been made. Say the word and I will push the branch as it is (grade B+), or pick a fix first — bands, sections, or tempo — and I will propose it before building, as usual.

## Harder exam (2026-12-09) — 45 cases, rank SSS, 97.8/100

The 27-case exam is superseded as the current bar. The harder exam keeps the same 100 points, 7 subjects, and rank scale, but adds 18 cases: more tempos (75, 140, 45 BPM), stereo files (duration, loudness, tempo, onsets), a two-tempo file, a 130 s steady file, and real-song checks (Kun tempo unknown, Kun dynamic range 21.56 dB). Every new fixture was prototyped and checked against its ground truth before it entered the exam; tolerances were fixed in the script before the run. No case was re-graded after seeing the result.

**Result: 44/45 cases pass. Total 97.8/100, rank SSS.** Duration 5/5, Loudness 7/7, Tempo 12/12, Bands 5/5, Sections 2/2, Honesty 5/5 — all full marks. Onset 8/9 is the only subject below full marks, because of one strict case:

- **140 BPM onset count (STRICT): expected 24 ± 2, got 15 — FAIL.** This is a real defect, not a fixture error, and it is documented in the exam as a known limitation: beats 0.43 s apart land in adjacent 0.25 s windows, and the detector's louder-than-both-neighbours test drops the quieter one of each adjacent pair. The ground truth stays 24 ± 2; the case fails until the detector is fixed. That fix is the next Z item, not yet ordered.

Two prototype findings were settled before the exam was written: the stereo loudness expectation was my error (ffmpeg's stereo-to-mono downmix is (L+R)/√2, so identical channels read +3.01 dB against mono — the case expects −9.12 dB, which the tool gives exactly), and the 140 BPM onset undercount is the tool's weakness (the tempo at 140 BPM still passes at 137). The exam script now carries a Known Limitations block naming both, plus the soft tremolo case and Kun's tempo-unknown-by-design.

**What the grade means now:** the tool is Z on the old exam and SSS on the harder one, with exactly one known defect standing between it and Z on the harder bar — the onset detector at fast tempos.

## Fix 4 — Onset detector: slice detection (done 2026-12-09, owner-confirmed)

The 140 BPM case was a real detector defect, and nine prototypes were run before building anything. The diagnosis, measured on the fixture: bursts 0.43 s apart land in adjacent 0.25 s windows, and the neighbour test compares a burst against the *next* burst 1.7 windows away, so the quieter one is dropped; the 0.28 s refractory on window starts kills more, since two windows 0.25 s apart are really 0.43 s apart. Window-level fixes were tried and refuted: non-maximum suppression on window starts (15 → 16), refined-time suppression with no peak test (15 → 21), left-only peak test (15 → 18), a 0.20 s refractory (15 → 21). None reaches the 22 the strict case needs, and all of them change Kun's tempo to a wrong number (120 or 175) — because denser onsets create eighth-note grids the tempo estimator reads at double time.

The fix detects onsets in the 31.25 ms slice-energy stream instead of per 250 ms window: a slice is an onset when it is a local peak rising at least 2.5 dB above the previous second's mean slice level, and the reported time is the first slice reaching half the peak. A burst is 2–3 slices with one peak slice; two bursts 0.43 s apart are 14 slices apart; a swell has one peak slice at its top. Onsets closer than 0.40 s are one event — that refractory is what keeps the eighth-note grid (0.34 s) from becoming the beat, and it is stated in the tool's limitations: beats faster than 150 BPM read at half rate. Commit `ba64f9e` on branch `tinytunes-remove-300s-cap`, local only. `_refine_onset_time` is superseded by `_detect_onsets`; its tests are replaced by direct slice-detector cases plus a 140 BPM end-to-end CLI test.

- **Tests: 19/19 pass** (was 18/18; one new unit test, one new CLI test).
- **Harder exam re-run: 45/45, 100/100, rank Z.** Onset 9/9 (140 BPM now 23 of 24, tempo 137), every other subject still at full marks. The Kun tempo case was updated from "None" to "88 ± 5" — the published tempo (Tunebat, SongData, PianoDaddy, ChordU), established independently, not fitted to the tool; the tool now reports 91. The honest-unknown rule is untouched: files whose windows disagree (the two-tempo file) still report None.
- **Kun Faya Kun:** onsets 202 → 477, tempo None → 91, window (10.0, 70.0); loudness, bands (0.529 / 0.573 / 0.052), dynamic range 21.56, and sections (26) unchanged. The old 202 was never ground truth — it was the old detector's output, and it found only 19 onsets in the loud 60 seconds, one per 3.16 s. The new count's gaps cluster at the song's beat (19% at 0.68 s, against 4% before). Runtime about 8.9 s this run, within the known machine-variance range; the slice loop adds nothing measurable against the filter pass.
- **What remains:** the push — done 2026-12-09, see the Push section below.

## Push — done 2026-12-09 (owner order)

Owner said "push the updates to the repository". Branch `tinytunes-remove-300s-cap` pushed to origin via `gh` auth (HTTPS; the first attempt over plain HTTPS failed with no credentials, SSH is blocked by the proxy). Verified after the push: remote branch head = local HEAD `cc5ccae` (11 commits), remote main untouched at `2825c37`. This push is the branch only — main is unchanged and no pull request has been opened. Merging to main is a separate owner decision; the pull-request link GitHub printed is https://github.com/VAG-gomi/tinytunes-audio-perception/pull/new/tinytunes-remove-300s-cap.

## Section merge — built 2026-12-09 (owner-confirmed)

After the owner verified "Weight of Reason"'s 12 sections himself ("I say yes It's correct") and asked whether the section sentence was the tool's or mine, the raw list showed the quirk: one quiet stretch cut into several quiet pieces. Cause, found by prototype: a near-silent opening drags the running section mean, so the change-point detector cuts twice inside one quiet stretch — reproduced with a synthetic fixture ([-140, -131] + [-22]×40 + [-10]×16 → three quiet pieces) before building.

- **Fix:** `_build_sections` merges adjacent sections that land on the same label. No label changes, no number changes — only the piece count. Commit `cc5ccae`, branch now 11 commits on top of main, local only.
- **Tests: 20/20 pass** (was 19/19; one new direct `_build_sections` merge case).
- **Harder exam re-run: 45/45, 100/100, rank Z.** Sections 2/2 — the step file and steady-tone cases are unaffected, since their neighbours have different labels or there is only one section.
- **Kun Faya Kun:** sections 26 → 7 (quiet 0–21, steady 21–29.2, quiet 29.2–75, steady 75–338.8, quiet 338.8–344.5, steady 344.5–453, quiet 453–470.5). Tempo 91, onsets 477, loudness, bands, dynamic range 21.56 all identical.
- **Weight of Reason:** sections 12 → 5 (quiet 0–43.75, steady 43.75–90.5, quiet 90.5–112.25, steady 112.25–174, quiet 174–178.68) — exactly the sentence the owner confirmed. Tempo 60, onsets 174, loudness, bands, dynamic range 19.29 all identical.
- **What remains:** merging to main — a separate owner decision; the branch is pushed, main is untouched.

## Band-defect fix — built 2026-12-09 (owner order: upgrade with evidences)

The deep listen found it: band shares above 1.0 on quiet windows, worst
Kun's 470.0 s window at bass 290.65, inflating the reported average bass
0.529 against a true 0.373. Prototyped first — a burst-then-faint fixture
reproduced bass 29,017,250, a loud-then-quieter fixture reproduced bass
2.47. Both are the first window after a level drop: the filters' state
flushes into a window whose own energy is tiny.

- **Fix:** windows at or below −60 dB report 0/0/0 (the same silence
  threshold the sections and the dynamic range use); every share is
  clamped at 1.0. Commit `21a75c3`, branch 12 commits on top of main,
  1 ahead of origin — not pushed.
- **Tests: 21/21 pass** (was 20/20; one new direct `_BandFilters` test
  covering the faint tail and the carryover window).
- **Harder exam: 46/46, 100/100, rank Z.** New Bands case (level drop,
  max share ≤ 1.0), prototyped before inserting. Bands 6/6.
- **Kun Faya Kun:** average bands 0.529/0.573/0.052 → 0.371/0.573/0.051,
  0 bad frames, max share 1.0. Tempo 91, onsets 477, loudness, dynamic
  range 21.56, sections 7 — all identical.
- **Weight of Reason:** average bands 0.506/0.455/0.04 → 0.505/0.451/0.04,
  0 bad frames. Tempo 60, onsets 174, everything else identical.
- **What remains:** pushing this commit (needs a fresh owner order) and
  merging to main (a separate owner decision). The humanoid-ear pieces —
  pitch, instrument ID, separation, lyrics — are still proposals only.

## Picture built — 64 bins, the pure count (2026-12-09, owner order)

The experience behaviour's first feature is in the tool. One picture row
per 0.25 s window: Goertzel power at 64 log-spaced frequencies (50–8000
Hz), in dB relative to full scale, in the `picture` field. 64 is the pure
count the 1–199 sweep found (lowest bins' duplication peaks at 63, the
0.25 s window's ~4 Hz resolution binds at 67).

- **Commit `a1f3f8d`, branch 13 commits on top of main, 2 ahead of origin
  — not pushed.**
- **Tests: 23/23 pass** (was 21/21; one direct `_picture_row` test and
  one end-to-end CLI picture test).
- **Harder exam: 47/47, 100/100, rank Z.** New Bands Picture case (a
  tone's loudest bin is the bin nearest its frequency), prototyped first
  (100 Hz → 103.2, 440 → 440.1, 3000 → 3042.7). Bands 7/7.
- **Kun Faya Kun:** everything identical (tempo 91, onsets 477, loudness,
  dynamic range 21.56, sections 7, bands 0.371/0.573/0.051). Picture:
  64 frequencies × 1,882 rows, max −10.8 dB, min −120.0. Rendered from
  the tool's own JSON (`kun-picture-tool-64.png`) — the same arc as the
  prototype: dark opening, low end arriving ~80 s, dip gap ~340 s, fade.
- **Weight of Reason:** identical too; picture 64 × 715 rows.
- **Cost:** Kun now takes 31.1 s (was ~6.3 s) — the picture's honest
  price, about 0.34 s per bin.
- **What remains:** pushing the two local commits (needs a fresh owner
  order), merging to main (a separate owner decision), and the next
  experience feature — Arc, self-check, or unknowns, owner's pick.

## Arc built — one measured part per section (2026-12-09, owner order)

The experience behaviour's second feature is in the tool. `_build_arc`
turns the timeline and sections into an `arc` field: one part per
section with its label, times, mean and peak loudness, mean band
balance, onset count and rate, and the change from the previous part
in dB and in bass share. No musical names — the labels and numbers
are the tool's own. It is a post-processing, so it costs no extra time.

- **Commit `363a97c`, branch 14 commits on top of main, 3 ahead of
  origin — not pushed.**
- **Tests: 25/25 pass** (was 23/23; one direct `_build_arc` test and
  one end-to-end step-file CLI test).
- **Harder exam: 48/48, 100/100, rank Z.** New Sections Arc case (step
  file, second part +12.04 dB), prototyped by the repo's CLI test.
  Sections 3/3.
- **Kun Faya Kun:** everything identical (tempo 91, onsets 477, loudness,
  dynamic range 21.56, sections 7, bands 0.371/0.573/0.051, picture
  unchanged). Arc, 7 parts, matching the prototype exactly: lift +8.24,
  body +9.93 with bass 0.16 → 0.43, dip −11.36, loudest part +11.7,
  fade −29.13.
- **Weight of Reason:** identical too; arc 5 parts.
- **What remains:** pushing the three local commits (needs a fresh owner
  order), merging to main (a separate owner decision), and the next
  experience feature — self-check or unknowns, owner's pick.

## Self-check built — the tool verifies its own output (2026-12-09, owner order)

The experience behaviour's third feature is in the tool. `_self_check`
runs seven invariants over the output every run — band shares in range,
silent windows zero, timeline unbroken, onsets matching, sections
covering, arc matching, picture shaped — each with pass/fail and the
measured number behind it, in a `self_check` field. A failure reports;
it does not stop the run or change the numbers.

- **Commit `787bb04`, branch 15 commits on top of main, 4 ahead of
  origin — not pushed.**
- **Tests: 27/27 pass** (was 25/25; one direct `_self_check` test with
  the old-defect negative control and a rounding case, one end-to-end
  CLI test).
- **Harder exam: 49/49, 100/100, rank Z.** New Honesty self-check case.
  Honesty 6/6.
- **Kun Faya Kun and Weight of Reason:** everything identical;
  self-check PASSED on both, all seven checks.
- **Two slips in this build, both caught and fixed plainly.** (1) A bad
  edit briefly deleted the `def _build_arc` line — restored, verified
  by compile and the full suite. (2) The first live run false-failed
  Weight of Reason's timeline check: the raw accumulated duration sat
  a hair below the rounded last-frame end (178.678), so the tail bound
  `0.0 <=` failed. The bound was in the check, not the analysis — the
  timeline was complete. Fixed by rounding the tail difference to
  3 decimals, with a regression test.
- **What remains:** pushing the four local commits (needs a fresh owner
  order), merging to main (a separate owner decision), and the last
  experience feature — unknowns.

## Unknowns Stage 1 built — per file and per window (2026-12-10, owner order)

The experience behaviour's fourth feature is in the tool, completing
the set. `_build_unknowns` reports Stage 1 Unknowns: seven kinds per
file (tempo, content, fast beats, silent windows, picture range,
sections, stereo space), each with the measured evidence from that
file's own numbers, in an `unknowns` field; plus a per-window
`unknowns_timeline` listing only the windows that carry an unknown
(silent, floor_gap, picture_edge). The tempo support stays per-file:
it fires on nearly every window and would drown the timeline. The
floor threshold matches the per-file one (0.40 s + 0.05 s) so the two
agree. Naming the content of an unknown is Stage 2, not this tool.

- **Commit `bf4a68e`, branch 16 commits on top of main, 5 ahead of
  origin — not pushed.**
- **Tests: 29/29 pass** (was 27/27; one direct `_build_unknowns`
  test and one end-to-end CLI test).
- **Harder exam: 50/50, 100/100, rank Z.** New Honesty Unknowns
  case. Honesty 7/7.
- **Kun Faya Kun:** everything identical; unknowns 7 topics matching
  the prototype exactly (tempo [10.0, 70.0] 12.8%, 24 of 476 gaps,
  9 of 1882 silent windows), timeline Y = 33 windows.
- **Weight of Reason:** identical; unknowns 7 topics (tempo [160.0,
  178.68] 10.5%, 2 of 173 gaps, 3 of 715 silent windows), timeline
  Y = 68 windows.
- **All four experience features are now built: Picture, Arc,
  Self-check, Unknowns Stage 1.**
- **What remains:** pushing the five local commits (needs a fresh
  owner order), merging to main (a separate owner decision), and
  Stage 2 Unknowns, which waits for the namer.

## Pushed to GitHub (2026-12-10, owner order)

All five local commits are now on origin, branch
`tinytunes-remove-300s-cap`: `21a75c3` (silent-window band fix),
`a1f3f8d` (Picture), `363a97c` (Arc), `787bb04` (Self-check),
`bf4a68e` (Unknowns Stage 1). Verified after the push: remote branch
head = local HEAD `bf4a68e`; remote main untouched at `2825c37`. No
merge and no pull request have been made — merging to main remains a
separate owner decision.

## Merged to main — main is whole at Stage 1 (2026-12-10, owner order)

The branch `tinytunes-remove-300s-cap` was fast-forward merged into
main (`2825c37..bf4a68e`, 16 commits, no merge commit — main was the
branch's ancestor). Verified on main before pushing: tests 29/29,
harder exam 50/50, 100/100, rank Z. Remote main = local main =
`bf4a68e`. The branch still exists at the same commit; it was not
deleted. Main now holds the whole of Stage 1: the cap removal,
streaming decode, Ideas 1+2, Butterworth bands, sections, honest-
unknown tempo, dynamic range, docs, and all four experience
features — Picture, Arc, Self-check, Unknowns Stage 1. What remains
is Stage 2, which waits for the namer.
