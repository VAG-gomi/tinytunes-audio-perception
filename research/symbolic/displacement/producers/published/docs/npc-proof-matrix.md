# NPC proof matrix (job 5 A6, 2026-12-14)

Question: for which kinds of audio does the NPC verifier —
rebuilding from TinyTunes information alone, original audio
refused by design (`tinytunes_npc.py`) — return the same
hearing and the same naming, and where it does not, what is
the named bound with numbers?

Script: `research/tools/npc_proof_matrix.py`. It generates
deterministic synthetic fixtures (4.0 s, 44.1 kHz unless
noted), analyses each with `--naming --partials-data-prefix`,
hands **only the `.ttp`** to `npc_rebuild`, first proves the
NPC refuses the original file, then re-analyses the rebuilt
WAV with `--naming` and compares. No CORA, no dataset, no
naming-rule change. Owner ear not run here; it remains the
final bar and is owed on a subset only if the owner chooses.

Kinds: speech-like (formant harmonic syllable bursts, f0
110–160 Hz — synthetic, not a voice, no words), white noise,
digital silence, transient/clicks (2 ms bursts + decaying
1 kHz ping every 0.5 s), polyphonic (3-note chords, changing
each second), low-bitrate MP3 (the tone/music segment encoded
32 kbit/s mono 22.05 kHz with FFmpeg/libmp3lame for fixture
creation only), HE-AAC fallback, tone/music segment (melody
+ bass, stereo).

## Bars (fixed before the matrix was run)

Refusal bar, every kind with a fixture: `npc_rebuild` on the
original audio raises `ValueError`; the NPC input is the
`.ttp` only.

Hearing bars, every kind (the D8 measurable bars,
`research/tools/verification_gate.py`, decoder gain 0 dB
because the `.ttp` stores its own gain):

- Loudness: ≥99% of 0.25 s windows within ±0.5 dB.
- Sections: identical boundaries/labels (final end ±0.25 s),
  arc changes within 0.1 dB.
- Bands: mean bass/mid/treble shares within 0.05 each.
- Picture: ≥99% of rows correlate ≥0.9 (held, not lowered).
- Onsets: count within 5% and ≥95% of rebuilt beats within
  0.25 s of an original beat; 0 against 0 passes.
- Tempo: identical, or the same unknown.
- Naming: identical naming label, original vs rebuilt.

Waveform bars per kind (original decoded samples vs rebuilt,
44.1 kHz stereo view, common length; for MP3 the reference
is the decoded MP3, not the pre-encode WAV):

| Kind | Waveform bar |
|---|---|
| speech-like | SNR ≥10 dB and correlation ≥0.90 |
| noise | none — hearing bars are the bar; SNR/correlation reported as diagnostic (residual is regenerated shaped noise, phase invented) |
| silence | rebuilt RMS ≤−60 dBFS and peak ≤−50 dBFS; SNR n/a |
| transient/clicks | SNR ≥5 dB and correlation ≥0.70 |
| polyphonic | SNR ≥10 dB and correlation ≥0.90 |
| low-bitrate MP3 | SNR ≥10 dB and correlation ≥0.90, and the decoder report names the owned MP3 decoder or the fallback reason (no silent FFmpeg) |
| HE-AAC fallback | fallback named in the report, or owned decode; if no HE-AAC fixture can be produced locally, the bound stands and the kind is not counted as a pass |
| tone/music | SNR ≥10 dB and correlation ≥0.90 |

Verdict per kind: PASS only if every applicable bar passes.
Any missed bar becomes a named bound with its numbers and
mechanism — no kind left untested, no bar lowered after the
run. Job pass bar (task card): every kind passes its bars
or carries a named bound.

## Results (run 2026-12-14, bars above unchanged)

Refusal bar: passed for all 7 fixture kinds — the NPC
refused each original file and rebuilt from the `.ttp` only
(`.ttp` sizes 2 KB silence to 907 KB noise for 4 s).

