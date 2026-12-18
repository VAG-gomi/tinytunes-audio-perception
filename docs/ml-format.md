# TinyTunes ML format v3 (.ttml)

Root law (owner, 2026-12-13): if audio cannot be created
without TinyTunes, it is not a virtual ear for AI. This spec
is complete enough to write a decoder with no TinyTunes code.
`research/tools/ml_spec_decoder.py` is that independent decoder
(it also reads v1/v2 files; see historical rule below).

v3 (confidence/proof stage 2): construction tensors are
unchanged from v2.  Confidence becomes fixed-8 + unknown mask
(below), proof metadata gains `tensor_proof_details_json` and
`proof_state_schema=tinytunes.proof-state/v2`.

v2 (v0.28.1.0 fixes job 3, 2026-12-14): size-knee sweep —
neighbours are the big lever. Top-16 peaks plus neighbour-bin
ratios replaced top-32 peaks at the same byte size and raised
Kun reconstruction SNR 5.85 -> 11.64 dB (picture 0.9800);
residual bands 48 -> 24 (measured -0.02 dB, ~4.0 KiB/s
smaller; band edges are a formula in the band count, so the
spec stays clean). See `docs/size-knee.md`.

## Container: safetensors-compatible

8-byte little-endian uint64 header length, UTF-8 JSON header,
then tensor payload. Header maps tensor name to
`{dtype, shape, data_offsets:[start,end]}` (offsets relative
to payload start) plus `__metadata__` string map. Dtypes:
F32, F16, I64, I16, I8, U8, little-endian, row-major.
Readable by safetensors/numpy/torch, or by hand from this
paragraph.

## Metadata

`format=tinytunes-ml/v3 safetensors-compatible, sample_rate=
44100, frame=2048, hop=512, top_k=16, residual_bands=24,
channels=2, duration_sec, construction_frames, amp_db_min=-80,
amp_db_max=0, neighbour_scale=64,
neighbour_order=left_re,left_im,right_re,right_im,
naming_vocab_json, confidence_names_json,
source_schema_version, proof_state_schema,
confidence_mask_state, naming_run, naming_content_unknown,
historical_v1, quantization_discards, judgement`, plus
proof-state keys (below).

## Description tensors (ML features/labels)

- `picture_db` F16 [windows,64], `picture_frequencies_hz` F32 [64]
- `melody_pitch_hz` F32 [frames], 0 = no pitch. Semantics:
  line-following tracked pitch (see README melody); contested
  rival-line frames are in the analysis JSON `melody.contested`,
  not yet a tensor.
- `timeline` F32 [windows,4] rms_db,bass,mid,treble
- `naming_label_ids` I64 [windows], vocab in metadata JSON
- `confidence` F32 [8], fixed order in `confidence_names_json`:
  loudness_bands, tempo, melody_pitch, sections,
  separation_timbre_peakiness, picture, stereo_space, naming
- `confidence_unknown_mask` F32 [8], same order, values in
  {0,1}.  Mask 1 exactly where JSON confidence was null
  (absent evidence) or naming did not run; the paired value
  is 0.0.  Mask 0 with value 0.0 is a measured 0.0.  NaN and
  sentinel values are forbidden.  `naming_run=false`
  distinguishes naming-not-run (mask 1) from naming-ran with
  UNKNOWN confidence (mask 1, `naming_run=true`);
  `naming_content_unknown=true` records a null
  `content_confidence` beside a numeric gate confidence.
  Absent-evidence tensor values elsewhere (melody 0 Hz on
  silence, stereo 0.0 silent windows) have no value-absence
  encoding in v3: that is an explicit bound, not a claim
  that 0 was measured content.
- `stereo` F32 [windows,4] balance,correlation,width,centroid
- `fingerprint_harmonics` F32 [10]

## Construction tensors

Per frame (hop 512, frame 2048, Hann) and channel, the top-16
spectral peaks (local maxima, bins 2..1022) by magnitude:

- `partial_bin` I16 [frames,2,16]: FFT bin, -1 = padding,
  ascending bin order
- `partial_amp_q` U8 same shape: amplitude dB =
  amp_db_min + q/255*(amp_db_max-amp_db_min); amp=10^(dB/20).
  Amp is the peak magnitude normalised as |X[bin]|*2/window_sum.
- `partial_phase_q` U8: phase = q/255*2pi - pi
- `partial_neigh_q` I8 [frames,2,16,4]: complex ratios of the
  neighbouring bins to the peak bin, order
  left_re,left_im,right_re,right_im, each
  q = clamp(round(ratio_part*64), -127, 127) (round half to
  even). Dequantized ratio = (q_re + i*q_im)/64. Neighbour
  spectrum value = peak spectrum value * ratio. Padding
  partials have all-zero neighbours.
