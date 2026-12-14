# TinyTunes ML format v1 (.ttml)

Root law (owner, 2026-12-13): if audio cannot be created
without TinyTunes, it is not a virtual ear for AI. This spec
is complete enough to write a decoder with no TinyTunes code.

## Container: safetensors-compatible

8-byte little-endian uint64 header length, UTF-8 JSON header,
then tensor payload. Header maps tensor name to
`{dtype, shape, data_offsets:[start,end]}` (offsets relative
to payload start) plus `__metadata__` string map. Dtypes:
F32, F16, I64, I16, U8, little-endian, row-major. Readable by
safetensors/numpy/torch, or by hand from this paragraph.

## Metadata

`sample_rate=44100, frame=2048, hop=512, top_k=32,
residual_bands=48, channels=2, duration_sec, amp_db_min=-80,
amp_db_max=0, naming_vocab_json, confidence_names_json,
quantization_discards, judgement`.

## Description tensors (ML features/labels)

- `picture_db` F16 [windows,64], `picture_frequencies_hz` F32 [64]
- `melody_pitch_hz` F32 [frames], 0 = no pitch
- `timeline` F32 [windows,4] rms_db,bass,mid,treble
- `naming_label_ids` I64 [windows], vocab in metadata JSON
- `confidence` F32 [fields], names in metadata JSON
- `stereo` F32 [windows,4] balance,correlation,width,centroid
- `fingerprint_harmonics` F32 [10]

## Construction tensors

- `partial_bin` I16 [frames,2,32]: FFT bin, -1 = padding
- `partial_amp_q` U8 same shape: amplitude dB =
  amp_db_min + q/255*(amp_db_max-amp_db_min); amp=10^(dB/20)
- `partial_phase_q` U8: phase = q/255*2pi - pi
- `residual_band_q` U8 [frames,2,48]: band RMS dB, same
  dequantization. Band edges are log-spaced frequencies
  edge[i]=30*(20000/30)^(i/48) Hz for i=0..48; a bin's band
  is the largest i<48 with bin*44100/2048 >= edge[i+1], else 0
  (equivalently walk edges in order).

## Reconstruction algorithm (normative)

Per frame/channel: zero spectrum size 2048. For each partial
with bin>=0: value = amp * (sum of Hann window)/2 *
exp(i*phase) at bin, conjugate at 2048-bin. Residual: for
bins 1..1023 not within 1 of a partial bin, deterministic
noise: LCG state starts 12345+channel, per bin in order
state=(1103515245*state+12345) mod 2^31, u=state/2^31,
phase=2pi*u, magnitude = band_rms * sqrt(band_bin_count) *
(window_sum/2) / sqrt(1024) * 2. Set spectrum, conjugate
mirror. Inverse FFT, multiply Hann window
w[i]=0.5-0.5*cos(2pi*i/2047), overlap-add at hop 512,
divide by window-sum envelope/2 (frame/(2*hop)) where envelope >0.2 else 0. Trim to
duration_sec*44100 samples. Output stereo float WAV.

Quantization discards: 8-bit log amplitude, 8-bit phase,
top-32 peaks/frame/channel, 48 residual bands. Rebuild is
construction/enhancement, not waveform identity. Owner ear
is the final bar.

## Proof state (v0.28.1.0, audit M3)

Every label/name/confidence carries proof state so ML
consumers cannot trust unproven labels as ground truth.
Metadata keys: `label_proof_state` (naming: `tuned-on-known`,
texture-only, blind test owed), `label_proof_detail`,
`confidence_calibration` (`calibrated-on-fixtures` synthetic known-truth,
not measured probability), `confidence_proof_detail`,
`tensor_proof_states_json` (per-tensor: measured /
tuned-on-known / calibrated-on-fixtures / blind-tested),
`proof_state_law`. A strict consumer must refuse or downweight
labels whose proof state is not `blind-tested`. JSON naming
and confidence fields carry the same `proof_state`.
