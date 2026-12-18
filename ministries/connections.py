"""Connections ministry: versioned per-frame export fields.

Assembly/measurement for tinytunes.connections/v2 (docs/connections-schema.md).
Opt-in only; null is UNKNOWN, never zero. Independence is a new
measurement, labelled as such. No naming/proof upgrade.

Stage-2 grade law (2026-12-17): every field declares its
grade per subfield in ``grade_detail`` (string carrier) and
``subfield_grades`` (machine map); the headline ``grade`` is
the weakest subfield grade, or ``unknown`` when no frame is
known. Deterministic transforms (phase/coherence, stereo
balance/correlation/width/asymmetry) are ``measured``;
selection/model-dependent fields (formant, lattice,
independence, split) are ``estimated`` with method named.
No default grade. Schema v2 + recomputed ALGORITHM_SHA256:
old v1 outputs invalidate by schema id, never silently mix.
"""
from __future__ import annotations

import gc
import hashlib
import json
from array import array
import math
import statistics
from pathlib import Path

from ministries.core import SAMPLE_RATE
from ministries.decoder import decode_audio
from ministries.partials import STEREO_SR
from ministries.picture import PICTURE_DB_FLOOR, _picture_frequencies
from ministries.split import _fft

SCHEMA = "tinytunes.connections/v2"
# Per-subfield grades (weakest subfield = headline grade).
# Detail strings are the method registry, capped at 240 chars.
SUBFIELD_GRADES = {
    "formant_track": {
        "peaks_hz": "estimated", "strength": "estimated",
        "identity_swap_rate": "estimated"},
    "lattice_track": {
        "f0_hz": "estimated", "assigned_fraction": "estimated",
        "layer_energy_share": "estimated",
        "identity_continuity": "estimated"},
    "independence": {
        "clusters": "estimated",
        "cluster_energy_share": "estimated",
        "decorrelation": "estimated",
        "birth_death_sync": "estimated"},
    "split_spectra": {
        "holding_db": "estimated", "hitting_db": "estimated",
        "holding_fraction": "estimated"},
    "picture_phase": {
        "phase_rad": "measured", "coherence": "measured"},
    "stereo_fine": {
        "balance": "measured", "correlation": "measured",
        "width_side_share": "measured",
        "lr_track_asymmetry": "measured"},
}
GRADE_DETAILS = {
    "formant_track": (
        "estimated: peaks_hz/strength from smoothed-envelope "
        "peak selection (theta 0.20, >=150 Hz apart, top 3); "
        "identity_swap_rate from nearest-Hz slot tracking"),
    "lattice_track": (
        "estimated: f0_hz from harmonic-lattice candidate "
        "scoring; assigned_fraction/layer_energy_share from "
        "nearest-lattice peak assignment; identity_continuity "
        "from tracked-layer retained energy"),
    "independence": (
        "estimated: clusters from harmonic peak grouping; "
        "cluster_energy_share/decorrelation/birth_death_sync "
        "derived from selected cluster seeds"),
    "split_spectra": (
        "estimated: holding_db/hitting_db/holding_fraction "
        "from median-mask harmonic-percussive split model"),
    "picture_phase": (
        "measured: phase_rad/coherence deterministic FFT "
        "phase transforms; sub-threshold magnitudes are null "
        "(UNKNOWN), not zero"),
    "stereo_fine": (
        "measured: balance/correlation/width_side_share/"
        "lr_track_asymmetry deterministic channel transforms; "
        "mono/low-energy frames null (UNKNOWN), not zero"),
}
_GRADE_RANK = {"unknown": 0, "estimated": 1, "measured": 2}
# Canonical algorithm descriptor; ALGORITHM_SHA256 is its
# hash, recomputed for v2 grade/schema semantics.
ALGORITHM_DESCRIPTOR = "|".join(
    [SCHEMA]
    + [f"{field}.{sub}={grade}"
       for field in sorted(SUBFIELD_GRADES)
       for sub, grade in sorted(SUBFIELD_GRADES[field].items())]
    + ["null=UNKNOWN", "headline=weakest-subfield"])
