# Deep listening: Kun Faya Kun (2026-12-09)

Owner order: listen to Kun Faya Kun very deeply, like an ear — and if a
humanoid ear is needed to do it, simulate one with my own builds, because
if I don't have it I build it.

## How I listened — and the honest boundary

I have no ears. I cannot hear this mp3 the way you do. What I did instead:

- **The tool's own measurements**, read finely: all 1,882 windows of RMS,
  bands and onsets from the saved full analysis, averaged in 10-second
  blocks, plus onset density per minute.
- **A spectrogram I built because I didn't have one.** ffmpeg here has no
  spectrogram filter, so I wrote one (`workspace/tinytunes-work/
  spectrogram_kun.py`): decode to mono 16 kHz, STFT, log-frequency
  50–8,000 Hz, rendered as time-vs-frequency images. It uses numpy only
  for this one-off analysis — the tool itself stays stdlib-only per the
  owner's direction. Two images: the whole song and the first 90 seconds.
- **The song's identity**, checked against published sources, so the
  measurements have something to be about.

Evidence labels: OBSERVED = the tool's data or the spectrogram image;
SOURCE FACT = published record about the song; INFERRED = the strongest
explanation among the tested alternatives; UNKNOWN = what neither the data
nor the sources settle.

## What the song is (SOURCE FACT)

"Kun Faya Kun", a qawwali composed by A. R. Rahman for the 2011 Hindi film
Rockstar, dedicated to the Sufi saint Nizamuddin Auliya, lyrics by Irshad
Kamil, sung by Rahman with Javed Ali and Mohit Chauhan (the Nizami Bandhu
lip-synced the scene; the recording is the three singers). Raga Bhairavi.
The title phrase is from the Quran: *kun faya kun* — "Be, and it is."
The refrain that carries the song is *kun faya kun ... ya kareem karam
karein* — be, and it is; O Most Generous, have mercy, Giver, have mercy.

## The arc — seven parts (OBSERVED)

The tool's 7 merged sections, read against the 10-second blocks and the
spectrogram. Times are the tool's; the musical names are mine.

**1. 0–21 s, quiet — the bare opening.** OBSERVED: average RMS −28.7 dB
in the first 10 s, mid-led (bass 0.14, mid 0.78), 4 onsets. The first
window is digital silence (−140 dB); the first beat lands at 0.72 s.
Spectrogram: near-black, then a few long horizontal lines low in the
mid-range — a single sustained tone and its harmonics, with long gaps
between. One voice, almost alone.

**2. 21–29 s, steady — a first lift.** OBSERVED: block 20–30 s averages
−20.3 dB, peak −13.9 dB, the loudest moment so far. A phrase arrives and
the level steps up, then settles again.

**3. 29–75 s, quiet — the long sparse stretch.** OBSERVED: RMS −20 to
−25 dB, mid 0.74–0.84, bass 0.12–0.27, onsets 4–12 per 10 s. Spectrogram:
repeating arch-shaped contours in the mid-range — a melody rising and
falling in regular phrases — over a sustained low tone that never leaves.
This is the voice carrying the song while the room stays empty around it.

**4. 75–339 s, steady — the body, the qawwali in full.** OBSERVED: at
~80 s the low end arrives all at once — bass 0.23 → 0.57, average RMS
−20.4 → −15.1 dB. From here the song stays loud (−11 to −15 dB) with
bass 0.33–0.57 and 10–14 onsets per 10 s. Spectrogram: the bottom fills
with dense vertical striations (percussive hits, one after another) while
bright horizontal lines run through the middle (sustained tones that hold
for seconds). Onset density climbs through the song: 48 in minute 0,
61, 69, 60, 63, 65, 75 in minute 6 — the busiest minute — then falls.
Inside this stretch, 220–230 s goes sparse again (5 onsets), a breath
before the pulse returns.

**5. 339–344 s, quiet — the dip.** OBSERVED: average −19.6 dB, 4 onsets.
Spectrogram: a clear dark vertical gap in the middle of the dense body —
everything pulls back for five seconds, then returns.

**6. 344–453 s, steady — the return and the loudest stretch.**
OBSERVED: the peak of the whole song, −7.7 dB, lands at 440–450 s.
Onsets 9–14 per 10 s. The chorus at its fullest.

