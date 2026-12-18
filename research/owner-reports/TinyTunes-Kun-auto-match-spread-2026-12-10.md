# Auto match capacitor — direct audio-to-audio match

Original: Kun Faya Kun (decoded mono 16 kHz, the samples the tool measured).
Reconstruction: /home/hatch/workspace/your_files/kun-reconstruction-spread.wav

## Overall (per 0.25 s window, rectangular FFT, bins where the original is above -80 dB)

- Windows scored: 1873 of 1882
- Global normalisation gain removed: -3.79 dB (estimated as the median per-window RMS ratio)
- Mean spectral distance: **7.05 dB** (mean |dB diff| between the two log-magnitude spectra)
- Mean spectral correlation: **0.652**
- Mean per-band energy ratio (recon vs original, dB): bass 0.32, mid -0.57, treble 0.54
- Mean waveform correlation: **0.0** (low is expected: the tool is phase-blind)
- Mean RMS ratio: 0.0 dB (should be near 0: the decoder rescales each window to the measured RMS)

## Worst windows (largest spectral distance)

- 340.5 s: 11.45 dB, corr 0.298, bands {'bass': 5.13, 'mid': -6.2, 'treble': 5.31}, waveform corr 0.1
- 56.5 s: 11.09 dB, corr 0.451, bands {'bass': 4.35, 'mid': -0.58, 'treble': 8.35}, waveform corr 0.116
- 55.75 s: 11.01 dB, corr 0.475, bands {'bass': 6.03, 'mid': -0.37, 'treble': 4.81}, waveform corr 0.162
- 382.25 s: 10.99 dB, corr 0.746, bands {'bass': -7.63, 'mid': 0.53, 'treble': -11.98}, waveform corr 0.103
- 350.25 s: 10.88 dB, corr 0.433, bands {'bass': 0.84, 'mid': -0.35, 'treble': -0.67}, waveform corr -0.089
- 69.75 s: 10.82 dB, corr 0.517, bands {'bass': 1.98, 'mid': -0.43, 'treble': 4.2}, waveform corr 0.093
- 222.75 s: 10.81 dB, corr 0.365, bands {'bass': 6.88, 'mid': -5.28, 'treble': 6.36}, waveform corr -0.077
- 345.0 s: 10.72 dB, corr 0.45, bands {'bass': 2.23, 'mid': -0.62, 'treble': 10.52}, waveform corr -0.011
- 467.5 s: 10.7 dB, corr 0.679, bands {'bass': 0.0, 'mid': 0.17, 'treble': -0.68}, waveform corr -0.089
- 333.75 s: 10.69 dB, corr 0.464, bands {'bass': 4.27, 'mid': -7.55, 'treble': 8.43}, waveform corr 0.039

## Best windows (smallest spectral distance)

- 343.25 s: 4.54 dB, corr 0.545, bands {'bass': 2.85, 'mid': -0.64, 'treble': 1.79}
- 24.0 s: 4.85 dB, corr 0.73, bands {'bass': 1.08, 'mid': -0.96, 'treble': 0.68}
- 86.75 s: 4.89 dB, corr 0.776, bands {'bass': -0.2, 'mid': 2.47, 'treble': -2.0}
- 329.5 s: 4.89 dB, corr 0.826, bands {'bass': 0.22, 'mid': -1.69, 'treble': -1.47}
- 329.75 s: 5.04 dB, corr 0.743, bands {'bass': 1.52, 'mid': -0.95, 'treble': 1.79}

## Boundary

This measures the sound itself, not the tool's measurements of it. It does not inject the original's phases or spectrum into the reconstruction, and it does not tune to the tool's own picture.