ALGORITHM_SHA256 = hashlib.sha256(
    ALGORITHM_DESCRIPTOR.encode()).hexdigest()
BASELINE = "fdf622f2e932dc28dabbce9f97eae14b2b4645d7"
FIELD_NAMES = ("formant", "independence", "lattice", "split", "phase", "stereo")
FIELD_KEYS = {
    "formant": "formant_track", "independence": "independence",
    "lattice": "lattice_track", "split": "split_spectra",
    "phase": "picture_phase", "stereo": "stereo_fine",
}
THETA_FORMANT = 0.20
SIZE_CAP_BYTES_PER_SEC = 20_000


def parse_connections(value):
    if value is None or value is False:
        return None
    if value is True or value == "all":
        return list(FIELD_NAMES)
    raw = value if isinstance(value, (list, tuple)) else str(value).split(",")
    names = [str(v).strip() for v in raw if str(v).strip()]
    if names == ["all"]:
        return list(FIELD_NAMES)
    unknown = sorted(set(names) - set(FIELD_NAMES))
    if unknown or not names:
        raise ValueError(f"unknown connections field(s): {', '.join(unknown)}; "
                         f"known: all,{','.join(FIELD_NAMES)}")
    return [n for n in FIELD_NAMES if n in names]


def _r(v, dp):
    return None if v is None else round(float(v), dp)


def _spans(unknown):
    """unknown: list[(frame, reason)] -> merged spans (frame_sec applied later)."""
    spans = []
    for frame, reason, frame_sec in unknown:
        start, end = frame * frame_sec, (frame + 1) * frame_sec
        if spans and spans[-1]["reason"] == reason and abs(spans[-1]["end_sec"] - start) < 1e-9:
            spans[-1]["end_sec"] = round(end, 3)
        else:
            spans.append({"start_sec": round(start, 3),
                          "end_sec": round(end, 3), "reason": reason})
    return spans


def _headline_grade(field_key, known):
    if not known:
        return "unknown"
    grades = SUBFIELD_GRADES[field_key].values()
    return min(grades, key=lambda g: _GRADE_RANK[g])


def _field(frame_sec, frames, known, unknown, field_key, **data):
    """Field object with declared per-subfield grade.

    No default grade: field_key must be a registered field;
    headline grade is the weakest subfield grade, unknown
    when nothing is known.
    """
    grade = _headline_grade(field_key, known)
    detail = GRADE_DETAILS[field_key]
    if not known:
        detail = ("unknown: no known frames; values are null "
                  "(UNKNOWN), not zero; " + detail)
    obj = {"schema": SCHEMA, "t0_sec": 0.0, "frame_sec": frame_sec,
           "frames": frames,
           "coverage": round(known / frames, 4) if frames else 0.0,
           "unknown_spans": _spans([(f, r, frame_sec) for f, r in unknown]),
           "grade": grade,
           "grade_detail": detail[:240],
           "subfield_grades": dict(SUBFIELD_GRADES[field_key]),
           "producer": {"baseline": BASELINE, "algorithm_sha256": ALGORITHM_SHA256}}
    obj.update(data)
    return obj


def _error_field(field_key, reason="duration_mismatch"):
    return {"schema": SCHEMA, "t0_sec": 0.0, "frame_sec": 0.25, "frames": 0,
            "coverage": 0.0,
            "unknown_spans": [{"start_sec": 0.0, "end_sec": 0.0, "reason": reason}],
            "grade": "unknown",
            "grade_detail": (f"unknown: {reason}; field values "
                             "UNKNOWN, not zero")[:240],
            "subfield_grades": dict(SUBFIELD_GRADES[field_key]),
            "error": reason,
            "producer": {"baseline": BASELINE, "algorithm_sha256": ALGORITHM_SHA256}}


