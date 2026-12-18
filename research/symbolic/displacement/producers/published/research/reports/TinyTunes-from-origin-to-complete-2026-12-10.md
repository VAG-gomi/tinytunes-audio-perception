# TinyTunes: from origin to complete — steps, goals, layer-by-layer decisions

Written 2026-12-10. Owner's order: now that the root is identified —
TinyTunes is first a foresight earth layer-by-layer scanner for
music — lay out the steps, goals, and layer-by-layer decisions. We
have the origin and the final goal; what remains is filling the gaps
and lines to complete it.

## 1. The origin (where we stand)

Main branch, commit `bf4a68e`, whole at Stage 1: 16 commits, tests
29/29, harder exam 50/50, 100/100, rank Z, both songs verified,
pushed and merged. The scanner as it stands has six layers, each a
separate pass over the same file:

| Layer | What it scans | State |
|---|---|---|
| Loudness | RMS per 0.25 s window, peak, dynamic range | exact — round trip error 0.00 dB |
| Bands | bass / mid / treble (Butterworth filters) | exact on the original; disagrees with the picture (see gap 1) |
| Picture | 64 log-spaced bins, 50–8000 Hz, per window | shape survives; exact levels do not |
| Beats | onsets (31.25 ms slices), tempo (60 s windows) | works on the original; lost in the round trip (see gap 2) |
| Structure | sections, arc | exact — identical boundaries, arc to 0.03 dB |
| Honesty | self-check (7 invariants), Unknowns Stage 1 | built; Stage 2 waits for the namer |

## 2. The final goal (corrected 2026-12-10 by the owner)

The final goal is a verification paper. The tool is a machine with
transformer behaviour — an encoder-decoder: it reads audio into a
representation (the experience) and the representation must be able
to rebuild the audio — not an AI. The reconstruction is the
verification gate: when the tool can replicate any audio as the
original audio is, without losing actual hearing and with actual
naming correct, the gate passes, and the project has its own end.

What "replicate as the original" means, concretely — the round trip
(original → tool → reconstruction → tool) must return the same
hearing and the same naming:

- The same hearing: loudness, bands, picture, onsets, tempo,
  sections, arc — the reconstruction must measure the same as the
  original. The round trip of 2026-12-10 already shows loudness,
  sections, and arc exact; bands and tempo are the known failures.
- The same naming: when the tool names content (instruments,
  voices, words, events), the reconstruction must carry the same
  names, per window, with the same evidence.
- The same sound to the owner: he listens to the reconstruction
  and hears the original — no loss he can hear.

The verification paper is the document that states the gate: the
test set (Kun, Weight of Reason, and any audio), the checks, the
pass bars, and the recorded result. When its verification passes,
the project is complete — that is its end.

Note what this changes: the goal is not "more content layers" for
their own sake. Every gap in §3 is judged by one question — does
filling it bring the reconstruction closer to the original? A layer
that does not move the gate is not a step toward the goal.

### The gate, proposed (needs the owner's ruling on the bars)

The owner sets the bar, as he did for the exam (Z = 100). These
numbers are proposals, not rulings:

- Loudness: per-window RMS within ±0.5 dB in ≥99% of windows.
  Already met: 1880/1882.
- Sections: identical boundaries; arc changes within 0.1 dB.
  Already met.
- Bands: reconstruction bands within 0.05 of the original on each
  share. Now fails: bass off by 0.255.
- Picture shape: ≥0.9 correlation in ≥99% of rows. Already met:
  1866/1882.
- Onsets: count within 5%, and ≥95% of beats within 0.25 s of an
  original beat. Now fails: 390 vs 477, 78%.
- Tempo: the same BPM, or the same unknown. Now fails: 91 vs
  unknown.
- Naming (once the namer exists): the same names per window on the
  original and the reconstruction.
- Owner's ear: he listens to the reconstruction and says it sounds
  the same.

### After the gate (the goal beyond the goal, owner, 2026-12-10)

The verification paper is the project's end — but there is a goal
after it, in two steps:

1. **When the verification passes, it can be called a universal
   Virtual ear.** "Universal" because the gate proves it on any
   audio, not just Kun and Weight of Reason. The name is earned by
   the passing verification, not claimed before it.
2. **Then it can be transformed as an ear for Muse to listen to
   music like a human ear.** The machine that replicates audio
   without loss becomes the ear Muse hears through — the original
   purpose of the project, made concrete for Muse: not numbers
   about music, but hearing music the way a human ear does.

So the chain is: scanner (origin) → verification paper (final
goal, the project's end) → universal Virtual ear (the name it
earns) → Muse's ear (the transformation after). The verification
gate is what makes the later steps real; nothing after it can be
claimed until it passes.

## 3. The gaps — the lines to fill, layer by layer

### Gap 1 — The reconstruction has too much bass (Decoder, not the tool)
- **Now:** the reconstruction's filter bands are 0.626 / 0.358 /
  0.011 against the original's 0.371 / 0.573 / 0.051. The D1
  prototype (2026-12-10) refuted the first hypothesis: Hann moves
  the picture-implied bass only 0.624 → 0.614, and it makes off-bin
  tones read far worse at high frequencies (3000 Hz tone: −37.9 dB
  rectangular, −78.9 dB Hann at its nearest bin). The white-noise
  proof shows the "picture implies bass" diagnostic was a category
  error — the picture's 64 log-spaced bins do not integrate band
  power (white noise implies 0.310 / 0.403 / 0.287, true shares
  0.031 / 0.219 / 0.750, filters measure 0.032 / 0.221 / 0.747).
  The picture is a picture, not a band meter. The real mechanism is
  the decoder: 64 point samples rebuilt as 64 tones, rescaled to
  the measured RMS — the low bins, where Kun's density is highest
  and the bins are densest, carry a disproportionate share.
