# TinyTunes — Kun Faya Kun spread-decoder round trip (2026-12-10)

**What this is:** the tool's analysis of the original Kun Faya Kun
compared with the tool's analysis of the spread-decoder
reconstruction of Kun, using the same comparison method as the v4
round trip (`workspace/tinytunes-work/compare_reconstruction.py`).
The comparison script for this run is
`workspace/tinytunes-work/compare_spread.py`; its full output is
`workspace/your_files/kun-reconstruction-spread-comparison.txt`.

**The decoder (our own law, derived, not copied):** each picture
bin's power is spread over its interval as many sub-sines, instead
of one sine at the bin frequency. The amplitude comes from the
point density S_i (S_i = 10^(dB_i/10) / 8, power per Hz; ENBW =
4 Hz for the rectangular 0.25 s window): each sub-sine in a 4 Hz
sub-interval carries power S_i · 4, amplitude √(8·S_i). The
sub-sines are the FFT grid (4 Hz spacing), random phases, seeded.
Per-window RMS rescale to the measured RMS, 10 ms crossfade, a
second per-window RMS rescale, one global normalisation of −3.79 dB
(peak 1.5469 before normalisation). Prototype:
`workspace/tinytunes-work/spread_decoder_prototype.py` (numpy;
the tool is untouched). The owner ordered this prototype after
setting the working chain: internet first, then doubt, then his
direction, then mathematics and physics.

**Inputs (SOURCE FACT):**
- Original: `workspace/user/files/Kun_Faya_Kun_0_28d8.mp3`,
  analysed by main at `bf4a68e` —
  `workspace/your_files/kun-faya-kun-tinytunes-analysis-full.json`.
- Reconstruction: `workspace/your_files/kun-reconstruction-spread.wav`
  (30,112,044 bytes, 16 kHz mono IEEE float, 470.500 s), analysed by
  the same main — `workspace/your_files/kun-reconstruction-spread-tinytunes-analysis.json`.
  Listening copy: `workspace/your_files/kun-reconstruction-spread.mp3`.

## What survived

| Measure | Original | Spread recon | Gap |
|---|---|---|---|
| Duration | 470.516 s | 470.500 s | 0.016 s |
| Average RMS (gain removed) | −16.58 dB | −16.58 dB | 0.00 dB |
| Peak RMS (gain removed) | −7.74 dB | −7.74 dB | 0.00 dB |
| Dynamic range | 21.56 dB | 21.44 dB | 0.12 dB |
| Per-window loudness within 0.5 dB | — | 1880 / 1882 | mean error 0.00 dB |
| Sections | 7 | 7, identical boundaries | 0 |
| Arc changes | +8.24, −4.48, +9.93, −11.36, +11.7, −29.13 | +8.19, −4.48, +9.93, −11.36, +11.7, −29.08 | ≤ 0.05 dB |
| Average bands | 0.371 / 0.573 / 0.051 | 0.386 / 0.539 / 0.069 | +0.015 / −0.034 / +0.018 |
| Onset count | 477 | 466 | 97.7% |
| Tempo | 91 BPM | honestly unknown | not wrong |
| Self-check | passed | passed | — |

## What was lost

- **Picture shape.** Mean per-row Pearson correlation 0.909
  (1878 non-flat rows). Rows ≥ 0.9: **1256 / 1882 (67%)**.
  Mean |dB difference| per bin 4.37 dB after gain removal — the
  best of any decoder (v4: 8.50 dB) — but the per-bin fluctuation
  noise is ~5.7 dB std, and that wobble caps the correlation. This
  is the "in expectation" ceiling: each Goertzel bin sees only ~2–3
  sub-sines with random phases, so the re-measured density wobbles
  around the target instead of landing on it.
- **Beat timing.** 334 of 466 recon beats fall within 0.25 s of an
  original beat (**71.7%**). Median beat gap 0.812 s (original
  0.688 s). Near-floor gaps (≤ 0.45 s) 29 of 465 (original 24 of
  476). The onset count survived but the timing did not — the
  noise-like slices fluctuate more, so onsets are found in the
  wrong places. This is Gap 2 (attacks), not Gap 1; the spread
  decoder does not fix it and slightly worsens it (v4: 78%).