def _frames(duration, frame_sec):
    if duration <= 0:
        return 0, False
    exact = duration / frame_sec
    frames = math.ceil(exact - 1e-9)
    tail = exact - math.floor(exact) > 1e-9
    return frames, tail


def _hann(n):
    return [0.5 - 0.5 * math.cos(2 * math.pi * i / (n - 1)) for i in range(n)]


def _spectrum(samples, start, count, fft_size):
    seg = samples[start:start + count]
    window = _hann(count)
    data = [complex(seg[i] * window[i], 0.0) for i in range(len(seg))]
    data += [0j] * (fft_size - len(data))
    return _fft(data), sum(window)


def _peaks(samples, start, count, fft_size):
    spec, wsum = _spectrum(samples, start, count, fft_size)
    bins = fft_size // 2 + 1
    mag = [abs(spec[b]) * 2.0 / wsum for b in range(bins)]
    peaks = []
    for j in range(2, bins - 2):
        if mag[j] > mag[j - 1] and mag[j] >= mag[j + 1] and mag[j] > 0.0005:
            a, b, c = mag[j - 1], mag[j], mag[j + 1]
            denom = a - 2 * b + c
            shift = 0.5 * (a - c) / denom if denom else 0.0
            freq = (j + shift) * SAMPLE_RATE / fft_size
            amp = b - 0.25 * (a - c) * shift
            if 40 <= freq <= 8000:
                peaks.append((float(freq), float(amp), j))
    peaks.sort(key=lambda p: -p[1])
    return peaks[:96]


def _formant(samples, duration):
    frame_sec, count = 0.05, 800
    frames, tail = _frames(duration, frame_sec)
    peaks_out, strength_out, unknown, known = [], [], [], 0
    slots = [None, None, None]
    swaps = tracked = 0
    for frame in range(frames):
        if tail and frame == frames - 1:
            peaks_out.append([None] * 3); strength_out.append([None] * 3)
            unknown.append((frame, "tail")); continue
        seg = samples[frame * count:(frame + 1) * count]
        if not seg or math.sqrt(sum(v * v for v in seg) / len(seg)) < 1e-4:
            peaks_out.append([None] * 3); strength_out.append([None] * 3)
            unknown.append((frame, "silence")); slots = [None] * 3; continue
        spec, wsum = _spectrum(samples, frame * count, count, 1024)
        bins = 513
        mag = [abs(spec[b]) * 2.0 / wsum for b in range(bins)]
        env = [sum(mag[max(0, b - 2):min(bins, b + 3)]) /
               len(mag[max(0, b - 2):min(bins, b + 3)]) for b in range(bins)]
        lo, hi = math.ceil(200 * 1024 / SAMPLE_RATE), math.floor(4000 * 1024 / SAMPLE_RATE)
        band_max = max(env[lo:hi + 1]) if hi >= lo else 0.0
        cand = []
        for b in range(max(1, lo), min(bins - 1, hi + 1)):
            if env[b] > env[b - 1] and env[b] >= env[b + 1] and band_max > 0:
                strength = env[b] / band_max
                if strength >= THETA_FORMANT:
                    cand.append((b * SAMPLE_RATE / 1024, strength))
        cand.sort(key=lambda p: -p[1])
        chosen = []
        for freq, strength in cand:
            if all(abs(freq - f) >= 150 for f, _ in chosen):
                chosen.append((freq, strength))
            if len(chosen) == 3:
                break
        # Nearest-Hz identity slots before output sort (S3).
        new_slots = [None] * 3
        remaining = list(chosen)
        for i, old in enumerate(slots):
            if old is not None and remaining:
                best = min(remaining, key=lambda p: abs(math.log2(p[0] / old)))
                if abs(math.log2(best[0] / old)) < 0.25:
                    new_slots[i] = best[0]; remaining.remove(best); tracked += 1
        for freq, _ in remaining:
            for i in range(3):
                if new_slots[i] is None:
                    if slots[i] is not None:
                        swaps += 1
                    new_slots[i] = freq; break
        slots = new_slots
        chosen.sort(key=lambda p: (-p[1], p[0]))
        if chosen:
            known += 1
        else:
            unknown.append((frame, "silence"))
        peaks_out.append([_r(chosen[i][0], 1) if i < len(chosen) else None for i in range(3)])
        strength_out.append([_r(chosen[i][1], 4) if i < len(chosen) else None for i in range(3)])
    return _field(frame_sec, frames, known, unknown, "formant_track",
                  peaks_hz=peaks_out,
                  strength=strength_out,
                  identity_swap_rate=round(swaps / tracked, 4) if tracked else None)


