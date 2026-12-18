# v7 fresh controls — STOP FAIL (no refit, no freeze, no seed)

Manifest `d727b19c40b0ac03fba5f0a9bf23e818c01d6693e50b6d74e2ea625185573265` owner-approved. Supply {'noise_like_no_stable_pitch': {'eligible_clips': 351, 'eligible_uploaders': 219}, 'sparse_events': {'eligible_clips': 62, 'eligible_uploaders': 45}, 'sustained_tonal_bed_pad': {'eligible_clips': 417, 'eligible_uploaders': 163, 'sources': {'FSD50K': 73, 'BSD35k-CS': 260, 'BSD10k': 84}}}. Bytes 899959329 -> 899959329 (cap 10605168000).

- sustained_tonal_bed_pad: transform verified 97/112, per-variant {'crop': 10, 'gain_minus12db': 16, 'gain_plus6db': 16, 'codec_mp3_64k': 16, 'lowpass': 16, 'quantize': 13, 'combined_crop_mp3_gain': 10}, within verified false 1/120, suspect 2/120, landmark-positive 3/120, pass=False
- noise_like_no_stable_pitch: transform verified 90/112, per-variant {'crop': 7, 'gain_minus12db': 16, 'gain_plus6db': 16, 'codec_mp3_64k': 16, 'lowpass': 16, 'quantize': 12, 'combined_crop_mp3_gain': 7}, within verified false 0/120, suspect 0/120, landmark-positive 0/120, pass=False
- sparse_events: transform verified 95/112, per-variant {'crop': 8, 'gain_minus12db': 16, 'gain_plus6db': 16, 'codec_mp3_64k': 16, 'lowpass': 16, 'quantize': 15, 'combined_crop_mp3_gain': 8}, within verified false 0/120, suspect 1/120, landmark-positive 1/120, pass=False
- cross verified false 0/768, suspect 7/768

Controls burned regardless. No threshold refit, no second fresh set without new card/hash/owner ruling. Pool NOT frozen, seed blocked.

## Selection / acquisition / compute record

- Metadata-first supply: pad 417 clips/163 uploaders, noise
  351/219, sparse 62/45. Licence CC0/CC-BY exact; clips+uploaders
  disjoint from v6 controls, diagnostic pool, burned; noise/sparse
  also disjoint capped+reserve tranches. Distinct uploaders across
  all 48 fresh controls. Duration 2-30 s; skips pad1/noise4/sparse8.
- Pad pool screen-pass supply disjoint from pool was only 3, so pad
  controls used the control-only sustained-tonal definition fixed in
  run_gate.py before acquisition (pad/drone/organ/choir +
  ambient/sustain/chord/drone/pad, bad-token exclusions, greedy
  shared-specific-token hard-negative ordering). This is a bound:
  pad controls are sustained-tonal material, not all pool-family
  screen-pass material.
- Cumulative GET bytes 839,285,989 -> 899,959,329 (fresh gate
  +60,673,340 B; cap 10,605,168,000 B). Report header bytes_start
  was reset on compute resume; this line is authoritative.
- Compute: first execution interrupted for runtime before any texture
  result; same acquired controls resumed with FFT/prefix-sum wave
  correlation, equivalence vs frozen verify PASS on 33 burned pairs.
  No threshold/design refit.

## Diagnosis (no refit)

Crop/combined are the failing variants in every texture
(pad 10/16, noise 7/16, sparse 8/16; quantize pad13/noise12/
sparse15). Gain/codec/lowpass are 16/16 everywhere. Crop weighted
medians sit at the 0.30 threshold (pad 0.400, noise 0.296, sparse
0.312) despite high wave/spec medians: excerpt identity is
waveform-evident but landmark-token votes do not survive crop frame
phase at the frozen weighted threshold. Pad within verified false
1/120 is a near-identical pair (landmark 0.792, weighted 0.724,
wave 0.978, spec 0.756) — metadata-distinct clips that are
waveform-near-identical, i.e. likely same recording/preset render;
verifier flagged identity, distinctness assumption failed. Pad
landmark-positive distinct pairs only 3/120 (<8) = UNDERPOWERED
hard-negative gate as well as FAIL.