- `residual_band_q` U8 [frames,2,24]: band RMS dB, same
  dequantization as amp. Residual is every bin not within 1
  of a partial bin. Band edges are log-spaced frequencies
  edge[i]=30*(20000/30)^(i/24) Hz for i=0..24; a bin's band
  is the largest i<24 with bin*44100/2048 >= edge[i+1], else 0
  (equivalently walk edges in order). Band RMS is over the
  residual bins in the band, magnitudes normalised as amp.

## Reconstruction algorithm (normative)

Per frame/channel: zero spectrum size 2048, Hann window
w[i]=0.5-0.5*cos(2pi*i/2047), window_sum = sum(w).

1. Peak values: for each partial with bin>=0,
   value = amp * window_sum/2 * exp(i*phase).
2. Neighbours first, in partial order k=0..15: set
   spectrum[bin-1] = peak_value * left_ratio and
   spectrum[bin+1] = peak_value * right_ratio, with conjugate
   mirrors at 2048-(bin-1) and 2048-(bin+1). Later partials
   overwrite earlier neighbours.
3. Peaks overwrite neighbours: spectrum[bin] = peak value,
   conjugate at 2048-bin.
4. Residual: for bins 1..1023 not within 1 of a partial bin,
   deterministic noise: LCG state starts 12345+channel, per
   bin in order (state advances for every bin 1..1023,
   including kept bins) state=(1103515245*state+12345)
   mod 2^31, u=state/2^31, phase=2pi*u, magnitude =
   band_rms * sqrt(band_bin_count) * (window_sum/2) /
   sqrt(1024) * 2, where band_bin_count counts all bins
   0..1024 in the band. Set spectrum, conjugate mirror.
5. Inverse FFT (1/2048 scaling), multiply Hann window,
   overlap-add at hop 512, divide by the squared-window
   envelope (sum over frames of w[i]^2 at each sample; the
   window is applied at analysis and synthesis, so the
   envelope is w^2, not w) where envelope >0.2 else 0. Trim
   to duration_sec*44100 samples. Output stereo float WAV.
   (Envelope corrected in job 3: the v1 spec's window-sum/2
   envelope scaled rebuilds ~1.5x and masked the neighbour
   gain; measured Kun segment v1 6.75 dB, v2 same-size
   16.12 dB, v2 shipped 16.03 dB — docs/size-knee.md.)

Quantization discards: 8-bit log amplitude, 8-bit phase,
top-16 peaks/frame/channel, neighbour ratios I8 scale 64
(clamped at |ratio| ~1.98), 24 residual bands, residual fine
spectrum/phase replaced by seeded noise. Rebuild is
construction/enhancement, not waveform identity. Owner ear
is the final bar.

## Proof state (v0.28.1.0 audit M3; stage-2 taxonomy)

Every label/name/confidence carries proof state so ML
consumers cannot trust unproven labels as ground truth.
Metadata keys: `label_proof_state` (naming: `tuned-on-known`,
texture-only, blind test owed), `label_proof_detail`,
`confidence_calibration`, `confidence_proof_detail`,
`tensor_proof_states_json`, `tensor_proof_details_json`
(per-tensor method detail, length-capped), `proof_state_law`,
`proof_state_schema=tinytunes.proof-state/v2`.  States:
`measured` (deterministic transform, no selection),
`estimated` (algorithmic/selection-dependent: melody,
fingerprint, partial_* including `partial_neigh_q`, residual,
stereo), `tuned-on-known`, `calibrated-on-fixtures`,
`uncalibrated`, `unknown` (absent evidence; null confidence),
`blind-tested` (reserved).  Enum-validating consumers may
break on the new states; that breakage is stated, not safe.
A strict consumer must refuse or downweight labels whose
proof state is not `blind-tested`.  JSON naming and
confidence fields carry the same `proof_state`; null
confidence carries `level=unknown`, `proof_state=unknown`.

## Historical v1/v2 files

Old JSON (`tinytunes.audio-perception/v1`) and old .ttml
(ML v1/v2, no mask tensor) remain readable as historical:
`confidence_mask_state=unknown-historical-v1`, stored numeric
confidence preserved, no mask invented, never reinterpreted
as v2 honest UNKNOWN.  Exporting a v1 analysis writes ML v2
historical form; exporting v2 writes ML v3 fixed-8 + mask.
