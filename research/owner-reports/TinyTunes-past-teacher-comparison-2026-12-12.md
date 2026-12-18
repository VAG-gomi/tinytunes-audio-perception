# TinyTunes past-teacher comparison — 2026-12-12

Owner framing: present → past → future. Bring the past HPSS split
(harmonic/percussive, the two clear audios) back as a teacher for the
present lattice separation, so the future ear is built on what worked.
The split is a development teacher only; it is not stored data and the
tool must stand alone on new audio.

## Method

Kun quiet segment 30–90 s. Teacher: `kun-harmonic-16k.npy` /
`kun-percussive-16k.npy` sliced to the segment. Compared lattice
layers, linked layers, and tracked partials v2 against teacher parts
by per-window (0.25 s) RMS correlation and mean log-spectrum
correlation. Phase differs by construction, so waveform correlation
is not used.

## Results (OBSERVED)

Teacher RMS: harmonic 0.0821, percussive 0.0436.

| layer | window-RMS corr H | window-RMS corr P | log-spec corr H | log-spec corr P |
|---|---|---|---|---|
| original segment | 0.950 | 0.829 | 0.981 | 0.953 |
| lattice-1 | 0.923 | 0.590 | 0.866 | 0.825 |
| lattice-2 | 0.839 | 0.661 | 0.874 | 0.833 |
| lattice-residual | 0.782 | 0.762 | 0.835 | 0.919 |
| lattice-linked-1 | 0.907 | 0.597 | 0.857 | 0.820 |
| lattice-linked-2 | 0.818 | 0.632 | 0.868 | 0.826 |
| tracked-partials-v2 | 0.974 | 0.695 | 0.947 | 0.878 |

Band energy shares (bass/mid/treble): teacher harmonic
0.277/0.691/0.033, teacher percussive 0.301/0.612/0.087,
lattice-1 0.329/0.635/0.036, lattice-2 0.206/0.754/0.040,
lattice-residual 0.353/0.647/0.000.

## Reading (INFERRED, bounded)

- Lattice layers already track the harmonic teacher strongly in time
  (0.92 / 0.84 window-RMS correlation). Geometry is finding holding
  energy, matching the owner's ear: voice separated, harmonica noise
  remains (harmonica is also a holding harmonic lattice).
- Residual tracks the percussive teacher spectrally (0.919) but also
  harmonic (0.835), and its treble share is 0.000 against percussive
  0.087: the hitting detail above 2 kHz is being lost, not stored.
- Tracked partials v2 is closest to the harmonic teacher overall
  (0.974 / 0.947), consistent with the owner's "more clear" verdict.

## Missing measurement named

Per-point holding/hitting behaviour at fine time-frequency
resolution, attached to each partial: not only which lattice a
partial belongs to, but whether that point is holding or hitting,
plus the residual spectrum shape (especially treble). That is what
the past split knew and the present summary throws away.

## Not authorised / next

No ministry build yet. Next step is the owner's ruling: build the
holding/hitting-per-partial measurement as a prototype, judged
paired against this teacher and by the owner's ear.

## Prototype built 2026-12-12 (owner tap)

`tinytunes-work/holding_hitting_partials.py`: each tracked partial
carries a holding fraction from median-filtered spectrogram
behaviour (time-median holding, freq-median hitting), sampled at
the partial's bin. 111,437 partials measured; holding fraction
median 0.649, mostly-holding 43.9%, mostly-hitting 15.7%.

Teacher check: holding-partials window-RMS corr H 0.928 / P 0.464,
log-spec H 0.894; hitting-partials window-RMS corr P 0.921
(residual layer was 0.762), treble share 0.036 (residual was 0.000,
teacher percussive 0.087 — gap remains, honestly).

Audios: `your_files/kun-segment-holding-partials.mp3`,
`your_files/kun-segment-hitting-partials.mp3`. Owner ear pending.