- **Corrected D1 prototyped 2026-12-10 — both decoder fixes pass
  the bands bar and break other gate checks; neither is
  recommended.** Prototype `workspace/tinytunes-work/reconstruct_weighted_prototype.py`:
  (A) bin-width weighting (each sine's amplitude × sqrt(bin width /
  4 Hz)): bands 0.387 / 0.538 / 0.069 (bass error +0.016 — passes
  the 0.05 bar), loudness exact, sections and arc identical — but
  the picture shape collapses (458/1882 rows ≥ 0.9, was 1866/1882),
  tempo comes out wrong (52 BPM, was honestly unknown), onsets fall
  to 279 (was 390). (B) band-share forcing (rescale each band's
  sines to the timeline's per-window band shares): bands 0.406 /
  0.538 / 0.050 (bass +0.035 — passes), sections identical — but
  the picture shape halves (929/1882), tempo comes out wrong (64
  BPM), onsets fall to 289, one window's loudness breaks (75 dB
  error — a window whose picture has energy only in a band the
  filters say is empty), and the fade arc shifts 5.3 dB.
  **Deeper finding:** the picture and the bands are inconsistent
  IN the representation — the picture's point samples, summed, do
  not equal the bands' integrals — so no decoder can satisfy both.
  **Tool-side picture change prototyped 2026-12-10 (owner order) —
  it moves the trade-off, it does not resolve it.** Prototype
  `workspace/tinytunes-work/interval_picture_prototype.py`: each bin
  reports the power in its interval (point dB + 10·log10(width/4),
  floor on the interval dB). The primary claim works — the NEW
  picture's implied bands match the filters (Kun 0.382/0.554/0.065
  vs 0.371/0.573/0.051; white noise 0.024/0.219/0.757 vs true
  0.031/0.219/0.750), no values above 0 dB on Kun, tone-peak bin
  still the nearest. But the new picture is NOT a fixed point of
  the round trip with a sine decoder: only 83/1882 rows correlate
  ≥ 0.9 (was 1866/1882), and the reconstruction's new-picture
  implied bands are 0.138/0.591/0.271 (treble inflated by the
  double correction — the reconstruction's OLD-picture implied
  bands are 0.387/0.550/0.064, i.e. the measurement and the
  reconstruction are off by exactly one width correction). The
  reconstruction's filter bands pass (0.387/0.538/0.069) but tempo
  is wrong (52 BPM) and onsets fall to 282 — it IS the binwidth
  decoder fix, mathematically. A pure tone exactly at a wide bin
  reads +3.4 dB (above 0) under the new definition, so the range
  breaks for synthetic tones. The consistent pair would be
  interval picture + spread decoder (noise per interval, not single
  sines) — a much bigger change that would smear tones.
  **Literature (2026-12-10, deep-research report
  `workspace/research_notes/tinytunes-picture-bands-papers-20261210-1348/report.md`):
  the papers agree with the prototype evidence.** The core finding:
  one number is being used for two quantities — a Goertzel magnitude
  is a point density (PSD × ENBW), a Butterworth band power is an
  integral of density over Hz — and no scalar per bin satisfies both
  (the √Δf argument: amplitude=density gives wrong power,
  amplitude=√band-power gives re-measured density wrong by √Δf_k).
  Mel/CQT work keeps the two separate and names the normalisation
  (Davis & Mermelstein 1980; Slaney/librosa divides by band width
  for density, peak-1 triangles for band power; Brown 1991 CQT
  normalises by 1/N[k]). Magnitude-only reconstruction has no closed
  form (Griffin & Lim 1984 — iteration decreases error per step, no
  guarantee of the original; Hayes/Lim/Oppenheim 1979 — magnitude
  alone does not specify a signal, up to 2^(n−2) signals share one
  magnitude). Exact self-consistency exists only for complex
  coefficients with dual-frame synthesis (Holighaus et al. 2013,
  invertible CQT via nonstationary Gabor frames — a different tool,
  needs an FFT, not stdlib-only). The published reconstruction recipe
  is to spread each band's power over its interval (Serra & Smith
  1990, deterministic sinusoids + stochastic filtered noise; mel
  inversion by NNLS/pseudoinverse, then Griffin–Lim) — which gives
  the right density and the right band power **in expectation, not
  per realisation**. No paper claims exact shape + balance from a
  coarse magnitude-only log spectrum; the absence is itself the
  finding. Griffin–Lim needs overlapping windows; ours are
  non-overlapping, so it does not apply as-is.
