# TinyTunes — the record so far (consolidated 2026-12-12)

Plain English first. TinyTunes is an ear and eye for agents:
it listens to audio and writes down what it hears as numbers.
The final goal is a verification paper: rebuild the audio from
only those numbers, hear the same thing again, and the owner
hears no loss. Then it earns the name universal Virtual ear.

## What the tool measures now

Loudness per window and per slice, band balance, onsets,
tempo (honest unknown when unsure), sections and arc, a
64-bin picture per window, melody pitch per 50 ms, separation
(holding vs hitting), timbre texture, and peakiness
(concentration inside each picture bin, added 2026-12-12).
Stdlib-only Python, no uploads, self-check every run.
GitHub main = d4a748f (peakiness), pushed and verified.

## What the evidence settled

- The picture/bands trade-off is a stated limit (D1).
- Attacks are stored (slice RMS, D2). Muse names first (D3).
- Gate bars ruled bar by bar (D8); owner's ear is final bar.
- Phase invention refuted three ways: coherent phase helps
  picture but not tonality; harmonic locking buys tonality
  with picture; iterative recovery and picture-row phase
  optimization do not beat the stored representation.
- Attempt engine: breeding winners explores near known
  recipes; the score is the teacher.
- Monte Carlo + active shield (owner's architecture):
  paired channel evidence across three segments, two songs.
  Picture load-bearing, envelope carries onsets, melody buys
  YIN at a picture price, separation minor for reconstruction.
- Peakiness is a real new channel: paired picture +0.094,
  flatness +0.070, YIN +0.109, bands neutral (tool-measured).
  Full Kun reconstruction: picture harvest 0.806 (coherent
  0.764), onsets 473/474, tempo 91, YIN frames 108 (was 69).
  Owner's ear verdict pending on this reconstruction.

## What is not done

Gate does not pass whole (picture bar 99% held, ear open).
No instrument naming, no lyrics, stereo/wider picture not
authorised, shipping (private/public, license) undecided,
owner has not run the tool himself. Detailed reports remain
in workspace/your_files/; this file is the single summary.
