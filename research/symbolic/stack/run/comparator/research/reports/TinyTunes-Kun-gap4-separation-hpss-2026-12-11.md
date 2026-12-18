# TinyTunes — Gap 4: separation (harmonic-percussive, HPSS)

**Date:** 2026-12-11
**Owner order:** "Start Gap 4 (separation prototype)" — 2026-12-11 00:18:13.
**Built with:** Modder v4 (the default). Prototype only; the tool is untouched.
**Status:** The separation works. The harmonic component carries the tempo (91 BPM, same window as the original), the melody (62.8% agreement with the tracked melody), and nearly the original's band balance. The percussive component captures 88.7% of the original's onsets and is brighter. The reconstruction is exact (nothing is lost). The split is by time-frequency structure, not by instrument identity — a voice consonant leaks into the percussive part, a tabla resonance leaks into the harmonic part. That is expected and honest.

## Task card (Modder v4, step 1)

- **Target:** A separation prototype for Kun, in the workspace only.
- **Owner/permission evidence:** The owner's tap "Start Gap 4 (separation prototype)", 2026-12-11 00:18:13.
- **Domain:** audio / separation (a prototype).
- **Requested behavior:** Separate Kun into its sources so each can be heard and named on its own. The first prototype is harmonic-percussive separation: sustained tones (voice, harmonium) vs transients (tabla, claps).
- **Must remain unchanged:** The tool code, the Kun analysis (the input), the SOUL, the roadmap's gaps and order, the D1/D2 decisions, the melody track, the timbre features.
- **Risk level:** Low. Workspace prototype only. The tool is untouched. The outputs are two WAVs, two mp3s, two tool analyses, and this report.
- **Acceptance tests:** (1) Reconstruction is exact (harmonic + percussive = original). (2) The harmonic component carries the tempo and the melody. (3) The percussive component captures the onsets. (4) Listening: the owner can hear the voice/harmonium in the harmonic part and the tabla/claps in the percussive part.
- **Rollback artifact:** The Kun original audio and analysis, unchanged.

## Baseline (Modder v4, step 2)

Gap 3 timbre verdict (2026-12-11): timbre IS measurable on the mixture, but it does NOT identify instruments and does NOT align with the sections. The mixture's fingerprint is a blend. To NAME instruments, the mixture must be separated first. Gap 4 is separation, then lyrics. The roadmap's order is Gap 4 after Gap 3.

## Reconnaissance (Modder v4, step 3)

Input: Kun's decoded audio (`kun-original-16k.f32`, mono 16 kHz float32, 7,528,258 samples, 470.52 s). No ground-truth separated stems exist for Kun, so separation accuracy cannot be measured against ground truth (no SDR). Verification is by reconstruction exactness, tempo/onset/pitch agreement with the original, and listening.

## Thinking check (Modder v4, step 4) — the three ways, run before planning

### Meta-cognition

- **What am I assuming?** That harmonic = voice/harmonium and percussive = tabla/claps. But the voice has percussive consonants, and the tabla has harmonic resonances. The split is by time-frequency structure, not by instrument identity. Named: HPSS separates by structure; a consonant will leak into the percussive part, a tabla resonance into the harmonic part.
- **What am I assuming?** That the median filter lengths (17 frames, 17 bins) are appropriate for Kun. These are standard values (Fitzgerald 2010), but they are a starting point, not tuned to this music. Stated.
- **What information am I not receiving?** No ground-truth stems. So I cannot measure separation accuracy directly. Verification is by reconstruction, tempo/onset/pitch agreement, and listening.
- **What would change my mind?** If the percussive component did not capture the onsets, or the harmonic component did not carry the melody or the tempo, the separation would not be working.

### Paradoxical-cognitive

- **Two truths.** Separation must be clean (each source in one component) AND complete (nothing lost). Both are true. The mechanism is the soft mask: each time-frequency bin is split between harmonic and percussive by a Wiener mask, so the two masked STFTs sum back to the original exactly, but the split is soft — a bin can be partly harmonic and partly percussive. The paradox is resolved by the soft mask: it is not a hard assignment.
- **Two truths.** The harmonic component is tonal AND the voice has transients (consonants). Both are true. The consonants leak into the percussive component. That is expected and honest — the split is by structure, not by instrument.

### Asymmetry perspective

- **Time scale.** The STFT window is 2048 samples (128 ms). That is long for transients (a tabla hit is ~10–20 ms) but good for low frequencies (100 Hz needs ~10 ms per cycle; 128 ms gives ~13 cycles). The window is a compromise. The percussive separation will be smeared in time (a tabla hit spreads over the window). Named.
- **Phase.** The separation is computed on the magnitude spectrogram, but the phase is from the original. The two components share the original's phase (via the real-valued mask). They are not independent — they are correlated. The reconstruction is exact, but the components overlap. The energies therefore do not add up to the total (see verification).
- **Median filter directions.** The time-median enhances harmonic, the frequency-median enhances percussive. The two directions are different operations. Stated: 17 frames in time, 17 bins in frequency.

## Plan and implementation (Modder v4, steps 5-6)

**Method: harmonic-percussive separation (HPSS), Fitzgerald 2010** — the standard first separation method.

- **STFT:** Hann window 2048 samples (128 ms), hop 512 (32 ms), 16 kHz. The hop matches the tool's slice size (31.25 ms) closely. 1025 bins × 14,700 frames.
- **Harmonic enhancement:** median filter along TIME (17 frames). A sustained tone stays at the same frequency, so it survives a time median; a transient does not.
- **Percussive enhancement:** median filter along FREQUENCY (17 bins). A transient hits all frequencies at once, so it survives a frequency median; a sustained tone does not.
- **Soft masks (Wiener-style, power 2):** M_h = H² / (H² + P²), M_p = P² / (H² + P²), applied to the original complex STFT. The masks sum to 1, so the two masked STFTs sum back to the original exactly.
- **ISTFT:** overlap-add with window-sum normalisation. One defect caught and fixed: the STFT's last frame ends 322 samples (20 ms) before the input's last sample, so the ISTFT output was shorter than the input; the tail is now padded with zeros (the very end of the fade-out, essentially silent).

