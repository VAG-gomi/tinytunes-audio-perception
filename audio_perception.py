#!/usr/bin/env python3
"""TinyTunes audio-perception tool.

Reads an authorized audio file (owned WAV/FLAC/MP3 decode, FFmpeg
fallback for other formats) and writes structured JSON. The
analysis is intentionally bounded and deterministic: it describes signal
features and timing, not lyrics, identity, emotion, or human experience.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import shutil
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
from ministries.bands import _BandFilters, _biquad_coefficients
from ministries.texture import _separation, _timbre
from ministries.melody import MELODY_FRAME_SEC, MelodyFramer, _distance_transform_min, _pitch_window, _track_melody
from ministries.rhythm import ONSET_FAST_MIN_GAP_SEC, ONSET_ULTRA_MIN_GAP_SEC, _detect_onsets, _estimate_tempo, _select_beats, _select_beats_with_support
from ministries.structure import _build_arc, _build_sections, _build_unknowns, _dynamic_range_db, _self_check, join_naming_story
from ministries.peakiness import (
    PEAKINESS_SUBPOINTS,
    _peakiness_coefficients,
    _peakiness_and_position_row,
    _peakiness_row,
)
from ministries.split import split_audio_file
from ministries.partials import STEREO_SR, partials_audio_file
from ministries.lattice import lattice_audio_file
from ministries.listening import listening_render
from ministries.naming import NAMING_SR, naming_audio_file
from ministries.partials_data import decode_partials_file, partials_data_audio_file
from ministries.stereo import stereo_audio_file
from ministries.fingerprint import fingerprint_audio_file
from ministries.confidence import build_confidence
from ministries.proof_state import (AUDIO_PERCEPTION_SCHEMA,
                                     PROOF_STATE_SCHEMA,
                                     proof_state_metadata)
from ministries.eye import write_eye_page
from ministries.ml_export import ml_export_audio_file
from ministries.evidence import evidence_audio_file
from ministries.connections import connections_audio_file, parse_connections
from ministries.decoder import (
    DECODER_FFMPEG, SanitizeStats, aac_fallback_report,
    active_decode_cache, decode_audio, decode_plan,
    is_owned_aac, is_owned_flac, is_owned_mp3, is_owned_wav,
    iter_mono_windows, mp3_fallback_report, probe_report,
    sanitize_samples, scan_mp3, scan_mp4, shared_decode_cache)

SAMPLE_RATE = 16_000
WINDOW_SECONDS = 0.25
# No duration cap: analysis proceeds in time order, in a single streaming
# decode, so a long file is analysed in full instead of being cut off
# at 300 s, and is decoded only once instead of once per chunk.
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


def analyze_audio(audio_path: str, max_seconds: float | None = None) -> dict[str, Any]:
    """Analyse an audio file in time order, in full unless limited.

    max_seconds=None (the default) means the whole file: there is no
    duration cap. Passing max_seconds still limits the analysis to that
    many seconds from the start, as before. The 0.25 s windows are
    unchanged; decoding is a single streaming pass (owned
    WAV/FLAC/MP3 decoder ministry, FFmpeg otherwise), read one
    0.25 s window at a time in time order, so a long file is
    decoded once, never cut off, and never held whole in memory.
    """
    path = Path(audio_path).expanduser().resolve()
    if not path.is_file():
        raise FileNotFoundError(f"Audio file does not exist: {path}")
    if path.stat().st_size > 512 * 1024 * 1024:
        raise ValueError("Audio file exceeds the 512 MB safety limit")
    limit = max(1.0, float(max_seconds)) if max_seconds is not None else None
    wav_info = (is_owned_wav(path) or is_owned_flac(path)
                or is_owned_mp3(path) or is_owned_aac(path))
    if wav_info is not None:
        decoder_report = probe_report(path)
        probed = decoder_report["duration_sec"]
    else:
        mp3_scan = scan_mp3(path)
        mp4_scan = scan_mp4(path) if mp3_scan is None else None
        fallback_scan = mp3_scan or mp4_scan
        if shutil.which("ffmpeg") is None:
            if fallback_scan is not None \
                    and fallback_scan.fallback_reason is not None:
                raise ValueError(
                    f"{fallback_scan.fallback_reason}; FFmpeg "
                    "fallback is not installed, so this file "
                    "cannot be decoded honestly (WAV, FLAC, "
                    "owned MP3 and owned MP4/AAC work without "
                    "FFmpeg)")
            raise ValueError(
                "this format is not owned by TinyTunes yet and "
                "FFmpeg is not installed: WAV, FLAC, owned "
                "MP3 and owned MP4/AAC work without FFmpeg; "
                "other formats need FFmpeg on PATH")
        if mp3_scan is not None \
                and mp3_scan.fallback_reason is not None:
            decoder_report = mp3_fallback_report(mp3_scan)
        elif mp4_scan is not None \
                and mp4_scan.fallback_reason is not None:
            decoder_report = aac_fallback_report(mp4_scan)
        else:
            decoder_report = {"decoder": DECODER_FFMPEG,
                              "discards": None,
                              "exactness": "ffmpeg decode; "
                                           "discards not "
                                           "reported by ffmpeg"}
        probed = (_ffprobe_duration(path)
                  if shutil.which("ffprobe") else None)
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
    peak_position_rows: list[list[float]] = []
    # Melody observations per 50 ms frame during the streaming pass
    # (MelodyFramer: YIN/autocorrelation + centre-aligned lattice
    # candidates, rolling tail only — raw audio never held whole).
    # Frame count matches the established scheme (9409 for Kun).
    melody_framer = MelodyFramer()

    # Time-based sequence: one streaming decode, one window after
    # another. Owned WAV/FLAC/MP3/MP4-AAC streams through the decoder
    # ministry; other formats stream through one ffmpeg process.
    ffmpeg_san = SanitizeStats()

    def _windows():
        if active_decode_cache() is not None:
            # A5 shared decode: the coordinator opened a cache
            # scope because other ministries will hear this
            # same 16 kHz mono view (split/lattice) or sibling
            # views; decode once through the shared contract
            # and slice windows from the identical samples.
            # Samples equal the streaming path exactly
            # (streaming resampler == whole-buffer, same
            # native limit/sanitise/antiphase rules; regression
            # in tests/test_shared_decode.py). Core-only runs
            # never open a scope and keep streaming below.
            samples_all, report = decode_audio(
                path, SAMPLE_RATE, 1, limit)
            # Preserve the streaming report shape byte-for-byte:
            # FLAC prediction stats and the >2-channel
            # channel-conversion discard are decode_audio
            # report extras the streaming core never emitted
            # (other ministries still receive them unchanged
            # from their own decode_audio return).
            report.pop("prediction", None)
            if isinstance(report.get("discards"), list):
                report["discards"] = [
                    d for d in report["discards"]
                    if d.get("kind") != "channel-conversion"]
            decoder_report.clear()
            decoder_report.update(report)
            for start in range(0, len(samples_all), window_size):
                yield samples_all[start:start + window_size]
            return
        if wav_info is not None:
            for samples, report in iter_mono_windows(
                    path, SAMPLE_RATE, window_size, limit):
                # Report finalized in place at stream end
                # (MP3 discards need decode statistics).
                decoder_report.clear()
                decoder_report.update(report)
                yield samples
            return
        proc = subprocess.Popen(
            _stream_command(path, limit),
            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            while True:
                data = proc.stdout.read(window_bytes)
                if not data:
                    break
                count = len(data) // 4
                # B2/B8: FFmpeg float output is sanitised
                # like owned decode; counts named in discards.
                yield sanitize_samples(list(struct.unpack(
                    f"<{count}f", data[:count * 4])), ffmpeg_san)
        finally:
            if proc.poll() is None:
                proc.kill()
            proc.wait()
            stderr = proc.stderr.read().decode(
                "utf-8", errors="replace")
            proc.stdout.close()
            proc.stderr.close()
        if proc.returncode != 0:
            message = stderr.strip()[-400:]
            raise ValueError(
                f"ffmpeg could not decode the audio: {message}")

    start_sec = 0.0
    window_durations: list[float] = []
    for samples in _windows():
        count = len(samples)
        decoded_seconds += count / SAMPLE_RATE
        if count == 0:
            break
        # G4 seam tail (2026-12-14): a tail under half a
        # window used to be dropped from the timeline while
        # duration/story kept it (2.125 s file, timeline and
        # sections ending 2.0 s, self-check passed). Every
        # non-empty tail is now the final partial window,
        # measured at its actual length, so duration,
        # timeline, sections and naming story end together.
        if True:
            bands, sum_sq, sub_rms = band_filters.process_window(samples)
            picture_rows.append(_picture_row(samples, picture_coeffs))
            _pk_row, _pos_row = _peakiness_and_position_row(samples, peakiness_coeffs)
            peakiness_rows.append(_pk_row)
            peak_position_rows.append(_pos_row)
            rms = math.sqrt(sum_sq / len(samples))
            rms_db = 20.0 * math.log10(max(rms, 1e-7))
            # Melody observations via MelodyFramer: 0.1 s frame,
            # 0.05 s hop, lattice candidates centre-aligned
            # (queued until the centred 4096 frame is available).
            melody_framer.push_window(samples)
            energies.append(rms_db)
            sub_energies.append(sub_rms)
            window_durations.append(len(samples) / SAMPLE_RATE)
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

    san_entry = ffmpeg_san.discard()
    if san_entry is not None:
        discards = decoder_report.get("discards")
        if discards is None:
            decoder_report["discards"] = [san_entry, {
                "kind": "ffmpeg-discards-unknown",
                "detail": "encoder discards not reported by "
                          "ffmpeg; unknown, not absent"}]
        else:
            decoder_report["discards"] = [
                d for d in discards
                if d.get("kind") != "sample-sanitisation"] + [san_entry]

    starts = [frame["start_sec"] for frame in frames]
    primary_beat_times, _ = _detect_onsets(
        sub_energies, starts, durations=window_durations)
    fast_beat_times, _ = _detect_onsets(
        sub_energies, starts, min_gap_sec=ONSET_FAST_MIN_GAP_SEC,
        durations=window_durations)
    ultra_beat_times, _ = _detect_onsets(
        sub_energies, starts, min_gap_sec=ONSET_ULTRA_MIN_GAP_SEC,
        durations=window_durations)
    # G1: reported beats/onset_count are the grid the tempo
    # came from (fast/ultra promoted only on tight support),
    # not the primary grid with its count halved above 150 BPM.
    (beat_times, tempo, tempo_window,
     tempo_support) = _select_beats_with_support(
        primary_beat_times, decoded_seconds,
        fast_beat_times, ultra_beat_times)
    for beat in beat_times:
        index = int(beat / WINDOW_SECONDS)
        if 0 <= index < len(frames):
            frames[index]["onset"] = True

    section_spans = _build_sections(energies)
    sections: list[dict[str, Any]] = []
    for start, end, label in section_spans:
        for frame in frames[start:end]:
            frame["energy"] = label
        sections.append({
            "start_sec": frames[start]["start_sec"],
            "end_sec": frames[end - 1]["end_sec"],
            "label": label,
            "section_basis": "loudness",
            "naming_story": [],
            "story": f"{label} loudness section; naming not run; musical structure UNKNOWN",
        })
    arc = _build_arc(frames, section_spans, beat_times)

    # Melody: Viterbi line-following over lattice candidates.
    # One entry per 50 ms frame. Pitch-null schema (B6/B10/G6):
    # pitch_hz is float or null -- null where no supported
    # pitch observation exists (silence, DC, clicks, isolated
    # impulse, long gaps); source is yin/ac/interp for a
    # reported pitch and "none" exactly where pitch is null;
    # median_pitch_hz is the median of non-null pitches, or
    # null when there are none. No pitch is invented.
    melody_pitch, melody_source, melody_contested = melody_framer.finish()
    melody_yin, melody_ac = melody_framer.yin, melody_framer.ac
    voiced_pitch = [p for p in melody_pitch if p is not None]
    melody = {
        "frame_sec": MELODY_FRAME_SEC,
        "method": "viterbi line-following over top-2 harmonic-lattice candidates (centre-aligned 4096 frame, 50-880 Hz, harmonic suppression), YIN/autocorrelation fallback only with no candidate; 0.1-semitone grid, transition 1.0/semitone; contested = rival candidate >= half score and >200 cents away (polyphony unknown marking); pitch_hz null (source none) where no supported pitch observation exists -- unsupported transient runs under 3 frames, gaps over 6 frames, leading/trailing unobserved frames; median_pitch_hz null when no frame has a pitch",
        "pitch_hz": [round(p, 2) if p is not None else None
                     for p in melody_pitch],
        "median_pitch_hz": (round(statistics.median(voiced_pitch), 2)
                            if voiced_pitch else None),
        "voiced_frames": len(voiced_pitch),
        "pitch_null_frames": len(melody_pitch) - len(voiced_pitch),
        "source": melody_source,
        "contested": melody_contested,
        "contested_frames": sum(melody_contested),
        "yin_frames": sum(1 for v in melody_yin if v is not None),
        "ac_only_frames": sum(1 for y, a in zip(melody_yin, melody_ac) if y is None and a is not None),
        "interp_frames": sum(1 for s in melody_source if s == "interp"),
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
        "peak_position_windows": peak_position_rows,
        "median": round(statistics.median(flat_peakiness), 2) if flat_peakiness else None,
    }

    duration = decoded_seconds
    # B7/G5: no windows -> no level was measured; report
    # null, never an invented -120 dB (silence itself reads
    # the unified -140 dB floor in measured windows).
    average_db = statistics.mean(energies) if energies else None
    peak_db = max(energies) if energies else None
    self_check = _self_check(frames, duration, beat_times, sections, arc, picture_freqs, picture_rows)
    tempo_window_sec = [round(tempo_window[0], 2), round(tempo_window[1], 2)] if tempo_window else None
    unknowns, unknowns_timeline = _build_unknowns(
        frames, duration, beat_times, tempo, tempo_window_sec,
        sections, picture_freqs, picture_rows,
        source={"decoder": decoder_report["decoder"],
                "discards": decoder_report["discards"],
                "decoder_report": decoder_report})
    result = {
        "schema_version": AUDIO_PERCEPTION_SCHEMA,
        "proof_state_schema": PROOF_STATE_SCHEMA,
        "proof": proof_state_metadata(),
        "source": {
            "path": str(path),
            "file_name": path.name,
            "file_size_bytes": path.stat().st_size,
            "duration_sec": round(duration, 3),
            "probed_duration_sec": probed,
            "sample_rate_hz": SAMPLE_RATE,
            "channels": 1,
            "decoder": decoder_report["decoder"],
            "discards": decoder_report["discards"],
            "decoder_report": decoder_report,
        },
        "summary": {
            "average_rms_db": (round(average_db, 2)
                               if average_db is not None else None),
            "peak_rms_db": (round(peak_db, 2)
                            if peak_db is not None else None),
            "too_short": duration < WINDOW_SECONDS / 2,
            "dynamic_range_db": _dynamic_range_db(energies),
            "estimated_tempo_bpm": tempo,
            "tempo_window_sec": tempo_window_sec,
            "tempo_support_fraction": (round(tempo_support, 4)
                                       if tempo_support is not None
                                       else None),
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
            "Tempo is reported only when 60-second windows agree on one tight, repeated beat; otherwise it is null (unknown), never a blend of different feels. Onsets are detected in 31.25 ms slices; primary onsets closer than 0.40 s are one event; a fast pass resolves 150-240 BPM only on tight support (>=0.75) and an ultra pass 241-360 BPM only on support >=0.90, and the reported onsets are the grid the tempo came from; click sweep 60-300 BPM onset count approx clicks and tempo within 2 BPM or honest null (2026-12-14). Sound already loud in the first slice is an onset at t=0; a quieter file start is not claimed. Onset values are estimates and can be wrong for sparse or highly syncopated audio.",
            "The picture measures 64 log-spaced frequency bins (50-8000 Hz) in each 0.25 s window, in dB relative to full scale; it is the tool's picture of the situation, not an image file. A 0.25 s window cannot separate tones closer than about 4 Hz, so 64 is the finest count whose lowest bins still add distinct information.",
            "The arc lists one part per section with its measured loudness, band balance, onset rate, and change from the previous part; it names no musical structure — the labels and numbers are the tool's own.",
            "The melody is one tracked pitch per 50 ms frame, from a Viterbi line-following tracker over top-2 harmonic-lattice candidates (YIN/autocorrelation fallback only where no candidate exists; stdlib-only). It follows one candidate line through dominance changes in polyphonic music rather than switching to the loudest voice, so which line it follows is a continuity choice, not a claim that the line is the melody; frames with a rival candidate are marked contested (polyphony unknown marking). The per-frame source says whether YIN anchored (yin), autocorrelation filled (ac), or neither (interp: bridged gap or candidate-only frame). Where no supported pitch observation exists -- silence, DC, clicks, an isolated impulse, gaps over 6 frames, leading/trailing unobserved frames -- pitch_hz is null and source is none, and median_pitch_hz is null when no frame has a pitch; a pitched event under 3 frames (150 ms of hops) is reported as no pitch, not guessed. It is a line, not a transcription: it names no notes, instruments, or words.",
            "The separation reports, per window, the fraction of the picture energy that is holding (harmonic: a sustained note, steady across windows) and, by subtraction, the fraction that is hitting (percussive: a burst across frequencies). The split is by behaviour, not by instrument, and it is measured from the coarse 0.25 s picture, so transients repeating at the window rate read partly holding, and percussion under a loud sustained sound registers by its energy share. It names no instruments.",
            "The timbre reports, per window, a spectral fingerprint from the picture: the centroid (brightness), the flatness (near 0 tonal, near 1 noise-like), and the rolloff (the frequency below which 85% of the picture energy sits), with the file's medians; silent windows are null. It is texture, not naming: it distinguishes holding from hitting but does not identify instruments, because inside the holding part the instruments are still blended.",
            "The peakiness reports, per window and picture bin, how concentrated the energy inside the bin is (peak power over median power across 5 sub-frequencies): near 1 for flat noise, large for a harmonic peak. It is concentration structure the smoothed picture discards; it stores no phase and no fine magnitudes, and names nothing.",
            "The self-check verifies the tool's own output every run — band shares in range, silent windows zero, timeline unbroken and ending at the duration (a dropped seam tail fails), onsets matching, sections covering the whole duration, arc matching, picture shaped — and reports pass or fail; a failure reports, it does not change the numbers. A file under half a window (0.125 s) is explicit too-short: self-check fails, summary levels are null when no window was measured, and no level is invented. Silence reads one floor everywhere: -140 dB for RMS, slices and picture bins.",
            "Unknowns are reported per file and per window (Stage 1): each names what the tool could not determine, with the measured evidence from that file's own numbers. Naming the content of an unknown needs a hearer and is Stage 2, not this tool.",
            "The tool does not upload audio and should only be given files the caller is authorized to analyze.",
        ],
    }
    result["confidence"] = build_confidence(result)
    return result


def _run_stdio() -> int:
    for line in sys.stdin:
        if not line.strip():
            continue
        try:
            request = json.loads(line)
            if request.get("tool") not in (None, "analyze_audio"):
                raise ValueError("Unknown tool; use analyze_audio")
            result = analyze_audio(request["audio_path"], request.get("max_seconds"))
            if request.get("connections"):
                result["connections"] = connections_audio_file(
                    request["audio_path"], request["connections"],
                    result["picture"]["windows_db"], request.get("max_seconds"),
                    picture_duration=result["source"]["duration_sec"])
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
    parser.add_argument("--split-prefix", default=None,
                        help="Also split holding/hitting layers (split ministry) "
                             "to PREFIX-holding.wav and PREFIX-hitting.wav")
    parser.add_argument("--partials-prefix", default=None,
                        help="Also rebuild stereo partials + residual "
                             "(partials ministry) to PREFIX-partials.wav")
    parser.add_argument("--lattice-prefix", default=None,
                        help="Also write geometric lattice layers (lattice ministry) "
                             "to PREFIX-lattice-1/2/residual.wav")
    parser.add_argument("--partials-data-prefix", default=None,
                        help="Also save partials information to "
                             "PREFIX-partials.ttp (partials data ministry)")
    parser.add_argument("--decode-partials", default=None,
                        help="Rebuild audio from a saved .ttp file only; "
                             "writes --decode-out WAV and prints JSON")
    parser.add_argument("--decode-out", default="decoded-partials.wav",
                        help="Output WAV for --decode-partials")
    parser.add_argument("--stereo", action="store_true",
                        help="Also provide stereo + full-band fields "
                             "(stereo ministry): balance, correlation, "
                             "width, treble above 8/12 kHz per 5 s")
    parser.add_argument("--fingerprint", action="store_true",
                        help="Also provide harmonic fingerprint "
                             "(fingerprint ministry): harmonics, "
                             "odd/even, formant peak as naming evidence")
    parser.add_argument("--eye-prefix", default=None,
                        help="Also write owner-eye visual page to "
                             "PREFIX-eye.html (eye ministry)")
    parser.add_argument("--naming", action="store_true",
                        help="Also name what is sounding (naming ministry), "
                             "evidence-labelled, texture only")
    parser.add_argument("--evidence", action="store_true",
                        help="Also provide instrument-evidence + "
                             "voice-presence channels (evidence "
                             "ministry): family scores ranked, "
                             "proof_state tuned-on-known, identity "
                             "UNKNOWN")
    parser.add_argument("--ml-export-prefix", default=None,
                        help="Also export ML tensors + compact construction "
                             "partials to PREFIX-ml.ttml (ML ministry, "
                             "safetensors-compatible, docs/ml-format.md)")
    parser.add_argument("--connections", nargs="?", const="all", default=None,
                        help="Also emit connections/v2 fields: all or "
                             "comma list formant,independence,lattice,split,phase,stereo")
    parser.add_argument("--listen", action="store_true",
                        help="With --split-prefix, also render the holding layer "
                             "clean listening render (vol 101%%, no EQ)")
    args = parser.parse_args()
    try:
        return _dispatch(args, parser)
    except (OSError, ValueError) as error:
        # B1/B3 honest refusal: empty/fake/missing/undecodable
        # input is a structured JSON refusal with a nonzero
        # exit, never a raw traceback. Decoder errors are
        # ValueError subclasses; file errors are OSError.
        print(json.dumps({
            "ok": False,
            "refusal": True,
            "error": str(error),
            "error_kind": type(error).__name__,
            "audio_path": args.audio_path,
        }, indent=2))
        return 1


def _dispatch(args, parser) -> int:
    if args.stdio:
        return _run_stdio()
    if args.decode_partials:
        print(json.dumps(decode_partials_file(
            args.decode_partials, args.decode_out), indent=2))
        return 0
    if not args.audio_path:
        parser.error("audio_path is required unless --stdio is used")
    # A5 shared decode scope: opened only when a ministry
    # beyond the core will decode, so core-only (and eye-only)
    # runs keep the streaming never-held-whole path. The plan
    # names every view this dispatch will request -- core
    # 16 kHz mono, split/lattice same view, fingerprint/
    # naming/evidence 44.1 kHz mono, partials/partials-data/
    # stereo/ML 44.1 kHz stereo -- so each view decodes once
    # and is evicted after its last ministry. Core limit is
    # max(1.0, max_seconds) inside analyze_audio while
    # ministries receive max_seconds raw; below 1 s those are
    # honestly different views and decode separately.
    core_limit = (max(1.0, float(args.max_seconds))
                  if args.max_seconds is not None else None)
    views = [(SAMPLE_RATE, 1, core_limit)]
    if args.split_prefix:
        views.append((SAMPLE_RATE, 1, args.max_seconds))
    if args.partials_prefix:
        views.append((STEREO_SR, 2, args.max_seconds))
    if args.partials_data_prefix:
        views.append((STEREO_SR, 2, args.max_seconds))
    if args.stereo:
        views.append((STEREO_SR, 2, args.max_seconds))
    if args.fingerprint:
        views.append((NAMING_SR, 1, args.max_seconds))
    if args.naming:
        views.append((NAMING_SR, 1, args.max_seconds))
    if args.lattice_prefix:
        views.append((SAMPLE_RATE, 1, args.max_seconds))
    if args.evidence:
        views.append((NAMING_SR, 1, args.max_seconds))
    if args.ml_export_prefix:
        views.append((STEREO_SR, 2, args.max_seconds))
    connections = getattr(args, "connections", None)
    if connections:
        parse_connections(connections)
        views.append((SAMPLE_RATE, 1, args.max_seconds))
        if "stereo" in parse_connections(connections):
            views.append((STEREO_SR, 2, args.max_seconds))
    if len(views) == 1:
        result = _dispatch_report(args)
    else:
        with shared_decode_cache(
                decode_plan(args.audio_path, views)):
            result = _dispatch_report(args)
    print(json.dumps(result, indent=2))
    return 0


def _dispatch_report(args) -> dict[str, Any]:
    result = analyze_audio(args.audio_path, args.max_seconds)
    if getattr(args, "connections", None):
        result["connections"] = connections_audio_file(
            args.audio_path, args.connections,
            result["picture"]["windows_db"], args.max_seconds,
            picture_duration=result["source"]["duration_sec"])
    if args.split_prefix:
        result["split"] = split_audio_file(
            args.audio_path, args.split_prefix, args.max_seconds)
        if args.listen:
            result["listening"] = listening_render(
                result["split"]["holding_wav"],
                f"{args.split_prefix}-holding-listening.mp3")
    if args.partials_prefix:
        result["partials"] = partials_audio_file(
            args.audio_path, args.partials_prefix, args.max_seconds)
    if args.partials_data_prefix:
        result["partials_data"] = partials_data_audio_file(
            args.audio_path, args.partials_data_prefix, args.max_seconds)
    if args.stereo:
        result["stereo"] = stereo_audio_file(
            args.audio_path, args.max_seconds)
    if args.fingerprint:
        result["fingerprint"] = fingerprint_audio_file(
            args.audio_path, args.max_seconds)
    if args.naming:
        result["naming"] = naming_audio_file(
            args.audio_path, args.max_seconds)
        join_naming_story(result["sections"], result["naming"])
        if "confidence" in result["naming"]:
            result["confidence"]["naming"] = result["naming"]["confidence"]
    if args.lattice_prefix:
        result["lattice"] = lattice_audio_file(
            args.audio_path, args.lattice_prefix, args.max_seconds)
    if args.evidence:
        evidence = evidence_audio_file(
            args.audio_path, args.max_seconds,
            melody=result.get("melody"))
        result["instrument_evidence"] = evidence["instrument_evidence"]
        result["voice_presence"] = evidence["voice_presence"]
    if args.ml_export_prefix:
        result["ml_export"] = ml_export_audio_file(
            result, args.audio_path, args.ml_export_prefix, args.max_seconds)
    if args.eye_prefix:
        result["eye"] = write_eye_page(result, args.eye_prefix)
    return result


if __name__ == "__main__":
    raise SystemExit(main())
