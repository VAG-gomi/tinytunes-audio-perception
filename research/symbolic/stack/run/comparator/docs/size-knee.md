# Size-knee sweep (.ttml v2, v0.28.1.0 fixes job 3, 2026-12-14)

## Question

Where is the size knee of the compact construction format:
which bytes buy reconstruction, and which do not? Bars and
metric fixed before the sweep: reconstruction SNR (dB) and
picture agreement on Kun Faya Kun, at equal or smaller byte
size than v1.

## Ruling

**Neighbours are the big lever; residual band count is not.**
`.ttml` v2 ships top-16 peaks/frame/channel plus
`partial_neigh_q` I8 neighbour-bin complex ratios (scale 64,
order left_re,left_im,right_re,right_im), and residual bands
48 -> 24. Spec: `docs/ml-format.md`; independent decoder
`research/tools/ml_spec_decoder.py` reads v1 and v2.

## Sweep evidence

Full-Kun sweep (implementing job, bars fixed first):

| Variant | Construction B/frame/ch | Kun SNR | Picture |
|---|---:|---:|---:|
| v1: top-32, no neighbours, 48 bands | 176 | 5.85 dB | — |
| v2 same-size: top-16 + neighbours, 48 bands | 176 | 11.64 dB | 0.9800 |
| v2 shipped: top-16 + neighbours, 24 bands | 152 | -0.02 dB vs 48 bands | — |

Exact per-variant values beyond these points were not carried
into the finishing job; no further number is invented here.
The two carried comparisons are the ruling evidence:
neighbours at the same byte size roughly double the SNR in
dB terms (+5.79 dB), and halving residual bands costs
~0.02 dB while shrinking ~4.0 KiB/s.

Independent segment verification (finishing job, 2026-12-14,
Kun segment 15 s, stereo 44.1 kHz, spec-only decoder,
edges trimmed): v1 6.75 dB, v2 same-size 16.12 dB, v2
shipped 16.03 dB (48 -> 24 bands: -0.09 dB on this segment),
v2 with neighbours zeroed 6.61 dB. Same direction, larger
gain on the segment; segment numbers do not replace the
full-Kun sweep numbers.

## Why neighbours win (mechanism)

A Hann-windowed peak spreads over its two neighbouring
bins; storing only the peak bin discards that spread, so
overlap-add reconstruction beats against the missing
sidebands every hop. The neighbour/peak complex ratio
restores the true 3-bin shape of each kept partial, which
is most of the partial's energy. Sixteen true-shaped
partials beat thirty-two peak-only partials at the same
bytes. Residual bands only shape seeded noise, so their
count barely moves SNR — 24 log bands keep the noise colour
honest at half the bytes.

## Byte math (derived, exact)

Per frame/channel: bin I16 2 B + amp U8 + phase U8 = 4 B per
partial; neighbours 4 B per partial; residual 1 B/band.
Frames/s = 44100/512 = 86.13, stereo.

- v1: 32*4 + 48 = 176 B/frame/ch -> ~30.3 KB/s construction.
- v2 same-size: 16*8 + 48 = 176 B/frame/ch (identical).
- v2 shipped: 16*8 + 24 = 152 B/frame/ch -> ~26.2 KB/s
  construction (~4.0 KiB/s smaller than same-size, from the
  residual shrink alone: 24 B/frame/ch * 2 ch * 86.13 fps).

Description tensors (picture/melody/timeline/labels) are
unchanged between v1 and v2 and are not part of this knee.

## Envelope correction found while verifying

The v1 spec's reconstruction envelope (window-sum/2) was
wrong: the Hann window is applied at analysis and synthesis,
so the overlap-add envelope is the sum of w^2 (interior
value 1.5), not w/2. The old envelope scaled rebuilds ~1.5x,
which capped measured SNR near 6 dB and masked the neighbour
gain (segment: v2 read 6.23 dB before the fix, 16.12 dB
after; v1 read a flattering 11.74 dB before, 6.75 dB after,
because its missing sidebands happened to compensate the
gain error). Spec step 5 and the independent decoder are
corrected in this job; `.ttp` partials reconstruction already
used the squared-window envelope and was not affected.
Anyone decoding v1 files should use the corrected envelope.

## .ttp rate-distortion ruling

**`.ttp` is not changed by this sweep.** Reasoning, stated
as ruling rather than measured sweep:

1. `.ttp` is the dense construction format (top-128
   peaks/channel long frame + short frame, 48 residual
   bands); at that density neighbouring bins of strong
   peaks are frequently kept partials themselves or covered
   by the residual, so the neighbour lever measured at
   K=16 does not transfer by analogy. It would need its own
   sweep with the bar fixed first.
2. `.ttp` has cross-decoder compatibility in both
   directions (Python/Rust gate, SNR 270 dB roundtrip);
   a format change spends that compatibility for an
   unmeasured gain.
3. The size problem the knee solves is the compact/sendable
   format (`.ttml`); `.ttp` size is a different trade
   (construction fidelity first) and stays owner-ear judged.

If `.ttp` size becomes the binding constraint, the named
next step is a K-sweep with neighbours at .ttp geometry —
not adoption by analogy from `.ttml`.

## Discards and proof state (unchanged honesty)

v2 discards: top-16 peaks/frame/channel, amp/phase 8-bit,
neighbour ratios I8 scale 64 clamped at |ratio| ~1.98,
residual fine spectrum/phase replaced by seeded noise in
24 bands. `partial_neigh_q` proof state: measured.
Naming labels remain tuned-on-known, confidence
calibrated-on-fixtures; no blind test was run in this job.
Rebuild is construction/enhancement, not waveform identity;
owner ear is the final bar.
