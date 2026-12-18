# TinyTunes research tools (workspace prototypes, now in repo)

Owner direction 2026-12-12: add the other tools created for
TinyTunes, even the inside/workspace ones, to the repository.

`reports/` holds the chronological evidence reports (50):
Kun listening, reconstruction round trips, gate rulings,
phase/attempt-engine/peakiness/lattice/split records.

`tools/` holds 90 Python prototype and research scripts, chronological
in spirit: decoders (spread, coherent, harmonic, envelope),
round-trip and verification gate, attempt engine v1–v4 and
shield accounting, phase oracle, iterative recovery, peakiness
and peak-position channels, partials / grouped / tracked /
wide-stereo partials, geometric lattice grouping and identity
linking, holding/hitting per partial, split-ministry prototypes,
exam scripts, and the earlier pitch/melody/timbre/separation
prototypes that became ministries.

Honest bounds:
- These are research prototypes, not the shipped tool. The
  shipped tool is `audio_perception.py` + `ministries/`,
  stdlib-only. Many prototypes use numpy/scipy.
- Scripts may reference workspace paths, songs, and analysis
  JSONs that are deliberately not in this repo (no songs, no
  clips, no large data). Paths need adjusting to run elsewhere.
- A prototype enters the shipped tool only after paired
  evidence and the owner's ear earn it ministry status, as
  peakiness, peak position, and split did.
