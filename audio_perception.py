#!/usr/bin/env python3
"""TinyTunes audio-perception tool.

Reads an authorized audio file through ffmpeg and writes structured JSON. The
analysis is intentionally bounded and deterministic: it describes signal
features and timing, not lyrics, identity, emotion, or human experience.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import statistics
import struct
import subprocess
import sys
from pathlib import Path
from typing import Any

from ministries.picture import (
    PICTURE_BINS,
    PICTURE_DB_FLOOR,
    PICTURE_HIGH_HZ,
    PICTURE_LOW_HZ,
    _picture_coefficients,
    _picture_frequencies,
    _picture_row,
)
from ministries.texture import _separation, _timbre
from ministries.melody import MELODY_FRAME_SEC, _distance_transform_min, _pitch_window, _track_melody
from ministries.rhythm import _detect_onsets, _estimate_tempo
from ministries.structure import _build_arc, _build_sections, _build_unknowns, _dynamic_range_db, _self_check
from ministries.peakiness import (
    PEAKINESS_SUBPOINTS,
    _peakiness_coefficients,
    _peakiness_row,
)

SAMPLE_RATE = 16_000
WINDOW_SECONDS = 0.25
# No duration cap: analysis proceeds in time order, in a single streaming
# decode, so a long file is analysed in full instead of being cut off
# at 300 s, and is decoded only once instead of once per chunk.
# Band balance is measured with real filters, not Goertzel leakage.
# The old method read power at 12 fixed frequencies with no window:
# for a pure tone the reading at a nearby frequency can cancel to
# exactly zero (an exact whole number of cycles of offset), so a
# 100 Hz or 200 Hz tone was reported as mid, not bass (annual exam
# 2026-12-09: Bands 9/15). A Hann window does not fix it — the
# 200 Hz tone still reads as mid.
#
# Instead, each window is passed through continuous 4th-order
# Butterworth filters (RBJ biquad cookbook, stdlib math only):
# bass is the energy below 250 Hz, treble the energy above 2000 Hz,
# mid is the energy left over. A 4th-order Butterworth is two biquad
# sections with Q = 0.5412 and 1.3066 (cascading two identical
# Q = 0.7071 sections is NOT a Butterworth and is too shallow:
# a 200 Hz tone then reads bass 0.50 instead of 0.86).
# The filters run continuously across windows — their state is kept
# between windows — so there is no per-window edge transient after
# the first few milliseconds. The RMS sum of squares is accumulated
# in the same single pass over the samples (Idea 1, kept).
BASS_CUTOFF_HZ = 250.0
TREBLE_CUTOFF_HZ = 2000.0
_BUTTERWORTH_Q = (0.541196100146, 1.306562964876)


def _biquad_coefficients(kind: str, frequency: float, q: float) -> tuple[float, float, float, float, float]:
    """RBJ biquad coefficients (b0, b1, b2, a1, a2), a0 normalised to 1."""
    w0 = 2.0 * math.pi * frequency / SAMPLE_RATE
    cos_w0 = math.cos(w0)
    alpha = math.sin(w0) / (2.0 * q)
    if kind == "lowpass":
        b0 = (1.0 - cos_w0) / 2.0
        b1 = 1.0 - cos_w0
        b2 = (1.0 - cos_w0) / 2.0
    else:  # highpass
        b0 = (1.0 + cos_w0) / 2.0
        b1 = -(1.0 + cos_w0)
        b2 = (1.0 + cos_w0) / 2.0
    a0 = 1.0 + alpha
    a1 = -2.0 * cos_w0
    a2 = 1.0 - alpha
    return (b0 / a0, b1 / a0, b2 / a0, a1 / a0, a2 / a0)


# (lowpass section 1, lowpass section 2, highpass section 1, highpass section 2)
_BAND_COEFFICIENTS = (
    _biquad_coefficients("lowpass", BASS_CUTOFF_HZ, _BUTTERWORTH_Q[0]),
    _biquad_coefficients("lowpass", BASS_CUTOFF_HZ, _BUTTERWORTH_Q[1]),
    _biquad_coefficients("highpass", TREBLE_CUTOFF_HZ, _BUTTERWORTH_Q[0]),
    _biquad_coefficients("highpass", TREBLE_CUTOFF_HZ, _BUTTERWORTH_Q[1]),
)


def _ffprobe_duration(path: Path) -> float | None:
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(path),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    try:
        return max(0.0, float(result.stdout.strip()))
    except ValueError:
        return None


def _stream_command(path: Path, limit: float | None) -> list[str]:
    """One ffmpeg command that decodes the file once, in time order.

    A single streaming decode (no per-chunk seeking) is both faster and
    exact: seeking once per chunk re-decodes the file from the start up
    to that chunk, so a long file was decoded several times over.
    """
    command = ["ffmpeg", "-v", "error", "-i", str(path)]
    if limit is not None:
        command += ["-t", f"{limit:.3f}"]
    command += ["-ac", "1", "-ar", str(SAMPLE_RATE), "-f", "f32le", "pipe:1"]
    return command


class _BandFilters:
    """Continuous band filters for one file, kept across windows.

    State is the per-section (x1, x2, y1, y2) history, 16 floats.
    process_window returns (bands, sum_sq, sub_rms): the band shares
    for this window, the sum of sample*sample over it, and the RMS of
    each of 8 sub-windows (31.25 ms each), all accumulated in the same
    pass. The sub-window RMS values ARE the onset detection stream:
    onsets are found as peaks in the 31.25 ms slice energies (see
    _detect_onsets), not per 0.25 s window. Honest bound
    on sum_sq: this loop adds naively, while CPython's sum() uses
    compensated summation — the measured difference is ~5e-13 on a
    sum of ~245 (relative ~2e-15), far below the 0.01 dB rms_db is
    rounded to. See the test for the bound.
    """

    def __init__(self) -> None:
        self._state = [0.0] * 16

    def process_window(self, samples: list[float]) -> tuple[dict[str, float], float, tuple[float, ...]]:
        (lb0_1, lb1_1, lb2_1, la1_1, la2_1) = _BAND_COEFFICIENTS[0]
        (lb0_2, lb1_2, lb2_2, la1_2, la2_2) = _BAND_COEFFICIENTS[1]
        (hb0_1, hb1_1, hb2_1, ha1_1, ha2_1) = _BAND_COEFFICIENTS[2]
        (hb0_2, hb1_2, hb2_2, ha1_2, ha2_2) = _BAND_COEFFICIENTS[3]
        s = self._state
        lx1_1, lx2_1, ly1_1, ly2_1 = s[0], s[1], s[2], s[3]
        lx1_2, lx2_2, ly1_2, ly2_2 = s[4], s[5], s[6], s[7]
        hx1_1, hx2_1, hy1_1, hy2_1 = s[8], s[9], s[10], s[11]
        hx1_2, hx2_2, hy1_2, hy2_2 = s[12], s[13], s[14], s[15]
        bass_energy = 0.0
        treble_energy = 0.0
        sum_sq = 0.0
        # Sub-window energies for onset refinement, recorded cheaply:
        # instead of adding to a per-slice accumulator on every sample,
        # note the running sum_sq at each 31.25 ms boundary (7 notes
        # per window) and difference them afterwards. Adding per
        # sample cost ~3 s on Kun Faya Kun; this way costs ~nothing.
        sub_size = max(1, len(samples) // 8)
        sub_bounds: list[float] = []
        sub_count = 0
        for x in samples:
            sum_sq += x * x
            sub_count += 1
            if sub_count >= sub_size:
                # The len() check runs once per 500 samples, not once
                # per sample: checking it every sample cost ~1 s on Kun.
                if len(sub_bounds) < 7:
                    sub_bounds.append(sum_sq)
                sub_count = 0
            # Lowpass, section 1 then section 2 (4th-order Butterworth).
            y1 = lb0_1 * x + lb1_1 * lx1_1 + lb2_1 * lx2_1 - la1_1 * ly1_1 - la2_1 * ly2_1
            lx2_1, lx1_1, ly2_1, ly1_1 = lx1_1, x, ly1_1, y1
            y2 = lb0_2 * y1 + lb1_2 * lx1_2 + lb2_2 * lx2_2 - la1_2 * ly1_2 - la2_2 * ly2_2
            lx2_2, lx1_2, ly2_2, ly1_2 = lx1_2, y1, ly1_2, y2
            bass_energy += y2 * y2
            # Highpass, section 1 then section 2.
            y1 = hb0_1 * x + hb1_1 * hx1_1 + hb2_1 * hx2_1 - ha1_1 * hy1_1 - ha2_1 * hy2_1
            hx2_1, hx1_1, hy2_1, hy1_1 = hx1_1, x, hy1_1, y1
            y2 = hb0_2 * y1 + hb1_2 * hx1_2 + hb2_2 * hx2_2 - ha1_2 * hy1_2 - ha2_2 * hy2_2
            hx2_2, hx1_2, hy2_2, hy1_2 = hx1_2, y1, hy1_2, y2
            treble_energy += y2 * y2
        self._state = [
            lx1_1, lx2_1, ly1_1, ly2_1,
            lx1_2, lx2_2, ly1_2, ly2_2,
            hx1_1, hx2_1, hy1_1, hy2_1,
            hx1_2, hx2_2, hy1_2, hy2_2,
        ]
        sub_sq = []
        previous = 0.0
        for bound in sub_bounds:
            sub_sq.append(bound - previous)
            previous = bound
        sub_sq.append(sum_sq - previous)
        sub_counts = [sub_size] * len(sub_bounds) + [len(samples) - len(sub_bounds) * sub_size]
        while len(sub_sq) < 8:
            sub_sq.append(0.0)
            sub_counts.append(0)
        sub_rms = tuple(
            math.sqrt(sq / count) if count > 0 else 0.0
            for sq, count in zip(sub_sq, sub_counts)
        )
        if sum_sq == 0.0:
            return {"bass": 0.0, "mid": 0.0, "treble": 0.0}, sum_sq, sub_rms
        # Silence and carryover (deep listening 2026-12-09): the band
        # filters hold state from the previous window, so in a
        # near-silent window the flushed state can dwarf the window's
        # own energy — Kun's 470.0 s window (RMS -116.69 dB) reported
        # bass 290.65, and a synthetic burst-then-faint fixture reported
        # bass 29,017,250. Below -60 dB — the same silence threshold
        # the sections and the dynamic range use — there is nothing to
        # share out, so the bands are 0. And a share can never exceed
        # all of the energy: the first window after a level drop read
        # bass 2.47 (filter state from the loud window), so every
        # share is clamped at 1.0.
        rms_db = 20.0 * math.log10(math.sqrt(sum_sq / len(samples)))
        if rms_db <= -60.0:
            return {"bass": 0.0, "mid": 0.0, "treble": 0.0}, sum_sq, sub_rms
        mid_energy = max(0.0, sum_sq - bass_energy - treble_energy)
        return {
            "bass": min(1.0, round(bass_energy / sum_sq, 4)),
            "mid": min(1.0, round(mid_energy / sum_sq, 4)),
            "treble": min(1.0, round(treble_energy / sum_sq, 4)),
        }, sum_sq, sub_rms




def analyze_audio(audio_path: str, max_seconds: float | None = None) -> dict[str, Any]:
    """Analyse an audio file in time order, in full unless limited.

    max_seconds=None (the default) means the whole file: there is no
    duration cap. Passing max_seconds still limits the analysis to that
    many seconds from the start, as before. The 0.25 s windows are
    unchanged; the decoding is a single streaming ffmpeg process, read
    one 0.25 s window at a time in time order, so a long file is decoded
    once, never cut off, and never held whole in memory.
    """
    path = Path(audio_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")
    if path.stat().st_size > 512 * 1024 * 1024:
        raise ValueError("Audio file exceeds the 512 MB safety limit")
    probed = _ffprobe_duration(path)
    limit = max(1.0, float(max_seconds)) if max_seconds is not None else None
    window_size = int(SAMPLE_RATE * WINDOW_SECONDS)
    window_bytes = window_size * 4
    frames: list[dict[str, Any]] = []
    energies: list[float] = []
    sub_energies: list[tuple[float, ...]] = []
    decoded_seconds = 0.0
    band_filters = _BandFilters()
    picture_freqs = _picture_frequencies()
    picture_coeffs = _picture_coefficients(picture_freqs)
    picture_rows: list[list[float]] = []
    peakiness_coeffs = _peakiness_coefficients(picture_freqs)
    peakiness_rows: list[list[float]] = []
    # Melody observations: one YIN pitch and one autocorrelation pitch
    # per 50 ms frame, computed during the streaming pass from that
    # frame's own 0.1 s of audio (0.05 s hop, matching the prototype).
    # The Viterbi tracker runs after the pass, on the stored
    # observations — the raw audio is never held whole. The frames
    # overlap across window boundaries: the frame starting at 0.20 s
    # of a window needs the next window's first 0.05 s, so it is
    # deferred one window via _pitch_pending (the last 800 samples).
    # The final pending tail is discarded, so the frame count matches
    # the prototype's (9409 for Kun).
    melody_yin: list[float | None] = []
    melody_ac: list[float | None] = []
    pitch_pending: list[float] | None = None

    # Time-based sequence: one streaming decode, one window after another.
    proc = subprocess.Popen(
        _stream_command(path, limit),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    try:
        start_sec = 0.0
        while True:
            data = proc.stdout.read(window_bytes)
            if not data:
                break
            count = len(data) // 4
            decoded_seconds += count / SAMPLE_RATE
            if count < window_size // 2:
                break  # Short tail at the end of the file: not a window.
            samples = list(struct.unpack(f"<{count}f", data[: count * 4]))
            bands, sum_sq, sub_rms = band_filters.process_window(samples)
            picture_rows.append(_picture_row(samples, picture_coeffs))
            peakiness_rows.append(_peakiness_row(samples, peakiness_coeffs))
            rms = math.sqrt(sum_sq / len(samples))
            rms_db = 20.0 * math.log10(max(rms, 1e-7))
            # Melody: pitch of each 50 ms frame, on a 0.1 s analysis
            # window with 0.05 s hop (the prototype's frame scheme).
            # A 0.05 s frame is too short for pitch — it made the
            # autocorrelation agree with the prototype in only 64% of
            # frames. The 0.1 s frame is the prototype's, and it is
            # what the melody is verified against. Four frames sit
            # fully inside this window; the fifth (starting at 0.20 s)
            # spans into the next window and is deferred via
            # pitch_pending. The frame RMS is from that frame's own
            # samples, for the silence check.
            frame_len = int(SAMPLE_RATE * 0.1)
            hop = int(SAMPLE_RATE * MELODY_FRAME_SEC)

            def _pitch_frame(seg: list[float]) -> None:
                seg_sq = sum(x * x for x in seg)
                seg_rms = math.sqrt(seg_sq / len(seg)) if seg else 0.0
                seg_db = 20.0 * math.log10(max(seg_rms, 1e-7))
                yin_hz, ac_hz = _pitch_window(seg, seg_db)
                melody_yin.append(yin_hz)
                melody_ac.append(ac_hz)

            if pitch_pending is not None:
                _pitch_frame(pitch_pending + samples[:hop])
            for start in range(0, len(samples) - frame_len + 1, hop):
                _pitch_frame(samples[start:start + frame_len])
            pitch_pending = samples[len(samples) - hop:]
            energies.append(rms_db)
            sub_energies.append(sub_rms)
            frames.append({
                "start_sec": round(start_sec, 3),
                "end_sec": round(start_sec + len(samples) / SAMPLE_RATE, 3),
                "rms_db": round(rms_db, 2),
                "bands": bands,
                "onset": False,
                # D2 (2026-12-10, owner ruling): store the per-slice RMS
                # — the 8 sub-window RMS values the onset detector
                # already builds — so a decoder can shape attacks.
                # Same -140 dB floor and 2-decimal rounding as rms_db.
                # 8 values, one per 31.25 ms slice, in dB.
                "slice_rms_db": [
                    round(20.0 * math.log10(max(r, 1e-7)), 2)
                    for r in sub_rms
                ],
            })
            start_sec += len(samples) / SAMPLE_RATE
    finally:
        if proc.poll() is None:
            proc.kill()
        proc.wait()
        stderr = proc.stderr.read().decode("utf-8", errors="replace")
        proc.stdout.close()
        proc.stderr.close()
    if proc.returncode != 0:
        message = stderr.strip()[-400:]
        raise ValueError(f"ffmpeg could not decode the audio: {message}")

    beat_times, onset_windows = _detect_onsets(sub_energies, [frame["start_sec"] for frame in frames])
    for index in onset_windows:
        if 0 <= index < len(frames):
            frames[index]["onset"] = True

    tempo, tempo_window = _estimate_tempo(beat_times, decoded_seconds)

    section_spans = _build_sections(energies)
    sections: list[dict[str, Any]] = []
    for start, end, label in section_spans:
        for frame in frames[start:end]:
            frame["energy"] = label
        sections.append({
            "start_sec": frames[start]["start_sec"],
            "end_sec": frames[end - 1]["end_sec"],
            "label": label,
        })
    arc = _build_arc(frames, section_spans)

    # Melody: the Viterbi tracker over the per-frame pitch observations.
    # One pitch per 50 ms frame, with a per-frame source saying how much
    # to trust it (yin = anchored, ac = filled from the autocorrelation,
    # interp = interpolated by continuity alone). The melody covers
    # every frame; a pitch is always returned.
    melody_pitch, melody_source = _track_melody(melody_yin, melody_ac)
    melody = {
        "frame_sec": MELODY_FRAME_SEC,
        "method": "viterbi: YIN anchors (weight 1.0) + autocorrelation coverage (weight 0.3), transition 0.5/semitone",
        "pitch_hz": [round(p, 2) for p in melody_pitch],
        "source": melody_source,
        "yin_frames": sum(1 for v in melody_yin if v is not None),
        "ac_only_frames": sum(1 for y, a in zip(melody_yin, melody_ac) if y is None and a is not None),
        "interp_frames": sum(1 for y, a in zip(melody_yin, melody_ac) if y is None and a is None),
    }

    # Separation: the harmonic-percussive balance, measured from the
    # picture. One harmonic energy fraction per window (the percussive
    # fraction is 1 minus it), plus the file's overall harmonic
    # energy share. Holding vs hitting, by behaviour, not instrument.
    harmonic_fractions, overall_harmonic = _separation(picture_rows)
    separation = {
        "window_sec": WINDOW_SECONDS,
        "method": "harmonic-percussive balance from the picture: median along time (5 windows) for holding, median along frequency (9 bins) for hitting, soft Wiener masks; fraction of each window's picture energy that is holding",
        "harmonic_fraction": [round(f, 3) for f in harmonic_fractions],
        "overall_harmonic_fraction": round(overall_harmonic, 3) if overall_harmonic is not None else None,
    }

    # Timbre: the spectral fingerprint of each window, measured from
    # the picture. Brightness, tonality and the energy edge, per
    # window, with the file's medians. Texture, not naming.
    timbre = _timbre(picture_rows, picture_freqs)

    # Peakiness: concentration inside each picture bin, per window.
    flat_peakiness = [v for row in peakiness_rows for v in row]
    peakiness = {
        "window_sec": WINDOW_SECONDS,
        "method": "peak power / median power across 5 sub-frequencies inside each picture bin interval; near 1 flat noise, large harmonic peak; concentration, not phase",
        "windows": peakiness_rows,
        "median": round(statistics.median(flat_peakiness), 2) if flat_peakiness else None,
    }

    duration = decoded_seconds
    average_db = statistics.mean(energies) if energies else -120.0
    peak_db = max(energies) if energies else -120.0
    self_check = _self_check(frames, duration, beat_times, sections, arc, picture_freqs, picture_rows)
    tempo_window_sec = [round(tempo_window[0], 2), round(tempo_window[1], 2)] if tempo_window else None
    unknowns, unknowns_timeline = _build_unknowns(frames, duration, beat_times, tempo, tempo_window_sec, sections, picture_freqs, picture_rows)
    return {
        "schema_version": "tinytunes.audio-perception/v1",
        "source": {
            "path": str(path),
            "file_name": path.name,
            "file_size_bytes": path.stat().st_size,
            "duration_sec": round(duration, 3),
            "probed_duration_sec": probed,
            "sample_rate_hz": SAMPLE_RATE,
            "channels": 1,
        },
        "summary": {
            "average_rms_db": round(average_db, 2),
            "peak_rms_db": round(peak_db, 2),
            "dynamic_range_db": _dynamic_range_db(energies),
            "estimated_tempo_bpm": tempo,
            "tempo_window_sec": tempo_window_sec,
            "onset_count": len(beat_times),
        },
        "timeline": frames,
        "picture": {
            "frequencies_hz": [round(f, 1) for f in picture_freqs],
            "windows_db": picture_rows,
        },
        "beats_sec": [round(value, 3) for value in beat_times],
        "sections": sections,
        "arc": arc,
        "melody": melody,
        "separation": separation,
        "timbre": timbre,
        "peakiness": peakiness,
        "self_check": self_check,
        "unknowns": unknowns,
        "unknowns_timeline": unknowns_timeline,
        "limitations": [
            "Signal-level analysis only; it does not identify lyrics, people, genres, or emotions.",
            "Sections mark sustained loudness changes (at least 3 dB for at least 2 s), not musical structure.",
            "Dynamic range is peak loudness minus the 5th percentile of sounding windows (above -60 dB); near-silence does not set the floor, so digital silence cannot inflate it.",
            "Tempo is reported only when 60-second windows agree on one tight, repeated beat; otherwise it is null (unknown), never a blend of different feels. Onsets are detected in 31.25 ms slices; onsets closer than 0.40 s are treated as one event, so beats faster than 150 BPM read at half rate. Onset values are estimates and can be wrong for sparse or highly syncopated audio.",
            "The picture measures 64 log-spaced frequency bins (50-8000 Hz) in each 0.25 s window, in dB relative to full scale; it is the tool's picture of the situation, not an image file. A 0.25 s window cannot separate tones closer than about 4 Hz, so 64 is the finest count whose lowest bins still add distinct information.",
            "The arc lists one part per section with its measured loudness, band balance, onset rate, and change from the previous part; it names no musical structure — the labels and numbers are the tool's own.",
            "The melody is one tracked pitch per 50 ms frame, from a Viterbi tracker over YIN anchors and autocorrelation coverage (stdlib-only, decimated to 4 kHz). It follows the dominant pitch and can switch sources in polyphonic music; the per-frame source says whether a pitch is anchored (yin), filled (ac), or interpolated (interp). It is a melody, not a transcription: it names no notes, instruments, or words.",
            "The separation reports, per window, the fraction of the picture energy that is holding (harmonic: a sustained note, steady across windows) and, by subtraction, the fraction that is hitting (percussive: a burst across frequencies). The split is by behaviour, not by instrument, and it is measured from the coarse 0.25 s picture, so transients repeating at the window rate read partly holding, and percussion under a loud sustained sound registers by its energy share. It names no instruments.",
            "The timbre reports, per window, a spectral fingerprint from the picture: the centroid (brightness), the flatness (near 0 tonal, near 1 noise-like), and the rolloff (the frequency below which 85% of the picture energy sits), with the file's medians; silent windows are null. It is texture, not naming: it distinguishes holding from hitting but does not identify instruments, because inside the holding part the instruments are still blended.",
            "The peakiness reports, per window and picture bin, how concentrated the energy inside the bin is (peak power over median power across 5 sub-frequencies): near 1 for flat noise, large for a harmonic peak. It is concentration structure the smoothed picture discards; it stores no phase and no fine magnitudes, and names nothing.",
            "The self-check verifies the tool's own output every run — band shares in range, silent windows zero, timeline unbroken, onsets matching, sections covering, arc matching, picture shaped — and reports pass or fail; a failure reports, it does not change the numbers.",
            "Unknowns are reported per file and per window (Stage 1): each names what the tool could not determine, with the measured evidence from that file's own numbers. Naming the content of an unknown needs a hearer and is Stage 2, not this tool.",
            "The tool does not upload audio and should only be given files the caller is authorized to analyze.",
        ],
    }


def _run_stdio() -> int:
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            request = json.loads(line)
            if request.get("tool") not in (None, "analyze_audio"):
                raise ValueError("Unknown tool; use analyze_audio")
            result = analyze_audio(request["audio_path"], request.get("max_seconds"))
            print(json.dumps({"ok": True, "result": result}), flush=True)
        except Exception as error:  # Keep connector failures machine-readable.
            print(json.dumps({"ok": False, "error": str(error)}), flush=True)
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze authorized audio into structured perception data")
    parser.add_argument("audio_path", nargs="?", help="Path to an audio file")
    parser.add_argument("--max-seconds", type=float, default=None,
                        help="Limit analysis to this many seconds from the start; omit for the full file")
    parser.add_argument("--stdio", action="store_true", help="Read JSON-line tool requests from stdin")
    args = parser.parse_args()
    if args.stdio:
        return _run_stdio()
    if not args.audio_path:
        parser.error("audio_path is required unless --stdio is used")
    print(json.dumps(analyze_audio(args.audio_path, args.max_seconds), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