**Script:** `workspace/tinytunes-work/hpss_prototype.py` (numpy + scipy, workspace only).
**Outputs:** `workspace/your_files/kun-harmonic.wav` and `kun-percussive.wav` (IEEE float), `kun-harmonic.mp3` and `kun-percussive.mp3` (96 kbps, for listening), and the tool's own analysis of each (`kun-harmonic-tinytunes-analysis.json`, `kun-percussive-tinytunes-analysis.json`).

## Verification (Modder v4, step 7)

**Reconstruction — exact.** STFT reconstruction max error 5.86e-14 (the masks sum to 1). Time-domain relative RMS error 0.0000. Harmonic + percussive = the original. Nothing is lost.

**Energy split.** Harmonic 59.0%, percussive 17.7% (sum 76.6%). The sum is less than 100% because the two components are correlated — they share the original's phase — so the cross-term (2·Re(harmonic × conj(percussive))) makes up the remaining 23.4%. This is normal for Wiener-mask HPSS. The harmonic component has most of the energy, which fits a song dominated by voice and harmonium.

| Measure | Original | Harmonic | Percussive |
|---|---:|---:|---:|
| Tempo | 91 BPM [10, 70] | **91 BPM [10, 70]** | None (honestly unknown) |
| Onsets | 477 | 473 | **758** |
| Sections | 7 | 9 | 5 |
| Avg RMS | −16.58 dB | −20.19 dB | −27.07 dB |
| Peak RMS | −7.74 dB | −9.92 dB | −13.09 dB |
| Dynamic range | 21.56 dB | 22.53 dB | 32.12 dB |
| Bands b/m/t | 0.371/0.573/0.051 | **0.386/0.575/0.034** | 0.327/0.540/0.116 |
| Self-check | True | True | True |

**Harmonic component — carries the tempo and the melody.** Tempo 91 BPM, the same window [10.0, 70.0] as the original. Onsets 473 (vs 477). Bands 0.386/0.575/0.034, nearly the original's 0.371/0.573/0.051 (slightly less treble). Sections 9 (vs 7) — it splits two boundaries differently, but the shape is close. Pitch: the autocorrelation pitch on the harmonic audio agrees with the tracked melody within 1 semitone in **62.8%** of frames (median difference 0.47 semitones, 9,360/9,409 frames measured). That is lower than the 83.6% YIN-autocorrelation agreement, but it is a majority, and the median difference is less than half a semitone. The harmonic component retains the melody, but not perfectly — some of the voice's fundamental is lost where it was masked as percussive (consonants, breath), and the HPSS filtering itself changes the spectrum the pitch estimator sees.

**Percussive component — carries the onsets.** Onsets 758 (vs original 477) — many more, because it is full of transients. **It captures 88.7% of the original's onsets** (423/477 within 0.25 s). Only 56.9% of its own beats match an original beat (431/758) — the rest are extra onsets (tabla subdivisions, consonants, and transients the original's onset detector did not count). Tempo is honestly unknown (None) — with 758 onsets it cannot find a consistent tempo, which is correct for a transient-rich signal. Bands 0.327/0.540/0.116 — more treble (0.116 vs 0.051), because transients have high-frequency content. That fits.

**Onset coverage.** The harmonic component captures 75.1% of the original's onsets (358/477); the percussive component captures 88.7% (423/477). Together they cover the onsets, with overlap. The percussive component is the onset carrier.

**Listening.** Both mp3s are attached. The owner can hear whether the voice and harmonium are in the harmonic part and the tabla and claps are in the percussive part. No listening verdict has been given yet — that is the owner's ear, and it is the verification that matters most for this prototype.

## What this means

The separation works as a first prototype. The harmonic component is the song's tonal body (tempo, melody, nearly the original's band balance). The percussive component is the attacks (88.7% of the onsets, brighter, more onsets). The reconstruction is exact. This unlocks the timbre work: the fingerprint can now be taken on each separated source instead of on the blend. It also unlocks lyrics: the harmonic component (voice, without the tabla) is a cleaner input for hearing words than the mixture.

The limits are honest. The split is by structure, not by instrument: consonants leak into the percussive part, tabla resonances leak into the harmonic part. The harmonic component's pitch agreement (62.8%) is lower than the original's, so the melody is retained but not perfectly. A finer separation (e.g. NMF, or a source-specific model) would be needed to isolate a single instrument cleanly. That is the next step if the owner wants it, after hearing these two parts.

## Handover (Modder v4, step 8)

- **Artifacts:** `workspace/your_files/kun-harmonic.wav`, `kun-percussive.wav`, `kun-harmonic.mp3`, `kun-percussive.mp3`, `kun-harmonic-tinytunes-analysis.json`, `kun-percussive-tinytunes-analysis.json`, this report.
- **Changed surface:** two new separated audio files exist. No file in the tool, no analysis JSON, and no threshold number was changed.
- **Use:** the separated audios are prototypes for listening and for the next steps (timbre on separated sources, lyrics on the harmonic part). They are not yet built into the tool.
- **Rollback:** delete the WAVs, mp3s, analyses, and this report; the Kun original and analysis stand.
- **Retest triggers:** if the owner hears the wrong content in either part (e.g. voice in the percussive part, tabla in the harmonic part), that names where the split leaks; if a finer separation (NMF or a source model) is built, compare its onset capture and pitch agreement against these numbers.
