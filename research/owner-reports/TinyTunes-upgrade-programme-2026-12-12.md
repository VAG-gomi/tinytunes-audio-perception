# Upgrade programme, first results (2026-12-12)

Owner order: upgrade every code base, make the writings
better; owner ear on oracle audio: voices unclear, many
noises = unknown/unfinished replicas.

## Iterative phase recovery: refuted in this form

Griffin-Lim style iteration enforcing stored picture-density
magnitudes, Kun quiet segment, shield harvest:

| Variant | Picture | Flatness | YIN |
|---|---:|---:|---:|
| coherent baseline | 0.721 | 0.691 | 0.064 |
| iterative random init, 60 it | 0.121 | 0.971 | 0.000 |
| iterative coherent init, 5 it | 0.308 | 0.868 | 0.000 |
| iterative coherent init, 15 it | 0.213 | 0.981 | 0.000 |
| iterative coherent init, 30 it | 0.167 | 0.881 | 0.000 |

Mechanism: stored magnitudes are a smoothed density.
Enforcing them exactly erases harmonic peaks, so picture
shape and melody die while flatness improves. Iteration
toward the wrong target is worse than no iteration.
Remaining phase routes: per-window phase optimization
directly against picture rows plus tonality (untested), or
accept the limit. Storing finer magnitudes + phase remains
the codec route, against the ear's purpose.

## Programme order

1. Reconstruction methods (above; next: picture-row phase
   optimization prototype).
2. Code bases: tool, engine, decoders cleaned/documented/
   tested; shield + Monte Carlo made permanent modules.
3. Writings: consolidated record, plain English first.
