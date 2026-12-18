# Job 1: paired channel evidence, three segments (2026-12-12)

Owner handed over the next jobs 2026-12-12. Job 1: v4 paired
Monte Carlo sampling extended to Kun steady (200–260 s) and
Weight of Reason (30–90 s), 20 recipes x 4 channels x OFF/ON
each. One WoR run was killed by a machine restart at recipe
19/20 and rerun complete. Raw records in `tinytunes-work/`.

Mean harvest delta (ON - OFF):

| Channel | Segment | Picture | Bands | Flatness | YIN | Onsets |
|---|---|---:|---:|---:|---:|---:|
| melody | Kun quiet | -0.103 | -0.004 | -0.034 | +0.109 | +0.016 |
| melody | Kun steady | -0.105 | +0.007 | -0.003 | +0.035 | -0.052 |
| melody | WoR | -0.115 | -0.042 | -0.016 | +0.015 | +0.030 |
| separation | Kun quiet | +0.009 | +0.001 | +0.006 | -0.005 | 0.000 |
| separation | Kun steady | +0.013 | +0.001 | +0.002 | -0.012 | +0.022 |
| separation | WoR | +0.023 | +0.015 | +0.005 | -0.014 | -0.016 |
| envelope | Kun quiet | -0.075 | +0.001 | +0.038 | -0.018 | +0.780 |
| envelope | Kun steady | -0.078 | +0.022 | +0.020 | -0.048 | +0.815 |
| envelope | WoR | -0.090 | -0.008 | +0.016 | -0.015 | +0.903 |
| picture | Kun quiet | +0.261 | +0.516 | +0.516 | +0.673 | +0.117 |
| picture | Kun steady | +0.332 | +0.096 | +0.374 | +0.469 | +0.328 |
| picture | WoR | +0.547 | +0.454 | +0.388 | +0.514 | +0.134 |

## Verdict: the ranking holds across songs

1. Picture is load-bearing everywhere; strongest on WoR.
2. Envelope carries onsets (+0.78 to +0.90) at a consistent
   picture price (-0.075 to -0.090). A stable conversion.
3. Melody buys YIN at a consistent picture price (-0.103 to
   -0.115); the YIN gain shrinks as the passage densifies
   (quiet +0.109, steady +0.035, WoR +0.015).
4. Separation carries near nothing in all three segments
   (largest delta +0.023). Consistent, not a fluke.

Next job: separation given a real decoder role, paired test.
