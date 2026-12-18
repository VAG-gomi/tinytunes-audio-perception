# Attempt engine v4 prototype: Monte Carlo + active shield (2026-12-12)

Owner order: build as designed. Shield account plus paired
Monte Carlo channel sampling, Kun quiet segment (30–90 s),
20 random recipes x 4 channels x OFF/ON = 160 attempts,
about 28 minutes. Raw records:
`tinytunes-work/attempt-v4-records.json`.

## Shield check (before sampling)

Against the coherent baseline on full Kun, the shield names
every known trade as a conversion: harmonic blend converts
picture bleed into flatness/YIN harvest; v1 and v2 winners
additionally bleed onsets. Conservation
(harvest + waste + bleed = 1) closes on every domain.
Coherent itself bleeds picture 0.226 and YIN 0.700: the phase
gap, accounted.

## Paired channel deltas (harvest ON - OFF, mean, sign count)

| Channel | Picture | Bands | Flatness | YIN | Onsets |
|---|---:|---:|---:|---:|---:|
| melody | -0.103 (0+/15-) | -0.004 | -0.034 | +0.109 (7+/1-) | +0.016 |
| separation | +0.009 (8+/0-) | +0.001 | +0.006 | -0.005 | 0.000 |
| envelope | -0.075 (0+/15-) | +0.001 | +0.038 | -0.018 | +0.780 (20+/0-) |
| picture | +0.261 (20+/0-) | +0.516 | +0.516 | +0.673 | +0.117 |

## Reading: which stored information carries the replication

1. **Picture carries almost everything.** Turning it down
   (exponent 0.3) loses harvest in every domain, always.
   It is the load-bearing measurement.
2. **Envelope carries onsets, at a picture price.** Onsets
   harvest +0.780 in all 20 pairs; picture -0.075 in 15.
   A named conversion, exactly as the shield requires.
3. **Melody carries YIN, at a picture price.** YIN +0.109,
   picture -0.103. The tonality/picture trade, measured
   paired instead of argued.
4. **Separation carries almost nothing yet.** All deltas
   near zero; slight picture gain, never negative. The
   measurement exists but the decoder barely uses it:
   either the channel needs a stronger decoder role or it
   is decoration for reconstruction (it still serves
   naming). Honest unknown which.

Loudness is carried by window RMS alone; no channel moves it.

## Bounds

One segment, one song, random recipes (many harvests saturate
at 0, so medians understate; means and sign counts reported).
Channel OFF values are design choices (picture off = exponent
0.3, not zero). Results are paired evidence for this segment,
not universal law.
