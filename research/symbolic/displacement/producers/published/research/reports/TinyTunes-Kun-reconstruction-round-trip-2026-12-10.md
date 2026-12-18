# Kun Faya Kun, heard through the tool: the reconstruction round trip

Written 2026-12-10. Owner order: run the upgraded main tool on Kun
Faya Kun, then make a replicate audio from the tool's own experience
— so the owner can hear how good the tool is — then compare the made
audio with the actual music, and let the architecture, engineering,
decisions, and fixes appear from the comparison.

The framing is the owner's: the tool is an AI learning transformer.
Its JSON output is the latent representation (the bottleneck). The
reconstruction script is the decoder. The round trip — original →
tool → reconstruction → tool again — is the training loss: what
survives it is what the tool actually hears; what is lost is what it
cannot.

## 1. The main run (task one)

Main branch, commit `bf4a68e`, run on the owner's Kun Faya Kun mp3
(470.516 s), 26.6 s wall time:

- Tempo **91 BPM**, window [10.0, 70.0]; onsets **477**; sections **7**
- Average RMS −16.58 dB, peak −7.74 dB, dynamic range 21.56 dB
- Bands 0.371 / 0.573 / 0.051; self-check PASSED (7 checks)
- Unknowns: 7 topics; per-window timeline Y = **33** of 1,882 windows

## 2. The decoder (task two)

Script: `workspace/tinytunes-work/reconstruct_from_experience.py`
(workspace only, NOT part of the repo; the tool stays stdlib-only,
this script uses numpy the way the spectrogram did). Method, stated
plainly:

- One picture bin's dB is the amplitude of a sinusoid at that
  frequency (a sine of amplitude A at the bin reads 20·log10(A) dB,
  per the tool's own picture definition).
- The tool is phase-blind, so phases are random, seeded (0) for a
  reproducible result. Random phases are the honest choice: the tool
  does not know them.
- Each window's 64-sine sum is scaled to the window's measured RMS.
- Adjacent windows are joined with a 10 ms raised-cosine crossfade.
  Without it, the random-phase jumps click at every 0.25 s boundary
  (a 4 Hz click train the tool would itself read as onsets).
- Onsets, tempo, and sections are NOT injected: they must emerge
  from the reconstructed loudness and spectrum, or the comparison
  will say they did not survive.

Listening copy: `workspace/your_files/kun-reconstruction.mp3`
(96 kbps, 5.6 MB). Analysis copy:
`workspace/your_files/kun-reconstruction.wav` (IEEE float, 16 kHz
mono — see the format correction below).

### Two decoder corrections, found by the comparison

The comparison caught two errors in the decoder itself — not in the
tool, not in the representation:

1. **Per-window RMS rescale.** The first reconstruction read the
   near-silent window at 0.25 s as −50.6 dB instead of −131.41 dB,
   and the dip's quiet windows a few dB loud: the 10 ms crossfade
   bleeds a loud neighbour into a quiet window's tail. Fix: after
   building the file, re-scale every window to its measured RMS.
   The blend shape stays; only its level is corrected.
2. **32-bit float WAV.** 16-bit PCM (−96 dB floor) quantises the
   tool's quietest windows (−116 to −140 dB) to exact zero. The
   file is now IEEE float (format code 3, written by hand — the
   `wave` module writes format code 1, and a float payload under
   that header decodes as constant-magnitude noise: the broken v3
   run read average RMS −6 dB, dynamic range 0.31 dB, 0 onsets).

Both corrections are in the script. The numbers below are the
fourth reconstruction (v4), after both fixes.

## 3. The comparison: what survived

| Measure | Original | Reconstruction | Verdict |
|---|---|---|---|
| Duration | 470.516 s | 470.5 s | same |
| Average RMS | −16.58 dB | −16.58 dB (gain removed) | exact |
| Peak RMS | −7.74 dB | −7.74 dB (gain removed) | exact |
| Dynamic range | 21.56 dB | 21.48 dB | same |
| Per-window loudness | — | mean error 0.00 dB; 1880/1882 within 0.5 dB | exact |
| Sections | 7 | 7, identical boundaries | exact |
| Arc changes | +8.24, −4.48, +9.93, −11.36, +11.7, −29.13 | +8.21, −4.48, +9.93, −11.36, +11.7, −29.1 | exact |
| Picture shape | — | 1866/1882 rows correlate ≥ 0.9 | survives as a shape |
| Self-check | PASS | PASS | same |
| Unknowns timeline Y | 33 | 56 | more unknowns (see below) |

Loudness, sections, the arc, and the picture's shape all survive the
round trip essentially exactly. The representation is faithful for
those. The two windows outside 0.5 dB are the −140 dB floor windows,
where the gain arithmetic (−140 − (−2.38)) shows as 2.38 dB, not a
real error. The reconstruction was normalised by −2.38 dB globally
(random-phase sine sums have a higher crest factor than the original
music); all loudness numbers above are after removing that one
global gain.

## 4. The comparison: what was lost

### Bands shift — the reconstruction has too much bass

- Original bands: **0.371 / 0.573 / 0.051**
- Reconstruction bands: **0.626 / 0.358 / 0.011**

**CORRECTED 2026-12-10 (D1 prototype) — the mechanism below was
wrong.** The reconstruction's bass shift is real, but the picture
does not overstate bass — the diagnostic did. Summing the picture's
bin powers as if they were band powers is a category error: the 64
bins are log-spaced, so each bin represents a different bandwidth,
and the sum weights each bin equally regardless of the bandwidth it
covers. Proof by white noise: the picture-implied bands of white
noise are 0.310 / 0.403 / 0.287 — almost exactly the bin counts
(20/26/18 of 64) — while the true band-power shares are 0.031 /
0.219 / 0.750 and the tool's filters measure 0.032 / 0.221 / 0.747.
The filters are correct; the picture-implied bands are not a
band-power measure at all. The Hann prototype confirms it: Hann
moves the implied bass only 0.624 → 0.614, and it makes off-bin
tones read far worse at high frequencies (a 3000 Hz tone reads
−37.9 dB at its nearest bin with the rectangular window and −78.9 dB
with Hann). The reconstruction's real bass shift comes from the
decoder: 64 point samples of the spectrum rebuilt as 64 tones, with
the total power rescaled to the measured RMS — the low bins, where
Kun's density is highest and the bins are densest, end up carrying a
disproportionate share. The fix belongs in the decoder (weight each
sine by the bandwidth its bin represents, or use the timeline's
per-window band shares to distribute the power), not in the tool's
picture. The picture is a picture; it was never a band-power meter.

The original claim, struck: the picture's Goertzel "leaks loud
neighbours into the low bins" and "the picture is what overstates
bass". The numbers stand — the original's picture implies 0.624 and
the reconstruction's filters match its own picture (0.629 vs 0.626),
so the decoder is faithful to the picture. What was wrong is what
the comparison meant.

### Onsets and tempo degrade — the representation cannot carry attacks

- Onsets: **477 → 390**. 304 of the 390 reconstruction beats fall
  within 0.25 s of an original beat (78%).
- Median beat gap: **0.688 s → 0.906 s**. Near-floor gaps: 24 → 46.
- Tempo: **91 BPM → unknown** (None). The reconstruction's 60 s
  windows disagree, so the honest-unknown rule reports unknown —
  the rule works; the representation lost the timing.

Mechanism: the representation has 0.25 s time resolution for the
spectrum. A beat's sharp attack (a few ms in the original — a tabla
hit) is spread over the whole window in the reconstruction, because
the spectrum is constant inside a window and the slice energies
within it are nearly flat. The onset detector works on 31.25 ms
slices and needs a sharp rise; the reconstruction's rises happen
only at window boundaries, coarser and fewer. The beat grid
loosens, the tempo windows stop agreeing, and the tool correctly
says it does not know. The unknowns grow with it: timeline Y
33 → 56, floor gaps 24 → 46.

