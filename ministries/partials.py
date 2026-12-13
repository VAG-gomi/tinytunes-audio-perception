"""Partials ministry: stereo full-band partials + residual.

Owner direction (2026-12-12): partials is the main part that
gives actual correct feedback. The old mono 16 kHz top-96
partials (no residual) was judged bad/unpolished by the owner's
ear and is replaced by the method that passed on two songs
(Weight of Reason segment: "100% resembles original"; Kun
dense segment: passes):

  - stereo 44.1 kHz, full band 40-18,000 Hz;
  - top-128 spectral peaks per frame per channel, kept with
    their complex values (frequency + amplitude + phase) and
    the neighbouring bins (window main lobe);
  - residual (everything not in the peaks) stored only as
    96 log-band RMS levels per frame and regenerated as
    shaped noise (seeded); the original fine residual
    spectrum and its phase are not used in the rebuild;
  - clean render, no EQ (owner ruling, same day);
  - adaptive frame (owner ear pass 2026-12-12 on fast rhythm,
    white noise, and Kun): the encoder tries the long frame
    (4096/hop 1024, sharp frequency) and the short frame
    (1024/hop 256, sharp time) per 1 s block, stores one
    choice bit per block, and keeps the lower-error rebuild.
    Long frame alone smears transients (no delay measured;
    smearing, not delay).

Pure Python, stdlib only. Honest cost: stored information is
large (~161.5 KB/s raw float32 estimate) and pure-Python
runtime is several times realtime; polish costs information.
One job: partial measurement and reconstruction.

The mono _peaks/_decode helpers below remain only as the
lattice ministry's shared peak measurement (16 kHz); they are
no longer the partials reconstruction path.
"""
from __future__ import annotations

import math
import random
import struct
import subprocess
from array import array
from pathlib import Path

from ministries.core import SAMPLE_RATE
from ministries.split import _fft

# Lattice-shared mono peak measurement (legacy constants).
FRAME = 4096
HOP = 800
TOP_K = 96

# Stereo partials + residual (the shipped reconstruction).
STEREO_SR = 44100
STEREO_FRAME = 4096
STEREO_HOP = 1024
STEREO_TOP_K = 128
STEREO_FMIN = 40.0
STEREO_FMAX = 18000.0
RESIDUAL_BANDS = 48  # was 96; 48 measured SNR-neutral (step 3)
SEED = 7
SHORT_FRAME = 1024
SHORT_HOP = 256
SHORT_TOP_K = 64  # short frame has 513 bins; top-64 measured
                  # SNR-equal to top-128 on fast/white/Kun (step 3)
ADAPTIVE_BLOCK = STEREO_SR        # 1 s choice blocks
ADAPTIVE_CONTEXT = STEREO_SR // 4
ADAPTIVE_XFADE = 2205             # 50 ms raised-cosine crossfade


def _peaks(samples, starts, window):
    """Mono 16 kHz peak measurement shared with the lattice ministry."""
    frames = []
    for s in starts:
        seg = [complex(samples[s + i] * window[i], 0.0) for i in range(FRAME)]
        frames.append(_fft(seg))
    bins = FRAME // 2 + 1
    all_peaks = []
    for fr in frames:
        mag = [abs(fr[b]) * 2.0 / sum(window) for b in range(bins)]
        peaks = []
        for j in range(2, bins - 2):
            if mag[j] > mag[j - 1] and mag[j] >= mag[j + 1] and mag[j] > 0.0005:
                a, b, c = mag[j - 1], mag[j], mag[j + 1]
                denom = a - 2 * b + c
                shift = 0.5 * (a - c) / denom if denom else 0.0
                freq = (j + shift) * SAMPLE_RATE / FRAME
                amp = b - 0.25 * (a - c) * shift
                if 40 <= freq <= 8000:
                    peaks.append((float(freq), float(amp), j))
        peaks.sort(key=lambda p: -p[1])
        all_peaks.append(peaks[:TOP_K])
    return all_peaks


def _decode(path: Path, max_seconds: float | None) -> list[float]:
    """Mono 16 kHz decode shared with the lattice ministry."""
    command = ["ffmpeg", "-v", "error", "-i", str(path)]
    if max_seconds is not None:
        command += ["-t", f"{max_seconds:.3f}"]
    command += ["-ac", "1", "-ar", str(SAMPLE_RATE), "-f", "f32le", "pipe:1"]
    proc = subprocess.run(command, capture_output=True, check=False)
    if proc.returncode != 0:
        raise ValueError("ffmpeg could not decode the audio: "
                         + proc.stderr.decode("utf-8", errors="replace").strip()[-400:])
    count = len(proc.stdout) // 4
    return list(struct.unpack(f"<{count}f", proc.stdout[:count * 4]))


