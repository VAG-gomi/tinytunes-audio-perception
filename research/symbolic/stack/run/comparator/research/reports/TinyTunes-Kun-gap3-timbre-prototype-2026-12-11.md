# TinyTunes — Gap 3: timbre (spectral fingerprints)

**Date:** 2026-12-11
**Owner order:** "Move to timbre (spectral fingerprints)" — 2026-12-11 00:15:33.
**Built with:** Modder v4 (the default). Prototype only; the tool is untouched.
**Status:** Timbre IS measurable on the mixture, but it does NOT identify instruments and does NOT align with the sections. The fingerprint is a texture signal, not an instrument label. The framework's question is answered in the direction of separation first: to name instruments, the mixture must be separated, because the mixture's fingerprint is a blend.

## Task card (Modder v4, step 1)

- **Target:** A timbre prototype for Kun, in the workspace only.
- **Owner/permission evidence:** The owner's tap "Move to timbre (spectral fingerprints)", 2026-12-11 00:15:33.
- **Domain:** audio / timbre (a prototype).
- **Requested behavior:** A spectral fingerprint per window that identifies instruments, or a test of whether such a fingerprint on the mixture carries instrument information.
- **Must remain unchanged:** The tool code, the Kun analysis (the input), the SOUL, the roadmap's gaps and order, the D1/D2 decisions, the melody track.
- **Risk level:** Low. Workspace prototype only. The tool is untouched. The outputs are a features JSON, a chart, and this report.
- **Acceptance tests:** (1) Does the centroid just follow the pitch? (2) Is the fingerprint stable within a section and different between sections? (3) Do the spectral shapes cluster into distinct groups, and do the clusters align with the sections? (4) Does flatness separate tonal from noisy windows?
- **Rollback artifact:** The Kun analysis and the melody track, unchanged.

## Baseline (Modder v4, step 2)

Gap 3 is "No instruments: pitch first, then timbre." Pitch is done (autocorrelation prototype, YIN refinement, melody tracker, melody audio). Timbre is the next layer. The three-ways framework's question for timbre (section 7) is: should timbre come before or after separation? The roadmap already says separation first, then lyrics, for voices; for instruments the same logic applies — a fingerprint on a mixture is not the same as a fingerprint on a separated source. This prototype tests whether the mixture's fingerprint is meaningful at all.

## Reconnaissance (Modder v4, step 3)

Input: Kun's Picture (64 log-spaced bins, 50–8000 Hz, 1,882 windows) from the analysis JSON, the 7 sections, and the melody track (for the pitch comparison). No ground-truth instrument labels exist for Kun, so instrument names cannot be validated — any name attached to a fingerprint is INFERRED, not measured.

## Thinking check (Modder v4, step 4) — the three ways, run before planning

### Meta-cognition

- **What am I assuming?** That a spectral fingerprint can identify an instrument from the mixture. But the mixture has several instruments at once. The fingerprint will reflect the loudest instrument, or the blend, not a single instrument. Named: this prototype tests whether the mixture's fingerprint is meaningful, not whether it identifies a specific instrument.
- **What am I assuming?** That the Picture (64 bins, ~8.4% apart) is enough resolution for a fingerprint. Timbre needs fine spectral detail (harmonics). The fingerprint might be too coarse. Noted; the prototype measures what the Picture gives, and the coarseness is a limit on the result.
- **What information am I not receiving?** No ground-truth instrument labels. So I cannot validate "this fingerprint = harmonium". I can only validate that the fingerprint changes in a structured way (with sections, with pitch) and clusters into groups. Instrument names would be INFERRED, not measured.
- **What would change my mind?** If the fingerprint features were highly correlated with the pitch, they would be pitch again, not timbre. If they did not cluster or did not change with the sections, the mixture's fingerprint would not be meaningful.

### Paradoxical-cognitive

- **Two truths.** Timbre is the instrument's character AND the mixture's blend. Both are true. The fingerprint measures the blend (what is actually in the audio), not the individual instrument. The paradox is: to identify an instrument, I need separation; but to know what to separate, I need to know what is there. The prototype tests whether the blend's fingerprint is a useful starting point.
- **Two truths.** The fingerprint must be stable (the same instrument has the same fingerprint) AND variable (it changes as the music changes). Both are true. The mechanism: stable within a texture, changing between textures. The prototype measures exactly this (within vs between-section variance).

### Asymmetry perspective

- **What is stored vs discarded?** The Picture gives magnitudes, not phases. Timbre depends on both the spectrum (magnitudes) and the time-domain waveform (phases, attack). A tabla's sharp attack vs a harmonium's slow attack is a key timbre cue, and the fingerprint from magnitudes alone misses it. The fingerprint is a spectral timbre, not a full timbre. Named.
- **Time scale.** The fingerprint is per 0.25 s window, but timbre is also about how the sound evolves within the window (attack, decay). The window is too coarse for attack. So the fingerprint is a static snapshot, not a dynamic one.
- **Summary vs shape.** The features (centroid, flatness, rolloff) are summary statistics that discard the full spectral shape. The shape (64 bins) is the full fingerprint. The prototype computes both and compares them.

## Plan and implementation (Modder v4, steps 5-6)

**Method: spectral fingerprint from the tool's own Picture.** Four features per 0.25 s window, computed from the 64-bin log spectrum converted to linear power (bins at the −120 dB floor treated as zero power):

- **Spectral centroid (Hz):** the frequency centre of mass (brightness). Sum(f × P) / sum(P).
- **Spectral flatness:** geometric mean / arithmetic mean of the linear powers. Near 1 = noise-like (percussion, breath); near 0 = tonal (harmonium, voice).
- **Spectral rolloff (Hz):** the frequency below which 85% of the total power sits.
- **Spectral shape:** the 64-bin dB vector, mean-subtracted per window (the full fingerprint, for clustering).

