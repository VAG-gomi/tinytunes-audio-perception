# TinyTunes — Gap 3 prototype: pitch tracking on Kun

**Date:** 2026-12-10
**Owner order:** "Gap 3, the pitch prototype"
**Status:** prototype, measured. Tool untouched. No tool change built.

## The question

Gap 3 is "no instruments": pitch first, then timbre. Pitch is the
smaller step — a measurement, like the picture — and timbre is the
larger one. This prototype tests whether pitch can be measured
reliably on Kun, before anything is built into the tool.

## Method

Autocorrelation pitch estimation, the standard first-principles
method. Frames of 0.1 s (1600 samples) with a 0.05 s hop (one pitch
value per 50 ms, finer than the tool's 0.25 s window, because a
melody can change note inside a quarter second). Per frame: subtract
the mean, Hann window, FFT autocorrelation normalised by zero lag,
highest peak in the lag range for 50-800 Hz, parabolic
interpolation for sub-sample lag, f0 = sample rate / lag,
confidence = the normalised autocorrelation at the peak. Frames
below -60 dB RMS report pitch None (unknown), the tool's own
silence threshold.

One defect was caught and fixed during the prototype: the parabolic
interpolation shift was unbounded, and when the three autocorrelation
values were nearly equal the denominator went near zero and the
shift blew up — it once gave a negative lag and a -135833 Hz
"pitch". The shift is now clamped to +/-0.5 samples and the frame
is rejected if the interpolated lag leaves the pitch range.

**Script:** `workspace/tinytunes-work/pitch_prototype.py`
(numpy, workspace only; the tool is untouched.)

## Numbers

9,409 frames. Pitch known in 9,364 (99.5%), unknown in 45 (the
silent frames). Confidence mean 0.639, median 0.645, 76.5% of
frames at or above 0.5. Pitch range 49.9-820.5 Hz.

Most common pitches (semitones from A4, count): -25 (1106), -20
(941), -23 (626), -8 (597), -32 (592), -27 (525), -11 (481), -4
(355). The top 8 semitones hold 55.8% of known frames — the
pitches cluster on specific notes, consistent with a tonal song,
not spread evenly. C# appears at three octaves (-32, -20, -8).

Continuity (adjacent-frame steps, raw track): median 0.71
semitones, 53.9% within 1 semitone, 30.2% jumping more than 6
semitones. The raw track is noisy frame to frame.

## Validation against the tool's picture

**Script:** `workspace/tinytunes-work/validate_pitch.py`. For each
0.25 s window, the median pitch over its five pitch frames is
compared to the picture's peak bin frequency. Is the picture peak
within 1 semitone of the pitch, or of a harmonic?

| Picture peak within 1 semitone of | Windows | Share |
|---|---:|---:|
| the pitch | 566 | 30.2% |
| 2x the pitch | 237 | 12.7% |
| 3x the pitch | 50 | 2.7% |
| 4x the pitch | 82 | 4.4% |
| half the pitch | 18 | 1.0% |
| none of these | 920 | 49.1% |
| **pitch or a harmonic** | **935** | **49.9%** |

Only half the windows have the picture peak at the pitch or a
harmonic. The other half sit at an unrelated frequency.

## Does smoothing fix it?

A 5-frame (0.25 s) median filter on the pitch track, in
log-frequency, was tested. Continuity improves a lot: median step
0.71 → 0.03 semitones, within 1 semitone 53.9% → 78.3%, jumps over
6 semitones 30.2% → 10.3%. But the picture agreement barely
moves: pitch 30.2% → 30.0%, pitch-or-harmonic 49.9% → 49.5%.
So the frame-to-frame jumps were spurious noise (the median
filter removes them), but the disagreement with the picture is
systematic, not noise. The pitch and the picture peak genuinely
disagree in about half the windows even after smoothing.

The likely mechanism (INFERRED): polyphony. The picture's peak bin
is the single loudest frequency, which in a rich texture — voice,
harmonium, tabla, strings — is often a harmonic, another
instrument's note, or a percussion transient, not the vocal
fundamental. The autocorrelation pitch tracks the dominant
periodicity (the fundamental); the picture peak tracks the single
loudest bin. They are different things in polyphonic music, so the
picture peak is the wrong reference for validating pitch. A proper
validation needs a known melody transcription (ground truth),
which is not available here.

## What this means

Pitch IS measurable on Kun: 99.5% coverage, mean confidence 0.64,
pitches clustered on specific notes, and the track is smooth after
a median filter. But the simple autocorrelation is not yet reliable
enough to build into the tool as the pitch layer. It needs: (1) a
median filter or equivalent smoothing to remove spurious jumps;
(2) a better estimator (YIN or similar) to reduce octave errors;
(3) a proper validation against a known melody, not the picture
peak. The pitch is a starting point, not the finished layer. The
next step is the owner's ruling on whether to refine the pitch
estimator, or to accept this level and move to timbre — and the
timbre work (spectral fingerprints) is the larger step that needs
its own prototype.

## Files

- Prototype: `workspace/tinytunes-work/pitch_prototype.py`
- Pitch track: `workspace/your_files/kun-pitch-track.json`
  (9,409 frames, pitch_hz and confidence per 50 ms)
- Validation: `workspace/tinytunes-work/validate_pitch.py`
