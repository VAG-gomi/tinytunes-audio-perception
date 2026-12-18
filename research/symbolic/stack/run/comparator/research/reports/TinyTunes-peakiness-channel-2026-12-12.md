# New channel: per-bin peakiness (2026-12-12)

Owner approved the recommendation: store one more measurement
carrying structure cheaply, paired-tested before commitment.

Channel: per window, per picture bin, peakiness = peak power /
mean power inside the bin interval (median 4.0, p90 16.8 on
Kun quiet). Decoder sharpens spread density toward bin centre
in proportion to log peakiness, energy-preserving per bin.
Paired ON vs flat, 12 seeds, Kun quiet segment:

| Domain | Delta harvest | Sign |
|---|---:|---|
| picture | +0.109 | 10+/1- |
| bands | -0.002 | neutral |
| flatness | -0.026 | 4+/8- |
| yin | +0.071 | 9+/1- |
| onsets/loudness | 0.000 | neutral |

First version without energy preservation gave picture +0.133
but bands -0.093; normalization removed the bands cost.

Verdict: peakiness is a real channel. It buys picture and
melody together, the trade every phase route failed, at a
small flatness cost. It carries concentration structure the
smoothed picture threw away, without storing phase.

Next, owner ruling needed: build peakiness into the tool as a
stored measurement (64 values per window, like the picture),
then decoder use and full-song gate. Code/writings upgrades
continue in parallel.
