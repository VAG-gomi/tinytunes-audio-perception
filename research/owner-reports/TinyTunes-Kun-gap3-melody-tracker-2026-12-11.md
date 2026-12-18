# TinyTunes — Gap 3: the melody tracker (Viterbi)

**Date:** 2026-12-11
**Owner order:** "Build the melody tracker (YIN anchors + autocorrelation coverage)" — 2026-12-11 00:05:29.
**Built with:** Modder v4 (the default). Prototype only; the tool is untouched.
**Status:** The tracker works as designed. It fills the YIN gaps (100% coverage), follows YIN almost exactly where YIN is confident (99.8%), and is smoother than the autocorrelation (82.0% within 1 semitone vs 53.9% raw). But it does not fully solve the source-switching problem: 9.4% of its steps are still large jumps, and 81.6% of those have no YIN support. The multi-pitch question is still open.

## Task card (Modder v4, step 1)

- **Target:** A melody tracker prototype for Kun, in the workspace only.
- **Owner/permission evidence:** The owner's tap "Build the melody tracker (YIN anchors + autocorrelation coverage)", 2026-12-11 00:05:29.
- **Domain:** audio / pitch (a prototype).
- **Requested behavior:** A melody tracker that uses YIN's confident pitches as anchors and the autocorrelation's coverage to fill the gaps, and decides which source to follow where the two methods disagree.
- **Must remain unchanged:** The tool code, the two pitch tracks (the inputs), the SOUL, the roadmap's gaps and order, the D1/D2 decisions.
- **Risk level:** Low. Workspace prototype only. The tool is untouched. The outputs are a new track JSON, two charts, and this report.
- **Acceptance tests:** Coverage (fraction of frames with a tracked pitch); continuity (median step, % within 1 semitone, % >6 semitones — should be much smoother than the raw autocorrelation); YIN agreement (where YIN has a pitch, the tracked pitch within 1 semitone — should be high, since YIN is the anchor); picture agreement (same validator as before, with the same caveat); and a chart showing the tracked melody against the two inputs.
- **Rollback artifact:** The two input pitch tracks and the YIN refinement report, unchanged.

## Baseline (Modder v4, step 2)

The D4 re-run verdict (2026-12-11): YIN is the most accurate pitch measured, but sparse (9.7% raw coverage, 19.9% smoothed). The autocorrelation is dense (99.5% coverage) but noisy. The melody tracker should use both methods — YIN anchors + autocorrelation coverage — and decide which source to follow. The multi-pitch question is explicit: one pitch per frame, or several?

## Reconnaissance (Modder v4, step 3)

Inputs (existing tracks, not re-measured): `kun-pitch-track-yin.json` (YIN, threshold 0.1, raw 909 known / smoothed 1,877 known) and `kun-pitch-track.json` (autocorrelation, 9,364 known). Both are 9,409 frames at 0.05 s hop. The D4 re-run's two checks are the design input: YIN and autocorrelation agree within 1 semitone in 83.6% of the frames where YIN is confident (median difference 0.03 semitones), and where YIN is unknown the autocorrelation's confidence drops from 0.903 to 0.607.

## Thinking check (Modder v4, step 4) — the three ways, run before planning

### Meta-cognition

- **What am I assuming?** That the melody is a single pitch sequence. But the music is polyphonic (voice + harmonium). The tracker will follow the dominant pitch, which may switch between sources. Named: the tracker tracks the dominant melody, not all pitches. The multi-pitch question remains open.
- **What information am I not receiving?** No ground truth (the true melody). Verification is by coverage, continuity, YIN agreement, and picture agreement — all proxies, not ground truth. Stated honestly below.
- **Am I confusing a measurement with the thing?** The picture agreement measures agreement with the picture peak, not whether the tracked pitch is correct. It is reported with that caveat, as before.
- **What would change my mind?** If the tracked melody were less continuous than the autocorrelation's smoothed track, or if it disagreed with YIN where YIN is confident, the tracker would be broken. Neither happened (see verification).

