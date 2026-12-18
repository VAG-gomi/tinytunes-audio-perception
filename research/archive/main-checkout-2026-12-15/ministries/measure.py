"""Shared measurement ministry (corpus-blind fix v2, A7).

One measurement pass consumed by both naming and evidence:
spectral/envelope/pitch features plus the Rust-parity voice
terms (pitch, formant, movement, syllabic envelope, breath,
richness -- melody terms excluded by design, A5). Extracted
from naming.py so naming can consume voice evidence without
a circular import through evidence.py. Pure Python.
"""
from __future__ import annotations

import heapq
import math
import statistics
from operator import mul

from ministries.split import _fft

NAMING_SR = 44100
FRAME = 4096
HOP = 2048
TOP_K = 128
# Audibility gate (bug hunt B4/B5, 2026-12-14): naming must
# not name what cannot be heard as if it were sounding.
# Peak at/below -60 dBFS (the tool's silence threshold) is
# silence/below-gate, however tonal its shape; power mostly
# above 16 kHz is ultrasonic content, not an audible sound;
# a constant offset is DC, not noise. Bounds are stated in
# the evidence, and what sits under the gate stays UNKNOWN.
AUDIBILITY_PEAK_DB = -60.0
ULTRASONIC_HZ = 16000
ULTRASONIC_SHARE = 0.9
DC_SHARE = 0.99
DC_MIN_OFFSET = 1e-3
# Core bound (glitch hunt G3, 2026-12-14): naming hears
# 44.1 kHz, the core hears mono 16 kHz (Nyquist 8 kHz). A
# 12 kHz tone's autocorrelation pitch (324 Hz, conf 0.97)
# named it "voice-like range" while the core measured only
# alias/discarded residue (-105 dB). When most power sits
# above the core Nyquist, or the centroid does, no
# voice-like/layered name may fire; the bound is surfaced
# as core_bound instead of feeding alias evidence onward.
CORE_NYQUIST_HZ = 8000
ABOVE_CORE_SHARE = 0.5
# Too-short bound (B7, 2026-12-14): below one FFT frame
# (4096 samples, ~0.093 s) naming has no spectral frame at
# all; a 0.01 s tone fell through to "noise-like". Such
# input is explicit too-short, content UNKNOWN (empty input
# still reads silence via the peak gate first).
NAMING_MIN_SEC = FRAME / NAMING_SR
# Quiet bound (G5, 2026-12-14): core band shares are
# zeroed at RMS <= -60 dB, but naming's peak gate let a
# tone at RMS -61 dB / peak -58 dB be named tonal while
# its bands read 0.0. Sound at/below -60 dB RMS is below
# the gate like silence, except sparse loud peaks
# (crest > 15, the sparse-events rule), which are events
# in silence and still named as such.
QUIET_RMS_DB = -60.0
QUIET_MAX_CREST = 15.0
# Duty-cycle bound (blind pilot fix, 2026-12-14): crest factor
# measures peak-vs-average, not sparseness. Rain on tin and
# frying fish tripped the sparse rule at 0.9 confidence because
# poppy continuous noise has high crest over a sounding bed.
# quiet_fraction = share of 10 ms envelope frames whose RMS is
# below -50 dBFS; bed_level_db = 10th-percentile envelope RMS
# in dBFS (floored at the tool's -140 dB silence floor). True
# sparse events sit in actual quiet between events (high
# quiet_fraction); eventful noise does not (pilot rain/frying
# measured 0.014/0.015). Sparse naming requires both.
QUIET_ENV_DB = -50.0
SPARSE_MIN_QUIET_FRACTION = 0.5
# B12 performance (2026-12-14, measured): naming_features on
# 10 s took ~5.5 s; profile: _fft 75% (frame FFTs 4096 +
# pitch autocorrelation FFTs 16384), the rest per-bin/per-
# sample Python loops. Optimisations below keep the same
# arithmetic and rounded features (regression-compared):
# pitch FFT 16384 -> 8192 (lags searched are 55..734 and
# 8192-4410=3782 > 734, so circular wrap cannot reach a
# searched lag; autocorrelation values are the same),
# precomputed window/frequency/band-bin tables, C-speed
# sum/map slice reductions instead of per-bin loops, and
# nlargest(TOP_K) instead of sorting every peak. Bound
# that remains: pure-Python FFT per 2048-hop frame plus
# whole-file + timeline double computation in
# naming_audio_file; Rust naming is the fast path.
_WINDOW = [0.5 - 0.5 * math.cos(2 * math.pi * i / (FRAME - 1))
           for i in range(FRAME)]