def _lattice_score(peaks, f0):
    score = 0.0
    for freq, amp, _b in peaks:
        k = round(freq / f0)
        if k >= 1:
            dist = abs(math.log2(freq / (k * f0)))
            if dist < 0.03:
                score += amp * (1.0 - dist / 0.03)
    return score


def _lattice(samples, duration):
    frame_sec, count = 0.05, 800
    frames, tail = _frames(duration, frame_sec)
    f0_out, assigned_out, share_out, continuity_out, unknown = [], [], [], [], []
    known = 0
    prev = [None, None]
    for frame in range(frames):
        if tail and frame == frames - 1:
            f0_out.append([None, None]); assigned_out.append([None] * 3)
            share_out.append([None] * 3); continuity_out.append(None)
            unknown.append((frame, "tail")); continue
        peaks = _peaks(samples, frame * count, count, 2048)
        if not peaks:
            f0_out.append([None, None]); assigned_out.append([None] * 3)
            share_out.append([None] * 3); continuity_out.append(None)
            unknown.append((frame, "silence")); prev = [None, None]; continue
        candidates = [f for f, _, _b in peaks if 60 <= f <= 600]
        scored = sorted(((_lattice_score(peaks, f0), f0) for f0 in candidates), reverse=True)
        lattices = []
        for score, f0 in scored:
            if score <= 0.001:
                continue
            if all(abs(math.log2(f0 / g)) > 0.08 for g in lattices):
                lattices.append(f0)
            if len(lattices) == 2:
                break
        if lattices and any(prev):
            ordered, remaining = [], list(lattices)
            for last in prev:
                if last and remaining:
                    best = min(remaining, key=lambda f: abs(math.log2(f / last)))
                    if abs(math.log2(best / last)) < 0.25:
                        ordered.append(best); remaining.remove(best); continue
                if remaining:
                    ordered.append(remaining.pop(0))
            lattices = ordered
        energy = [0.0, 0.0, 0.0]; counts = [0, 0, 0]; retained = 0.0
        for freq, amp, _b in peaks:
            best_layer, best_dist = 2, 1.0
            for li, f0 in enumerate(lattices):
                k = round(freq / f0)
                if k >= 1:
                    dist = abs(math.log2(freq / (k * f0)))
                    if dist < best_dist:
                        best_dist, best_layer = dist, li
            layer = best_layer if best_dist < 0.03 else 2
            energy[layer] += amp * amp; counts[layer] += 1
            if layer < 2 and prev[layer] is not None and \
                    abs(math.log2(lattices[layer] / prev[layer])) < 0.25:
                retained += amp * amp
        total_e = sum(energy) or 1.0; total_c = sum(counts) or 1
        known += 1
        f0_out.append([_r(lattices[i], 1) if i < len(lattices) else None for i in range(2)])
        assigned_out.append([round(c / total_c, 4) for c in counts])
        share_out.append([round(e / total_e, 4) for e in energy])
        continuity_out.append(None if frame == 0 or not any(prev)
                              else round(retained / total_e, 4))
        prev = (lattices + [None, None])[:2]
    return _field(frame_sec, frames, known, unknown, "lattice_track",
                  f0_hz=f0_out,
                  assigned_fraction=assigned_out, layer_energy_share=share_out,
                  identity_continuity=continuity_out)