### Picture levels do not survive exactly

Mean per-row Pearson correlation ≥ 0.9 in 1866/1882 rows (the other
16 are the flat silent rows, where correlation is undefined), but
the mean absolute bin difference is 8.50 dB. The picture survives
as a shape, not as exact levels: tones sit between bins, the
fractional-cycle term moves individual bin readings, and the
crossfade mixes adjacent windows. The picture is a shape, not a
measurement-grade spectrum.

## 5. What appears from the comparison

Proposals only — nothing here is built, and each needs the owner's
ruling before building:

1. **Hann-window the picture's Goertzel.** The picture's low bins
   are inflated by rectangular-window leakage; a Hann window would
   cut the sidelobes and bring the picture's implied bass (0.624)
   toward the filters' bass (0.371). Cost: the picture changes
   slightly everywhere; the exam's Picture case and the Kun numbers
   would need re-verification.
2. **Carry attacks through the representation.** Either compute the
   picture per slice (31.25 ms) instead of per window — 8× the
   Goertzel work, and the Picture already costs +25 s on Kun — or
   store the per-slice RMS (the onset stream the detector already
   builds) alongside the picture, so a decoder can shape attacks.
   Without one of these, any reconstruction from the tool's output
   will lose the beat grid's tightness and the tempo with it.
3. **Accept the bound.** The tool measures the shape of sound, not
   its attacks. The round trip proves the shape is faithful and the
   attacks are not — that can stand as a stated limit, the way the
   150 BPM cap and the 50–8000 Hz picture range already do.

The decoder itself is done: two corrections applied, verified by the
v4 numbers. What the round trip measures now is the representation,
not the decoder.
