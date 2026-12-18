# TinyTunes connections schema v1

Additive opt-in `--connections[=all|formant,independence,lattice,split,phase,stereo]`.
Off by default; off output is unchanged. Top-level `connections` carries
`schema:"tinytunes.connections/v1"`, producer identity (baseline
`fdf622f`, flag state, requested/emitted fields), and field objects.
Every field carries schema, `t0_sec:0`, frame_sec, frames, coverage,
unknown_spans, grade, producer. Null is UNKNOWN, never zero; no
interpolation. Partial tail frames are null with reason `tail` and count
in coverage. Unknown spans are sorted, non-overlapping, adjacent
same-reason merged. Duration disagreement with picture over 0.25 s emits
`{schema,frames:0,coverage:0,unknown_spans,error:"duration_mismatch"}`.
Rounding: Hz 1 dp, dB 2 dp, ratios/correlations/phase 4 dp, coverage 4 dp.

## Frozen algorithm constants (implementation manifest)

- Formant: 0.05 s, 800 samples at 16 kHz, Hann FFT1024, magnitude
  `2|X|/sum(window)`, 5-bin moving-average envelope, local maxima
  200–4000 Hz, strength relative to band maximum, theta_formant=0.20,
  minimum peak separation 150 Hz, K=3, nearest-Hz slot tracking
  (log2 ratio <0.25) before strength-desc/Hz-asc output sort.
- Peaks (lattice/independence): Hann FFT, magnitude as above, strict
  local maxima amp>0.0005, parabolic frequency/amp interpolation,
  40–8000 Hz, top 96 by amp.
- Lattice: 0.05 s FFT2048; candidates are peaks 60–600 Hz; score
  sum amp*(1-dist/0.03) for harmonic log2 distance dist<0.03; top two
  separated by >0.08 octave; f0 floor score>0.001; identity reorder by
  nearest previous f0 within 0.25 octave; assignment to nearest lattice
  within 0.03 octave else residual; fractions/shares by peak amp².
  identity_continuity is amp² share assigned to a lattice whose f0 is
  within 0.25 octave of previous frame's same slot; first frame null.
- Independence (new measurement): 0.25 s FFT4096 peaks; greedy strongest
  seed clusters, assign remaining peaks harmonic to seed within 0.03
  octave, cap 8 (overflow amp² merged into smallest share); shares by
  amp². Decorrelation: mean pairwise Pearson correlation of cluster
  Goertzel magnitudes over five 0.05 s subframes at seed frequencies;
  null with fewer than two clusters or zero variance. Birth/death sync:
  seed births+deaths versus previous frame (match within 0.25 octave);
  1.0 if at least two events co-occur, 0.0 if exactly one, null if
  none/first. Grade `measured` when peaks exist, else `unknown`.
- Split spectra: 0.25 s, picture bins (`bin_hz[64]`), HPSS soft masks
  from picture power: holding median time radius2, hitting median
  frequency radius4, mask=h²/(h²+p²); dB rows are picture dB +
  10log10(mask), floor -140 declared; silent windows (all picture bins
  at floor) null rows/fraction, reason `silence`.
- Picture phase: 0.25 s FFT4096 nearest picture bin, wrapped phase;
  coherence over five 0.05 s FFT1024 subframes =
  |sum(mag*unit phasor)|/sum(mag), null below magnitude floor 0.0001.
  A frame is known when at least one bin has coherence; otherwise
  UNKNOWN reason `silence`. No unwrapping. Consumer velocity gate theta_phase is parent-owned.
- Stereo fine: 0.25 s at 44.1 kHz; balance/correlation/width use the
  stereo ministry estimators; energy floor RMS<0.0001 null reason
  `low_energy`; mono all null coverage0 reason `mono`;
  lr_track_asymmetry = mean positive 31.25 ms slice-RMS rises L minus R.
- Size cap 20 KB/s total serialized connections; completeness priority,
  never truncation; whole-field omission beyond cap with
  `unknown_reason:"size_cap"`, coverage0. Runtime ≤+50% aggregate,
  single field >+30% re-card, memory ≤+20%; actuals reported.
- Parity exact after rounding except ≤0.1% values within 0.5 ulp of a
  rounding boundary; independence clusters/grade identical, ratios
  within 1e-3. API payload limit: connections object ≤20 KB/s of audio
  plus existing 1 MB request limit.