def _goertzel_mag(samples, freq):
    coeff = 2 * math.cos(2 * math.pi * freq / SAMPLE_RATE)
    s1 = s2 = 0.0
    for x in samples:
        s = x + coeff * s1 - s2; s2 = s1; s1 = s
    power = s1 * s1 + s2 * s2 - coeff * s1 * s2
    return math.sqrt(power) if power > 0 else 0.0


def _pearson(a, b):
    ma, mb = statistics.mean(a), statistics.mean(b)
    da = [v - ma for v in a]; db = [v - mb for v in b]
    denom = math.sqrt(sum(v * v for v in da) * sum(v * v for v in db))
    return None if denom == 0 else sum(x * y for x, y in zip(da, db)) / denom


def _independence(samples, duration):
    frame_sec, count = 0.25, 4000
    frames, tail = _frames(duration, frame_sec)
    clusters_out, shares_out, decorr_out, sync_out, unknown = [], [], [], [], []
    known = 0; prev_seeds = None
    for frame in range(frames):
        if tail and frame == frames - 1:
            clusters_out.append(None); shares_out.append([None] * 8)
            decorr_out.append(None); sync_out.append(None)
            unknown.append((frame, "tail")); continue
        peaks = _peaks(samples, frame * count, count, 4096)
        if not peaks:
            clusters_out.append(None); shares_out.append([None] * 8)
            decorr_out.append(None); sync_out.append(None)
            unknown.append((frame, "silence")); prev_seeds = None; continue
        remaining = list(peaks); clusters = []
        while remaining and len(clusters) < 8:
            seed = remaining.pop(0); members = [seed]; rest = []
            for peak in remaining:
                k = round(peak[0] / seed[0])
                if k >= 1 and abs(math.log2(peak[0] / (k * seed[0]))) < 0.03:
                    members.append(peak)
                else:
                    rest.append(peak)
            clusters.append((seed[0], sum(a * a for _, a, _ in members)))
            remaining = rest
        total = sum(e for _, e in clusters) + sum(a * a for _, a, _ in remaining)
        shares = [e / total if total else 0.0 for _, e in clusters]
        if remaining and shares:
            shares[shares.index(min(shares))] += sum(a * a for _, a, _ in remaining) / total
        seeds = [s for s, _ in clusters]
        # Decorrelation over five subframes.
        decorr = None
        if len(seeds) >= 2:
            envelopes = []
            for seed in seeds:
                envelopes.append([_goertzel_mag(
                    samples[frame * count + j * 800:frame * count + (j + 1) * 800], seed)
                    for j in range(5)])
            vals = []
            for i in range(len(seeds)):
                for j in range(i + 1, len(seeds)):
                    v = _pearson(envelopes[i], envelopes[j])
                    if v is not None:
                        vals.append(v)
            decorr = statistics.mean(vals) if vals else None
        sync = None
        if prev_seeds is not None:
            births = [s for s in seeds if all(abs(math.log2(s / p)) >= 0.25 for p in prev_seeds)]
            deaths = [p for p in prev_seeds if all(abs(math.log2(s / p)) >= 0.25 for s in seeds)]
            events = len(births) + len(deaths)
            sync = None if events == 0 else (1.0 if events >= 2 else 0.0)
        prev_seeds = seeds; known += 1
        clusters_out.append(len(clusters))
        shares_out.append([round(shares[i], 4) if i < len(shares) else None for i in range(8)])
        decorr_out.append(_r(decorr, 4)); sync_out.append(_r(sync, 4))
    return _field(frame_sec, frames, known, unknown, "independence",
                  clusters=clusters_out,
                  cluster_energy_share=shares_out, decorrelation=decorr_out,
                  birth_death_sync=sync_out)