### Paradoxical-cognitive

- **Two truths.** The tracker must be smooth (follow the melody) AND responsive (follow real note changes). Both are true. The mechanism that holds both is the transition cost: it penalises jumps but allows them when the observation strongly supports them (especially YIN, whose weight is higher).
- **Two truths.** YIN is accurate but sparse; autocorrelation is dense but noisy. Both are true. The mechanism is the weighting: YIN weight 1.0 (anchor), autocorrelation weight 0.3 (fallback), continuity ties them together.

### Asymmetry perspective

- **YIN and autocorrelation are not symmetric.** YIN weight 1.0, autocorrelation weight 0.3. Intentional, stated. YIN is trusted; the autocorrelation is the fallback.
- **The output must carry its confidence.** The tracker outputs a pitch for every frame (100% coverage), but the confidence varies: anchored frames (YIN) are high confidence, filled frames (autocorrelation) are lower, interpolated frames (neither) are lowest. The track therefore carries a per-frame `source` field (`yin` / `ac` / `interp`), not just the pitch. Without it, the tracker would hide the uncertainty (false confidence).
- **The state space is quantised.** States are 0.5 semitones apart; the measurements are continuous. Quantisation loses up to 0.25 semitones. Acceptable for a melody (notes are 1 semitone apart), stated.

## Plan and implementation (Modder v4, steps 5-6)

**Method: Viterbi dynamic programming** — the standard CS method for melody tracking. A hidden Markov model over a pitch-state grid, with the most likely pitch sequence found by dynamic programming.

- **States:** semitones from A4, -40 to +12, in 0.5-semitone steps (105 states). The range covers both inputs (YIN 51.4–623.5 Hz, autocorrelation 49.9–820.5 Hz).
- **Observation cost (robust, capped quadratic):**
  - YIN raw pitch available: weight 1.0 × min((s − yin)², 25).
  - Else autocorrelation smoothed pitch available (5-frame median filter in log-frequency, computed inside the tracker): weight 0.3 × min((s − ac)², 25).
  - Else neither: cost 0 (the tracker interpolates by continuity).
  - The cap (25 = 5 semitones squared) makes the loss robust: a single large error, such as an octave spike in the autocorrelation, cannot dominate.
- **Transition cost:** 0.5 × |s − s′| per semitone of jump.
- **Decoding:** forward Viterbi with backpointers, then backtrack. Runtime 0.77 s for 9,409 frames.
- **Why raw YIN, not smoothed YIN, as the anchor:** the Viterbi's continuity prior does the smoothing. Using the smoothed YIN would double-smooth. The raw YIN (909 frames) is the anchor; the smoothed autocorrelation is the fallback (it has fewer octave spikes than the raw autocorrelation).

**Script:** `workspace/tinytunes-work/melody_tracker.py`.
**Output:** `workspace/your_files/kun-melody-track.json` (9,409 frames: `pitch_hz`, `source` per frame, weights and parameters recorded in the file).

## Verification (Modder v4, step 7)

| Measure | Tracked melody | Raw autocorrelation | Smoothed autocorrelation | YIN smoothed |
|---|---:|---:|---:|---:|
| Coverage | **100%** (9,409/9,409) | 99.5% | 99.5% | 19.9% |
| Median step | **0.00 semitones** | 0.71 | 0.03 | 0.01 |
| Within 1 semitone | **82.0%** | 53.9% | 78.3% | 86.2% |
| Jumps >6 semitones | **9.3%** | 30.2% | 10.3% | 7.6% |

