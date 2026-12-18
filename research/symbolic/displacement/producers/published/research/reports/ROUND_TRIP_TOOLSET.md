# TinyTunes round-trip tool set — how to use it

**What it is:** one command that does a whole reconstruction round
trip, so trying a new decoder is one step instead of four. It
synthesises the reconstruction from the tool's own analysis of Kun,
runs the tool on it, compares it with the original by the same
method as the v4 / spread comparisons, makes the listening mp3,
and prints the verification gate bars (D8 proposals) with PASS /
FAIL. Every variant tried is appended to the results table, so the
whole line of tries stays visible in one place.

**The tool itself is untouched.** Everything here is a workspace
prototype (numpy only). The tool stays stdlib-only.

## Run a known decoder

```
cd ~/workspace/tinytunes-work
python3 round_trip.py --decoder spread --name my-variant
```

Registered decoders: `v4` (plain 64-sine), `spread` (4 Hz),
`spread2` (2 Hz), `spread05` (0.5 Hz). `--name` is the variant
label; it goes into the file names and the results table.

## Try a new decoder

Write a script that takes `<analysis.json> <out.wav>` — the same
interface as the others — and run it by path:

```
python3 round_trip.py --decoder /path/to/new_decoder.py --name my-variant
```

It must print its global normalisation gain as
`normalised by X (Y dB)` (the other decoders do); if it does not,
the gain is taken from the average-RMS difference instead.

## Record a reconstruction that already exists

```
python3 round_trip.py --compare-only \
  --recon-analysis <recon-analysis.json> \
  --name <label> --gain <dB>
```

This only compares and records; it does not rebuild anything.

## What you get back

For each variant `<name>`, in `workspace/your_files/`:
- `kun-reconstruction-<name>.wav` — the reconstruction
- `kun-reconstruction-<name>.mp3` — the listening copy
- `kun-reconstruction-<name>-tinytunes-analysis.json` — the tool on it
- `kun-reconstruction-<name>-comparison.txt` — the full comparison

And the results table, updated every run:
- `workspace/your_files/TinyTunes-round-trip-results.md`
  (backed by `workspace/tinytunes-work/round_trip_results.json`)

## List what is registered and tried

```
python3 round_trip.py --list
```

## The gate bars (D8 proposals, not yet owner-ruled)

Loudness (within 0.5 dB in ≥ 99% of windows), sections (identical
boundaries/labels, arc within 0.1 dB), bands (each share within
0.05), picture (rows ≥ 0.9 in ≥ 99% of rows), onsets (count within
5% AND ≥ 95% of beats within 0.25 s), tempo (same tempo, or the
same unknown). Owner ear is OPEN — only the owner can fill it.

**Counting correction (2026-12-10):** the earlier reports said
"spread passes 5 vs v4's 4". That used a finer, inconsistent
counting (sections and arc counted separately, onset count and
beat timing counted separately). The tool set uses the D8 bars as
written — six measurable bars. Under that scheme v4 and the
spread family are tied at 3/6, passing *different* bars: v4
passes the picture bar and fails the bands bar; the spread family
passes the bands bar and fails the picture bar. That is the
trade-off, stated cleanly. The numbers in the table (picture %,
bands, onset count, beat %) carry the differences.