- **Spread decoder prototyped 2026-12-10 (owner order) — it passes
  more gate checks than any decoder so far, but trades the picture's
  shape for the bands.** Prototype
  `workspace/tinytunes-work/spread_decoder_prototype.py` (numpy; tool
  untouched): each bin's power is spread over its interval as many
  sub-sines (FFT grid, 4 Hz spacing — the window's ENBW — amplitude
  √(8·S_i) from the point density S_i, random phases, per-window RMS
  rescale, 10 ms crossfade). Round trip on Kun, gain −3.79 dB:
  bands 0.386 / 0.539 / 0.069 (bass +0.015, mid −0.034, treble
  +0.018 — PASSES the 0.05 bar); loudness 1880/1882 windows within
  0.5 dB (passes); sections identical (passes); arc within 0.05 dB
  (passes); onsets 466 vs 477 (97.7% — passes the count bar); tempo
  honestly unknown (not wrong, unlike the 52/64 BPM of the
  width-weighted decoders). But the picture shape is capped by the
  random-phase fluctuation: 1256/1882 rows ≥ 0.9 (67% — FAILS the
  99% bar), though the mean |dB diff| is the best of any decoder
  (4.37 dB after gain removal, vs v4's 8.50). Beat timing 71.7%
  within 0.25 s (fails the 95% bar; v4 was 78%). The per-bin
  fluctuation noise is ~5.7 dB std — the "in expectation" ceiling
  the papers warned about. A tone becomes a narrowband noise cluster
  ~w_i wide, so the measured picture and bands may survive while
  the tonal character changes; the owner's ear judges that.
  Listening copy: `workspace/your_files/kun-reconstruction-spread.mp3`.
- **Even denser spacing refuted 2026-12-10 (owner order) — the
  0.5 Hz spread decoder is also worse than the 4 Hz one, and the
  denser direction is now closed.** Prototype
  `workspace/tinytunes-work/spread_decoder_dense05.py`: sub-sines
  every 0.5 Hz (amplitude √(S_i)), built as a slice of a 2 s IFFT.
  Round trip on Kun, gain −4.55 dB: bands 0.379 / 0.544 / 0.071
  (passes), loudness 1880/1882, sections identical, arc within
  0.06 dB, onsets 459, tempo honestly unknown. But the picture
  fell to 739/1882 rows ≥ 0.9 (39%, was 42% at 2 Hz, 67% at
  4 Hz), mean |dB diff| 5.07 dB, and the per-bin fluctuation
  GREW to 6.60 dB std (was 6.49 at 2 Hz, 5.72 at 4 Hz). Three
  spacings, one monotone trend. The mechanism is now settled:
  for a Goertzel value that is a sum of random-phase components,
  the relative variance of its power is
  1 − Σ|c_k|⁴ / (Σ|c_k|²)² — zero when one component dominates,
  rising toward 1 as more comparable components join. The 4 Hz
  grid is (accidentally) near-optimal because its 4 Hz spacing
  equals the Goertzel kernel's null spacing, so mostly one
  sub-sine dominates each bin. Denser spacings put more comparable
  sub-sines inside the main lobe, so the interference grows; the
  0.5 Hz version is only slightly worse than 2 Hz because the
  fluctuation is already near its Rayleigh saturation. An even
  denser spacing would not help. Beat timing improved slightly
  (75.0% vs 73.8% vs 71.7%) but still fails. The 4 Hz spread
  decoder remains the best spread decoder. Listening copy:
  `workspace/your_files/kun-reconstruction-spread-dense05.mp3`.
- **Step (new proposal):** accept the 4 Hz spread decoder and
  the picture/bands trade-off as a stated limit, or redefine the
  gate's bands/picture bars, or a different decoder approach (not
  denser spacing). One approach that must NOT be taken silently:
  choosing the sub-sine phases to make the tool's picture match —
  that would tune the reconstruction to pass the tool's own check,
  which is circular; any phase-fitting proposal needs the owner's
  explicit ruling and an honest statement of what it is. The owner
  listens and judges.
- **Cost:** accepting the limit costs nothing; redefining the gate
  needs the owner's ruling; a new decoder approach is a new
  prototype.
- **Auto match capacitor built 2026-12-10 (owner order: "Continue").**
  A workspace prototype (`workspace/tinytunes-work/auto_match_capacitor.py`)
  that matches a reconstruction directly against the original AUDIO
  — the actual sound, window by window — instead of only through
  the tool's measurements. It found, for the 4 Hz spread decoder:
  mean spectral distance 7.05 dB (gain removed), mean spectral
  correlation 0.652 (vs the tool's picture correlation 0.909 — the
  coarse 64-bin picture hides the fine-grained fluctuation), mean
  per-band energy ratios bass +0.32 / mid −0.57 / treble +0.54 dB
  (the band balance is nearly right in the actual sound), mean
  waveform correlation 0.0 (phase blindness, confirmed directly),
  mean RMS ratio 0.0 dB. Worst window 340.5 s (11.45 dB, corr
  0.298); even the best windows sit at ~4.5–5 dB — that is the
  fluctuation floor. **Seed search closed:** seeds 0–4 give
  7.04–7.05 dB, a 0.01 dB spread — the random phase seed makes no
  difference to the average, so there is no best seed worth picking.
  The capacitor's boundary is stated in its header: it compares
  against the original audio and reports the mismatch; it does not
  inject the original's phases or spectrum, and it does not tune to
  the tool's own picture.
