# Attempt engine v3: picture-weighted, multi-segment (2026-12-11)

Owner order: build v3. Picture weighted x3 with penalty below
60%, three segments judged together (Kun quiet 30–90 s, Kun
steady 200–260 s, Weight of Reason 30–90 s), channel genes
ch_melody and ch_picture added. 6 generations, population 10,
60 attempts, about 35 minutes.

## Result

Nothing beat the hand-built coherent recipe. It led from
generation 0 to the end: score 6.034, picture 81.4% averaged
across segments, onsets and loudness perfect, flatness 0.72,
bands 0.58, YIN 0.30. Winner genes are exactly the coherent
decoder: alpha 0, gamma 1, envelope 1, phase drift 0.

## Honest reading

With picture carrying your D8 priority, the engine confirms
coherent phase is the best recipe in the current gene space
across two songs, and evolution found no improvement in 60
attempts. The trade-off surface is real: recipes that restore
tonality (YIN, flatness) lose picture, and under your ruling
that trade is correctly refused.

The limit is the search itself: breeding winners explores near
known recipes. The owner's next architecture idea, raised
during this run, is Monte Carlo paired sampling with an active
shield defence layer from PROTOCOL_SINGULARITY: many random
paired attempts (channel OFF vs ON, same seed), error accounted
per domain like the shield's harvest/heat/bleed, observer kept
separate from theory. That explores wider and defends the bars
by accounting instead of by score weights alone.
