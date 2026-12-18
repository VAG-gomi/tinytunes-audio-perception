# Harder exam card v3 (music identity + song words) — stress test (2026-12-16)

Verdict: **CONFIRM WITH AMENDMENTS** after must-changes M23–M32
amended into card §13–§14. Score **30/60**: music-identity
validity 5/10, song-words validity 5/10, leakage/contamination
5/10, copyright/licence 5/10, bars/power 5/10, runtime/burden
5/10. Card only; no implementation/training/draw/download.

Core attacks: (1) solo instrument naming sold as mixture
ownership/separation; (2) same performer/song/melody/session
leakage across splits, incl. stems/mixes/covers; (3) spoken-word
or TTS success sold as real sung-word hearing; (4) copyrighted
lyrics/commercial songs as training shortcut or redistributed
corpus; (5) Bangla synthetic filling real denominators;
(6) pretrained music-tagging/ASR contamination as proof;
(7) closed-set forced naming on untaught instruments/words;
(8) story 500/512 headline rescuing music/words failure.

Must-changes M23–M32 amended: taught-only classes + OOV UNKNOWN;
mixture presence multi-label with ownership UNKNOWN; performer/
song/session/instrument disjointness + fingerprint leakage STOP;
sung/spoken/accompanied separate strata; singer/song/melody
disjointness; lyrics copyright bound, hashes only; Bangla
NOT ESTABLISHED branch; shadow/ASR comparator-only margin priced;
per-class/per-word/F1 floors + abstention pricing; runtime/
licence arithmetic vs cap with split branch, ear owner-names-first.
Survives: manifest-before-seed, burned registry, denominators,
reconstruction-only input, echo ineligible, tuned-on-known,
holdout once per track, verdict vector no-rescue.
Residual risks named: real Bangla sung corpus may not exist
owner-free at frozen sizes; mixture ground truth depends on
corpus stem quality; singing-voice class overlaps song-words
track (independence check must price shared material).