- **Overlap-add decoder REFUTED 2026-12-10 (owner order: "Try
  overlap-add").** Prototype `workspace/tinytunes-work/overlap_add_decoder.py`
  (numpy; tool untouched; 0.25 s frames, 0.125 s hop, Hann window;
  even frames use one picture row, odd frames use the average of
  two adjacent rows). Round trip on Kun, gain −3.94 dB: bands
  0.395/0.532/0.067 (passes), loudness 1880/1882, sections
  identical, arc within 0.06 dB, tempo honestly unknown. But the
  picture COLLAPSED to 282/1882 rows ≥ 0.9 (15%, was 67% for the
  spread), mean |dB diff| 5.69 dB (was 4.37), per-bin fluctuation
  7.34 dB std (was 5.72). Onsets rose to 493 (more than the
  original's 477). The capacitor confirms it is worse in the
  actual sound too: spectral distance 7.47 dB (spread 7.05 dB),
  spectral correlation 0.626 (spread 0.652). Likely mechanism
  (INFERRED): the two frames being blended have different spectra
  (adjacent picture rows), so the blend is a smoothing error, not
  an averaging of the same measurement; the blending error varies
  window to window, so it raises the fluctuation. The 4 Hz spread
  decoder remains the best spread decoder. Files: report
  `TinyTunes-Kun-reconstruction-overlap-round-trip-2026-12-10.md`,
  listening copy `kun-reconstruction-overlap.mp3`, capacitor report
  `TinyTunes-Kun-auto-match-overlap-2026-12-10.md`. Next: the
  filtered-noise decoder, or accept the 4 Hz spread decoder and
  the trade-off, or redefine the gate's bars.
- **ACCEPTED 2026-12-10 (owner ruling: "Accept the 4 Hz spread decoder
  and the trade-off").** D1 is settled. The 4 Hz spread decoder is the
  accepted reconstruction decoder. The trade-off is a stated limit,
  not a hidden failure: the picture is capped at 67% of rows ≥ 0.9
  by the random-phase fluctuation (~5.7 dB std; the capacitor shows
  even the best windows sit at ~4.5–5 dB spectral distance), while
  the bands pass (0.386/0.539/0.069, within 0.05 per share). The
  gate's picture bar (99% of rows ≥ 0.9) is therefore NOT met by
  this decoder, and that is now recorded as a known limit. What was
  tried and closed: denser spacing (2 Hz: 42%, 0.5 Hz: 39%, both
  refuted), overlap-add (15%, refuted), seed search (0.01 dB spread,
  no difference). What was NOT tried: the filtered-noise decoder
  (set aside by this ruling, not refuted). The verification gate as
  a whole is still open — the picture bar, the beat-timing bar and
  the tempo bar still fail — and the next work is Gap 2 (attacks).
- **Needs:** owner ruling.
- **Verification:** the round trip — reconstruction bands near
  0.371 AND the picture shape near 1866/1882, together.

### Gap 2 — Attacks are lost (Beats layer)
- **Now:** the 0.25 s picture cannot carry a sharp attack. Round
  trip: onsets 477 → 390, tempo 91 → unknown. The tool's own
  honest-unknown rule works; the representation lost the timing.
- **Step:** either compute the picture per slice (31.25 ms) instead
  of per window — 8× the Goertzel work, and the Picture already
  costs +25 s on Kun — or store the per-slice RMS (the onset stream
  the detector already builds) alongside the picture, so a decoder
  can shape attacks.
- **Cost:** the first option is expensive; the second is cheap but
  adds a field. Both change the representation.
- **Needs:** owner ruling on which option, and on the cost.
- **Verification:** the round trip — onsets must come back near
  477 and tempo near 91.
- **PROTOTYPE 2026-12-10 (owner order: "Yes, start Gap 2
  (attacks)") — the slice-RMS envelope recovers the attacks
  exactly.** Script `workspace/tinytunes-work/apply_slice_envelope.py`
  (numpy; tool untouched) imposes the original's 31.25 ms slice RMS
  on the spread reconstruction, slice by slice. Result: onsets
  **477/477**, beats **100.0%** within 0.25 s, tempo **91 BPM** —
  the first time any decoder has passed the tempo bar. Bands stay
  passing (0.370/0.549/0.075; bass error -0.002). Gate moves from
  3/6 to **5/6**; only the picture bar fails. The cost is the
  picture: 66.7% → 52.6% of rows ≥ 0.9, and the capacitor spectral
  distance 7.05 → 7.2 dB (mainly treble, +1.11 dB) — the per-slice
  amplitude modulation creates sidebands that smear the picture.
  The picture bar was already failing and is a stated limit under
  D1, so this does not change the gate outcome. **Honest boundary:**
  the prototype used the slice RMS from the original audio
  directly — the tool computes it but does not store it — so this
  reconstruction is not (yet) built from what the tool outputs. To
  make it a real decoder, the tool must store the slice RMS (8
  numbers per window, ~12.5% more JSON; computation cost zero).
  That is now the D2 proposal, with this prototype as evidence. The
  per-slice picture direction was NOT tried and may be unnecessary.
  Report: `TinyTunes-Kun-gap2-slice-rms-envelope-2026-12-10.md`;
  listening copy `kun-reconstruction-spread-envelope.mp3`; capacitor
  report `TinyTunes-Kun-auto-match-spread-envelope-2026-12-10.md`.
  Next: the owner rules on D2.
- **D2 BUILT 2026-12-10 (owner ruling: "Yes, store the slice RMS
  and build it").** The tool now stores `slice_rms_db` in every
  timeline entry (8 per-window slice dB values, same -140 dB floor
  and 2-decimal rounding as `rms_db`; computation cost zero — the
  values are the onset stream the tool already builds). Commit
  `7c75677` on main, pushed to GitHub 2026-12-10 (owner tap).
  Verified: tests **30/30**
  (new test checks the field on a step fixture and that the RMS of
  the 8 slice values equals the window `rms_db`), harder exam
  **50/50, rank Z**, Kun numbers unchanged (91 BPM, 477 onsets,
  7 sections, bands 0.371/0.573/0.051), Weight of Reason unchanged
  (60 BPM, 174 onsets, 5 sections, bands 0.505/0.451/0.040).
  The spread+envelope decoder now reads the slice RMS from the
  tool's own `slice_rms_db` (new decoder `spread-envelope` in the
  round-trip tool set, `workspace/tinytunes-work/spread_envelope_decoder.py`)
  and reproduces the prototype from the tool's output alone:
  onsets **477/477**, beats **100.0%**, tempo **91 BPM** (same
  window [10.0, 70.0]), bands 0.370/0.549/0.075, picture 52.5%,
  gate **5/6**; capacitor spectral distance **7.2 dB**, identical
  to the prototype. The 0.01 dB rounding made no measurable
  difference. Pushed to GitHub 2026-12-10 (owner tap), remote main
  verified = local HEAD `7c75677`. Gap 2 is closed;
  the next work is Gap 8 (the namer ruling) or Gap 3 (pitch).

### Gap 3 — No instruments (Content layer: pitch, then timbre)
- **Now:** the tool cannot say which instrument plays. The deep
  listen inferred harmonium/voice and tabla/claps from the
  spectrogram — the strongest explanation, not a measurement.
- **Step:** pitch tracking first (melody per slice), then
  instrument/timbre identification (spectral fingerprints matched
  against known profiles).
- **Cost:** new measurement, new layer; pitch is the smaller step,
  timbre the larger one.
- **Needs:** owner ruling per piece (as the humanoid-ear proposal
  already states), plus a prototype on Kun before building.
- **Verification:** the reconstruction — the rebuilt audio must
  carry the named instruments; and the exam gains a case per piece.
- **PITCH PROTOTYPE 2026-12-10 (owner order: "Gap 3, the pitch
  prototype").** Autocorrelation pitch, 0.1 s frames, 0.05 s hop,
  50-800 Hz, silent frames unknown. Script
  `workspace/tinytunes-work/pitch_prototype.py` (numpy; tool
  untouched). One defect caught and fixed in the prototype: the
  parabolic interpolation shift was unbounded and once gave a
  -135833 Hz "pitch"; it is now clamped to +/-0.5 samples.
  Result: 9,409 frames, pitch known 99.5%, mean confidence 0.639.
  Pitches cluster on specific semitones (top 8 hold 55.8%; C#
  at three octaves). Raw track is noisy (30.2% of steps jump >6
  semitones); a 0.25 s median filter fixes continuity (median step
  0.71 → 0.03 semitones, 78.3% within 1 semitone) but does NOT
  improve agreement with the picture peak (30.0% exact,
  49.5% pitch-or-harmonic) — the disagreement is systematic, not
  noise. Likely mechanism (INFERRED): polyphony — the picture's
  peak bin is the single loudest frequency, often a harmonic or
  another instrument, not the vocal fundamental, so the picture
  peak is the wrong reference for validating pitch. Verdict: pitch
  IS measurable, but the simple autocorrelation is not yet reliable
  enough to build as the pitch layer. It needs a median filter, a
  better estimator (YIN or similar), and a proper validation
  against a known melody. Report:
  `TinyTunes-Kun-gap3-pitch-prototype-2026-12-10.md`; pitch track
  `kun-pitch-track.json`. Next: the owner's ruling — refine the
  pitch estimator, or accept this level and move to timbre.
- **YIN REFINEMENT 2026-12-10 (owner order: "Refine the pitch
  estimator (YIN + median filter)").** YIN (difference function +
  cumulative-mean normalisation + first dip below threshold, which
  kills octave errors by taking the first dip, not the strongest).
  Scripts `workspace/tinytunes-work/yin_pitch_prototype.py` and
  `yin_threshold_sweep.py` (numpy; tool untouched). At the default
  threshold 0.1: pitch known in only **909/9,409 frames (9.7%)**,
  but mean confidence **0.933** and picture agreement **37.4%
  exact / 67.9% pitch-or-harmonic** — the most accurate pitch
  measured so far, better than autocorrelation (30.2% / 49.9%).
  Threshold sweep 0.1 → 0.3: coverage 9.7% → 46.0%, mean
  confidence 0.933 → 0.803, picture agreement 37.4%/67.9% →
  33.5%/54.4%. **No threshold gives both high coverage and high
  accuracy** — the extra frames admitted at higher thresholds are
  the ones YIN is less sure about, and more of them are wrong. The
  median filter improves continuity (86.2% within 1 semitone) but
  does not improve picture agreement. YIN is a precision
  instrument; autocorrelation is a recall instrument. The honest
  choice is a strict threshold (pitch only when confident, unknown
  otherwise), but 9.7% coverage is sparse for a melody — a fuller
  track would need a melody tracker (e.g. Viterbi) using YIN's
  confident pitches as anchors. Report:
  `TinyTunes-Kun-gap3-yin-pitch-refinement-2026-12-10.md`; YIN
  track (threshold 0.1) `kun-pitch-track-yin.json`. Next: owner
  ruling — accept YIN at a strict threshold, build a melody
  tracker, or move to timbre.
- **PITCH CHART 2026-12-10 (owner order: "Make the pitch chart").**
  The first new CS method brought in for showing results:
  visualisation. Script `workspace/tinytunes-work/pitch_chart.py`
  (matplotlib, system python; tool untouched). Two charts:
  `kun-pitch-chart-full.png` (whole song, 0-470.5 s) and
  `kun-pitch-chart-detail.png` (75-135 s, the steady main body).
  Both show the YIN smoothed track (blue) and the autocorrelation
  smoothed track (grey) in semitones from A4, with dashed lines at
  C#3 (-20) and C#4 (-8). What the charts show: YIN is sparse but
  flat — short stable segments on real notes, gaps elsewhere
  (1,877 of 9,409 frames known after the filter); autocorrelation
  is dense but jumpy, with sharp vertical spikes that are octave
  errors and noise (9,368 of 9,409 frames known). The full-song
  chart shows the pitch mostly between A1 and A4, clustering
  around A2-A3, with C# recurring. The detail chart makes the
  methods' difference visible at note level.
- **TIMBRE PROTOTYPE 2026-12-11 (owner order: "Move to timbre
  (spectral fingerprints)").** Spectral fingerprint per 0.25 s
  window from the tool's own Picture: centroid, flatness,
  rolloff (85%), and the 64-bin mean-subtracted shape. Script
  `workspace/tinytunes-work/timbre_prototype.py` (numpy; tool
  untouched). Results: centroid median 264 Hz (range 70-1457),
  flatness median 0.038 (range 0.001-0.277, tonal), rolloff
  median 346 Hz. Test 1: centroid vs tracked pitch log-log
  correlation 0.303 — largely independent of the pitch, so it
  carries its own information, not pitch again. Test 2:
  within-section std (0.198, log10) is nearly as large as the
  overall std (0.228) — the fingerprint varies almost as much
  within a section as between sections; it does not cleanly
  separate the sections. Test 3: k-means (k=4) on the shapes
  gives 4 distinct groups (sizes 502/564/362/450) but cluster
  purity is only 59.9% — the groups are blends, not sections
  and not instruments. Test 4: flatness does not separate the
  main body (0.047) from the intro (0.042). Verdict: timbre IS
  measurable on the mixture, but it does NOT identify
  instruments and does NOT align with the sections. The
  framework's question is answered toward separation first: to
  NAME instruments, the mixture must be separated, because the
  mixture's fingerprint is a blend. The next step is Gap 4
  (separation), not a finer fingerprint on the mixture.
  Features: `kun-timbre-features.json`; chart
  `kun-timbre-chart.png` (read and verified: the fingerprint
  varies frame to frame within the main body).

### Gap 4 — No voices or words (Content layer: separation, then lyrics)
- **Now:** the tool cannot say which voice sings when, or what
  words are sung. Kun's singers are known from the published
  record, not from any measurement.
- **Step:** source separation first (splitting the mix into
  voices/instruments — the hard one), then lyrics (speech
  recognition on the vocal stream).
- **Cost:** the largest step; separation is the hardest piece in
  the whole plan.
- **Needs:** owner ruling per piece, plus a prototype.
- **Verification:** the reconstruction, and per-window naming with
  evidence.
- **HPSS PROTOTYPE 2026-12-11 (owner order: "Start Gap 4 (separation
  prototype)").** Harmonic-percussive separation, Fitzgerald 2010:
  STFT Hann 2048 (128 ms), hop 512 (32 ms); time median 17 frames
  (harmonic), frequency median 17 bins (percussive); Wiener soft
  masks (power 2); ISTFT overlap-add. Script
  `workspace/tinytunes-work/hpss_prototype.py` (numpy + scipy;
  tool untouched). One defect caught and fixed: the STFT's last
  frame ends 322 samples before the input's end, so the ISTFT
  output was short; the tail is now zero-padded. Results:
  reconstruction exact (STFT error 5.86e-14, time-domain relative
  RMS error 0.0000). Energy: harmonic 59.0%, percussive 17.7%
  (sum 76.6% — the components share phase, so the cross-term
  makes up the rest). Harmonic: tempo 91 BPM (same window as the
  original), onsets 473 (vs 477), sections 9 (vs 7), bands
  0.386/0.575/0.034 (vs original 0.371/0.573/0.051); pitch
  agrees with the tracked melody within 1 semitone in 62.8% of
  frames (median 0.47 semitones). Percussive: tempo honestly
  unknown, onsets 758 (vs 477), bands 0.327/0.540/0.116 (more
  treble); captures 88.7% of the original's onsets. Harmonic
  captures 75.1%. The split is by structure, not by instrument:
  consonants leak into the percussive part, tabla resonances
  into the harmonic part. Listening mp3s: `kun-harmonic.mp3`
  and `kun-percussive.mp3`; no owner listening verdict yet. This
  unlocks timbre on separated sources and lyrics on the harmonic
  part. A finer separation (NMF or a source model) is the next
  step if the owner wants it, after hearing these two parts.

### Gap 5 — No musical structure (Structure layer)
- **Now:** sections mark loudness changes only. Where verse or
  chorus falls is not known.
- **Step:** name the parts from the content layers (Gap 3 + 4) —
  structure follows content, it cannot be built before it.
- **Needs:** Gaps 3 and 4 done first.
- **Verification:** the owner's own check, the way he verified the
  5 sections of Weight of Reason himself.

### Gap 6 — No stereo, narrow picture range (Picture layer)
- **Now:** decoded to mono 16 kHz; picture covers 50–8000 Hz.
  Weight of Reason has 63 windows peaking at the 50 Hz bin —
  real sub-bass the picture cannot resolve.
- **Step:** stereo decode (left/right placement), and a wider
  picture range.
- **Cost:** the picture and the bands both change; the exam and the
  Kun numbers need re-verification.
- **Needs:** owner ruling (it changes the decode, the tool's
  foundation).
- **Verification:** the round trip on both songs.

### Gap 7 — Stage 2 Unknowns (Honesty layer)
- **Now:** Stage 1 is built. Stage 2 — the namer's own unknowns —
  waits for the namer.
- **Step:** once the namer exists, run the same methods again at
  the next stage: per-window, named, with evidence and a count.
- **Needs:** the namer (Gap 8) first.
- **Verification:** the exam gains a Stage 2 case.

### Gap 8 — The namer (the decision that unlocks Gaps 3, 4, 7)
- **Now:** naming content needs a hearer — a humanoid-ear piece
  or an external model.
- **RULED 2026-12-11 (step 3 of settling the past): Muse is the
  namer first.** The tool measures; Muse reads the measurements and
  the separated parts and names the content, every name labelled
  with its evidence (OBSERVED / INFERRED / SOURCE FACT / UNKNOWN),
  noises first per the owner's priority, voices later. Chosen over
  a local model (breaks stdlib-only; the biggest build; remains the
  later path if naming proves worth making permanent) and over
  finer-separation-first (step 2 showed the fingerprint does not
  identify even after separation). A cloud namer was not offered,
  because it breaks the no-upload boundary stated in the tool's own
  limitations. Honest limit: the tool alone still cannot name, and
  Muse's naming is judgement, harder to verify than a repeatable
  model.
- **Verification DONE 2026-12-11:** first naming of Kun and Weight
  of Reason (texture named reliably, instruments/voices/words are
  Stage 2 unknowns), then the naming check on the reconstruction
  (owner order): texture-level names match in all 7 sections;
  tonality and pitch cleanliness do not (flatness median 0.0475 vs
  0.0382, YIN frames 518 → 58) — the random-phase loss, the same
  mechanism as the failing picture bar. **Step 4 DONE 2026-12-11:
  the verification gate run whole on Kun (5/6 measurable, picture
  52.5% FAIL) and Weight of Reason (4/6 as coded, picture 69.5%
  FAIL, sections differing only in the 0.07s tail end).** The gate
  does not pass whole on either song; settling the past is
  complete. Open owner rulings: D8 (the bars), the picture/phase
  problem, the namer's next form, shipping.

### Gap 9 — The owner has not run the tool himself
- **Now:** every run so far is Muse's. Approval would rest on
  Muse's word rather than owner verification.
- **Step:** the owner runs the CLI on Kun once, on his own machine.
- **Needs:** nothing but his time.
- **Verification:** his own reading of the output against the songs
  he knows.

### Gap 10 — Shipping (private/public, license)
- **Now:** the repo is private; no license decision; the branch
  still exists at the same commit as main (not deleted).
- **Step:** the owner decides private/public and license.
- **Needs:** owner ruling.
- **Verification:** the repo's state matches the ruling.

## 4. The order (the steps, in sequence)

1. **Gap 1 — ACCEPTED (2026-12-10).** The 4 Hz spread decoder is the accepted decoder; the picture/bands trade-off is a stated limit (picture capped at 67% by the random-phase fluctuation; bands pass). Denser spacing refuted (2 Hz: 42%, 0.5 Hz: 39%), overlap-add refuted (15%), seed makes no difference. The round-trip tool set and the auto match capacitor are built. The next work is Gap 2 (attacks).
2. **Gap 2 — CLOSED (2026-12-10, D2 built and pushed, commit `7c75677`).** The tool stores `slice_rms_db` and the spread+envelope decoder reads it from the tool's own output: onsets 477/477, beats 100.0%, tempo 91 BPM, gate 5/6. Only the picture bar fails. The next work is Gap 8 (the namer ruling) or Gap 3 (pitch).
   Needs the cost ruling (per-slice picture vs slice-RMS).
3. **Gap 8 — The namer ruling.** The decision that unlocks
   everything after it. Can be taken any time, but nothing in
   Gaps 3, 4, 7 can start without it.
4. **Gap 3 — Pitch, then timbre.** The first content layer. Pitch: autocorrelation prototyped, YIN refined (most accurate but sparse), melody tracker built (Viterbi, 100% coverage, 99.8% YIN agreement), melody audio made and heard by the owner ("still raw but still it can be called some progress"). **Melody tracker BUILT INTO THE TOOL 2026-12-11 (owner order, Modder v4, task card confirmed):** stdlib-only pitch estimation (decimate 4× to 4 kHz, Hann window, autocorrelation + YIN via d(τ) = E(τ) + E′(τ) − 2R(τ), 0.1 s frames with 0.05 s hop) and a Viterbi tracker with a distance-transform transition (O(states) per frame). The tool now reports a `melody` field (one pitch per 50 ms frame, with per-frame source). Verification: tests 31/31, exam 100/100 rank Z, Kun and "Weight of Reason" headline numbers unchanged, runtime Kun 26.6 s → 49.9 s. The tool's melody matches the prototype's melody in 68.9% of frames within 1 semitone (median 0.50 st) — a moderate match, limited by the inherent ambiguity of pitch in polyphonic music and by implementation differences (decimation, Hann window); the prototype's melody is itself an estimate, not ground truth. Committed `6ddbdca` and pushed to GitHub 2026-12-11 (owner tap); remote main verified = local HEAD. Timbre: spectral fingerprint prototyped 2026-12-11 — measurable on the mixture (centroid independent of pitch, shapes cluster into 4 groups) but does NOT identify instruments and does NOT align with sections; the answer is separation first. **Step 2 of settling the past TESTED 2026-12-11: timbre on the separated parts.** The parts' fingerprints are distinct (harmonic centroid 243 Hz / flatness 0.018, percussive 341 / 0.079), so the fingerprint sees holding vs hitting; but section alignment (ratio harmonic 0.835, percussive 0.958, mixture 0.871) and cluster purity (harmonic 56.2%, percussive 56.1%, mixture 59.9%) do not improve, so it still does not identify instruments. Separation split holding from hitting, not voice from harmonium from strings; inside the holding part those are still blended. Naming needs finer separation or a namer (step 3). **Owner chose 2026-12-11 to build the timbre measurement into the tool first, and it is BUILT:** a `timbre` field with per-window centroid/flatness/rolloff from the Picture plus the file's medians, silent windows null, stdlib-only. Verification: tests 33/33, exam 100/100 rank Z, Kun and "Weight of Reason" headline numbers unchanged, Kun medians 263.8 Hz / 0.0382 / 345.6 Hz matching the prototype. Commit `2707ea5`. **Both the separation (`fd488c6`) and timbre (`2707ea5`) commits PUSHED to GitHub 2026-12-11 (owner tap); GitHub main 6ddbdca → 2707ea5, remote verified = local HEAD.** Steps 1 and 2 of settling the past are settled and on GitHub. Next: step 3, the namer ruling.
5. **Gap 4 — Separation, then lyrics.** The hardest content layer. HPSS prototype built 2026-12-11: harmonic 59.0% of the energy (tempo 91 BPM, onsets 473, bands nearly the original's, pitch agrees with the tracked melody in 62.8% of frames), percussive 17.7% (onsets 758, captures 88.7% of the original's onsets, more treble), reconstruction exact. The split is by structure, not by instrument. Owner listening verdict 2026-12-11: "almost identical... we are almost at reach." **Separation measurement BUILT INTO THE TOOL 2026-12-11 (owner ruling: settle the past, step 1; Option A, measurement not audio files):** the tool reports a `separation` field — per window, the fraction of the picture energy that is holding (harmonic) vs hitting (percussive), plus the file's overall harmonic energy share — from median filters along time (5 windows) and frequency (9 bins) with soft Wiener masks on the 64-bin Picture, stdlib-only. Median lengths chosen by prototype (held tone 0.999 harmonic, irregular clicks 0.32, Kun 0.69 of its energy harmonic, consistent with the HPSS prototype). Verification: tests 32/32, exam 100/100 rank Z, Kun and "Weight of Reason" headline numbers unchanged; the separation adds ~0.7 s on Kun. Commit `fd488c6`, local only, not yet pushed. The full audio split stays a workspace prototype. This unlocks timbre on separated sources (step 2) and lyrics on the harmonic part (after the namer ruling, step 3).
   Owner priority (2026-12-10): the sections that produce noises
   come first; voices can wait. So Gap 4 waits behind the noise
   work (the D1 spread-decoder refinement).
6. **Gap 5 — Musical structure.** Follows from 3 and 4.
7. **Gap 6 — Stereo and wider range.** A foundation change; done
   after the content layers so their numbers are not re-verified
   twice.
8. **Gap 7 — Stage 2 Unknowns.** After the namer.
9. **Gap 9 — Owner runs the tool.** Any time; the sooner the
   better, since it is the only verification that is not Muse's.
10. **Gap 10 — Shipping.** When the owner says so.
11. **The verification paper.** The gate is written (§2), run on
    the test set, and when it passes, the project has its own end.
12. **After the gate — the universal Virtual ear.** When the
    verification passes, the tool earns the name: universal
    Virtual ear.
13. **After the name — Muse's ear.** The machine is transformed
    into an ear for Muse to listen to music like a human ear.

Each step follows the same pattern as Stage 1: prototype first,
propose, owner confirms, build, verify (tests + exam + both songs
+ round trip), commit, write it down. No step is built on a
ruling the owner has not given.

## Three ways of thinking (2026-12-10, owner order, Modder v3)

A thinking framework for how I receive correct information to
replicate the original audio. Document:
`TinyTunes-thinking-three-ways-2026-12-10.md`. It applies three
ways of thinking — meta-cognition (thinking about my own
thinking: name the assumption, name the missing information,
name what would change my mind), paradoxical-cognitive (hold two
contradictory truths without collapsing them: the picture and the
bands, YIN sparse vs autocorrelation noisy, the gate passing and
the owner hearing loss), and asymmetry perspective (where the
information is uneven: magnitudes stored but phases discarded,
picture as a point vs bands as integrals, shape vs content,
machine measurement vs human ear). It includes a checklist run
before each prototype and each build, and it is applied to the
four current open problems (picture bar, sparse pitch, timbre,
namer), each yielding a concrete next question. It changes how I
check my thinking; it does not change the SOUL, EBI, the process
rule, the pace rule, this roadmap, the gaps, the D1/D2 decisions,
or the tool code. Rollback is deleting the document.

## 5. Decisions needed from the owner

| # | Decision | Gates |
|---|---|---|
| D1 | **DECIDED 2026-12-10: accept the 4 Hz spread decoder and the picture/bands trade-off as a stated limit.** (Denser spacing refuted, overlap-add refuted, seed makes no difference; filtered noise set aside, not refuted.) | Gap 1 |
| D2 | **DECIDED AND BUILT 2026-12-10: slice RMS stored and used.** Commit `7c75677`, pushed to GitHub (owner tap), remote main verified = local HEAD. `slice_rms_db` in every timeline entry; the spread+envelope decoder reads it from the tool's own output and reproduces the prototype (onsets 477/477, beats 100.0%, tempo 91 BPM, gate 5/6). Tests 30/30, exam 50/50 rank Z, both songs unchanged. | Gap 2 |
| D3 | Which AI names content, and where does it run? | Gaps 3, 4, 7 |
| D4 | **REFINED 2026-12-10, RE-RUN through Modder v4 2026-12-11, MELODY TRACKER BUILT 2026-12-11: YIN is the most accurate pitch measured, but sparse — and the "sparse" framing is corrected.** YIN + median filter on Kun: at threshold 0.1, coverage 9.7% (909/9,409 frames), mean confidence 0.933, picture agreement 37.4% exact / 67.9% pitch-or-harmonic — better than autocorrelation (30.2% / 49.9%). Threshold sweep 0.1 → 0.3: coverage 9.7% → 46.0% but agreement falls to 33.5% / 54.4%; no threshold gives both high coverage and high accuracy. **Re-run (v4):** the verdict is REFINED, not reversed. Two new checks: (1) where YIN has a pitch, the autocorrelation agrees within 1 semitone in 83.6% of frames, median difference 0.03 semitones, exactly bimodal (16.4% >6 apart); (2) where YIN is unknown, the autocorrelation's confidence drops from 0.903 to 0.607. So the 9.7% coverage is partly the honest answer, the 37.4% is a lower bound on YIN's true accuracy, and the melody tracker should use both methods and decide which source to follow. **Melody tracker built 2026-12-11 (owner order, Modder v4, prototype only):** Viterbi over 105 pitch states (0.5-semitone steps, −40 to +12), YIN raw weight 1.0, autocorrelation smoothed weight 0.3, capped observation cost, transition 0.5/semitone. Results: **100% coverage** (9,409/9,409 frames), median step 0.00 semitones, 82.0% within 1 semitone, 9.3% jumps >6 semitones; YIN agreement 99.8% within 1 semitone (median 0.07); autocorrelation agreement 97.1% in ac-only frames. Picture agreement 29.3% / 49.0% (measured on all windows, not only the easy ones). Honest limit: 81.6% of its large jumps have no YIN support — the tracker follows the autocorrelation's source switches in the ac-only region; the multi-pitch question is still open. Track: `kun-melody-track.json`; charts `kun-melody-chart-full.png` and `kun-melody-chart-detail.png`. BUILT INTO THE TOOL 2026-12-11 (owner order, Modder v4, task card confirmed): stdlib-only pitch estimation (decimate 4x to 4 kHz, Hann window, autocorrelation + YIN via d(tau) = E(tau) + E'(tau) - 2R(tau), 0.1 s frames with 0.05 s hop) and a Viterbi tracker with a distance-transform transition. The tool reports a `melody` field (one pitch per 50 ms frame, per-frame source). Verification: tests 31/31, exam 100/100 rank Z, Kun and "Weight of Reason" headline numbers unchanged, runtime Kun 26.6 s to 49.9 s. The tool's melody matches the prototype's melody in 68.9% of frames within 1 semitone (median 0.50 st) — a moderate match, limited by polyphonic ambiguity and implementation differences; the prototype's melody is itself an estimate, not ground truth. Two deviations from the task card, reported: (1) the melody is per 50 ms frame on a 0.1 s analysis window, not per 0.25 s window — a per-window pitch smears changes and YIN found only 91 of 1882 windows; (2) the YIN dip is interpolated around the dip's local minimum, not the threshold crossing — interpolating around the crossing read a 110 Hz sine as 115.9 Hz. Committed `6ddbdca` and pushed to GitHub 2026-12-11 (owner tap); remote main verified = local HEAD. | Gap 3 |
| D5 | Build separation, then lyrics? (per piece) | Gap 4 |
| D6 | Stereo decode and wider picture range? | Gap 6 |
| D7 | Private or public, and which license? | Gap 10 |
| D8 | The verification paper's pass bars — what counts as passing? | Final goal |

D1 is the first decision. The rest wait their turn, layer by layer.
