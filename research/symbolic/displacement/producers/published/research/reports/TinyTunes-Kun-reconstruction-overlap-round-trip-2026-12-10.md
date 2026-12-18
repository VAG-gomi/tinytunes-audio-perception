# TinyTunes — Kun Faya Kun overlap-add round trip (2026-12-10)

**What this is:** the tool's analysis of the original Kun Faya Kun
compared with the tool's analysis of the overlap-add decoder
reconstruction, using the round-trip tool set (`round_trip.py
--decoder overlap --name overlap`). The full comparison is
`workspace/your_files/kun-reconstruction-overlap-comparison.txt`.

**The decoder, and its prediction:** instead of separate 0.25 s
windows joined by a 10 ms crossfade, use overlapping windows —
0.25 s frames, 0.125 s hop, Hann window. Even frames use one
picture row; odd frames use the average of two adjacent rows, so
the signal interpolates smoothly between rows instead of jumping
at the window edge. The prediction was that the two overlapping
frames, having independent random phases, would average down the
wobble and lift the picture from 67% toward 80%. **That prediction
is refuted.** The picture collapsed to 15%.

**The decoder:** each frame is built by the spread method (4 Hz
FFT grid, each bin's power spread over its interval as sub-sines,
random phases, seeded), rescaled to its target RMS, Hann-windowed,
and overlap-added. After the overlap-add, a per-window RMS rescale
sets each 0.25 s window to the measured RMS, then one global peak
normalisation of −3.94 dB (peak 1.5799 before normalisation).
Prototype: `workspace/tinytunes-work/overlap_add_decoder.py`
(numpy; the tool is untouched). Registered in the round-trip tool
set as decoder `overlap`.

**Inputs (SOURCE FACT):**
- Original: `workspace/user/files/Kun_Faya_Kun_0_28d8.mp3`,
  analysed by main at `bf4a68e`.
- Reconstruction: `workspace/your_files/kun-reconstruction-overlap.wav`
  (30,112,044 bytes, 16 kHz mono IEEE float, 470.500 s).
  Listening copy: `workspace/your_files/kun-reconstruction-overlap.mp3`.

## Results (gain removed where stated)

| Measure | Original | Overlap-add | 4 Hz spread |
|---|---|---|---|
| Average RMS | −16.58 dB | −16.58 dB | −16.58 dB |
| Peak RMS | −7.74 dB | −7.74 dB | −7.74 dB |
| Dynamic range | 21.56 dB | 21.44 dB | 21.44 dB |
| Loudness within 0.5 dB | — | 1880 / 1882 | 1880 / 1882 |
| Sections | 7 | 7, identical | 7, identical |
| Arc changes | +8.24, −4.48, +9.93, −11.36, +11.7, −29.13 | within 0.06 dB | within 0.05 dB |
| Average bands | 0.371 / 0.573 / 0.051 | 0.395 / 0.532 / 0.067 | 0.386 / 0.539 / 0.069 |
| Onset count | 477 | 493 (103.4%) | 466 (97.7%) |
| Beats within 0.25 s | — | 75.3% | 71.7% |
| Tempo | 91 BPM | honestly unknown | honestly unknown |
| Picture rows ≥ 0.9 | — | **282 / 1882 (15%)** | 1256 / 1882 (67%) |
| Mean per-row correlation | — | 0.849 | 0.909 |
| Mean \|dB diff\| per bin | — | 5.69 dB | 4.37 dB |
| Per-bin fluctuation std | — | 7.34 dB | 5.72 dB |
| Unknowns timeline Y | 33 | 42 | 40 |
| Self-check | passed | passed | passed |

## The refutation, stated plainly

The overlap-add made the picture **much worse**: 15% of rows at
0.9, against 67% for the spread, and the per-bin fluctuation
grew from 5.72 dB to 7.34 dB. The auto match capacitor confirms
it is worse in the actual sound too, not just in the tool's
measurement: mean spectral distance 7.47 dB (spread 7.05 dB),
mean spectral correlation 0.626 (spread 0.652). Report:
`workspace/your_files/TinyTunes-Kun-auto-match-overlap-2026-12-10.md`.

**Likely mechanism (INFERRED):** the two frames being blended
have *different* spectra (adjacent picture rows), not the same
spectrum twice. So the blend is a smoothing error, not an
averaging of the same measurement. Each tool window's re-measured
spectrum is a mix of its own row and its neighbours', and the
neighbours differ enough — the spectrum at 0.25 s resolution
changes fast with the music — that the mix correlates poorly
with the original row. The blending error varies window to
window, so it also raises the per-bin fluctuation. The onsets
rose to 493 (more than the original's 477), likely because the
Hann overlap creates amplitude modulation at the 8 Hz frame rate
that the onset detector reads as extra attacks.

## Gate check (proposed bars, D8 — not yet owner-ruled)

| Bar | Overlap-add | Verdict |
|---|---|---|
| Loudness within ±0.5 dB in ≥ 99% | 1880 / 1882 | PASS |
| Identical sections, arc within 0.1 dB | identical; ≤ 0.06 dB | PASS |
| Bands within 0.05 per share | +0.023 / −0.041 / +0.017 | PASS |
| Picture rows ≥ 0.9 in ≥ 99% | 282 / 1882 (15%) | **FAIL** |
| Onset count within 5%, ≥ 95% beats within 0.25 s | count 103.4% (PASS); timing 75.3% | timing **FAIL** |
| Same tempo, or the same unknown | 91 vs unknown | not met (honest) |
| Owner listens and says it sounds the same | not yet judged | OPEN |

The overlap-add passes 3 of 6 measurable bars, the same count
as v4 and the spread family — but it is the worst of them on the
picture (15% vs 67% vs 99%). The 4 Hz spread decoder remains the
best spread decoder and the best whole on the picture among the
spread family.

## Files

- `workspace/tinytunes-work/overlap_add_decoder.py` — the decoder.
- `workspace/your_files/kun-reconstruction-overlap.wav` — the reconstruction.
- `workspace/your_files/kun-reconstruction-overlap-tinytunes-analysis.json` — the tool on the reconstruction.
- `workspace/your_files/kun-reconstruction-overlap.mp3` — listening copy.
- `workspace/your_files/kun-reconstruction-overlap-comparison.txt` — full comparison output.
- `workspace/your_files/TinyTunes-Kun-auto-match-overlap-2026-12-10.md` — the capacitor's audio-to-audio match.
