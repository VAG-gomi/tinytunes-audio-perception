# TinyTunes — Step 2: timbre on the separated parts (2026-12-11)

Owner order: settle the past, step 2. The timbre fingerprint on the
mixture was measurable but did not identify instruments and did not
align with sections (cluster purity 59.9%, within-section std 0.198
vs overall 0.228). Step 1 settled the separation into the tool. Step 2
asks: does the same fingerprint, measured on each separated part
(harmonic = holding, percussive = hitting), do better?

## Method

The identical fingerprint as the mixture prototype (centroid,
flatness, rolloff, mean-subtracted 64-bin shape, from the tool's
Picture), applied to three Pictures: the mixture, the harmonic part,
and the percussive part. The separated parts are the HPSS prototype's
output, analysed by the tool. Section labels are the original Kun
sections for all three, so the alignment numbers are comparable.
Script: `workspace/tinytunes-work/timbre_separated_prototype.py`.
Features: `kun-timbre-separated-features.json`. Chart:
`kun-timbre-separated-chart.png`. Workspace only; the tool is
untouched by this prototype.

## Results

### Test 1 — Are the parts' fingerprints distinct? Yes.

| Part | Centroid (Hz) | Flatness | Rolloff (Hz) |
|---|---:|---:|---:|
| Mixture | 264 | 0.038 | 346 |
| Harmonic (holding) | 243 | 0.018 | 346 |
| Percussive (hitting) | 341 | 0.079 | 477 |

The holding part is more tonal (flatness halved against the mixture),
the hitting part is brighter and noisier (flatness 4.4× the holding
part's, centroid and rolloff higher). The separation worked, and the
fingerprint sees it.

### Test 2 — Section alignment: not improved.

Centroid log10 std, within-section vs overall (ratio below 0.7 would
mean alignment):

| Part | Overall | Within | Ratio |
|---|---:|---:|---:|
| Mixture | 0.228 | 0.198 | 0.871 |
| Harmonic | 0.237 | 0.198 | 0.835 |
| Percussive | 0.263 | 0.252 | 0.958 |

All three vary within sections as much as between them. The holding
part aligns slightly better than the mixture; the hitting part aligns
worst. Neither aligns.

### Test 3 — Cluster purity: not improved.

k-means (k=4) on the spectral shapes, purity against the original
sections: mixture 59.9%, harmonic 56.2%, percussive 56.1%. The shapes
still cluster into groups that do not align with sections. Separation
did not make the clusters cleaner.

### Test 4 — Centroid vs tracked pitch.

Log-log correlation: mixture 0.303, harmonic 0.251, percussive 0.329.
The holding part's brightness is even more independent of the melody
pitch than the mixture's. The fingerprint carries its own information;
it is not pitch again.

## Verdict

The fingerprint distinguishes holding from hitting clearly (Test 1).
But on the separated parts it still does not align with sections and
does not cluster more cleanly (Tests 2 and 3). So it does not identify
instruments or musical structure any better than on the mixture.

The reason is honest: separation split holding from hitting, not voice
from harmonium from strings. Inside the holding part, those
instruments are still blended, so its fingerprint is still a blend.
The timbre's limit was never only the mixture; it is that
holding-versus-hitting is not instrument identity. Naming instruments
needs either finer separation (voice vs harmonium vs strings, which
HPSS does not do) or a namer — an AI that recognises instruments.
That is step 3, the namer ruling.

## Decision for the owner

The fingerprint is a real texture measurement (brightness, tonality,
rolloff per window). Building it into the tool would report that
texture every run. But it does not name instruments, so it does not
by itself move the ear toward hearing content. The choice: build the
timbre measurement into the tool as texture, or leave it a prototype
and go to step 3, the namer ruling, where instrument naming would
come from.