**7. 453–470 s, quiet — the fade.** OBSERVED: 450–460 s averages
−27.2 dB, 460–470 s averages −45.7 dB, 2 onsets. Spectrogram: the right
edge goes black. The song doesn't end, it withdraws.

## What the ear hears, layer by layer

**Rhythm (OBSERVED).** 477 onsets, about one per second. Tempo 91 BPM
(published 88–90) from the tool's window rule — the pulse the whole
qawwali walks on. The beat is steady; what changes is the density around
it: sparse in the opening, thickest in minute 6, gone in the fade.

**Texture (OBSERVED + INFERRED).** The opening is mid-led and thin
(voice and a sustained tone); the body is bass-led and thick. The
spectrogram's two signatures run through the whole song: long horizontal
lines — sustained harmonic tones, INFERRED to be harmonium and voice,
the instruments a qawwali is built from — and dense vertical marks in
the low end — short percussive hits, INFERRED to be tabla and handclaps.
Above ~4 kHz the song is nearly empty (treble share 0.05): nothing
bright or metallic lives here. These instrument names are the strongest
explanation, not a measurement — the tool has no instrument sense, and a
spectrogram alone cannot prove which hand made a sound.

**Voices and words (SOURCE FACT, not heard by the tool).** Three voices
— Rahman, Javed Ali, Mohit Chauhan — singing Irshad Kamil's lines. The
tool cannot hear a single word of it: it has no lyrics sense at all. What
the words are is known from the published lyrics, not from any measurement
in this session.

## What the deep listen found wrong — a real defect

**Band shares exceed 1.0 on quiet windows, and it corrupts the reported
average bass.** OBSERVED: 6 of Kun's 1,882 windows have a band share
above 1.0. The worst is the 470.0 s window (RMS −116.69 dB): bass
290.65, treble 1.75. Cause: the band filters carry state from the
previous loud window, so in a near-silent window the filtered bass energy
can dwarf the window's own energy, and the share is a division by a tiny
number. The same defect appears in milder form at 86.75 s (bass 1.01 at
RMS −15.85 dB) and in the fade (465–468 s, bass 1.00–1.00).

The consequence is not small: the average bass I have quoted all day,
0.529, is wrong. Excluding the bad frames it is **0.373** (mid 0.575,
treble 0.051 — barely changed). The three shares should sum to 1.0; the
reported ones sum to 1.154, which is how the defect should have been
caught earlier. It was not caught because no one checked the sum. That
one is mine.

"Weight of Reason" has 1 bad frame and its averages are unaffected
(0.506 → 0.507), so the defect bites hardest on Kun's long fade.

**Proposal (not built):** when a window's RMS is below the −60 dB
silence threshold — the same threshold the sections and the dynamic range
already use — report its bands as 0/0/0, and clamp every share at 1.0.
The exam's band cases are loud pure tones, so the exam would not have
caught this; the exam stays Z, and that itself is a finding about the
exam's coverage.

## What I still cannot hear (UNKNOWN)

- The exact notes of the melody — the spectrogram shows the contour
  rising and falling, not the notes.
- Which voice sings when, and whether a given hit is tabla or a clap.
- The words as sung, moment by moment — no lyrics sense exists.
- Overlapping voices separated from each other — the mix is one sound
  to every measurement I have.

## The humanoid ear — proposal, not built

This deep listen used measurements plus a picture of the sound. A
humanoid ear simulation — something that hears content the way the tool
now hears shape — would need four pieces, in this order:

1. **Pitch tracking** — the melody per slice, so the ear hears tunes,
   not just beats. (Autocorrelation per slice; the contour is already
   visible in the spectrogram.)
2. **Instrument / timbre identification** — spectral fingerprints per
   slice (harmonic structure, attack), matched against known instrument
   profiles, so the ear can say harmonium, tabla, voice.
3. **Source separation** — splitting the mix into its voices and
   instruments. The hard one.
4. **Lyrics** — speech recognition on the vocal stream, so the ear hears
   the words.

Before any of that, the silent-window band defect above should be fixed —
it is a measurement bug, not a new sense, and it corrupts the averages
the ear reports. Each piece needs its own owner ruling before building,
one by one, the same way every fix in this session was done.