def _split(picture_rows, bin_hz, duration):
    frame_sec = 0.25
    frames, tail = _frames(duration, frame_sec)
    frames = max(frames, len(picture_rows)) if not tail else frames
    holding, hitting, fraction, unknown = [], [], [], []
    known = 0
    power = [[0.0 if db <= PICTURE_DB_FLOOR + 1.0 else 10 ** (db / 10.0)
              for db in row] for row in picture_rows]
    for w in range(frames):
        if (tail and w == frames - 1) or w >= len(picture_rows):
            holding.append([None] * 64); hitting.append([None] * 64)
            fraction.append(None); unknown.append((w, "tail")); continue
        if sum(power[w]) <= 0:
            holding.append([None] * 64); hitting.append([None] * 64)
            fraction.append(None); unknown.append((w, "silence")); continue
        h_row, p_row = [], []; hold_e = total_e = 0.0
        for b in range(64):
            column = [power[g][b] for g in range(max(0, w - 2), min(len(power), w + 3))]
            harm = statistics.median(column)
            perc = statistics.median(power[w][max(0, b - 4):min(64, b + 5)])
            h2, p2 = harm * harm, perc * perc
            mask = h2 / (h2 + p2) if h2 + p2 > 0 else 0.5
            db = picture_rows[w][b]
            h_row.append(round(max(PICTURE_DB_FLOOR,
                                   db + 10 * math.log10(mask)) if mask > 0 else PICTURE_DB_FLOOR, 2))
            p_row.append(round(max(PICTURE_DB_FLOOR,
                                   db + 10 * math.log10(1 - mask)) if mask < 1 else PICTURE_DB_FLOOR, 2))
            hold_e += mask * power[w][b]; total_e += power[w][b]
        holding.append(h_row); hitting.append(p_row)
        fraction.append(round(hold_e / total_e, 4) if total_e else None)
        known += 1
    return _field(frame_sec, frames, known, unknown, "split_spectra",
                  bin_hz=bin_hz,
                  db_floor=PICTURE_DB_FLOOR, holding_db=holding,
                  hitting_db=hitting, holding_fraction=fraction)


def _phase(samples, bin_hz, duration):
    frame_sec, count = 0.25, 4000
    frames, tail = _frames(duration, frame_sec)
    phase_out, coherence_out, unknown = [], [], []
    known = 0
    for frame in range(frames):
        if tail and frame == frames - 1:
            phase_out.append([None] * 64); coherence_out.append([None] * 64)
            unknown.append((frame, "tail")); continue
        spec, wsum = _spectrum(samples, frame * count, count, 4096)
        subs = [_spectrum(samples, frame * count + j * 800, 800, 1024)
                for j in range(5)]
        phases, coherences = [], []
        for freq in bin_hz:
            b = min(2048, round(freq * 4096 / SAMPLE_RATE))
            mag = abs(spec[b]) * 2.0 / wsum
            phases.append(round(math.atan2(spec[b].imag, spec[b].real), 4)
                          if mag >= 0.0001 else None)
            weighted = 0j; weights = 0.0
            for sub_spec, sub_wsum in subs:
                sb = min(512, round(freq * 1024 / SAMPLE_RATE))
                smag = abs(sub_spec[sb]) * 2.0 / sub_wsum
                if smag >= 0.0001:
                    weighted += smag * complex(math.cos(math.atan2(sub_spec[sb].imag, sub_spec[sb].real)),
                                                math.sin(math.atan2(sub_spec[sb].imag, sub_spec[sb].real)))
                    weights += smag
            coherences.append(round(abs(weighted) / weights, 4) if weights else None)
        if sum(v is not None for v in coherences) >= 1:
            known += 1
        else:
            unknown.append((frame, "silence"))
        phase_out.append(phases); coherence_out.append(coherences)
    return _field(frame_sec, frames, known, unknown, "picture_phase",
                  bin_hz=bin_hz,
                  phase_rad=phase_out, coherence=coherence_out)