| Kind | Verdict | SNR dB | Corr | Picture mean r | Gate | Naming same | Missed bars |
|---|---|---:|---:|---:|---|---|---|
| speech-like | BOUND | 29.19 | 0.9994 | 0.926 | 3/6 | yes | Loudness, Sections, Picture |
| noise | BOUND | 3.13 | 0.7567 | 0.8109 | 5/6 | yes | Picture |
| silence | BOUND | n/a | n/a | 0.0 | 5/6 | yes | Picture |
| transient-clicks | BOUND | 6.38 | 0.8849 | 0.202 | 2/6 | **no** | Loudness, Sections, Bands, Picture, Naming |
| polyphonic | PASS | 29.76 | 0.9995 | 0.9932 | 6/6 | yes | — |
| low-bitrate-mp3 | PASS | 27.67 | 0.9991 | 0.9891 | 6/6 | yes | — |
| tone-music | BOUND | 27.94 | 0.9992 | 0.9803 | 5/6 | yes | Sections |
| he-aac-fallback | BOUND | n/a | n/a | n/a | n/a | n/a | FixtureUnavailable |

2 PASS, 6 BOUND. Every kind tested or bound-named; the
task-card pass bar is met in that form only — most kinds do
**not** return identical hearing under the held D8 bars.

## Named bounds, with mechanism

- **Transient/clicks — the real hearing loss.** Waveform bar
  passes (6.38 dB, corr 0.8849; onsets 8 vs 8, all matched),
  but regenerated residual noise fills the silent gaps:
  quiet windows rise from −56.1/−60.7 dB to −42.7/−39.3 dB,
  so Loudness is 8/16 windows, Bands move (mid 0.607→0.845,
  treble 0.266→0.151), picture rows 0/16 ≥0.9 (mean r
  0.202), and naming flips "sparse events in silence" →
  "percussive / rhythmic hits". Sparse-event silence between
  events is not preserved by the `.ttp` residual model.
- **Noise — picture bound, waveform diagnostic as predicted.**
  SNR 3.13 dB, corr 0.7567 (residual regenerated, phase
  invented); loudness/sections/bands/onsets/tempo/naming all
  return identical, but picture rows 0/16 correlate ≥0.9
  (mean r 0.8109): the 64-bin picture of rebuilt noise is
  noise-shaped, not the same noise. Naming both times:
  "high-frequency noise-like sound above core bound".
- **Silence — gate artifact bound.** Rebuilt audio is exact
  digital silence (RMS/peak floor bar passes, naming
  "silence / below audibility gate" both times, 5/6 bars);
  Picture fails 0/16 only because correlation of constant
  floor rows is undefined and the gate scores it 0.0. The
  bar was held as written; the bound is in the gate's
  picture statistic, not in the rebuild.
- **Speech-like — one-window misses.** SNR 29.19 dB, corr
  0.9994, naming identical, onsets 7 vs 7; Loudness and
  Picture each 15/16 (93.8% vs the 99% bar — at 16 windows
  one window is the whole margin), and the single section
  label flips "quiet" → "steady" on near-identical RMS
  (first windows −23.11 vs −23.10 dB): a section-label
  threshold sits between the two readings. Naming identity
  passes, but note the name itself is "percussive /
  rhythmic hits" both times — the synthetic speech-like
  fixture is not named voice-like; that is a naming-truth
  observation, separate from NPC identity.
- **Tone/music — section-label threshold only.** SNR
  27.94 dB, corr 0.9992, picture 16/16, naming identical
  ("dense bass-heavy ensemble"); the sole miss is the
  section label "peak" → "steady" at near-identical RMS
  (−16.71 vs −16.68 dB). Same threshold bound as speech.
- **HE-AAC fallback — unowned, fixture unavailable.** SBR/PS
  is unowned in `ministries/aac.py` (fallback named in the
  report, FFmpeg decodes). No HE-AAC fixture could be
  produced on this machine: FFmpeg's native AAC encoder is
  LC-only and `libfdk_aac` is not installed, so the fallback
  path was not exercised live. This kind is a bound, not a
  pass; it needs a supplied HE-AAC file to test.
- **Passes.** Polyphonic (29.76 dB, picture mean r 0.9932,
  naming "tonal ensemble with rhythmic layer" both times)
  and low-bitrate MP3 (27.67 dB vs the decoded MP3, decoder
  reported `tinytunes-mp3` — owned decode, no silent FFmpeg;
  naming identical) pass every bar.

Tempo was unknown (None) on both sides for every kind —
same-unknown passes, but this matrix proves nothing about
tempo return; the fixtures are 4 s and mostly aperiodic.
Owner ear not run; synthetic fixtures only, so no claim
about real speech, real music, or words (UNKNOWN as always).
