# TinyTunes — Kun Faya Kun spread-dense05 (0.5 Hz) round trip (2026-12-10)

**What this is:** the tool's analysis of the original Kun Faya Kun
compared with the tool's analysis of the 0.5 Hz spread-decoder
reconstruction, using the same comparison method as the v4, 4 Hz
spread and 2 Hz spread round trips. The comparison script is
`workspace/tinytunes-work/compare_spread_dense05.py`; its full
output is
`workspace/your_files/kun-reconstruction-spread-dense05-comparison.txt`.

**The refinement, and its result:** the 2 Hz refinement was
refuted — the picture fell from 67% to 42%. The proposal was to
try even denser, 0.5 Hz, about sixteen contributors per Goertzel
bin, where the averaging might finally apply. **It does not.**
The 0.5 Hz picture is 39%, slightly worse than the 2 Hz version's
42% and far below the 4 Hz version's 67%. The denser direction
is now exhausted: three spacings, one monotone trend.

**The decoder:** each bin's power spread over its interval as
sub-sines every 0.5 Hz (amplitude √(S_i) from the point density
S_i), random phases, seeded. Built as a slice of a 2 s signal
(32000-point IFFT, 0.5 Hz grid) — mathematically identical to
the explicit sub-sine sum, only faster. Per-window RMS rescale,
10 ms crossfade, second per-window RMS rescale, one global
normalisation of −4.55 dB (peak 1.6875 before normalisation).
Prototype: `workspace/tinytunes-work/spread_decoder_dense05.py`
(numpy; the tool is untouched).

**Inputs (SOURCE FACT):**
- Original: `workspace/user/files/Kun_Faya_Kun_0_28d8.mp3`,
  analysed by main at `bf4a68e`.
- Reconstruction:
  `workspace/your_files/kun-reconstruction-spread-dense05.wav`
  (30,112,044 bytes, 16 kHz mono IEEE float, 470.500 s).
  Listening copy:
  `workspace/your_files/kun-reconstruction-spread-dense05.mp3`.

## The three spread decoders, side by side (gain removed)

| Measure | Original | 4 Hz | 2 Hz | 0.5 Hz |
|---|---|---|---|---|
| Picture rows ≥ 0.9 | — | 1256 / 1882 (67%) | 783 / 1882 (42%) | 739 / 1882 (39%) |
| Mean per-row correlation | — | 0.909 | 0.886 | 0.883 |
| Mean \|dB diff\| per bin | — | 4.37 dB | 4.96 dB | 5.07 dB |
| Per-bin fluctuation std | — | 5.72 dB | 6.49 dB | 6.60 dB |
| Mean signed bias | — | +0.99 dB | +0.57 dB | +0.45 dB |
| Average bands | 0.371 / 0.573 / 0.051 | 0.386 / 0.539 / 0.069 | 0.383 / 0.540 / 0.070 | 0.379 / 0.544 / 0.071 |
| Onset count | 477 | 466 | 466 | 459 |
| Beats within 0.25 s | — | 334 / 466 (71.7%) | 344 / 466 (73.8%) | 344 / 459 (75.0%) |
| Tempo | 91 BPM | honestly unknown | 80 BPM (wrong) | honestly unknown |
| Sections | 7 | 7, identical | 7, identical | 7, identical |
| Arc changes | +8.24, −4.48, +9.93, −11.36, +11.7, −29.13 | within 0.05 dB | within 0.06 dB | within 0.06 dB |
| Loudness within 0.5 dB | — | 1880 / 1882 | 1880 / 1882 | 1880 / 1882 |
| Unknowns timeline Y | 33 | 40 | 38 | 40 |
| Self-check | passed | passed | passed | passed |

## The mechanism, now settled by three points

The fluctuation grows monotonically with the number of
contributors (5.72 → 6.49 → 6.60 dB) and the picture falls
monotonically (67% → 42% → 39%). The original "law of large
numbers" idea was backwards: it imagined averaging independent
measurements, but the sub-sines are components of one signal,
and their random phases interfere. The correct statistics:
for a Goertzel value that is a sum of random-phase components,
the relative variance of its power is 1 − Σ|c_k|⁴ / (Σ|c_k|²)²,
where c_k are the components' kernel-weighted amplitudes. It
is zero when one component dominates and rises toward 1 as
more comparable components join — saturating at the Rayleigh
limit. The 4 Hz grid is (accidentally) near-optimal for the
picture: its 4 Hz spacing equals the Goertzel kernel's null
spacing, so mostly one sub-sine dominates each bin and the
reading is nearly deterministic. Denser spacings put more
comparable sub-sines inside the main lobe, so the interference
grows. The 0.5 Hz version is only slightly worse than the
2 Hz version because the fluctuation is already near its
saturation — the trend is flattening, not turning around.
An even denser spacing would not help; the direction is closed.

The bands, loudness, sections, arc and onset count are the
same across all three spread decoders (all pass). Beat timing
improves slightly with density (71.7% → 73.8% → 75.0%) but
still fails the 95% bar. The 0.5 Hz tempo is honestly unknown
again (the 2 Hz version's wrong 80 BPM is gone).

## Gate check (proposed bars, D8 — not yet owner-ruled)

| Bar | 0.5 Hz | Verdict |
|---|---|---|
| Loudness within ±0.5 dB in ≥ 99% | 1880 / 1882 | PASS |
| Identical sections, arc within 0.1 dB | identical; ≤ 0.06 dB | PASS |
| Bands within 0.05 per share | +0.008 / −0.029 / +0.020 | PASS |
| Picture rows ≥ 0.9 in ≥ 99% | 739 / 1882 (39%) | **FAIL** |
| Onset count within 5%, ≥ 95% beats within 0.25 s | count PASS (96.2%); timing 75.0% | timing **FAIL** |
| Same tempo, or the same unknown | 91 vs unknown | not met (honest) |
| Owner listens and says it sounds the same | not yet judged | OPEN |

The 0.5 Hz version passes 4 gate checks; the 4 Hz spread
passes 5; v4 passes 4. The 4 Hz spread decoder remains the
best spread decoder and the best whole by gate-check count.

## What remains for D1

The denser direction is closed. The remaining options are:
accept the 4 Hz spread decoder and the picture/bands
trade-off as a stated limit; redefine the gate's bands/picture
bars; or a different decoder approach (not denser spacing).
One approach that must NOT be taken silently: choosing the
sub-sine phases to make the tool's picture match — that would
tune the reconstruction to pass the tool's own check, which is
circular. Any phase-fitting proposal needs the owner's explicit
ruling and an honest statement of what it is.

## Files

- `workspace/tinytunes-work/spread_decoder_dense05.py` — the decoder.
- `workspace/tinytunes-work/compare_spread_dense05.py` — this comparison.
- `workspace/your_files/kun-reconstruction-spread-dense05-comparison.txt` — full comparison output.
- `workspace/your_files/kun-reconstruction-spread-dense05.wav` — the reconstruction.
- `workspace/your_files/kun-reconstruction-spread-dense05-tinytunes-analysis.json` — the tool on the reconstruction.
- `workspace/your_files/kun-reconstruction-spread-dense05.mp3` — listening copy.