- **Tempo.** The original reports 91 BPM; the reconstruction
  reports unknown. That is the honest outcome (the attacks are
  smeared to window boundaries), not a wrong number — but the
  literal gate bar ("same tempo, or the same unknown") is not met.
- **Unknowns.** Timeline Y 40 (original 33): silent 11,
  floor_gap 29, picture_edge 4.

## Gate check (proposed bars, D8 — not yet owner-ruled)

| Bar | Spread | Verdict |
|---|---|---|
| Loudness within ±0.5 dB in ≥ 99% of windows | 1880 / 1882 (99.9%) | PASS |
| Identical section boundaries, arc within 0.1 dB | identical; ≤ 0.05 dB | PASS |
| Bands within 0.05 per share | +0.015 / −0.034 / +0.018 | PASS |
| Picture rows ≥ 0.9 in ≥ 99% of rows | 1256 / 1882 (67%) | **FAIL** |
| Onset count within 5%, ≥ 95% of beats within 0.25 s | count 97.7%; timing 71.7% | count PASS, timing **FAIL** |
| Same tempo, or the same unknown | 91 vs unknown | honest, literal bar not met |
| Owner listens and says it sounds the same | not yet judged | OPEN |

## The failure, stated plainly

The spread decoder passes more gate checks than any decoder so
far — five, against v4's four — but it does not pass the gate. The
failure is visible and specific: the picture's shape is capped at
67% by the random-phase fluctuation, and the beat timing at 71.7%.
That failure is not hidden behind the parts that passed. A tone
also becomes a narrowband noise cluster about as wide as its bin,
so the measured picture and bands may survive while the tonal
character changes; only the owner's ear judges that. The
refinement on the table is denser sub-sine spacing (1–2 Hz instead
of the 4 Hz FFT grid — more contributors per Goertzel bin, less
fluctuation; expected to lift the picture toward 85–90%,
probably not 99%). The alternative is to accept the trade-off as a
stated limit.

## Decoders compared (Kun round trip)

| Decoder | Bands | Picture rows ≥ 0.9 | Mean \|dB diff\| | Onsets | Tempo |
|---|---|---|---|---|---|
| v4 plain (one sine per bin) | 0.626 / 0.358 / 0.011 | 1866 / 1882 | 8.50 dB | 390 | unknown |
| Bin-width weighting | 0.387 / 0.538 / 0.069 | 458 / 1882 | 12.32 dB | 279 | 52 (wrong) |
| Band-share forcing | 0.406 / 0.538 / 0.050 | 929 / 1882 | 12.11 dB | 289 | 64 (wrong) |
| Interval picture + sine decoder | 0.387 / 0.538 / 0.069 | 83 / 1882 | 9.03 dB | 282 | 52 (wrong) |
| **Spread decoder** | **0.386 / 0.539 / 0.069** | **1256 / 1882** | **4.37 dB** | **466** | **unknown** |
| Original (target) | 0.371 / 0.573 / 0.051 | 1882 / 1882 | 0 dB | 477 | 91 |

The spread decoder is the best whole by gate-check count. v4
remains the best whole by picture shape (99%) and tonal character.
Neither passes the gate. The v4 plain reconstruction remains the
reference for what the picture can do; the spread reconstruction
is the reference for what the bands can do.

## Files

- `workspace/tinytunes-work/spread_decoder_prototype.py` — the decoder.
- `workspace/tinytunes-work/compare_spread.py` — this comparison.
- `workspace/your_files/kun-reconstruction-spread-comparison.txt` — full comparison output.
- `workspace/your_files/kun-reconstruction-spread.wav` — the reconstruction.
- `workspace/your_files/kun-reconstruction-spread-tinytunes-analysis.json` — the tool on the reconstruction.
- `workspace/your_files/kun-reconstruction-spread.mp3` — listening copy.