- **YIN agreement:** where YIN has a pitch (909 frames), the tracked pitch is within 1 semitone in **99.8%**, median difference **0.07 semitones**. The tracker follows YIN almost exactly where YIN is confident. This is the anchor working.
- **Autocorrelation agreement:** in ac-only frames (8,455), the tracked pitch is within 1 semitone of the smoothed autocorrelation in **97.1%**, median difference **0.18 semitones**. The tracker follows the autocorrelation where YIN is unknown.
- **Source counts:** yin 909, ac-only 8,455, interp 45. The 45 interp frames are the silent frames where neither method has a pitch; the tracker interpolates them by continuity.
- **Picture agreement:** 29.3% exact / 49.0% pitch-or-harmonic over 1,882 windows. This is lower than YIN raw (37.4% / 67.9%) and about the same as the autocorrelation (30.2% / 49.9%). The reason is coverage: YIN's 37.4% is measured only on its 909 confident frames (the easy ones); the tracker's 29.3% is measured on all 1,882 windows, including the hard frames where the pitch is ambiguous. The picture agreement is not the tracker's strength; its strength is coverage (100%) and continuity (82.0%) and YIN agreement (99.8%). The picture agreement is reported with the same caveat as before (the picture peak is often not the fundamental).
- **Most common tracked pitches:** −24 (1,143), −20 (1,031), −25 (816), −8 (567), −23 (518), −32 (504), −22 (432), −26 (423). These match the autocorrelation's most common pitches and YIN's, with C# recurring at three octaves (−32, −20, −8). Tracked pitch range 51.9–807.0 Hz, consistent with the inputs.
- **Large jumps — the honest limit:** 888 of 9,408 steps (9.4%) are >6 semitones. Of those, only **18.4% have YIN present at one end**; **81.6% (725 jumps) have no YIN at either end**. Most large jumps are in the ac-only region. The tracker is following the autocorrelation's source switches / octave errors where YIN is absent. The mechanism: a sustained wrong pitch in the autocorrelation (several frames, e.g. when the harmonium takes over) outweighs the one-time transition cost, so the tracker follows it. A single-frame spike is suppressed (the cap + transition cost), but a sustained switch is not. This is the limitation of single-pitch tracking in polyphonic music, not a bug in the tracker: it picks one source (the dominant periodicity) and follows it, switching when the dominant source changes. The multi-pitch question is still open.

**Charts:** `kun-melody-chart-full.png` (whole song) and `kun-melody-chart-detail.png` (75–135 s), showing the tracked melody (dark blue, thick) against YIN smoothed (blue) and autocorrelation smoothed (grey). Both were read and verified: the tracked melody holds notes as flat segments, follows YIN where YIN is present, and suppresses most of the autocorrelation's spikes, but still makes large jumps between notes and sources. The full-song chart shows the melody clustering around A2–A3 with C# recurring.

## What this means

The tracker does what it was asked to do: it fills the YIN gaps (100% coverage, from 9.7% raw), it follows YIN where YIN is confident (99.8%), and it is smoother than the autocorrelation (82.0% vs 53.9% raw / 78.3% smoothed). It is a usable first melody for Kun.

It does not solve the source-switching problem. In the ac-only region, where YIN is absent, the tracker follows the autocorrelation's switches between sources (81.6% of its large jumps have no YIN support). A fuller solution needs either a stronger continuity prior (which would risk missing real note changes), or the multi-pitch measurement (report several pitches per frame, then pick the melody among them) — which is a different measurement, not a better single-pitch tracker.

## Handover (Modder v4, step 8)

- **Artifacts:** `workspace/your_files/kun-melody-track.json` (the melody track, with per-frame source), `workspace/your_files/kun-melody-chart-full.png`, `workspace/your_files/kun-melody-chart-detail.png`, this report.
- **Changed surface:** a new melody track exists. No file in the tool, no pitch track, and no threshold number was changed.
- **Use:** the melody track is a prototype, not yet built into the tool. Building it in would need its own proposal, owner confirmation, and full verification (tests, exam, both songs, round trip).
- **Rollback:** delete the track, the charts, and this report; the two input pitch tracks and the YIN refinement report stand.
- **Retest triggers:** if a ground-truth melody becomes available, measure the tracker's accuracy against it; if a multi-pitch measurement is built, the tracker should take several pitches per frame as input instead of one.