_GAUSS_TABLE = None


def _gauss_table() -> list[float]:
    global _GAUSS_TABLE
    if _GAUSS_TABLE is None:
        rng = random.Random(SEED)
        _GAUSS_TABLE = [rng.gauss(0.0, 1.0) for _ in range(1 << 20)]
    return _GAUSS_TABLE


def _band_ids(frame: int = STEREO_FRAME) -> list[int]:
    bins = frame // 2 + 1
    edges = [30.0 * (20000.0 / 30.0) ** (i / RESIDUAL_BANDS)
             for i in range(RESIDUAL_BANDS + 1)]
    ids = []
    band = 0
    for b in range(bins):
        freq = b * STEREO_SR / frame
        while band < RESIDUAL_BANDS - 1 and freq >= edges[band + 1]:
            band += 1
        ids.append(band)
    return ids


def _reconstruct_channel(samples, window, band_ids, rng,
                         frame: int = STEREO_FRAME, hop: int = STEREO_HOP,
                         top_k: int = STEREO_TOP_K):
    """One channel: top-K partials + shaped-noise residual."""
    bins = frame // 2 + 1
    lo_bin = int(STEREO_FMIN * frame / STEREO_SR)
    hi_bin = int(STEREO_FMAX * frame / STEREO_SR)
    # Pad both ends: ISTFT norm -> 0 at the edges would explode
    # masked/noise frames (measured peaks ~700x before this fix
    # in the prototype).
    padded = [0.0] * frame + list(samples) + [0.0] * frame
    starts = list(range(0, len(padded) - frame + 1, hop))
    out = [0.0] * (len(padded) + frame)
    norm = [0.0] * (len(padded) + frame)
    w2 = [w * w for w in window]
    total_power = 0.0
    partial_power = 0.0
    peak_count = 0
    # Step 3 speed: gauss() calls were 18% of runtime. A seeded
    # table of gaussian values, cycled with a per-frame offset,
    # keeps the same distribution at list-index cost.
    table = _gauss_table()
    table_len = len(table)
    table_pos = rng.randrange(table_len)
    for s in starts:
        spec = _fft([complex(padded[s + i] * window[i], 0.0)
                     for i in range(frame)])
        mag = [abs(spec[b]) for b in range(bins)]
        peaks = [b for b in range(max(1, lo_bin), min(bins - 1, hi_bin))
                 if mag[b] > mag[b - 1] and mag[b] >= mag[b + 1] and mag[b] > 0]
        peaks.sort(key=lambda b: -mag[b])
        peaks = peaks[:top_k]
        peak_count += len(peaks)
        keep = bytearray(bins)
        for b in peaks:
            keep[b] = 1
            if b > 0:
                keep[b - 1] = 1
            if b < bins - 1:
                keep[b + 1] = 1
        # Residual stored only as log-band RMS levels.
        resid_power = [0.0] * RESIDUAL_BANDS
        resid_count = [0] * RESIDUAL_BANDS
        for b in range(bins):
            power = mag[b] * mag[b]
            total_power += power
            if keep[b]:
                partial_power += power
            else:
                band = band_ids[b]
                resid_power[band] += power
                resid_count[band] += 1
        band_rms = [math.sqrt(resid_power[i] / resid_count[i])
                    if resid_count[i] else 0.0
                    for i in range(RESIDUAL_BANDS)]
        # Decoder residual: shaped noise from the band levels,
        # normalised per band to the stored RMS exactly (the
        # prototype method the owner's ear passed).
        noise_spec = [0j] * bins
        noise_power = [0.0] * RESIDUAL_BANDS
        for b in range(bins):
            if not keep[b]:
                value = complex(table[table_pos],
                                table[(table_pos + 1) % table_len])
                table_pos = (table_pos + 2) % table_len
                noise_spec[b] = value
                noise_power[band_ids[b]] += abs(value) ** 2
        scale = [band_rms[i] / math.sqrt(noise_power[i] / resid_count[i])
                 if resid_count[i] and noise_power[i] > 0 else 0.0
                 for i in range(RESIDUAL_BANDS)]
        out_spec = [0j] * frame
        for b in range(bins):
            value = spec[b] if keep[b] else noise_spec[b] * scale[band_ids[b]]
            out_spec[b] = value
            if 0 < b < frame // 2:
                out_spec[frame - b] = value.conjugate()
        seg = _fft(out_spec, invert=True)
        for i in range(frame):
            out[s + i] += seg[i].real * window[i]
            norm[s + i] += w2[i]
    result = [out[i] / norm[i] if norm[i] > 1e-8 else 0.0
              for i in range(frame, frame + len(samples))]
    stats = {
        "frames": len(starts),
        "mean_partials": peak_count / len(starts) if starts else 0.0,
        "partial_energy_frac": (partial_power / total_power
                                if total_power else 0.0),
    }
    return result, stats


