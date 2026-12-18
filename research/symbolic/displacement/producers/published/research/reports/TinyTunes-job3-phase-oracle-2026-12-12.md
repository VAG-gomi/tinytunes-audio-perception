# Job 3: phase oracle ceiling test (2026-12-12)

Rebuild Kun quiet segment from stored picture magnitudes,
borrowing true phase in decreasing amounts. Shield harvest
(1 = perfect) per domain:

| Mode | Picture | Flatness | YIN | Bands | Onsets |
|---|---:|---:|---:|---:|---:|
| coherent (no true phase) | 0.721 | 0.691 | 0.064 | 0.692 | 1.000 |
| quant2 (sign only) | 0.238 | 0.935 | 0.208 | 0.717 | 1.000 |
| quant4 | 0.412 | 0.929 | 0.397 | 0.711 | 1.000 |
| picture64 (stored-phase design) | 0.025 | 0.623 | 0.397 | 0.000 | 1.000 |
| full true phase | 0.467 | 0.932 | 0.575 | 0.686 | 1.000 |

## Findings

1. True phase restores tonality: flatness 0.69 -> 0.93,
   YIN 0.06 -> 0.58, even sign-only phase gets most of the
   flatness. The ear's rawness is phase, confirmed.
2. True phase does NOT restore picture: 0.467, worse than
   coherent's 0.721. Stored magnitudes are a smoothed density,
   not the true spectrum; true phase with wrong magnitudes
   interferes wrongly. Magnitude resolution co-limits.
3. Storing phase at picture resolution (64 bins, interpolated)
   is refuted as designed: picture 0.025, bands collapse.
   Interpolated phase is worse than invented coherent phase.

## Meaning for the phase decision

The HPSS clarity came from true magnitudes AND true phases at
fine resolution together. Neither alone reaches it. Options
the evidence supports:
- Store finer magnitudes + phase: becomes a codec, against
  the ear's purpose.
- Iterative recovery (Griffin-Lim style): alternate enforcing
  stored magnitudes and waveform consistency; attacks both
  together without storing more. Untested here.
- Accept picture bleed as stated limit; tonality remains
  the ear's complaint.

Owner's ear: kun-segment-oracle-full.mp3 vs coherent.
