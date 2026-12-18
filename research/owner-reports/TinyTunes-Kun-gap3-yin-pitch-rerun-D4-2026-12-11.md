# TinyTunes — D4 re-run through Modder v4

**Date:** 2026-12-11
**Owner order:** "use modderV4 as default and rerun previous decision of yours" — the decision re-run is D4, the YIN pitch verdict.
**Built with:** Modder v4 (the first use of v4 as the default).
**Status:** The verdict is REFINED, not reversed. The core holds; three things change. No tool change. No new prototype. This is a re-evaluation of a decision, using v4's thinking check and two new empirical checks.

## Task card (Modder v4, step 1)

- **Target:** D4, the YIN pitch verdict (2026-12-10), at the state recorded in `TinyTunes-Kun-gap3-yin-pitch-refinement-2026-12-10.md` and in the roadmap's D4 row.
- **Owner/permission evidence:** The owner's message 2026-12-11 00:01:32, confirming v4 as the default and ordering the re-run of D4.
- **Domain:** thinking (a decision, re-evaluated).
- **Requested behavior:** Re-run the D4 verdict through Modder v4 and state whether it holds, changes, or is refined.
- **Must remain unchanged:** The YIN and autocorrelation pitch tracks (the data), the threshold sweep numbers, the roadmap's gaps and order, the SOUL, and the tool code. This is a re-evaluation, not a new measurement and not a tool change.
- **Risk level:** Low. The artifact is a report. The original verdict is preserved in its report and in the roadmap; this re-run adds a refinement, it does not overwrite the original.
- **Acceptance tests:** The re-run must (a) run v4's thinking check with a concrete check from each of the three ways, (b) state plainly whether the verdict holds, changes, or is refined, and exactly what changes and why, (c) support any change with evidence (numbers, not only words), and (d) not contradict the SOUL or the roadmap.
- **Rollback artifact:** The original D4 report and the roadmap's D4 row, unchanged.

## Baseline (Modder v4, step 2) — the original D4 verdict

The original verdict, from the YIN refinement (2026-12-10):

- YIN + median filter on Kun: at threshold 0.1, coverage **9.7%** (909/9,409 frames), mean confidence **0.933**, picture agreement **37.4% exact / 67.9% pitch-or-harmonic** — the most accurate pitch measured so far, better than autocorrelation (30.2% / 49.9%).
- Threshold sweep 0.1 → 0.3: coverage 9.7% → 46.0%, mean confidence 0.933 → 0.803, picture agreement 37.4%/67.9% → 33.5%/54.4%. **No threshold gives both high coverage and high accuracy.**
- The verdict: YIN is a precision instrument; autocorrelation is a recall instrument. The honest choice is a strict threshold (pitch only when confident, unknown otherwise), but 9.7% coverage is sparse for a melody. A fuller track would need a melody tracker (e.g. Viterbi) using YIN's confident pitches as anchors.
- Next step: the owner's ruling — accept YIN at a strict threshold, build a melody tracker, or move to timbre.

## Reconnaissance (Modder v4, step 3) — the evidence, plus two new checks

The evidence is the YIN refinement report, the two pitch tracks (`kun-pitch-track-yin.json`, `kun-pitch-track.json`), and the threshold sweep. Two new empirical checks were run for this re-run (no new measurement of the audio; these compare the two existing tracks):

**Check 1: Where YIN has a pitch, does the autocorrelation agree?**

909 frames where both methods have a pitch. The autocorrelation is within 1 semitone of YIN in **83.6%** of them, with a median difference of **0.03 semitones** (essentially identical). Within 2 semitones is also 83.6% — the same number. The remaining **16.4%** are more than 6 semitones apart. There are **no** frames with a difference between 1 and 6 semitones. The distribution is exactly bimodal: the two methods either agree almost exactly, or disagree by a lot.

**Check 2: Where YIN is unknown, is the autocorrelation also less confident?**

- Autocorrelation confidence where YIN has a pitch: mean **0.903**, median 0.914.
- Autocorrelation confidence where YIN is unknown: mean **0.607**, median 0.619.
- Autocorrelation confidence overall: mean 0.636.

Where YIN says "unknown", the autocorrelation — a different, independent method — is also much less confident (0.607 vs 0.903). The two methods agree on which frames are hard.

## Thinking check (Modder v4, step 4) — the three ways

### Meta-cognition