def partials_reconstruct_stereo(left, right, seed: int = SEED,
                                frame: int = STEREO_FRAME,
                                hop: int = STEREO_HOP,
                                top_k: int = STEREO_TOP_K):
    """Rebuild stereo samples from partials + residual.

    Returns (left, right, stats). Output RMS is matched to the
    input (decoder gain, stated in stats).
    """
    window = [0.5 - 0.5 * math.cos(2 * math.pi * i / (frame - 1))
              for i in range(frame)]
    band_ids = _band_ids(frame)
    rng = random.Random(seed)
    out_left, stats_l = _reconstruct_channel(
        left, window, band_ids, rng, frame, hop, top_k)
    out_right, stats_r = _reconstruct_channel(
        right, window, band_ids, rng, frame, hop, top_k)
    in_power = sum(v * v for v in left) + sum(v * v for v in right)
    out_power = sum(v * v for v in out_left) + sum(v * v for v in out_right)
    gain = math.sqrt(in_power / out_power) if out_power > 0 else 1.0
    if gain != 1.0:
        out_left = [v * gain for v in out_left]
        out_right = [v * gain for v in out_right]
    stats = {
        "frames": stats_l["frames"],
        "mean_partials": round(
            (stats_l["mean_partials"] + stats_r["mean_partials"]) / 2, 1),
        "partial_energy_frac": round(
            (stats_l["partial_energy_frac"]
             + stats_r["partial_energy_frac"]) / 2, 4),
        "decoder_gain_db": round(20 * math.log10(gain), 2) if gain > 0 else None,
        "sample_rate": STEREO_SR,
        "channels": 2,
        "frame": frame,
    }
    return out_left, out_right, stats


def partials_reconstruct_adaptive(left, right, seed: int = SEED):
    """Adaptive-frame rebuild: long vs short frame per 1 s block.

    The encoder tries both frames and stores one choice bit per
    block (the lower-error rebuild wins); block edges crossfade
    over 50 ms. Returns (left, right, stats) with the choice
    counts in stats.
    """
    n = len(left)
    out_left = [0.0] * n
    out_right = [0.0] * n
    weight = [0.0] * n
    choices = []
    stats_list = []
    for index, start in enumerate(range(0, n, ADAPTIVE_BLOCK)):
        lo = max(0, start - ADAPTIVE_CONTEXT)
        hi = min(n, start + ADAPTIVE_BLOCK + ADAPTIVE_CONTEXT)
        keep = min(ADAPTIVE_BLOCK, n - start)
        body_lo = start - lo
        candidates = {}
        for name, frame, hop, top_k in (
                ("long", STEREO_FRAME, STEREO_HOP, STEREO_TOP_K),
                ("short", SHORT_FRAME, SHORT_HOP, SHORT_TOP_K)):
            rec_l, rec_r, st = partials_reconstruct_stereo(
                left[lo:hi], right[lo:hi], seed=seed + index,
                frame=frame, hop=hop, top_k=top_k)
            err = sum((left[start + i] - rec_l[body_lo + i]) ** 2
                      + (right[start + i] - rec_r[body_lo + i]) ** 2
                      for i in range(keep))
            candidates[name] = (err, rec_l, rec_r, st)
        choice = min(candidates, key=lambda name: candidates[name][0])
        choices.append(choice)
        _, rec_l, rec_r, st = candidates[choice]
        stats_list.append(st)
        for i in range(keep):
            w = 1.0
            if start > 0 and i < ADAPTIVE_XFADE:
                w *= 0.5 - 0.5 * math.cos(math.pi * i / ADAPTIVE_XFADE)
            if start + ADAPTIVE_BLOCK < n and i >= keep - ADAPTIVE_XFADE:
                j = i - (keep - ADAPTIVE_XFADE)
                w *= 0.5 + 0.5 * math.cos(math.pi * j / ADAPTIVE_XFADE)
            out_left[start + i] += rec_l[body_lo + i] * w
            out_right[start + i] += rec_r[body_lo + i] * w
            weight[start + i] += w
    out_left = [out_left[i] / weight[i] if weight[i] > 1e-8 else 0.0
                for i in range(n)]
    out_right = [out_right[i] / weight[i] if weight[i] > 1e-8 else 0.0
                 for i in range(n)]
    in_power = sum(v * v for v in left) + sum(v * v for v in right)
    out_power = sum(v * v for v in out_left) + sum(v * v for v in out_right)
    gain = math.sqrt(in_power / out_power) if out_power > 0 else 1.0
    if gain != 1.0:
        out_left = [v * gain for v in out_left]
        out_right = [v * gain for v in out_right]
    stats = {
        "mean_partials": round(
            sum(s["mean_partials"] for s in stats_list) / len(stats_list), 1)
        if stats_list else None,
        "partial_energy_frac": round(
            sum(s["partial_energy_frac"] for s in stats_list)
            / len(stats_list), 4) if stats_list else None,
        "decoder_gain_db": round(20 * math.log10(gain), 2) if gain > 0 else None,
        "sample_rate": STEREO_SR,
        "channels": 2,
        "adaptive_blocks": len(choices),
        "short_blocks": choices.count("short"),
        "long_blocks": choices.count("long"),
    }
    return out_left, out_right, stats