def _stereo(left, right, duration, mono=False):
    frame_sec = 0.25
    frames, tail = _frames(duration, frame_sec)
    balance, correlation, width, asymmetry, unknown = [], [], [], [], []
    known = 0
    width_n = int(frame_sec * STEREO_SR)
    for frame in range(frames):
        if mono:
            balance.append(None); correlation.append(None)
            width.append(None); asymmetry.append(None)
            unknown.append((frame, "mono")); continue
        if tail and frame == frames - 1:
            balance.append(None); correlation.append(None)
            width.append(None); asymmetry.append(None)
            unknown.append((frame, "tail")); continue
        seg_l = left[frame * width_n:(frame + 1) * width_n]
        seg_r = right[frame * width_n:(frame + 1) * width_n]
        n = min(len(seg_l), len(seg_r))
        if n == 0:
            balance.append(None); correlation.append(None)
            width.append(None); asymmetry.append(None)
            unknown.append((frame, "too_short")); continue
        seg_l, seg_r = seg_l[:n], seg_r[:n]
        rms_l = math.sqrt(sum(v * v for v in seg_l) / n)
        rms_r = math.sqrt(sum(v * v for v in seg_r) / n)
        if max(rms_l, rms_r) < 0.0001:
            balance.append(None); correlation.append(None)
            width.append(None); asymmetry.append(None)
            unknown.append((frame, "low_energy")); continue
        corr = sum(a * b for a, b in zip(seg_l, seg_r)) / n / (rms_l * rms_r + 1e-18)
        mid = sum(((a + b) / 2) ** 2 for a, b in zip(seg_l, seg_r)) / n
        side = sum(((a - b) / 2) ** 2 for a, b in zip(seg_l, seg_r)) / n
        slice_n = max(1, int(0.03125 * STEREO_SR))
        def rise(seg):
            rms = [math.sqrt(sum(v * v for v in seg[i:i + slice_n]) /
                             len(seg[i:i + slice_n]))
                   for i in range(0, len(seg), slice_n)]
            return statistics.mean([max(0.0, rms[i + 1] - rms[i])
                                    for i in range(len(rms) - 1)]) if len(rms) > 1 else 0.0
        balance.append(round((rms_r - rms_l) / (rms_r + rms_l + 1e-18), 4))
        correlation.append(round(max(-1.0, min(1.0, corr)), 4))
        width.append(round(side / (mid + side + 1e-18), 4))
        asymmetry.append(round(rise(seg_l) - rise(seg_r), 4))
        known += 1
    return _field(frame_sec, frames, known, unknown, "stereo_fine",
                  balance=balance,
                  correlation=correlation, width_side_share=width,
                  lr_track_asymmetry=asymmetry)


def validate_connections(obj):
    if not isinstance(obj, dict) or obj.get("schema") != SCHEMA:
        raise ValueError("connections schema missing")
    for key, field in obj.items():
        if key in ("schema", "producer", "omitted_fields"):
            continue
        if not isinstance(field, dict) or field.get("schema") != SCHEMA:
            raise ValueError(f"{key}: schema missing")
        spans = field.get("unknown_spans", [])
        if spans != sorted(spans, key=lambda s: s["start_sec"]):
            raise ValueError(f"{key}: unknown_spans unsorted")
        for a, b in zip(spans, spans[1:]):
            if a["end_sec"] > b["start_sec"]:
                raise ValueError(f"{key}: unknown_spans overlap")
            if a["reason"] == b["reason"] and abs(a["end_sec"] - b["start_sec"]) < 1e-9:
                raise ValueError(f"{key}: adjacent same-reason spans unmerged")
        if not 0 <= field.get("coverage", -1) <= 1:
            raise ValueError(f"{key}: coverage out of range")
        if field.get("grade") not in _GRADE_RANK:
            raise ValueError(f"{key}: grade missing or not in "
                             "measured/estimated/unknown")
        detail = field.get("grade_detail")
        if not isinstance(detail, str) or not detail:
            raise ValueError(f"{key}: grade_detail carrier missing")
        if field.get("subfield_grades") != SUBFIELD_GRADES.get(key):
            raise ValueError(f"{key}: subfield_grades missing or "
                             "not the declared per-subfield grade")
    return True