_BINS = FRAME // 2 + 1
_BIN_FREQS = [b * NAMING_SR / FRAME for b in range(_BINS)]


def _bin_range(lo_hz: float, hi_hz: float) -> tuple[int, int]:
    lo = next(b for b in range(_BINS) if _BIN_FREQS[b] >= lo_hz)
    hi = next((b for b in range(lo, _BINS)
               if _BIN_FREQS[b] >= hi_hz), _BINS)
    return lo, hi


_BASS_BINS = _bin_range(20, 250)
_MID_BINS = _bin_range(250, 4000)
_TREBLE_BINS = _bin_range(4000, 18000)
_ULTRASONIC_BIN = _bin_range(ULTRASONIC_HZ, NAMING_SR)[0]
_ABOVE_CORE_BIN = _bin_range(CORE_NYQUIST_HZ, NAMING_SR)[0]
_HF_BINS = _bin_range(4000, CORE_NYQUIST_HZ)


def _clamp01(x: float) -> float:
    return max(0.0, min(1.0, x))



def naming_features(samples: list[float]) -> dict:
    # Defence in depth (B2/B8): decoder sanitises, but a
    # direct caller must not crash pstdev or read 600 dB.
    # B12: C-speed clean check (sum catches NaN/Inf, min/max
    # catch magnitude) instead of a per-sample generator.
    sample_sum = sum(samples)
    if samples and not (math.isfinite(sample_sum)
                        and -4.0 <= min(samples)
                        and max(samples) <= 4.0):
        samples = [0.0 if not math.isfinite(v)
                   else max(-4.0, min(4.0, v)) for v in samples]
        sample_sum = sum(samples)
    window = _WINDOW
    bins = _BINS
    band_power = {"bass": 0.0, "mid": 0.0, "treble": 0.0}
    ultrasonic_power = 0.0
    above_core_power = 0.0
    total_power = 0.0
    keep_power = 0.0
    centroid_num = 0.0
    hf_power = 0.0
    spectrum = [0.0] * bins
    flatness_values = []
    starts = list(range(0, max(0, len(samples) - FRAME + 1), HOP))
    for s in starts:
        spec = _fft([complex(v * w, 0.0) for v, w in
                     zip(samples[s:s + FRAME], window)])
        mag = list(map(abs, spec[:bins]))
        power = list(map(mul, mag, mag))
        total_power += sum(power)
        centroid_num += sum(map(mul, power, _BIN_FREQS))
        ultrasonic_power += sum(power[_ULTRASONIC_BIN:])
        above_core_power += sum(power[_ABOVE_CORE_BIN:])
        band_power["bass"] += sum(power[slice(*_BASS_BINS)])
        band_power["mid"] += sum(power[slice(*_MID_BINS)])
        band_power["treble"] += sum(power[slice(*_TREBLE_BINS)])
        hf_power += sum(power[slice(*_HF_BINS)])
        spectrum = list(map(float.__add__, spectrum, power))
        peaks = [b for b in range(4, bins - 1)
                 if mag[b] > mag[b - 1] and mag[b] >= mag[b + 1]]
        keep: set[int] = set()
        for b in heapq.nlargest(TOP_K, peaks, key=mag.__getitem__):
            keep.add(b)
            if b > 0:
                keep.add(b - 1)
            if b < bins - 1:
                keep.add(b + 1)
        keep_power += sum(power[b] for b in sorted(keep))
        mean_mag = sum(mag) / bins
        if mean_mag > 0:
            geo = math.exp(
                sum(map(math.log, [m + 1e-12 for m in mag])) / bins)
            flatness_values.append(geo / mean_mag)
    bands = {k: round(v / total_power, 3) if total_power else 0.0
             for k, v in band_power.items()}
    partial_frac = keep_power / total_power if total_power else 0.0
    # Envelope / onsets / crest.
    w = 441
    env = []
    for s in range(0, len(samples) - w + 1, w):
        seg = samples[s:s + w]
        env.append(math.sqrt(sum(map(mul, seg, seg)) / w + 1e-18))
    env_mean = statistics.mean(env) if env else 0.0
    env_cv = (statistics.pstdev(env) / env_mean) if env_mean else 0.0
    # Duty cycle: how much of the time is actually quiet, and
    # how loud the bed under the events is (see QUIET_ENV_DB).
    quiet_thr = 10 ** (QUIET_ENV_DB / 20.0)
    quiet_fraction = (sum(1 for e in env if e < quiet_thr)
                      / len(env)) if env else 0.0
    if env:
        env_sorted = sorted(env)
        bed = env_sorted[min(len(env_sorted) - 1,
                             int(0.10 * len(env_sorted)))]
        bed_level_db = max(-140.0, 20.0 * math.log10(max(bed, 1e-9)))
    else:
        bed_level_db = -140.0
    # Sparseness relative to the sound (corpus-blind fix v2,
    # mechanism 5): quiet inside the active span, and quiet
    # below a floor relative to the loudest envelope frame,
    # so clip padding alone cannot read as sparse texture.
    loud_idx = [i for i, e in enumerate(env) if e >= quiet_thr]
    if loud_idx:
        span = env[loud_idx[0]:loud_idx[-1] + 1]
        active_quiet_fraction = (
            sum(1 for e in span if e < quiet_thr) / len(span))
    else:
        active_quiet_fraction = quiet_fraction
    env_peak = max(env) if env else 0.0
    rel_thr = max(quiet_thr, env_peak * 10 ** (-40.0 / 20.0))
    relative_quiet_fraction = (
        sum(1 for e in env if e < rel_thr) / len(env)) if env else 0.0
    jumps = [math.log(env[i + 1] + 1e-9) - math.log(env[i] + 1e-9)
             for i in range(len(env) - 1)]
    # Syllabic modulation share: envelope-spectrum power in
    # 2-8 Hz over 0.5-20 Hz (audit candidate; clapping/call
    # articulation vs steady beds). Envelope is 100 Hz sampled.
    syllabic_share = 0.0
    if len(env) >= 64:
        env_ds = env
        while len(env_ds) > 8192:
            env_ds = [(env_ds[i] + env_ds[i + 1]) / 2
                      for i in range(0, len(env_ds) - 1, 2)]
        rate = 100.0 * len(env_ds) / len(env)
        mean_e = statistics.mean(env_ds)
        n_fft = 1
        while n_fft < len(env_ds):
            n_fft *= 2
        spec = _fft([complex((v - mean_e) * (0.5 - 0.5 * math.cos(
            2 * math.pi * i / max(1, len(env_ds) - 1))), 0.0)
            for i, v in enumerate(env_ds)]
            + [0j] * (n_fft - len(env_ds)))
        band = total_band = 0.0
        for b in range(1, n_fft // 2):
            freq = b * rate / n_fft
            power = spec[b].real ** 2 + spec[b].imag ** 2
            if 0.5 <= freq <= 20:
                total_band += power
                if 2 <= freq <= 8:
                    band += power
        syllabic_share = band / total_band if total_band else 0.0
    duration = len(samples) / NAMING_SR
    onset_times = [(i + 1) * w / NAMING_SR
                   for i, j in enumerate(jumps) if j > 0.5]
    onset_rate = len(onset_times) / duration if duration else 0.0
    # Onset regularity: 1 - CV of inter-onset intervals.
    # Rotor/clock/train pulses are regular; noise pops and
    # claps are not. Fewer than 3 onsets: no regularity claim.
    if len(onset_times) >= 3:
        intervals = [b - a for a, b in zip(onset_times, onset_times[1:])]
        mean_iv = statistics.mean(intervals)
        onset_regularity = (max(0.0, 1.0 - statistics.pstdev(intervals)
                                / mean_iv) if mean_iv else 0.0)
    else:
        onset_regularity = 0.0
    rms = (math.sqrt(sum(map(mul, samples, samples)) / len(samples))
           if samples else 0.0)
    peak = max(map(abs, samples), default=0.0)
    crest = peak / (rms + 1e-12)
    # Level / DC evidence for the audibility gate (B4/B5).
    dc_offset = sample_sum / len(samples) if samples else 0.0
    mean_sq = rms * rms
    dc_share = (dc_offset * dc_offset / mean_sq) if mean_sq else 0.0
    rms_db = 20.0 * math.log10(max(rms, 1e-7))
    peak_db = 20.0 * math.log10(max(peak, 1e-7))
    # Pitch by FFT autocorrelation every 0.25 s, 60-800 Hz.
    pitches, confs = [], []
    pitch_bins = []  # (bin_index, conf) per attempted 0.25 s bin
    pf, ph = 4410, 11025
    # B12: 8192 suffices (see table note above); was 16384.
    fft_size = 8192
    for s in range(0, max(0, len(samples) - pf), ph):
        seg = samples[s:s + pf]
        seg_rms = math.sqrt(sum(map(mul, seg, seg)) / pf)
        # Attempted = audible pitch frame (RMS >= -50 dBFS,
        # the quiet threshold; stage-0 audit definition).
        if seg_rms < quiet_thr:
            continue
        bin_idx = s // ph
        mean = sum(seg) / pf
        spec = _fft([complex(v - mean, 0.0) for v in seg]
                    + [0j] * (fft_size - pf))
        ac = _fft([complex(v.real * v.real + v.imag * v.imag, 0.0)
                   for v in spec], invert=True)
        lo, hi = NAMING_SR // 800, NAMING_SR // 60
        lag = max(range(lo, hi), key=lambda i: ac[i].real)
        conf = ac[lag].real / (ac[0].real + 1e-18)
        pitch_bins.append((bin_idx, conf))
        if conf > 0.3:
            pitches.append(NAMING_SR / lag)
            confs.append(conf)
    pitch_presence = (len(pitches) / len(pitch_bins)
                      if pitch_bins else 0.0)
    pitch_median_raw = statistics.median(pitches) if pitches else None
    pitch_movement_cents = (
        statistics.pstdev([1200 * math.log2(p / pitch_median_raw)
                           for p in pitches])
        if len(pitches) > 1 and pitch_median_raw else 0.0)
    # Pitch-bin share (A7 coarse redefinition): of the 0.25 s
    # bins containing an envelope onset, the share whose pitch
    # frame tracked (conf > 0.3). Pitched calls carry pitch
    # through their events; hit trains mostly do not.
    onset_bins = {int((i + 1) * w / NAMING_SR / 0.25)
                  for i, j in enumerate(jumps) if j > 0.5}
    pitched_bins = {b for b, c in pitch_bins if c > 0.3}
    # No onset bins: pitch sustained through no events, so
    # the share is the presence itself (vacuous case, stated).
    pitch_bin_share = (len(onset_bins & pitched_bins) / len(onset_bins)
                       if onset_bins else pitch_presence)
    voice_terms = _voice_terms(
        spectrum, pitch_median_raw,
        statistics.median(confs) if confs else 0.0,
        pitch_movement_cents, env_cv, onset_rate, 1 - partial_frac,
        round(centroid_num / total_power) if total_power else None)
    return {
        "bands": bands,
        "centroid_hz": round(centroid_num / total_power) if total_power else None,
        "flatness": round(statistics.median(flatness_values), 4)
        if flatness_values else None,
        "partial_frac": round(partial_frac, 3),
        "residual_frac": round(1 - partial_frac, 3),
        "env_cv": round(env_cv, 3),
        "quiet_fraction": round(quiet_fraction, 3),
        "bed_level_db": round(bed_level_db, 2),
        "onset_rate_per_sec": round(onset_rate, 2),
        "crest": round(crest, 2),
        "pitch_median_hz": round(statistics.median(pitches)) if pitches else None,
        "pitch_confidence": round(statistics.median(confs), 3) if confs else 0.0,
        "rms_db": round(rms_db, 2),
        "peak_db": round(peak_db, 2),
        "dc_offset": round(dc_offset, 6),
        "dc_share": round(dc_share, 4),
        "ultrasonic_share": round(
            ultrasonic_power / total_power, 4) if total_power else 0.0,
        "above_core_share": round(
            above_core_power / total_power, 4) if total_power else 0.0,
        "duration_sec": round(len(samples) / NAMING_SR, 3),
        "pitch_presence": round(pitch_presence, 3),
        "pitch_movement_cents": round(pitch_movement_cents, 1),
        "pitch_bin_share": round(pitch_bin_share, 3),
        "active_quiet_fraction": round(active_quiet_fraction, 3),
        "relative_quiet_fraction": round(relative_quiet_fraction, 3),
        "onset_regularity": round(onset_regularity, 3),
        "syllabic_share": round(syllabic_share, 3),
        "hf_tonal_share": round(
            hf_power / total_power, 4) if total_power else 0.0,
        **{k: round(v, 4) for k, v in voice_terms.items()},
    }




def _voice_terms(spectrum, pitch, pitch_conf, movement_cents,
                 env_cv, onset_rate, residual_frac, centroid):
    """Rust-parity voice terms (A5 subset; no melody input).

    Same formulas as evidence.py _voice: pitch in 70-400 Hz
    range, formant peakiness/envelope rise over harmonics
    H1-H10 from the accumulated naming spectrum, pitch
    movement, syllabic envelope, breath residual, harmonic
    richness. Blend/alias-suspect pitch zeroes pitch, formant
    and movement terms, as in the evidence channel.
    """
    harmonics = []
    if pitch:
        for k in range(1, 11):
            target = k * pitch
            if target > 16000:
                harmonics.append(0.0)
                continue
            band = [spectrum[b] for b in range(_BINS)
                    if target * 0.94 < _BIN_FREQS[b] < target * 1.06]
            harmonics.append(math.sqrt(max(band)) if band else 0.0)
        base = harmonics[0] + 1e-18
        harmonics = [h / base for h in harmonics]
    else:
        harmonics = [0.0] * 10
    blend = bool(pitch) and max(harmonics[1:] or [0.0]) > 10.0
    suspect = bool(pitch and centroid and centroid < 0.5 * pitch)

    def range_factor(p):
        # Naming voice range is wider than the evidence
        # channel's human 70-400 Hz: animal calls (rooster,
        # baby) track at 400-700 Hz and the label is
        # voice-like texture, not human identity.
        if not p:
            return 0.0
        if 70 <= p <= 650:
            return 1.0
        if 50 <= p < 70 or 650 < p <= 800:
            return 0.5
        return 0.0

    vt_pitch = 0.0
    if pitch and not suspect and not blend:
        vt_pitch = pitch_conf * range_factor(pitch)
    vt_formant = 0.0
    if pitch and not blend and not suspect:
        h10 = [min(h, 10.0) for h in harmonics]
        best = 0.0
        for i in range(2, 10):
            neighbours = [h10[i - 1]] + ([h10[i + 1]] if i < 9 else [])
            ratio = h10[i] / (statistics.mean(neighbours) + 1e-9)
            peakiness = (_clamp01((ratio - 1.0) / 2.0)
                         * _clamp01(h10[i] / 0.4))
            if not 300 <= (i + 1) * pitch <= 3500:
                peakiness *= 0.3
            best = max(best, peakiness)
        envelope_rise = _clamp01(
            (max(h10[2:]) / max(h10[0], h10[1], 1e-9) - 1.0) / 2.0)
        vt_formant = max(best, envelope_rise)
    vt_movement = 0.0
    if pitch and not blend:
        if movement_cents <= 120:
            vt_movement = _clamp01(movement_cents / 20.0)
        else:
            vt_movement = max(0.3, 1.0 - (movement_cents - 120) / 300.0)
    vt_syllabic = (_clamp01(env_cv / 0.35)
                   * (1.0 - _clamp01((env_cv - 1.2) / 1.5))
                   * _clamp01(onset_rate / 0.5))
    vt_breath = (_clamp01((residual_frac - 0.015) / 0.06)
                 * (1.0 - _clamp01((residual_frac - 0.3) / 0.3)))
    brightness = min(sum(h * h for h in
                         [min(x, 2.0) for x in harmonics][4:]), 4.0)
    vt_richness = _clamp01(brightness / 0.5)
    return {"vt_pitch": vt_pitch, "vt_formant": vt_formant,
            "vt_movement": vt_movement, "vt_syllabic": vt_syllabic,
            "vt_breath": vt_breath, "vt_richness": vt_richness}