**Script:** `workspace/tinytunes-work/timbre_prototype.py`.
**Output:** `workspace/your_files/kun-timbre-features.json` (centroid, flatness, rolloff, shape per window).
**Chart:** `workspace/tinytunes-work/timbre_chart.py` → `workspace/your_files/kun-timbre-chart.png` (three panels: centroid, flatness, rolloff over time, with section boundaries marked).

## Verification (Modder v4, step 7)

Windows: 1,882, sounding: 1,878 (4 silent windows). Centroid median 264 Hz, range 70–1457 Hz. Flatness median 0.038, range 0.001–0.277 (the spectrum is tonal, not noise-like). Rolloff median 346 Hz, range 69–3043 Hz.

**Test 1 — does the centroid just follow the pitch?** Log-log correlation between centroid and tracked pitch: **0.303**. Weak-to-moderate. The centroid is largely independent of the pitch — it carries its own information. It is not pitch again. (Some relationship is expected: a higher pitch tends to raise the centroid somewhat.)

**Test 2 — stable within a section, different between sections?** Section means (centroid / flatness / rolloff):

| Section | Centroid | Flatness | Rolloff |
|---|---:|---:|---:|
| quiet 0–21 s | 425 Hz | 0.042 | 587 Hz |
| steady 21–29.2 s | 533 Hz | 0.053 | 840 Hz |
| quiet 29.2–75 s | 458 Hz | 0.038 | 668 Hz |
| steady 75–338.8 s | 263 Hz | 0.047 | 389 Hz |
| quiet 338.8–344.5 s | 385 Hz | 0.044 | 525 Hz |
| steady 344.5–453 s | 313 Hz | 0.055 | 506 Hz |
| quiet 453–470.5 s | 291 Hz | 0.022 | 377 Hz |

The centroid varies between sections (263 to 533 Hz), but the within-section standard deviation (0.198 in log10) is nearly as large as the overall standard deviation (0.228). **The fingerprint varies almost as much within a section as it does between sections.** It does not cleanly separate the sections. It is tracking something that varies within the main body (the melody and the changing instrumentation), not the section texture alone. The main body has the lowest centroid (263 Hz) and rolloff (389 Hz) — the low voice/harmonium dominate — while the quiet intro has a higher centroid (425 Hz), because it has less low-frequency energy. This is a real observation about the arrangement, not a section marker.

**Test 3 — do the spectral shapes cluster?** K-means (k=4, deterministic, seed 0) on the normalised 64-bin shapes, 1,878 sounding windows. Cluster sizes 502, 564, 362, 450 (roughly balanced, no degenerate cluster). **Cluster purity (fraction in the dominant section): 59.9%.** The clusters do NOT cleanly align with the sections. Cluster 0 is 80% from the main steady section (mean centroid 189 Hz, flatness 0.032 — darkest, most tonal); cluster 1 is 59% from it (333 Hz, 0.070 — brightest and most noise-like); cluster 2 is 61% from it (226 Hz, 0.033); cluster 3 is only 38% from the quiet 29–75 s section (476 Hz, 0.047). The shapes DO cluster into 4 distinct groups — the fingerprint carries texture information finer than the sections — but the groups are blends, not sections and not instruments. I do not name them as instruments; without ground truth, any such name would be INFERRED, not measured.

**Test 4 — does flatness separate tonal from noisy?** Steady main body flatness 0.047, quiet intro 0.042. Almost the same. **Flatness does not separate the main body from the intro.** Both are tonal (low flatness). The flatness range (0.001–0.277) shows some windows are more noise-like, but the section means do not differ usefully. Flatness is not a strong discriminator here.

**Chart:** `kun-timbre-chart.png` was read and verified. It shows what the numbers say: the centroid and rolloff are noisy and vary a lot within the main body, not just between sections; the flatness is low overall with spikes. The fingerprint is a frame-to-frame texture signal, not a clean section marker.

## What this means

Timbre IS measurable on the mixture: the centroid is independent of the pitch (correlation 0.303), and the spectral shapes cluster into 4 distinct groups. But it does NOT identify instruments, and it does NOT align with the sections. The fingerprint is a texture signal, not an instrument label.

The framework's question is answered in the direction of separation first. To NAME instruments, the mixture must be separated, because the mixture's fingerprint is a blend: the 4 clusters are distinct blends, not single instruments, and they vary within the main body as the blend changes. A fingerprint on the mixture tells the tool the texture is changing; it does not tell the tool which instrument is playing.

The next step in Gap 3 is therefore Gap 4 (separation), not a finer fingerprint on the mixture. A finer fingerprint (e.g. MFCCs) would still be a fingerprint of the blend. Separation is the missing method.

## Handover (Modder v4, step 8)

- **Artifacts:** `workspace/your_files/kun-timbre-features.json` (centroid, flatness, rolloff, shape per window), `workspace/your_files/kun-timbre-chart.png`, this report.
- **Changed surface:** a new timbre features file exists. No file in the tool, no analysis JSON, and no threshold number was changed.
- **Use:** the timbre features are a prototype, not yet built into the tool. Building them in would need its own proposal, owner confirmation, and full verification.
- **Rollback:** delete the features file, the chart, and this report; the Kun analysis and the melody track stand.
- **Retest triggers:** if separation is built, compute the fingerprint on each separated source and test whether it identifies the instrument; if ground-truth instrument labels become available, measure the fingerprint's accuracy against them.