def build_connections(samples, picture_rows, requested, duration=None,
                      stereo=None, picture_duration=None):
    requested = parse_connections(requested) or []
    duration = len(samples) / SAMPLE_RATE if duration is None else duration
    bin_hz = [round(f, 1) for f in _picture_frequencies()]
    fields = {}
    mismatch = picture_duration is not None and abs(duration - picture_duration) > 0.25
    for name in requested:
        key = FIELD_KEYS[name]
        if mismatch:
            fields[key] = _error_field(key); continue
        if name == "formant":
            fields[key] = _formant(samples, duration)
        elif name == "independence":
            fields[key] = _independence(samples, duration)
        elif name == "lattice":
            fields[key] = _lattice(samples, duration)
        elif name == "split":
            fields[key] = _split(picture_rows, bin_hz, duration)
        elif name == "phase":
            fields[key] = _phase(samples, bin_hz, duration)
        elif name == "stereo":
            if stereo is None:
                fields[key] = _stereo([], [], duration, mono=True)
            else:
                fields[key] = _stereo(stereo[0], stereo[1], duration)
    result = {"schema": SCHEMA,
              "producer": {"baseline": BASELINE, "flag": "--connections",
                           "requested_fields": requested,
                           "algorithm_sha256": ALGORITHM_SHA256},
              **fields}
    # Size cap: whole-field omission only, largest first, never truncation.
    omitted = []
    while duration > 0 and len(json.dumps(result, separators=(",", ":")).encode()) > \
            SIZE_CAP_BYTES_PER_SEC * duration:
        candidates = [(len(json.dumps(result[FIELD_KEYS[n]], separators=(",", ":")).encode()), n)
                      for n in requested if result[FIELD_KEYS[n]].get("coverage", 0) > 0]
        if not candidates:
            break
        _size, name = max(candidates)
        key = FIELD_KEYS[name]
        result[key] = _field(result[key]["frame_sec"], result[key]["frames"], 0,
                             [(0, "size_cap")], key,
                             unknown_reason="size_cap")
        result[key]["grade_detail"] = (
            "unknown: size_cap; whole field omitted, values "
            "UNKNOWN, not truncated")
        # One span covering all frames.
        result[key]["unknown_spans"] = [{"start_sec": 0.0,
                                         "end_sec": round(result[key]["frames"] *
                                                           result[key]["frame_sec"], 3),
                                         "reason": "size_cap"}]
        omitted.append(key)
    if omitted:
        result["omitted_fields"] = omitted
    validate_connections(result)
    return result


def connections_audio_file(audio_path, requested, picture_rows,
                           max_seconds=None, picture_duration=None):
    path = Path(audio_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")
    decoded, _report = decode_audio(path, SAMPLE_RATE, 1, max_seconds)
    samples = array("f", decoded); del decoded; gc.collect()
    stereo = None
    if "stereo" in (parse_connections(requested) or []):
        # Determine true mono from decoder report channel conversion:
        # decode stereo view; identical scaled channels from mono are
        # detected by source probe in coordinator via stereo=None path.
        interleaved, report = decode_audio(path, STEREO_SR, 2, max_seconds)
        packed = array("f", interleaved); del interleaved; gc.collect()
        left, right = packed[0::2], packed[1::2]; del packed
        n = min(len(left), len(right))
        mono = report.get("channels") == 1
        stereo = None if mono else (left[:n], right[:n])
    return build_connections(samples, picture_rows, requested,
                             stereo=stereo, picture_duration=picture_duration)
