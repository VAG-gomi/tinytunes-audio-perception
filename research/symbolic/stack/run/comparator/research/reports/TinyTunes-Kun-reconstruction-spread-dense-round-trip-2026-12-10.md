# TinyTunes — Kun Faya Kun spread-dense (2 Hz) round trip (2026-12-10)

**What this is:** the tool's analysis of the original Kun Faya Kun
compared with the tool's analysis of the denser spread-decoder
reconstruction, using the same comparison method as the v4 and
4 Hz spread round trips. The comparison script is
`workspace/tinytunes-work/compare_spread_dense.py`; its full output
is `workspace/your_files/kun-reconstruction-spread-dense-comparison.txt`.

**The refinement, and its prediction:** the 4 Hz spread decoder
passes the bands but its picture is capped at 67% by a ~5.7 dB
per-bin fluctuation. The prediction was that putting the sub-sines
every 2 Hz instead of every 4 Hz — twice as many contributors in
each Goertzel bin — would shrink the wobble and lift the picture
toward 85–90%. **That prediction is refuted.** The denser
reconstruction is worse on the picture, not better.

**The decoder:** each bin's power spread over its interval as
sub-sines every 2 Hz (amplitude √(4·S_i) from the point density
S_i), random phases, seeded. Built as a slice of a 0.5 s signal
(8000-point IFFT, 2 Hz grid) — mathematically identical to the
explicit sub-sine sum, only faster. Per-window RMS rescale, 10 ms
crossfade, second per-window RMS rescale, one global normalisation
of −4.47 dB (peak 1.6728 before normalisation). Prototype:
`workspace/tinytunes-work/spread_decoder_dense.py` (numpy; the
tool is untouched).

**Inputs (SOURCE FACT):**
- Original: `workspace/user/files/Kun_Faya_Kun_0_28d8.mp3`,
  analysed by main at `bf4a68e`.
- Reconstruction: `workspace/your_files/kun-reconstruction-spread-dense.wav`
  (30,112,044 bytes, 16 kHz mono IEEE float, 470.500 s).
  Listening copy: `workspace/your_files/kun-reconstruction-spread-dense.mp3`.

## Results (gain removed where stated)

| Measure | Original | Dense (2 Hz) | 4 Hz spread | Gap vs original |
|---|---|---|---|---|
| Average RMS | −16.58 dB | −16.58 dB | −16.58 dB | 0.00 dB |
| Peak RMS | −7.74 dB | −7.74 dB | −7.74 dB | 0.00 dB |
| Dynamic range | 21.56 dB | 21.42 dB | 21.44 dB | 0.14 dB |
| Loudness within 0.5 dB | — | 1880 / 1882 | 1880 / 1882 | — |
| Sections | 7 | 7, identical | 7, identical | 0 |
| Arc changes | +8.24, −4.48, +9.93, −11.36, +11.7, −29.13 | +8.18, −4.48, +9.93, −11.36, +11.7, −29.07 | +8.19, −4.48, +9.93, −11.36, +11.7, −29.08 | ≤ 0.06 dB |
| Average bands | 0.371 / 0.573 / 0.051 | 0.383 / 0.540 / 0.070 | 0.386 / 0.539 / 0.069 | +0.012 / −0.033 / +0.019 |
| Onset count | 477 | 466 | 466 | 97.7% |
| Beats within 0.25 s | — | 344 / 466 (73.8%) | 334 / 466 (71.7%) | — |
| Tempo | 91 BPM | **80 BPM (wrong)** | honestly unknown | — |
| Picture rows ≥ 0.9 | — | **783 / 1882 (42%)** | 1256 / 1882 (67%) | — |
| Mean per-row correlation | — | 0.886 | 0.909 | — |
| Mean \|dB diff\| per bin | — | 4.96 dB | 4.37 dB | — |
| Per-bin fluctuation std | — | 6.49 dB | 5.72 dB | — |
| Unknowns timeline Y | 33 | 38 | 40 | — |
| Self-check | passed | passed | passed | — |

## The refutation, stated plainly

The denser spacing made the picture **worse**: 42% of rows at
0.9, against 67% for the 4 Hz version, and the per-bin
fluctuation grew from 5.72 dB to 6.49 dB std. The prediction —
more contributors per bin averages out the wobble — was wrong.
The tempo also regressed: the 4 Hz version was honestly unknown,
while the dense version reports 80 BPM, which is wrong against
the original's 91. The bands, loudness, sections, arc and onset
count are unchanged (all pass). Beat timing improved slightly
(73.8% vs 71.7%) but still fails the 95% bar.

**Likely mechanism (INFERRED, not measured):** the 4 Hz
sub-sines sit at the Goertzel kernel's nulls, so mostly one
sub-sine dominates each bin's measurement and the reading is
nearly deterministic. The 2 Hz sub-sines fall inside the
kernel's main lobe, so several comparable sub-sines interfere
with random phases — adding contributors added interference
instead of averaging. The law of large numbers only helps when
there are many contributors; at three or four, interference
dominates. A much denser spacing (0.5 Hz, ~16 contributors per
bin) might finally average out — or it might not. That is a
new proposal, untested, not a claim.

## Gate check (proposed bars, D8 — not yet owner-ruled)

| Bar | Dense | Verdict |
|---|---|---|
| Loudness within ±0.5 dB in ≥ 99% | 1880 / 1882 | PASS |
| Identical sections, arc within 0.1 dB | identical; ≤ 0.06 dB | PASS |
| Bands within 0.05 per share | +0.012 / −0.033 / +0.019 | PASS |
| Picture rows ≥ 0.9 in ≥ 99% | 783 / 1882 (42%) | **FAIL** |
| Onset count within 5%, ≥ 95% beats within 0.25 s | count PASS; timing 73.8% | timing **FAIL** |
| Same tempo, or the same unknown | 91 vs 80 (wrong) | **FAIL** |
| Owner listens and says it sounds the same | not yet judged | OPEN |

The dense refinement passes 4 gate checks; the 4 Hz spread
passes 5; v4 passes 4. The 4 Hz spread decoder remains the best
spread decoder and the best whole by gate-check count. The dense
version is not recommended.

## Files

- `workspace/tinytunes-work/spread_decoder_dense.py` — the decoder.
- `workspace/tinytunes-work/compare_spread_dense.py` — this comparison.
- `workspace/your_files/kun-reconstruction-spread-dense-comparison.txt` — full comparison output.
- `workspace/your_files/kun-reconstruction-spread-dense.wav` — the reconstruction.
- `workspace/your_files/kun-reconstruction-spread-dense-tinytunes-analysis.json` — the tool on the reconstruction.
- `workspace/your_files/kun-reconstruction-spread-dense.mp3` — listening copy.
