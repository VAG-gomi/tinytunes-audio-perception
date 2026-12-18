# Symbolic v2 fresh-scene generator spec (stage 0)

**Status:** SPEC ONLY. No fixture generated, no draw, no seed chosen.
**Manifest:** `MANIFEST.json` (hash reported in STAGE0-REPORT.md).
**Design:** `../BIBLE-v2-DESIGN.md` SHA-256 `3471e0c3…`, §7.

## Common rules

- Sample rate 44100 Hz, mono, float WAV. Durations per slot
  `[6, 8, 10, 12]` s, identical both halves; slot k = shape k at
  duration k. Only the mechanism-dimension value is drawn from the
  half's range (manifest); secondary parameters below are drawn from
  the same ranges in both halves.
- Seed derivation: `sha256(manifest_sha256 || owner_seed || family ||
  half || slot || draw_index)`. Owner seed only after manifest hash
  approved. No seed = no draw. No redraw ever.
- Peak normalisation to −6 dBFS event peak, except bed levels stated
  absolute (families 5, 6) which are set in dBFS before event gain and
  never normalised away — bed kind is the mechanism under test (L6).
- Exclusion only pre-registered technical criteria (manifest);
  replacement = next draw same slot; second exclusion = miss.
- Ground truth by construction: scene composition (sources, bed kind,
  independence, trajectory, exciter) recorded per fixture in a sealed
  truth file, hashed before scoring each stage.
- Weighted comparator runs on identical files; its label is mapped to
  story names for residue accounting only: voice-like/voice-range →
  same; percussive → percussive; sparse → sparse-events (it has no
  sparse-padded story — that absence is part of what is measured);
  noise → noise-bed; bass → bass-body; layered → layered; pad →
  sustained-pad; hf tonal/noise → hf-tonal/hf-noise; mixed → mixed-unknown.
  Machine-cycle, swept-tonal, stepped-hybrid have no weighted label;
  weighted texture credit on families 3/8/10 uses the acceptable set
  below, stated now, not after results.

## Acceptable texture sets (both systems, pre-stated)

Exact expected story, plus: family 3 {bass-body, noise-bed} for
weighted only; family 8 {sustained-pad, hf-tonal} weighted only;
family 10 {percussive, swept-tonal} both; family 7 {layered} both
(bed + events is two causes; noise-bed expected, layered acceptable);
family 11 {bass-body} weighted only. Symbolic texture credit is exact
expected story except families 7 and 10 as stated. Forbidden-target
and legal-neighbour bars use manifest story lists, not these sets.

## Family recipes (secondary ranges, both halves)

1. **bark_like_breath_events** — pitched breath bursts, f0 320–650 Hz,
   formant pair fixed per burst, breath noise −18…−12 dB rel, burst
   duration = mechanism, gap 0.4–1.2 s, room tone −52 dBFS.
2. **true_layered_voice_bed** — voice-like phrases (f0 110–260 Hz,
   formant excursion 1.3–1.6, phrase gaps 0.3–0.8 s) over independent
   bed/machine at mechanism level; bed onset/envelope independent of
   phrases by construction.
3. **stable_machine_hum** — f0 90–180 Hz harmonic stack, formants
   static, pitch jitter std = mechanism, no phrase gaps, cycle pulse
   shapes per roster.
4. **true_voice_phrase** — f0 100–300 Hz, formant excursion =
   mechanism, phrase length 0.8–2.0 s, breath gaps 0.25–0.6 s,
   breath noise −24…−16 dB rel.
5. **padded_sparse_events** — isolated events (click/tone/pop/bass hit
   per roster) in digital silence (exact zeros), padding fraction =
   mechanism, event peak −6 dBFS.
6. **true_sparse_room_tone** — same event roster over filtered-noise
   room tone at mechanism level dBFS, bed continuous under events.
7. **event_bed_plus_events** — continuous event bed (rain/frying/
   traffic/wind spectrum per roster) at mechanism level rel, plus
   discrete events 6–14 dB above bed.
8. **core_band_chirp_sweep** — harmonic chirp, centre 900–2400 Hz,
   extent = mechanism octaves, sweep period 1.5–4 s, smooth envelope,
   no strike attacks.
9. **true_percussive_train** — hits at mechanism rate, pitched
   (f0 150–400 Hz decaying) or unpitched per roster, decay 0.08–0.35 s.
10. **stepped_excitation_hybrid** — tone stepping in 100–400 cent
    steps at mechanism rate, each step re-struck (attack envelope),
    f0 base 200–600 Hz.
11. **motor_cycle_jitter** — rotational pulse train, base rate
    8–30 Hz, cycle jitter = mechanism %, harmonic body 60–160 Hz.
12. **sustained_pad_sweep** — harmonic pad f0 110–330 Hz, sweep rate =
    mechanism cents/s, formants static, slow swell, no events.
13. **bass_repeater_single_cause** — single bass body f0 = mechanism,
    pulse repetition 1–4 /s from same exciter, one envelope.
14. **two_independent_pitched_bodies** — two pitched trains/phrases,
    rate ratio = mechanism, independent onsets/envelopes/stops,
    f0s separated ≥ 5 semitones.
15. **noise_bed_no_events** — continuous filtered noise, centroid =
    mechanism, level modulation < 2 dB, no discrete events.
16. **hf_tonal_noise_pair** — centre = mechanism Hz; tonal slots
    harmonic tone/sweep, noise slots band noise, both continuous.

## Stage gates (design §7.3, binding)

Stage 1: sweep 64 generated; symbolic + weighted on identical sweep;
confidence calibration fitted on sweep only, frozen, hashed; probe
verdict to owner. Rule/anchor/cost change after sweep = new bible
version, new manifest, new seed; sweep burned.
Stage 2: holdout 64 generated and scored exactly once. No tuning
after. Predictions/forbidden/residue/confidence sealed by hash before
truth comparison within each stage.
