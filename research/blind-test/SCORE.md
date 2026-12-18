# TinyTunes blind naming pilot — score

Truth revealed by owner 2026-12-14 13:42 Etc/GMT+6, after predictions
were hashed (`57ebe5e3bd5110a6c8920caf95d0fc638496206511d913f18c55a8cafc0d089e`).
Pilot bar: >=5/6 texture matches AND zero identity claims.
Scoring rule: whole-file predicted texture must describe the dominant
texture of the true kind. Generic "mixed sound, texture only" is not a
match for a specific texture kind. Timeline is secondary evidence only.

| Clip | Truth (owner) | Prediction | Verdict | Reason |
|---|---|---|---|---|
| clip_1 | ceiling fan | noise-like sound, no stable pitch (0.9) | MATCH | Fan is continuous broadband noise/hum; texture correct, source UNKNOWN honestly |
| clip_2 | rain on tin roof | sparse events in silence (0.9) | MISS (borderline) | Drop events captured, but rain texture is pattering noise bed, not events in silence; timeline half mixed, half sparse. Generous scoring could call this a match; verdict below does not depend on it |
| clip_3 | auto-rickshaw travel at road | dense bass-heavy ensemble (0.75) | MATCH (texture) | Dense bass rumble dominates (bass share 0.88, centroid 207 Hz). Label wording defect: "ensemble" implies a music group; texture is right, word is wrong |
| clip_4 | frying pan, fish being cooked | sparse events in silence (0.9) | MISS | Frying texture is sizzling noise with pops; crest-factor rule (127.46) read the poppy envelope as sparse events. Confidence 0.9 was wrong |
| clip_5 | drum play | mixed sound, texture only (0.5) | MISS | Drum texture is percussive/rhythmic; only the last 1.52 s timeline segment said percussive. Tonal drum partials (0.799) defeated the percussive rule |
| clip_6 | scratching noise ASMR | mixed sound, texture only (0.5) | MISS | Scratching texture is noise-like/percussive (onset rate 21.65/s); generic mixed bucket swallowed it, high partial fraction (0.846) misled the rules |

## Verdict

- Texture matches: **2/6 strict, 3/6 generous** (clip_2 borderline).
- Identity claims: **0** — held.
- Pilot bar >=5/6: **FAIL** under either scoring.
- Naming proof_state stays `tuned-on-known`. This pilot is not
  blind-tested proof, and the 12-clip test with fresh clips is still
  owed before CORA learns from naming labels. Pilot clips are burned.

## Failure mechanisms (the answers this pilot bought)

1. **Sparse-events rule overfires on eventful noise.** Rain and frying
   both tripped the crest-factor rule at confidence 0.9. Eventful
   continuous noise is not "events in silence."
2. **Mixed bucket swallows percussive/noise kinds with high partial
   fraction.** Drum and scratching both landed generic at 0.5 despite
   high onset rates (10.07/s, 21.65/s).
3. **Confidence is miscalibrated on real blind audio.** Two 0.9
   predictions missed; the honest 0.5s also missed but at least said so.
   Fixture calibration does not transfer yet.
4. **Label wording:** "dense bass-heavy ensemble" for a rickshaw shows
   the vocabulary carries a music assumption. Texture right, word wrong.
5. What held: zero identity claims, UNKNOWN honesty, fan noise texture,
   bass-dominance measurement on the rickshaw.
