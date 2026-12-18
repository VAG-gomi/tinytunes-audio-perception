# TinyTunes — Gap 2 (attacks): slice-RMS envelope prototype

**Date:** 2026-12-10
**Owner order:** "Yes, start Gap 2 (attacks)" (2026-12-10 16:13:37 Etc/GMT+6)
**Status:** prototype, measured. Tool untouched. No tool change built yet.

## The problem

The representation holds the spectrum and the loudness constant inside
each 0.25 s window, so sharp attacks are smeared and the slice-level
rises the onset detector needs are weakened. In the 4 Hz spread
decoder (the accepted D1 decoder): onsets 466 vs the original's 477,
beat timing 71.7% within 0.25 s, tempo honestly unknown vs 91 BPM.

## The prototype

**Script:** `workspace/tinytunes-work/apply_slice_envelope.py`
(numpy, workspace only; the tool is untouched.)

The tool already computes the RMS of each 31.25 ms slice (8 per
window) — that IS the onset detection stream (`sub_rms` in
`audio_perception.py`, `process_window`) — but it does not store it
in the JSON output. The prototype tests whether imposing that
envelope recovers the attacks, before proposing the tool change
(storing the slice RMS) that would make it a real decoder.

Method: compute the 31.25 ms slice RMS of the original (from the
decoded mono 16 kHz audio, the same samples the tool measured) and
of the spread reconstruction. Scale each slice of the reconstruction
by (original slice RMS / reconstruction slice RMS), so the
reconstruction's slice RMS matches the original's exactly. The
window RMS is preserved exactly (it is the RMS of its slices).
Silent slices (either side below -80 dB) are left alone (gain 1.0),
so noise in silence is not amplified and nothing divides by ~0.
Peak-normalise if needed, and print the gain.

Why it should work: the onset detector reads ONLY the slice-RMS
stream, and the tempo is derived from the onset gaps. If the
reconstruction's slice RMS matches the original's exactly, the
detector sees the identical input, so the onsets and the tempo
should be recovered exactly. What it tests is whether the envelope
alone carries the attacks — the spectrum inside each window is
still the spread decoder's, and the per-slice gain is a slow (32 Hz)
amplitude modulation that creates sidebands, so the picture may
degrade somewhat.

## Numbers

Slice gains (15,024 of 15,056 slices modulated; 32 silent slices
left alone): min 0.008, max 8.522, median 1.520. Peak before
normalisation 2.3062, so the global gain was **-7.26 dB**.
(The median gain above 1 means the reconstruction's slice RMS is
typically lower than the original's — the original's energy is
concentrated in a few loud slices and low in the rest, while the
spread reconstruction's envelope is more uniform.)

Tool run on the envelope reconstruction (gain -7.26 dB removed
where appropriate):

| Measure | Original | Spread | Spread + envelope |
|---|---:|---:|---:|
| Tempo | 91 BPM | None | **91 BPM** |
| Onsets | 477 | 466 | **477** |
| Beats within 0.25 s | — | 71.7% | **100.0%** |
| Sections | 7 | 7 | 7 |
| Arc max diff | — | 0.05 dB | 0.08 dB |
| Bands b/m/t | 0.371/0.573/0.051 | 0.386/0.539/0.069 | **0.370/0.549/0.075** |
| Bands error | — | +0.015/-0.034/+0.018 | **-0.002/-0.025/+0.024** |
| Loudness within 0.5 dB | — | 99.8% | 99.8% (mean \|err\| 0.01 dB) |
| Picture rows ≥ 0.9 | — | 66.7% | **52.6%** |
| Picture mean corr | — | 0.909 | 0.895 |
| Picture mean \|dB diff\| | — | 4.37 dB | 4.86 dB |
| Picture per-bin std | — | 5.72 dB | 6.12 dB |
| Unknowns timeline | 33 | 40 | 37 |
| Self-check | pass | pass | pass |
| **Gate bars (D8)** | — | **3/6** | **5/6** |

Gate bars: loudness PASS, sections PASS, bands PASS, picture FAIL,
onsets PASS, tempo PASS. Owner ear OPEN.

## The capacitor (direct audio-to-audio)

Report: `TinyTunes-Kun-auto-match-spread-envelope-2026-12-10.md`.

- Mean spectral distance: **7.2 dB** (spread 7.05 dB — slightly worse).
- Mean spectral correlation: **0.644** (spread 0.652).
- Mean per-band energy ratios: bass +0.29 dB, mid -0.34 dB,
  treble **+1.11 dB** (spread +0.32/-0.57/+0.54 — the treble is
  worse; the mid is better).
- Mean waveform correlation 0.0 (phase blindness, as expected).
- Worst window 340.5 s (11.85 dB, corr 0.309) — the same window as
  the spread decoder's worst. Best windows ~4.6–5.3 dB, the same
  fluctuation floor.

## What this means

The envelope recovers the attacks **exactly**: onsets 477/477,
beats 100.0% within 0.25 s, tempo 91 BPM — the first time any
decoder has passed the tempo bar. The bands stay passing, and the
bass is now essentially exact (error -0.002). The gate moves from
3/6 to **5/6**, with only the picture bar failing.

The cost is the picture: 66.7% → 52.6% of rows ≥ 0.9, and the
capacitor spectral distance 7.05 → 7.2 dB (mainly treble, +1.11 dB).
The mechanism is the per-slice amplitude modulation creating
sidebands that smear the picture — the same fluctuation the picture
already suffers from, made slightly worse. The picture bar (99%)
was already failing and is a stated limit under D1, so this does
not change the gate outcome, but the picture is measurably worse.

## The honest boundary

This prototype used the slice RMS computed from the **original
audio directly**, not from the tool's output — the tool computes
it but does not store it. So this reconstruction is not (yet)
built from what the tool outputs. To make it a real decoder, the
tool must store the slice RMS (8 numbers per window, ~12.5% more
JSON — the computation cost is zero, it is already computed).
That is the D2 cost ruling, and it is now a proposal with
prototype evidence, not a decision.

A second, more expensive D2 direction was NOT tried: the per-slice
picture (store a picture per 31.25 ms slice, 8× the picture data,
so the spectrum as well as the envelope changes at attacks). It
would need the tool to compute a Goertzel picture per slice (8×
the picture cost) and is a bigger change. The slice-RMS envelope
may make it unnecessary — the envelope alone already recovers the
onsets and tempo exactly.

## Files

- Prototype: `workspace/tinytunes-work/apply_slice_envelope.py`
- Reconstruction: `workspace/your_files/kun-reconstruction-spread-envelope.wav`
- Listening copy: `workspace/your_files/kun-reconstruction-spread-envelope.mp3`
- Tool analysis: `workspace/your_files/kun-reconstruction-spread-envelope-tinytunes-analysis.json`
- Results table row: `workspace/your_files/TinyTunes-round-trip-results.md`
  (recorded as `spread-envelope`, decoder `spread`; the
  `--compare-only` mode records the table row but does not write a
  `-comparison.txt`)
- Capacitor report: `workspace/your_files/TinyTunes-Kun-auto-match-spread-envelope-2026-12-10.md`

## Next

The owner rules on D2: store the slice RMS in the tool's output
and use it in the decoder (the proposal, with this prototype as
evidence), or try the per-slice picture instead, or another
direction. If D2 is confirmed, the build is: add the slice RMS to
the timeline (tool change, tests, exam, both songs), add the
envelope step to the spread decoder in the round-trip tool set,
re-run the round trip, and verify the 5/6 bars hold from the
tool's own output alone.
