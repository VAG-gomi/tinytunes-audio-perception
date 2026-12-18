# Auto match capacitor — direct audio-to-audio match

Original: Kun Faya Kun (decoded mono 16 kHz, the samples the tool measured).
Reconstruction: /home/hatch/workspace/your_files/kun-reconstruction-overlap.wav

## Overall (per 0.25 s window, rectangular FFT, bins where the original is above -80 dB)

- Windows scored: 1873 of 1882
- Global normalisation gain removed: -3.94 dB (estimated as the median per-window RMS ratio)
- Mean spectral distance: **7.47 dB** (mean |dB diff| between the two log-magnitude spectra)
- Mean spectral correlation: **0.626**
- Mean per-band energy ratio (recon vs original, dB): bass 0.65, mid -0.53, treble 0.84
- Mean waveform correlation: **0.001** (low is expected: the tool is phase-blind)
- Mean RMS ratio: 0.0 dB (should be near 0: the decoder rescales each window to the measured RMS)

## Worst windows (largest spectral distance)

- 343.5 s: 17.13 dB, corr 0.64, bands {'bass': 2.12, 'mid': -7.85, 'treble': -8.38}, waveform corr -0.263
- 345.0 s: 12.42 dB, corr 0.483, bands {'bass': 7.07, 'mid': -0.81, 'treble': 11.27}, waveform corr 0.137
- 340.5 s: 11.71 dB, corr 0.329, bands {'bass': 3.57, 'mid': -3.42, 'treble': 6.38}, waveform corr -0.12
- 222.75 s: 10.63 dB, corr 0.393, bands {'bass': 6.88, 'mid': -4.17, 'treble': 5.39}, waveform corr -0.022
- 381.5 s: 10.52 dB, corr 0.661, bands {'bass': -8.3, 'mid': 0.56, 'treble': -5.53}, waveform corr -0.052
- 465.25 s: 10.48 dB, corr 0.653, bands {'bass': 0.03, 'mid': -1.36, 'treble': -1.16}, waveform corr 0.386
- 56.5 s: 10.43 dB, corr 0.449, bands {'bass': 2.54, 'mid': -0.36, 'treble': 7.07}, waveform corr 0.04
- 55.75 s: 10.42 dB, corr 0.475, bands {'bass': 6.21, 'mid': -0.3, 'treble': 4.03}, waveform corr -0.054
- 322.25 s: 10.42 dB, corr 0.567, bands {'bass': 1.44, 'mid': -4.13, 'treble': -0.22}, waveform corr -0.088
- 69.75 s: 10.41 dB, corr 0.514, bands {'bass': 2.64, 'mid': -0.32, 'treble': 3.23}, waveform corr -0.058

## Best windows (smallest spectral distance)

- 467.5 s: 5.41 dB, corr 0.72, bands {'bass': 0.02, 'mid': -0.94, 'treble': -0.71}
- 87.0 s: 5.83 dB, corr 0.816, bands {'bass': -0.02, 'mid': 0.52, 'treble': 4.43}
- 462.0 s: 5.85 dB, corr 0.633, bands {'bass': 0.14, 'mid': -3.5, 'treble': 1.03}
- 86.25 s: 5.96 dB, corr 0.764, bands {'bass': -0.05, 'mid': 0.93, 'treble': -0.41}
- 96.75 s: 5.96 dB, corr 0.679, bands {'bass': -1.27, 'mid': 4.36, 'treble': 0.34}

## Boundary

This measures the sound itself, not the tool's measurements of it. It does not inject the original's phases or spectrum into the reconstruction, and it does not tune to the tool's own picture.
