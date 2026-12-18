# Core width decision (job 5 A4, 2026-12-14)

## Decision

**Stay narrow.** The core stays 16 kHz mono with the 64-bin
50–8000 Hz picture. No schema bump, no naming-rule change.
Full-band and stereo hearing stays where it already lives:
naming/fingerprint/evidence at 44.1 kHz mono, stereo ministry
(balance/correlation/width, treble above 8/12 kHz) and
partials/ML at 44.1 kHz stereo. The core's blindness above
8 kHz and to placement stays a named bound (unknowns
`stereo_space`, naming `core_bound`, decoder
`stereo-cancellation` discard), not a silent one.

Sweep: `research/tools/core_width_sweep.py` (numpy research
only; the tool is untouched). Runtime of the sweep itself
~2m20s on this machine, mostly owned MP3 decode + naming
features + Goertzel timing.

## Bars (fixed before the sweep)

Widen to the cheapest variant meeting **all** of:

- **B1 materiality (real music):** above-8-kHz energy share
  ≥ 2% **or** side-energy share ≥ 10% on both Kun and Weight
  segments.
- **B2 gate/naming benefit:** ≥ 1 fixture's naming label or
  `core_bound` gate changes correctly against known truth,
  none regresses (simulated by moving only the core Nyquist
  in the gate; naming rules unchanged, per scope).
- **B3 derived-field movement:** separation overall harmonic
  fraction moves ≥ 0.05 absolute **or** timbre median centroid
  moves ≥ 25% on a real fixture.
- **B4 cost:** picture+peakiness Goertzel runtime and picture
  size each ≤ 2× the 16 kHz mono baseline.

Variants: 16/22.05/32/44.1 kHz × mono/stereo picture, bin
density preserved (64/68/73/77 bins to Nyquist), 0.25 s
windows. Fixtures: Kun Faya Kun 75–90 s, Weight of Reason
(with voice) 50–65 s, synthetic stereo (L 440 Hz / R 660 Hz),
antiphase (L 440 / R −440), high-frequency (12 kHz both
channels), synthetics 4 s. Sweep picture magnitudes are
exact-frequency DFT after ideal FFT-lowpass resampling,
validated against the shipped resampler + Goertzel row on
Kun 16 kHz mono: max difference **0.0 dB** (first window).
Runtime is the shipped pure-Python Goertzel picture+peakiness
kernel (6 Goertzel/bin/channel), timed on Kun windows.

## What the core currently discards (B1)

| Fixture | Above 8 kHz | Above 11.025 kHz | Side share | Corr |
|---|---:|---:|---:|---:|
| Kun 75–90 s | 0.19% | 0.09% | 39.4% | 0.22 |
| Weight 50–65 s | 0.09% | 0.02% | 21.9% | 0.56 |
| Synth stereo | 0% | 0% | 50% | 0.00 |
| Synth antiphase | 0% | 0% | 100% | −1.00 |
| Synth 12 kHz | 100% | 100% | 0% | 1.00 |

Rate widening fails B1 on real music by an order of
magnitude: the whole 8–11 kHz band a 22.05 kHz core would
add carries 0.10% (Kun) / 0.07% (Weight) of the energy.
Stereo passes B1 (side share 39%/22% ≥ 10%): placement is
real information the mono core discards. It is, however,
already measured — stereo ministry per 5 s, stereo
partials/ML — so B1 alone does not widen the core; B2–B4
decide whether duplicating it into the core pays.

## Naming/gate change (B2): none correct, one regression

Naming already hears 44.1 kHz, so widening the core gives it
no new ears; only the `core_bound` gate threshold moves.
Simulated labels are unchanged at every rate for Kun,
Weight, and synth stereo (all "dense bass-heavy ensemble" /
"dense bass-heavy ensemble" / "sustained pitched source,
voice-like range" respectively). The antiphase fixture is
named "antiphase stereo, mono content UNKNOWN" today via
the decoder discard override, at any core width.

The one change is a regression: the 12 kHz tone, correctly
named "high-frequency tonal sound above core bound" at
16/22.05 kHz core, becomes **"sustained pitched source,
voice-like range"** at 32/44.1 kHz core (alias pitch
324 Hz, confidence 0.97) — reopening the G3 bug the bound
was built to close. Fixing that needs a naming-rule change,
which is out of scope and would still leave B2 with zero
correct changes. **B2 fails for every variant.**

## Derived-field movement (B3)

Separation overall harmonic fraction / timbre median
centroid (Hz), from each variant's picture:

| Variant | Kun sep | Kun cent | Weight sep | Weight cent |
|---|---:|---:|---:|---:|
| 16k mono (now) | 0.613 | 203 | 0.733 | 173 |
| 16k stereo | 0.659 | 173 | 0.756 | 200 |
| 22.05k mono | 0.612 | 187 | 0.731 | 174 |
| 22.05k stereo | 0.657 | 173 | 0.755 | 207 |
| 32k mono | 0.650 | 212 | 0.727 | 143 |
| 32k stereo | 0.671 | 183 | 0.751 | 169 |
| 44.1k mono | 0.652 | 211 | 0.727 | 143 |
| 44.1k stereo | 0.671 | 183 | 0.751 | 171 |

Largest separation move is +0.059 (Kun 44.1k stereo, but
that variant fails B4 by 3×; the B4-passing stereo variant,
16k, moves +0.046/+0.023). Largest centroid move is
−17% (Weight 32k mono) — and it cannot be treble: above
8 kHz is 0.09% of Weight's energy. It is bin-grid shift:
the unwindowed Goertzel picture's bin frequencies move when
the grid extends, so derived fields move by redefinition,
not by new hearing. The same grid effect makes pure tones
read far below their level at wider rates (440/660 Hz synth
picture peak −9.1 dB at 16k, −23.2 dB at 32k; 12 kHz peak
−55.9 dB at 32k where the nearest bin, 11613 Hz, sits in a
rectangular-window null). No B4-passing variant meets B3,
and the movements that exist are substantially grid
artefacts. **B3 fails.**

Stereo placement itself is real: mean |L−R| picture
divergence where either channel sounds is 5.9 dB (Kun) /
4.7 dB (Weight) at 16k. That is the honest cost of staying
narrow, and it is why the stereo ministry exists; the
question was only whether the core picture should carry it
too.

## Runtime and size (B4)

Goertzel picture+peakiness, seconds of compute per
audio-second (Kun window, best of 3; baseline 1.54 s/s —
the core spectral kernel already runs slower than real time
in pure Python):

| Variant | Bins | Values/s | s per audio-s | Runtime × | Size × |
|---|---:|---:|---:|---:|---:|
| 16k mono | 64 | 256 | 1.54 | 1.00 | 1.00 |
| 16k stereo | 64 | 512 | 3.06 | 1.99 | 2.00 |
| 22.05k mono | 68 | 272 | 2.19 | 1.42 | 1.06 |
| 22.05k stereo | 68 | 544 | 4.36 | 2.83 | 2.12 |
| 32k mono | 73 | 292 | 3.46 | 2.25 | 1.14 |
| 32k stereo | 73 | 584 | 7.00 | 4.55 | 2.28 |
| 44.1k mono | 77 | 308 | 5.02 | 3.26 | 1.20 |
| 44.1k stereo | 77 | 616 | 10.08 | 6.55 | 2.41 |

Only 16k stereo (at the bar, 1.99×/2.00×) and 22.05k mono
(1.42×) pass B4; both fail B2 and B3. Bands/melody/rhythm
loops would additionally scale with rate (melody decimation
is fixed at ÷4, so its frame cost grows too), and every
core consumer — separation, timbre, peakiness, sections,
unknowns, confidence, Rust parity, `.ttml` description
tensors — would need redefinition and re-gating for a
schema-breaking change. That cost is not in the table and
only widens the gap.

## Synthetic bounds, stated plainly

- Antiphase: mono core picture peak −140 dB (total
  cancellation; mono RMS −240 dB vs channel −9.0 dB). A
  stereo picture sees the tone (−6.0 dB peak). Today the
  bound is named, not silent: `stereo-cancellation`
  discard, naming UNKNOWN, stereo ministry correlation −1.
- 12 kHz: core picture −140 dB at 16k **and** 22.05k
  (Nyquist 11.025 kHz); visible only from 32k, and even
  then grid-nulled (−55.9 dB peak for a −6 dB RMS tone).
  Today: `core_bound` naming + stereo-ministry above-8k
  share name it.
- Distinct stereo tones: mono picture already shows both
  tones; what mono loses is which side, not the content.

## Ruling

Stay narrow. Rate widening buys 0.09–0.19% of real-music
energy at 1.4–3.3× kernel cost and regresses the naming
gate at ≥32 kHz. Stereo core picture buys placement the
stereo ministry already reports, at 2× size/runtime plus a
schema break and full re-gating, with no naming benefit
and derived-field movement under the bar. Revisit only if
a consumer appears that needs per-window (0.25 s) stereo or
full-band picture specifically — e.g. a reconstruction
gate that the 5 s stereo ministry and 44.1 kHz partials
cannot serve — with its own bar fixed first.
