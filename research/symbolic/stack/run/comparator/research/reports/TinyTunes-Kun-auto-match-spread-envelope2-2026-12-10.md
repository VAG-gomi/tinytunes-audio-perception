# Auto match capacitor — direct audio-to-audio match

Original: Kun Faya Kun (decoded mono 16 kHz, the samples the tool measured).
Reconstruction: /home/hatch/workspace/your_files/kun-reconstruction-spread-envelope2.wav

## Overall (per 0.25 s window, rectangular FFT, bins where the original is above -80 dB)

- Windows scored: 1873 of 1882
- Global normalisation gain removed: -7.26 dB (estimated as the median per-window RMS ratio)
- Mean spectral distance: **7.2 dB** (mean |dB diff| between the two log-magnitude spectra)
- Mean spectral correlation: **0.644**
- Mean per-band energy ratio (recon vs original, dB): bass 0.29, mid -0.34, treble 1.11
- Mean waveform correlation: **0.0** (low is expected: the tool is phase-blind)
- Mean RMS ratio: 0.0 dB (should be near 0: the decoder rescales each window to the measured RMS)

## Worst windows (largest spectral distance)

- 340.5 s: 11.85 dB, corr 0.309, bands {'bass': 4.47, 'mid': -4.86, 'treble': 6.12}, waveform corr 0.071
- 55.75 s: 11.46 dB, corr 0.467, bands {'bass': 6.72, 'mid': -0.45, 'treble': 5.36}, waveform corr 0.14
- 345.0 s: 11.18 dB, corr 0.444, bands {'bass': 3.14, 'mid': -0.74, 'treble': 11.14}, waveform corr -0.036
- 56.5 s: 11.14 dB, corr 0.446, bands {'bass': 4.43, 'mid': -0.61, 'treble': 8.55}, waveform corr 0.122
- 333.75 s: 11.1 dB, corr 0.454, bands {'bass': 3.68, 'mid': -6.34, 'treble': 10.07}, waveform corr 0.032
- 330.5 s: 10.97 dB, corr 0.582, bands {'bass': -0.76, 'mid': -0.04, 'treble': 10.18}, waveform corr -0.027
- 222.75 s: 10.88 dB, corr 0.367, bands {'bass': 6.59, 'mid': -5.09, 'treble': 6.52}, waveform corr -0.07
- 69.75 s: 10.82 dB, corr 0.516, bands {'bass': 2.27, 'mid': -0.46, 'treble': 4.33}, waveform corr 0.076
- 334.0 s: 10.59 dB, corr 0.455, bands {'bass': 5.11, 'mid': -3.0, 'treble': 6.08}, waveform corr 0.098
- 350.75 s: 10.59 dB, corr 0.385, bands {'bass': 1.19, 'mid': -0.89, 'treble': 3.58}, waveform corr 0.02

## Best windows (smallest spectral distance)

- 343.25 s: 4.63 dB, corr 0.511, bands {'bass': 2.87, 'mid': -0.67, 'treble': 1.85}
- 468.75 s: 4.75 dB, corr 0.842, bands {'bass': 0.03, 'mid': -1.19, 'treble': 1.93}
- 86.75 s: 5.13 dB, corr 0.753, bands {'bass': -0.36, 'mid': 3.7, 'treble': -0.98}
- 3.25 s: 5.2 dB, corr 0.802, bands {'bass': -3.98, 'mid': 0.43, 'treble': -0.55}
- 335.75 s: 5.31 dB, corr 0.746, bands {'bass': -0.3, 'mid': 0.19, 'treble': 1.56}

## Boundary

This measures the sound itself, not the tool's measurements of it. It does not inject the original's phases or spectrum into the reconstruction, and it does not tune to the tool's own picture.