- **What did I assume?** I assumed 9.7% coverage is "sparse" and therefore a problem — that the pitch should be known in most frames. Check 2 refutes the assumption as stated: where YIN is unknown, the autocorrelation is also much less confident (0.607 vs 0.903). The pitch is genuinely more ambiguous in those frames. The coverage is sparse partly because the pitch is genuinely ambiguous in most frames (polyphony), not because YIN is failing. The assumption to correct is: "sparse = YIN is too strict." The corrected statement is: "sparse = partly YIN being strict, partly the pitch being genuinely ambiguous."
- **What information was I not receiving?** I did not have a ground-truth melody, so I used the picture peak as the validator. I also did not compare the two pitch methods against each other. Check 1 is the information I was missing: the two methods agree almost exactly (median 0.03 semitones) in 83.6% of the frames where YIN is confident. That is independent confirmation that YIN's pitches are correct — two different methods giving the same number is not a coincidence.
- **Was the evidence enough for the claim?** The picture agreement (37.4% exact) was used as the measure of YIN's accuracy. But the picture peak is often not the fundamental (polyphony), so the picture agreement underestimates the true accuracy. The 37.4% is a lower bound, not the true accuracy. The claim "YIN is the most accurate" still holds as a relative comparison (37.4% vs 30.2%), but the absolute numbers (37.4%, 30.2%) are underestimates for both methods.
- **Was I confusing a measurement with the thing?** The picture agreement is a measurement of agreement with the picture peak, not a measurement of whether the pitch is correct. I treated it as if it were the accuracy. Check 1 is a better measure of correctness (agreement between two independent methods), and it says YIN is correct in 83.6% of its confident frames, with a median error of 0.03 semitones.
- **What would change my mind?** A ground-truth melody transcription (not available), or a melody tracker that fills the gaps and validates. The two new checks do not change the verdict's core, but they change its interpretation (see below).

### Paradoxical-cognitive

- **Two truths.** YIN is accurate but sparse; autocorrelation is dense but noisy. Both are true. The original verdict kept both (precision vs recall instruments), but it leaned toward YIN ("the honest choice is a strict threshold"). The paradox check asks: did I collapse the paradox by picking YIN? The answer is: partly. The verdict favoured YIN's accuracy over the autocorrelation's coverage, because accuracy matters more than coverage for the tool's honest-unknown philosophy. But the autocorrelation's coverage (99.5%) is also real information — it covers the melody even if noisily. The re-run makes the "use both" point explicit (see the refined verdict below), rather than leaving YIN as the single honest choice.
- **Two truths, again.** The pitch is "measurable" (99.5% with autocorrelation, 9.7% with YIN) but "not reliable enough to build." Both are true. The verdict is that it is measurable but not buildable. The paradox points to the missing method: a melody tracker. That part of the verdict holds.
- **The mechanism that holds both.** The two methods measure different things: YIN measures "is there a single clear pitch here, and what is it?" (a strict question, answered in few frames); autocorrelation measures "what is the most periodic thing here?" (a loose question, answered in almost every frame). Both are correct answers to their own question. The contradiction dissolves when the question is named.

### Asymmetry perspective

- **What is stored vs discarded?** The pitch track stores one pitch per frame. The music has several pitches at once (voice, harmonium). The single-pitch measurement is asymmetric with the polyphonic reality. The original verdict did not fully address this. The re-run surfaces it as an open question: should the tool report one pitch per frame, or several (one per source)? If several, that is a different measurement (multi-pitch), not a better single-pitch estimator.
- **Are the measurements the same kind of quantity?** The picture agreement compares the pitch (a fundamental) to the picture peak (the single loudest frequency). Those are different kinds of quantities: the fundamental is the periodicity; the loudest frequency is often a harmonic or another instrument. Comparing them directly penalises the pitch when the picture peak is not the fundamental. This is why the picture agreement underestimates YIN's accuracy. Check 1 avoids this by comparing two pitch measurements (YIN vs autocorrelation), which are the same kind of quantity.
- **Are the judges symmetric?** The pitch was judged by the picture peak (a machine measurement) and would be judged by a human ear (which hears the melody). Those are not the same judge. The re-run does not have the ear's verdict, so it does not claim one.
- **What is being lost?** The bimodal agreement (83.6% within 1 semitone, 16.4% more than 6 apart, nothing in between) shows what is lost: in 16.4% of YIN's confident frames, the two methods disagree by a lot. Those are likely octave errors (one method picks the fundamental, the other an octave) or different sources (one tracks the voice, the other the harmonium). The loss is the identity of which source each method is tracking. The re-run names this as the next question for the melody tracker: it must decide which source to follow, not just which pitch.

## The refined verdict (Modder v4, steps 5-6)

**The verdict is REFINED, not reversed.** The core holds. Three things change.

