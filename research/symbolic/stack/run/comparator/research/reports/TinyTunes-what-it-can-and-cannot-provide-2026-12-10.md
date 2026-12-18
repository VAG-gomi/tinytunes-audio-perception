# TinyTunes: what it can provide you, and what it can't — yet

Written 2026-12-10. Run subjects: the two real songs the tool has
actually analysed — **Kun Faya Kun** (owner-uploaded mp3, 470.516 s)
and **Weight of Reason** (owner-uploaded mp4 video, 178.678 s). Every
claim below carries the number the tool measured on one or both of
them. Evidence labels: OBSERVED = the tool's own data; SOURCE FACT =
published record about the song; INFERRED = the strongest explanation
among the tested alternatives, not a measurement; UNKNOWN = what
neither the data nor the sources settle.

Tool state at writing: branch `tinytunes-remove-300s-cap`, commit
`787bb04`, 15 commits on top of main, 4 ahead of origin, not pushed.
Tests 27/27, harder exam 49/49, 100/100, rank Z. Stdlib-only Python,
ffmpeg decode to mono 16 kHz, no upload, no duration cap.

---

## 1. What TinyTunes can provide you

### How long it is, and how loud — the shape of the sound

OBSERVED. Duration, average and peak loudness, and dynamic range
(peak minus the 5th percentile of sounding windows above −60 dB):

- Kun Faya Kun: 470.516 s, 1,882 windows of 0.25 s. Average RMS
  −16.58 dB, peak RMS −7.74 dB, dynamic range 21.56 dB.
- Weight of Reason: 178.678 s, 715 windows. Average RMS −15.62 dB,
  peak RMS −6.69 dB, dynamic range 19.29 dB.

### How bright or dark it is — the band balance

OBSERVED. Continuous 4th-order Butterworth filters: bass below
250 Hz, treble above 2000 Hz, mid the remainder. Windows at or below
−60 dB report 0/0/0; no share ever exceeds 1.0:

- Kun: bass 0.371, mid 0.573, treble 0.051.
- Weight of Reason: bass 0.505, mid 0.451, treble 0.040.

### How fast it beats — tempo and onsets, with the honesty bound

OBSERVED, with the bound stated. Onsets are detected in 31.25 ms
slices (2.5 dB rise over a 1 s baseline, 0.40 s refractory). Tempo
comes from 60-second windows that must agree within 10 BPM, or the
tool reports unknown instead of a blend:

- Kun: 477 onsets, tempo **91 BPM**, read from the window
  [10.0, 70.0]. Verified against published tempo: 88–90 BPM
  (Tunebat 88, SongData 88, PianoDaddy 90). The tool's number agrees
  with the published number.
- Weight of Reason: 174 onsets, tempo **60 BPM**, read from the
  window [160.0, 178.68]. This one is NOT verified — the track is
  AI-generated, no published tempo exists, and only the final ~60 s
  supports a tempo. The first two minutes support nothing. The tool
  reports the reading and the window it came from, so you can see
  exactly how much of the file the number rests on.

### When it changes — sections and the arc

OBSERVED. Sections mark sustained loudness changes of at least 3 dB
held for 2 seconds, labelled by each section's own mean against the
file peak, adjacent same-label sections merged. The arc is one part
per section with its measured loudness, band balance, onset rate, and
change from the previous part:

- Kun: 7 sections — quiet 0–21 s, steady 21–29.2 s, quiet 29.2–75 s,
  steady 75–338.8 s, quiet 338.8–344.5 s, steady 344.5–453 s, quiet
  453–470.5 s. The arc reproduces the deep listen: lift +8.24 dB,
  body +9.93 dB with bass 0.16 → 0.43 (the low end arrives), dip
  −11.36 dB, loudest part +11.7 dB, fade −29.13 dB.
- Weight of Reason: 5 sections — quiet 0–43.8 s, steady 43.8–90.5 s,
  quiet 90.5–112.2 s, steady 112.2–174 s, quiet 174–178.7 s. The
  owner verified these sections himself ("I say yes It's correct").
  The labels and times are the tool's; the musical names
  (intro/body/dip/outro) were Muse's condensation, not the tool's.

### A picture of the situation — 64 frequency bins per window

OBSERVED. One picture row per 0.25 s window: Goertzel power at 64
log-spaced frequencies, 50–8000 Hz, in dB relative to full scale,
−120 dB floor. 64 is the pure count from the 1–199 bins sweep: the
finest count whose lowest rows still add distinct information (the
low-pair duplication peaks at 63; the 0.25 s window's ~4 Hz
resolution binds at 66.9):

- Kun: 64 frequencies × 1,882 rows, max −10.8 dB, min −120.0 dB.
  Rendered from the tool's own JSON, the picture shows the same arc
  as the deep listen: dark opening, low end arriving around 80 s,
  dip gap around 340 s, fade at the end.
- Weight of Reason: 64 × 715 rows, max −9.5 dB, min −120.0 dB.

### A check on itself — the self-check

OBSERVED. Seven invariants the tool verifies over its own output
every run — band shares in range, silent windows zero, timeline
unbroken, onsets matching, sections covering, arc matching, picture
shaped — each with pass/fail and the measured number behind it. A
failure reports; it does not stop the run or change the numbers:

- Kun: all 7 PASS (max share 1.0, max sum 1.0026, 9 silent
  windows, 477 beats = 477 onset flags).
- Weight of Reason: all 7 PASS (max share 1.0, max sum 1.0001,
  3 silent windows, 174 beats = 174 onset flags).

### What it does not know — stated per file and per window

OBSERVED. Stage 1 Unknowns (prototyped, not yet built into the
tool): each unknown carries the measured evidence from that file's
own numbers. Per window, only windows carrying an unknown are
listed — Kun: 33 of 1,882 windows; Weight of Reason: 68 of 715:

- Kun: tempo 91 unverified beyond its 12.8% window; 24 beat gaps
  near the 0.40 s detector floor; 9 silent windows; 4 windows
  peaking at the 50 Hz bin.
- Weight of Reason: tempo 60 unverified beyond its 10.5% window;
  2 gaps near the floor; 3 silent windows; 63 windows peaking at
  the 50 Hz bin — real sub-bass the picture cannot resolve.

### Formats and handling

OBSERVED. mp3 verified (every Kun run). mp4 and video audio
verified — the tool reads the audio track of a video file (Weight
of Reason ran from the mp4). A silent video fails loudly (exit 1),
it does not silently return zeros. Audio never leaves the machine;
there is no upload.

---

## 2. What it can't provide you now

### The words, the voices, the instruments — the content

UNKNOWN, on both songs. The tool measures the shape of sound, not
its content. It cannot say what words are sung, which voice sings
when, or which instrument plays:

- Kun Faya Kun: three voices sing it — Rahman, Javed Ali, Mohit
  Chauhan (SOURCE FACT, published record). Which voice sings when
  is UNKNOWN to the tool. The deep listen INFERRED harmonium/voice
  from sustained tones and tabla/claps from low-end hits — the
  strongest explanation from the spectrogram, not a measurement.
  The words are known from the published lyrics, not from any
  measurement in this session.
- Weight of Reason: no instrument, voice, or word is determined at
  all. The tool has no identification sense for any of them.

### Musical structure — verse, chorus, named parts

UNKNOWN, on both songs. The sections are loudness parts, not musical
parts. Kun's 7 sections and Weight of Reason's 5 sections say when
the sound gets louder or quieter and by how much. Where verse or
chorus falls is not known, and the tool names no musical structure —
the labels quiet/steady/peak and the numbers are its own.

### Stereo space and the video's picture

UNKNOWN. Both files are decoded to mono 16 kHz before measuring, so
left/right placement is lost. Weight of Reason is a video: the tool
reads its audio track and analyses nothing about the video frames.

### Sound outside the picture's range

UNKNOWN. The picture covers 50–8000 Hz in 64 bins. Content below
50 Hz and above 8000 Hz is not pictured, and tones closer than
about 4 Hz apart cannot be separated in a 0.25 s window:

- Weight of Reason: 63 windows peak at the 50 Hz bin — content
  below 50 Hz is present and unmeasured.
- Kun: 4 windows peak at the 50 Hz bin. Neither song peaks at the
  8000 Hz bin.

### Beats faster than 150 BPM

UNKNOWN. Onsets closer than 0.40 s are treated as one event, so
beats faster than 150 BPM read at half rate. Kun has 24 beat gaps
near the 0.40 s floor — a faster pulse cannot be ruled out. Weight
of Reason has 2. The limit is stated in the tool's limitations;
it is not hidden.

### A tempo when the file has no single steady beat

UNKNOWN, by design. When the 60-second windows disagree, the tool
reports tempo unknown instead of blending them into a wrong number.
Kun's whole-song 60 BPM from the early tool was exactly that kind
of wrong blend; the honest-unknown rule replaced it. Weight of
Reason's 60 BPM rests on the final stretch only — the tool says so
by reporting the window.

### What is in the near-silent windows

UNKNOWN. Kun has 9 windows at or below −60 dB and Weight of Reason
has 3; all report bands 0/0/0. Very quiet sound and true silence
read the same, so the tool cannot say what — if anything — is in
them.

### Naming what it doesn't know — Stage 2

UNKNOWN, and the next stage, not this one. Stage 1 Unknowns name
the *kind* of unknown from the tool's own measurements. Naming the
*content* — "this window holds a tabla", "this is the word X" —
needs a hearer: an AI or bot that tells the tool what the unknown
is. That is the Stage 2 design the owner set on 2026-12-10: the
same methods again at the next stage, once the tool hears more than
it does now. It is not built, and it touches the tool's boundaries
(stdlib-only, no upload), so which AI and where it runs is the
owner's ruling. The tool's own guess at content would be weak —
the deep listen's instrument names were inferences, not
measurements — so Stage 2 does not ask the tool to guess; it asks
a hearer to name, and the tool to point precisely at the gaps.

---

## What the two sections together mean

The first section is a hearing test the tool passes: on two real
songs it measures duration, loudness, brightness, beat, change,
picture, arc, and its own correctness — and says where each number
came from. The second section is the boundary of that hearing: the
tool hears the shape of sound and is honest about the shape's
edges, but it does not hear content, structure, stereo, or anything
outside its picture — and it says so per file and per window,
instead of guessing.

That boundary is the work ahead: Stage 1 Unknowns (the per-window
stream, prototyped) finishes the honest hearing the tool has now;
Stage 2 (the namer) is the hearing it does not have yet.
