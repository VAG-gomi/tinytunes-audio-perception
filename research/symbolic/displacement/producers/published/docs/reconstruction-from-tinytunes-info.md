# Can another AI create audio from scratch using only TinyTunes information?

Short answer: yes, an approximation; no, not the original.
Any capable agent (ChatGPT, Manus, Muse, a human programmer)
given only a TinyTunes JSON can write a decoder and synthesise
audio from it. What comes back is bounded by what the JSON
stores. That bound has been measured, not guessed.

## What the JSON gives a decoder

- `timeline`: per 0.25 s window RMS, band shares, onset flag,
  and `slice_rms_db` (8 attack-shaping values per window).
- `picture.windows_db`: 64 log-spaced bins, 50–8000 Hz, per window.
- `peakiness.windows` + `peak_position_windows`: concentration
  and true peak position inside each bin.
- `melody.pitch_hz` + `source` + `contested`: line-following tracked
  pitch per 50 ms frame (not dominant pitch; contested frames mark
  a rival line / polyphony unknown).
- `separation.harmonic_fraction`: holding share per window.
- `timbre`: centroid / flatness / rolloff per window.
- `sections`, `arc`, `beats_sec`, `summary`: structure and tempo.
- With `--split-prefix`, holding/hitting WAV layers are also
  written; those are separated original audio, not JSON, and
  must not be smuggled into a "from JSON only" claim.

## What the JSON does not give

- Phase. Fine magnitudes between bins. Stereo. Frequencies
  above 8000 Hz. Residual room/breath spectrum. Instrument or
  voice identity. Lyrics.

## Measured bound (Kun Faya Kun, owner ear is final bar)

- Spread decoder from picture+envelope: gate 5/6 measurable
  bars, picture 52.5% of rows ≥ 0.9 correlation, ear: still raw.
- Coherent phase: picture 76.4%, tonality barely moved.
- Peakiness sharpening: picture 80.6%, ear: broken old radio.
- Peak position: ear closer, scored 40% by the owner.
- Partials/tracked partials (workspace prototypes, finer than
  JSON): almost clear, voices mixed, low quality, lossy.
- Split ministry layers (separated original, not JSON):
  holding cleaner than any reconstruction by owner ear.

## How an external agent should try

1. Run TinyTunes on an authorised file; keep only the JSON.
2. Write a decoder: spread each picture bin into sub-tones,
   sharpen by peakiness toward peak position, shape attacks
   with `slice_rms_db`, follow `melody` for harmonic content.
3. Re-run TinyTunes on the reconstruction and compare JSONs
   (the round-trip gate), then listen. Numbers and ear are
   both judges; neither collapses the other.

The honest claim is recognition-grade approximation, not
replication. The gate passes whole only when the same hearing
and same naming return and the owner's ear says same.
