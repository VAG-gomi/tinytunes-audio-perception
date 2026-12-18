# TinyTunes — Gap 3 refinement: YIN pitch estimator + median filter

**Date:** 2026-12-10
**Owner order:** "Refine the pitch estimator (YIN + median filter)"
**Status:** prototype, measured. Tool untouched. No tool change built.

## The question

The autocorrelation prototype measured pitch but was noisy: 30% of
adjacent-frame steps jumped more than 6 semitones, and octave
errors are its known weakness (the autocorrelation has strong peaks
at 2x and 3x the period, so it often picks a multiple of the true
period). YIN should fix that by construction.

## Method

YIN (de Cheveigne & Kawahara 2002) works on the difference
function, not the autocorrelation: d(tau) = sum (x_t - x_{t+tau})^2,
which is small when tau is a period. The cumulative mean
normalised difference function d'(tau) = d(tau) / mean(d(1..tau))
removes the trend that makes lag 0 dominate, so the FIRST dip
below the threshold is the period — not the strongest dip, the
first one. Taking the first dip instead of the global minimum is
what kills octave errors: a multiple of the period is a later dip,
and the first dip is the fundamental. The difference function is
computed exactly from the FFT autocorrelation plus cumulative
energies: d(tau) = E(tau) + E'(tau) - 2R(tau).

Threshold: 0.1 (the YIN default). If no local minimum of d' below
0.1 exists in the pitch range, the frame is unknown (unvoiced).
Confidence is 1 - d'_min (1 = perfectly periodic). Then a 5-frame
(0.25 s) median filter in log-frequency is applied, the same
smoothing that fixed the autocorrelation track's continuity.

Frames: 0.1 s (1600 samples), 0.05 s hop, 50-800 Hz, silent frames
(< -60 dB RMS) unknown — the same frame scheme and silence rule as
the autocorrelation prototype, so the numbers are directly
comparable.

**Scripts:** `workspace/tinytunes-work/yin_pitch_prototype.py`
and `workspace/tinytunes-work/yin_threshold_sweep.py` (numpy,
workspace only; the tool is untouched).

## YIN at threshold 0.1

9,409 frames. Pitch known in **909 (9.7%)**, unknown in 8,500.
Confidence mean **0.933**, median 0.929, 100% at or above 0.5.
Pitch range 51.4-623.5 Hz. Most common pitches (semitones from A4):
-11 (172), -8 (160), -32 (133), -9 (70), -13 (40), -6 (40),
-10 (34), -20 (33). The dominant notes agree with the
autocorrelation prototype (-11, -8, -32 appear in both), which is
reassuring.

Continuity (raw): median step 0.07 semitones, 73.5% within 1
semitone, 18.4% over 6 semitones. With the median filter: median
step 0.01, 86.2% within 1 semitone, 7.6% over 6 semitones, and
coverage rises to 19.9% (the filter fills gaps from neighbours).

Picture agreement (the same validator as before, with the same
polyphony caveat): picture peak within 1 semitone of the pitch in
**37.4%** of compared windows, and at the pitch or a harmonic in
**67.9%** — better than the autocorrelation's 30.2% / 49.9%.
YIN's pitches are more accurate, but it only reports them in
one frame in ten.

## Threshold sweep

The threshold is YIN's main tuning knob. A higher threshold admits
more frames but risks more errors. Coverage, confidence,
continuity, and picture agreement for each threshold:

| Threshold | Coverage | Mean conf | Raw continuity (med step, <=1st, >6st) | Smoothed continuity | Picture exact | Picture pitch-or-harmonic |
|---:|---:|---:|---|---:|---:|---:|
| 0.10 | 9.7% | 0.933 | 0.07 st, 73.5%, 18.4% | 0.01 st, 86.2%, 7.6% | 37.4% | 67.9% |
| 0.15 | 17.6% | 0.902 | 0.09 st, 71.5%, 20.9% | 0.01 st, 82.9%, 10.5% | 33.7% | 63.7% |
| 0.20 | 25.9% | 0.871 | 0.10 st, 69.4%, 22.6% | 0.01 st, 81.1%, 11.3% | 34.3% | 60.4% |
| 0.25 | 35.5% | 0.837 | 0.12 st, 67.3%, 23.3% | 0.02 st, 79.5%, 11.3% | 34.8% | 57.8% |
| 0.30 | 46.0% | 0.803 | 0.16 st, 65.0%, 23.8% | 0.02 st, 77.1%, 12.0% | 33.5% | 54.4% |

(Picture agreement is for the raw track; the smoothed track's
agreement is slightly lower at every threshold, e.g. 33.1% /
62.5% at 0.1. That is partly a confound: the smoothed track is
judged on more windows, including the hardest ones the raw track
left unknown, so the two are not measured on the same set.)

## What this means

YIN is a precision instrument and autocorrelation is a recall
instrument. YIN at 0.1 is the most accurate pitch measured so far
(37.4% exact, 67.9% pitch-or-harmonic), but it covers only 9.7%
of frames. Raising the threshold buys coverage but costs accuracy:
at 0.3 the coverage is 46% but the picture agreement has fallen
to 33.5% / 54.4%, barely better than the autocorrelation's 30.2% /
49.9%, and still under half the frames. **No threshold gives both
high coverage and high accuracy.** The extra frames admitted at
higher thresholds are the ones YIN is less sure about, and more
of them are wrong.

The median filter improves continuity a lot (86.2% within 1
semitone) but does not improve picture agreement, so it fixes the
jumps without fixing the pitch itself.

So the refinement did what it was asked to do — it found the
accurate estimator — and it exposed the real trade-off. The
honest choice, in the tool's own spirit, is a strict threshold:
report pitch only when confident, unknown otherwise. But 9.7%
coverage is sparse for a melody; the tool would say "I don't
know" for nine frames in ten. A fuller pitch track would need a
melody tracker — something that uses YIN's confident pitches as
anchors and fills the gaps by continuity (for example a
Viterbi/dynamic-programming tracker) — which is a bigger piece of
work, not a threshold tweak.

## Verdict

YIN + median filter is the best pitch estimator measured so far,
and it is the one to build if the tool reports pitch only when
confident. It is not a full melody track. The next step is the
owner's ruling: accept YIN at a strict threshold (sparse but
confident), build a melody tracker to fill the gaps, or move to
timbre.

## Files

- YIN prototype: `workspace/tinytunes-work/yin_pitch_prototype.py`
- Threshold sweep: `workspace/tinytunes-work/yin_threshold_sweep.py`
- YIN pitch track (threshold 0.1, the most accurate):
  `workspace/your_files/kun-pitch-track-yin.json`
  (9,409 frames, raw and smoothed pitch_hz plus confidence)