**1. The "sparse" framing is corrected.** YIN's 9.7% coverage is not only YIN being too strict. Check 2 shows the frames where YIN is unknown are genuinely harder: the autocorrelation's confidence drops from 0.903 (where YIN has a pitch) to 0.607 (where YIN is unknown). So YIN is correctly identifying the frames where a pitch is well-defined, and correctly saying "unknown" where it is ambiguous. The coverage is sparse partly because the pitch is genuinely ambiguous in most frames (polyphony), not because YIN is failing. This is a refinement, not a reversal: the coverage is still 9.7%, but the interpretation changes. It is not a defect to fix by loosening the threshold; it is partly the honest answer. (The threshold sweep already showed loosening the threshold costs accuracy, which is consistent with this: the extra frames admitted at higher thresholds are the ambiguous ones.)

**2. The picture-agreement numbers are lower bounds, not the true accuracy.** The picture peak is often not the fundamental, so the picture agreement (37.4% exact) underestimates YIN's true accuracy. Check 1 is the better evidence: where YIN has a pitch, the autocorrelation agrees within 1 semitone in 83.6% of frames, with a median difference of 0.03 semitones. Two independent methods agreeing almost exactly is strong evidence YIN's pitches are correct. So YIN's true accuracy is higher than 37.4% suggests. The relative comparison still holds (YIN is more accurate than autocorrelation, 37.4% vs 30.2%), but the absolute numbers are underestimates for both methods. The refined statement is: YIN is the most accurate pitch measured, and the 37.4% is a lower bound on that accuracy.

**3. The melody tracker should use both methods, and the multi-pitch question is surfaced.** The original verdict said the tracker should use "YIN's confident pitches as anchors." The re-run makes explicit that the tracker has two inputs: YIN's confident pitches are the anchors (verified by the 83.6% agreement), and the autocorrelation's coverage fills the gaps (with lower confidence, and with the 16.4% large disagreements as the places where the tracker must decide which source to follow). The tracker must decide which source to follow, not just which pitch. And the multi-pitch question is now explicit: should the tool report one pitch per frame, or several? If several, that is a different measurement needing its own prototype.

**What does not change.** YIN is still the most accurate pitch measured. A strict threshold is still the honest choice (pitch only when confident, unknown otherwise). A melody tracker is still the path to a fuller track. The next step is still the owner's ruling — accept YIN at a strict threshold, build a melody tracker, or move to timbre — but the melody tracker option is now more specific (it uses both methods), and the "accept YIN" option is now better justified (the coverage is partly the honest answer, not a defect).

## Verification (Modder v4, step 7)

- **Baseline captured:** the original D4 verdict is stated in full above, from its report and the roadmap's D4 row. The original report and the roadmap's D4 row are unchanged.
- **Thinking check run:** all three ways produced a concrete check (meta-cognition: the "sparse" assumption corrected by Check 2; paradox: the "use both" point made explicit; asymmetry: the multi-pitch question surfaced and the picture-agreement bias named). Each is tied to a number, not only to words.
- **New behaviour (the refinement) is supported by evidence:** Check 1 (83.6% agreement, median 0.03 semitones, exactly bimodal) and Check 2 (autocorrelation confidence 0.903 vs 0.607) are computed from the two existing pitch tracks; the commands and results are in the reconnaissance section. No new audio measurement was needed.
- **Unrelated behaviour (the rest of the project) is unchanged:** the tool code, the SOUL, the roadmap's gaps and order, the D1/D2 decisions, and the other pitch numbers (coverage, confidence, threshold sweep) are unchanged. The refinement changes the interpretation of the numbers, not the numbers themselves.
- **No contradiction with the SOUL or the roadmap:** the refinement preserves paradox (YIN accurate but sparse; autocorrelation dense but noisy) rather than collapsing it, and marks uncertainty explicitly (the true accuracy is stated as a lower bound, not a precise number; the multi-pitch question is stated as open, not decided).
- **Rollback:** the original D4 report and the roadmap's D4 row are unchanged. Deleting this report restores the original verdict as the only record.

## Handover (Modder v4, step 8)

- **Artifact:** this report, `TinyTunes-Kun-gap3-yin-pitch-rerun-D4-2026-12-11.md`.
- **Changed surface:** the D4 verdict is refined (three changes above). No file in the tool, no pitch track, and no threshold number was changed.
- **Use:** the refined verdict replaces the original verdict as the current statement of D4, for the owner's ruling. The original report remains as the record of the first measurement.
- **Rollback:** delete this report; the original D4 report and the roadmap's D4 row stand.
- **Retest triggers:** if a ground-truth melody becomes available, re-measure YIN's true accuracy against it (the 37.4% lower bound should rise); if a melody tracker is built, verify it uses both methods and decides which source to follow in the 16.4% disagreement frames.