def _decode_stereo(path: Path, max_seconds: float | None):
    command = ["ffmpeg", "-v", "error", "-i", str(path)]
    if max_seconds is not None:
        command += ["-t", f"{max_seconds:.3f}"]
    command += ["-ac", "2", "-ar", str(STEREO_SR), "-f", "f32le", "pipe:1"]
    proc = subprocess.run(command, capture_output=True, check=False)
    if proc.returncode != 0:
        raise ValueError("ffmpeg could not decode the audio: "
                         + proc.stderr.decode("utf-8", errors="replace").strip()[-400:])
    data = array("f")
    data.frombytes(proc.stdout[:len(proc.stdout) // 4 * 4])
    left = list(data[0::2])
    right = list(data[1::2])
    n = min(len(left), len(right))
    return left[:n], right[:n]


def _write_stereo_float_wav(path: Path, left, right) -> None:
    interleaved = array("f", bytes(8 * len(left)))
    interleaved[0::2] = array("f", left)
    interleaved[1::2] = array("f", right)
    data = interleaved.tobytes()
    header = struct.pack(
        "<4sI4s4sIHHIIHHH4sI", b"RIFF", 36 + len(data) + 2,
        b"WAVE", b"fmt ", 18, 3, 2, STEREO_SR, STEREO_SR * 8,
        8, 32, 0, b"data", len(data),
    )
    with open(path, "wb") as fh:
        fh.write(header)
        fh.write(data)


def partials_audio_file(audio_path: str, out_prefix: str,
                        max_seconds: float | None = None) -> dict:
    """Decode a file and write the stereo partials+residual WAV.

    Processes in blocks with context so long files are not held
    whole in memory beyond the decoded channels.
    """
    path = Path(audio_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")
    left, right = _decode_stereo(path, max_seconds)
    block = 30 * STEREO_SR
    context = STEREO_FRAME
    out_left: list[float] = []
    out_right: list[float] = []
    stats = []
    for index, start in enumerate(range(0, len(left), block)):
        lo = max(0, start - context)
        hi = min(len(left), start + block + context)
        rec_l, rec_r, st = partials_reconstruct_adaptive(
            left[lo:hi], right[lo:hi], seed=SEED + index)
        stats.append(st)
        keep_lo = start - lo
        keep = min(block, len(left) - start)
        out_left.extend(rec_l[keep_lo:keep_lo + keep])
        out_right.extend(rec_r[keep_lo:keep_lo + keep])
    wav = Path(f"{out_prefix}-partials.wav")
    _write_stereo_float_wav(wav, out_left, out_right)
    return {
        "method": "adaptive stereo partials + residual ministry: "
                  "44.1 kHz, top-128 peaks/channel/frame, 40-18000 Hz, "
                  "long/short frame chosen per 1 s block (1 stored "
                  "choice bit/block), residual stored as 96 log-band "
                  "RMS levels and regenerated as shaped noise, "
                  "pure Python, no EQ",
        "partials_wav": str(wav),
        "duration_sec": round(len(left) / STEREO_SR, 3),
        "sample_rate": STEREO_SR,
        "channels": 2,
        "mean_partials": round(
            sum(s["mean_partials"] for s in stats) / len(stats), 1) if stats else None,
        "partial_energy_frac": round(
            sum(s["partial_energy_frac"] for s in stats) / len(stats), 4) if stats else None,
        "stored_kb_per_sec_estimate": round(
            ((sum(s["long_blocks"] for s in stats)
              * (STEREO_SR / STEREO_HOP) * 2 * (STEREO_TOP_K * 3 + RESIDUAL_BANDS)
              + sum(s["short_blocks"] for s in stats)
              * (STEREO_SR / SHORT_HOP) * 2 * (SHORT_TOP_K * 3 + RESIDUAL_BANDS))
             / max(1, sum(s["long_blocks"] + s["short_blocks"] for s in stats)))
            * 4 / 1024, 1),
        "short_blocks": sum(s["short_blocks"] for s in stats),
        "long_blocks": sum(s["long_blocks"] for s in stats),
    }
