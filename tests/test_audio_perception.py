import json
import math
import subprocess
import sys
import tempfile
import unittest
import wave
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from audio_perception import PICTURE_BINS, SAMPLE_RATE, _BandFilters, _biquad_coefficients, _build_arc, _build_sections, _build_unknowns, _detect_onsets, _distance_transform_min, _dynamic_range_db, _estimate_tempo, _picture_coefficients, _picture_frequencies, _picture_row, _pitch_window, _self_check, _separation, _timbre, _track_melody, analyze_audio

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "audio_perception.py"


class AudioPerceptionTests(unittest.TestCase):
    def make_fixture(self, directory: str) -> Path:
        path = Path(directory) / "fixture.wav"
        sample_rate = 16_000
        duration = 1.0
        frames = bytearray()
        for index in range(int(sample_rate * duration)):
            value = int(0.35 * 32767 * math.sin(2 * math.pi * 440 * index / sample_rate))
            frames.extend(value.to_bytes(2, byteorder="little", signed=True))
        with wave.open(str(path), "wb") as output:
            output.setnchannels(1)
            output.setsampwidth(2)
            output.setframerate(sample_rate)
            output.writeframes(frames)
        return path

    def test_cli_returns_signal_schema(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = self.make_fixture(directory)
            result = subprocess.run(
                ["python3", str(SCRIPT), str(fixture), "--max-seconds", "1"],
                check=True,
                capture_output=True,
                text=True,
            )
            payload = json.loads(result.stdout)
            self.assertEqual(payload["schema_version"], "tinytunes.audio-perception/v2")
            self.assertGreater(payload["source"]["duration_sec"], 0)
            self.assertGreater(len(payload["timeline"]), 0)

    def make_long_fixture(self, directory: str, duration: float = 301.0) -> Path:
        # 400 Hz at 16 kHz repeats exactly every 40 samples, so a long
        # fixture can be built by repeating one cycle instead of computing
        # a sine per sample.
        path = Path(directory) / "long_fixture.wav"
        sample_rate = 16_000
        cycle = bytearray()
        for index in range(40):
            value = int(0.35 * 32767 * math.sin(2 * math.pi * 400 * index / sample_rate))
            cycle.extend(value.to_bytes(2, byteorder="little", signed=True))
        total_samples = int(sample_rate * duration)
        frames = bytes(cycle) * (total_samples // 40)
        with wave.open(str(path), "wb") as output:
            output.setnchannels(1)
            output.setsampwidth(2)
            output.setframerate(sample_rate)
            output.writeframes(frames)
        return path

    def test_full_file_beyond_old_300s_cap_and_max_seconds_still_limits(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = self.make_long_fixture(directory)
            # No --max-seconds: the whole 301 s file must be analysed.
            result = subprocess.run(
                ["python3", str(SCRIPT), str(fixture)],
                check=True,
                capture_output=True,
                text=True,
            )
            payload = json.loads(result.stdout)
            self.assertGreater(payload["source"]["duration_sec"], 300)
            self.assertGreater(payload["source"]["probed_duration_sec"], 300)
            self.assertGreater(len(payload["timeline"]), 1200)
            self.assertGreater(payload["timeline"][-1]["end_sec"], 300)
            # --max-seconds still limits an analysis when asked.
            limited = subprocess.run(
                ["python3", str(SCRIPT), str(fixture), "--max-seconds", "1"],
                check=True,
                capture_output=True,
                text=True,
            )
            limited_payload = json.loads(limited.stdout)
            self.assertLessEqual(limited_payload["source"]["duration_sec"], 1.01)
            self.assertEqual(len(limited_payload["timeline"]), 4)

    def test_band_filters_measure_real_band_energy(self):
        # Annual exam 2026-12-09: the old Goertzel bands reported a
        # 100 Hz tone as mid. The filter bands must put each pure tone
        # in its own band (> 0.8), after the filters have settled.
        # The fused sum of squares must match a separate sum() pass
        # to ~1e-12 relative — NOT bit-identical, because CPython's
        # sum() uses compensated summation while the filter loop adds
        # naively (measured diff ~5e-13 on a sum of ~245), far below
        # the 0.01 dB rounding of rms_db.
        for frequency, band in [(100, "bass"), (200, "bass"), (440, "mid"), (880, "mid"), (3000, "treble")]:
            filters = _BandFilters()
            bands = None
            for window in range(8):
                samples = [
                    0.35 * math.sin(2 * math.pi * frequency * (window * 4000 + i) / SAMPLE_RATE)
                    for i in range(4000)
                ]
                bands, sum_sq, sub_rms = filters.process_window(samples)
            self.assertGreater(bands[band], 0.8, f"{frequency} Hz should be {band}: {bands}")
            self.assertAlmostEqual(bands["bass"] + bands["mid"] + bands["treble"], 1.0, places=4)
        filters = _BandFilters()
        samples = [0.35 * math.sin(2 * math.pi * 440 * i / SAMPLE_RATE) for i in range(4000)]
        _, sum_sq, sub_rms = filters.process_window(samples)
        separate = sum(sample * sample for sample in samples)
        self.assertAlmostEqual(sum_sq, separate, delta=1e-9)
        self.assertLess(abs(sum_sq - separate) / separate, 1e-12)
        # Sub-window RMS values: 8 slices, each about the tone's RMS.
        self.assertEqual(len(sub_rms), 8)
        for value in sub_rms:
            self.assertAlmostEqual(value, 0.35 / math.sqrt(2), delta=0.01)
        # Silence: no energy, all bands zero, not a division error.
        filters = _BandFilters()
        bands, sum_sq, sub_rms = filters.process_window([0.0] * 4000)
        self.assertEqual(bands, {"bass": 0.0, "mid": 0.0, "treble": 0.0})
        self.assertEqual(sum_sq, 0.0)
        self.assertEqual(sub_rms, (0.0,) * 8)
        # Coefficients match the RBJ biquad formula they implement.
        w0 = 2.0 * math.pi * 250 / SAMPLE_RATE
        alpha = math.sin(w0) / (2.0 * 0.541196100146)
        b0, _, _, _, _ = _biquad_coefficients("lowpass", 250, 0.541196100146)
        self.assertAlmostEqual(b0, ((1.0 - math.cos(w0)) / 2.0) / (1.0 + alpha), places=12)

    def test_silent_windows_report_zero_bands_and_shares_never_exceed_one(self):
        # Deep listening 2026-12-09: Kun's 470.0 s window (RMS
        # -116.69 dB) reported bass 290.65, and a synthetic
        # burst-then-faint fixture reported bass 29,017,250 — the
        # filters' state from the previous loud window dwarfs a
        # near-silent window's own energy. Below -60 dB the bands are
        # 0; and the first window after a level drop read bass 2.47,
        # so no share may exceed 1.0.
        filters = _BandFilters()
        loud = [
            0.8 * math.sin(2 * math.pi * 100 * (w * 4000 + i) / SAMPLE_RATE)
            for w in range(2) for i in range(4000)
        ]
        for start in (0, 4000):
            filters.process_window(loud[start:start + 4000])
        faint = [1e-5 * math.sin(2 * math.pi * 100 * i / SAMPLE_RATE) for i in range(4000)]
        bands, _, _ = filters.process_window(faint)
        self.assertEqual(bands, {"bass": 0.0, "mid": 0.0, "treble": 0.0})
        # Carryover in a sounding window: loud 100 Hz, then the same
        # tone 18 dB quieter — the first quieter window's bass share
        # must be 1.0, not 2.47.
        filters = _BandFilters()
        for window in range(4):
            samples = [
                0.9 * math.sin(2 * math.pi * 100 * (window * 4000 + i) / SAMPLE_RATE)
                for i in range(4000)
            ]
            filters.process_window(samples)
        samples = [
            0.05 * math.sin(2 * math.pi * 100 * i / SAMPLE_RATE)
            for i in range(4000)
        ]
        bands, _, _ = filters.process_window(samples)
        self.assertEqual(bands["bass"], 1.0)
        self.assertLessEqual(bands["mid"], 1.0)
        self.assertLessEqual(bands["treble"], 1.0)

    def test_picture_row_peaks_at_the_tone_frequency(self):
        # Picture feature 2026-12-09 (64 bins, the pure count from the
        # 1-199 sweep): a pure tone's loudest bin must be the bin nearest
        # its frequency, and silence must read the -140 dB floor
        # (G5 unified silence floor, 2026-12-14).
        freqs = _picture_frequencies()
        coeffs = _picture_coefficients(freqs)
        self.assertEqual(len(freqs), PICTURE_BINS)
        for tone, tol in [(100, 10), (440, 40)]:
            samples = [
                0.35 * math.sin(2 * math.pi * tone * i / SAMPLE_RATE)
                for i in range(4000)
            ]
            row = _picture_row(samples, coeffs)
            self.assertEqual(len(row), PICTURE_BINS)
            peak = freqs[row.index(max(row))]
            self.assertAlmostEqual(peak, tone, delta=tol)
            self.assertLessEqual(max(row), 0.0)
        row = _picture_row([0.0] * 4000, coeffs)
        self.assertEqual(row, [-140.0] * PICTURE_BINS)

    def test_cli_picture_present_and_consistent(self):
        # End to end: the picture rides with the analysis — 64
        # frequencies, one row per timeline window, peak bin near the
        # fixture's 440 Hz tone.
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_fixture(directory)
            result = analyze_audio(str(path))
        picture = result["picture"]
        self.assertEqual(len(picture["frequencies_hz"]), PICTURE_BINS)
        self.assertEqual(len(picture["windows_db"]), len(result["timeline"]))
        for row in picture["windows_db"]:
            self.assertEqual(len(row), PICTURE_BINS)
        peak = picture["frequencies_hz"][
            picture["windows_db"][0].index(max(picture["windows_db"][0]))
        ]
        self.assertAlmostEqual(peak, 440, delta=40)

    def test_build_arc_reports_measured_change(self):
        # Arc feature 2026-12-09: one part per section, each with its
        # measured loudness, bands and onset rate, and the change from
        # the part before. No musical names anywhere.
        frames = []
        for i in range(16):
            loud = i >= 8
            frames.append({
                "start_sec": i * 0.25,
                "end_sec": (i + 1) * 0.25,
                "rms_db": -10.97 if loud else -23.01,
                "bands": {"bass": 0.5 if loud else 0.2, "mid": 0.5 if loud else 0.8, "treble": 0.0},
                "onset": i in (0, 8, 9),
            })
        arc = _build_arc(frames, [(0, 8, "quiet"), (8, 16, "peak")])
        self.assertEqual(len(arc), 2)
        self.assertEqual(arc[0]["change_db"], None)
        self.assertEqual(arc[0]["bass_change"], None)
        self.assertEqual(arc[0]["mean_rms_db"], -23.01)
        self.assertEqual(arc[0]["bands"]["bass"], 0.2)
        self.assertEqual(arc[0]["onset_count"], 1)
        self.assertEqual(arc[0]["onsets_per_minute"], 30.0)
        self.assertAlmostEqual(arc[1]["change_db"], 12.04, places=2)
        self.assertAlmostEqual(arc[1]["bass_change"], 0.3, places=3)
        self.assertEqual(arc[1]["onset_count"], 2)
        self.assertEqual(arc[1]["onsets_per_minute"], 60.0)
        self.assertEqual(arc[1]["label"], "peak")
        self.assertEqual(_build_arc([], []), [])
        self.assertEqual(_build_arc(frames, []), [])

    def test_cli_arc_matches_sections(self):
        # End to end: a quiet-then-loud step file's arc has two parts,
        # the second about 12 dB louder than the first.
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "step.wav"
            sample_rate = 16_000
            frames = bytearray()
            for index in range(int(sample_rate * 4.0)):
                amp = 0.10 if index < sample_rate * 2 else 0.40
                value = int(amp * 32767 * math.sin(2 * math.pi * 440 * index / sample_rate))
                frames.extend(value.to_bytes(2, byteorder="little", signed=True))
            with wave.open(str(path), "wb") as output:
                output.setnchannels(1)
                output.setsampwidth(2)
                output.setframerate(sample_rate)
                output.writeframes(bytes(frames))
            result = analyze_audio(str(path))
        arc = result["arc"]
        self.assertEqual(len(arc), len(result["sections"]))
        self.assertEqual(len(arc), 2)
        self.assertEqual([p["label"] for p in arc], ["quiet", "peak"])
        self.assertAlmostEqual(arc[1]["change_db"], 12.04, delta=0.5)

    def test_self_check_passes_and_catches_the_old_defect(self):
        # Self-check feature 2026-12-09: seven invariants over the
        # tool's own output. A clean output passes all seven; the old
        # band defect (bass 290.65) must fail bands_in_range.
        frames = []
        for i in range(8):
            frames.append({
                "start_sec": round(i * 0.25, 3),
                "end_sec": round((i + 1) * 0.25, 3),
                "rms_db": -20.0,
                "bands": {"bass": 0.4, "mid": 0.5, "treble": 0.1},
                "onset": i == 0,
            })
        beats = [0.0]
        sections = [{"start_sec": 0.0, "end_sec": 2.0, "label": "steady"}]
        arc = [{"start_sec": 0.0, "end_sec": 2.0, "label": "steady"}]
        freqs = [50.0 * (160.0 ** (i / 63.0)) for i in range(64)]
        rows = [[-20.0] * 64 for _ in range(8)]
        result = _self_check(frames, 2.0, beats, sections, arc, freqs, rows)
        self.assertTrue(result["passed"])
        self.assertEqual(len(result["checks"]), 7)
        self.assertTrue(all(c["passed"] for c in result["checks"]))
        frames[0]["bands"]["bass"] = 290.65
        result = _self_check(frames, 2.0, beats, sections, arc, freqs, rows)
        self.assertFalse(result["passed"])
        failed = [c["name"] for c in result["checks"] if not c["passed"]]
        self.assertIn("bands_in_range", failed)
        # Rounding: a duration a hair below the last frame end (float
        # accumulation, as in Weight of Reason's 178.678) still passes
        # the timeline check — the stored times are 3-decimal.
        frames[0]["bands"]["bass"] = 0.4
        result = _self_check(frames, 2.0 - 1e-9, beats, sections, arc, freqs, rows)
        self.assertTrue(result["passed"])

    def test_cli_self_check_passes(self):
        # End to end: a clean analysis self-checks pass, all seven.
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_fixture(directory)
            result = analyze_audio(str(path))
        self_check = result["self_check"]
        self.assertTrue(self_check["passed"])
        self.assertEqual(len(self_check["checks"]), 7)
        self.assertTrue(all(c["passed"] for c in self_check["checks"]))

    def test_build_unknowns_names_the_gaps(self):
        # Stage 1 Unknowns 2026-12-10: seven per-file kinds, each with
        # measured evidence, plus a per-window timeline of the windows
        # that carry an unknown. The tempo support stays per-file: it
        # fires on nearly every window and would drown the timeline.
        frames = []
        for i in range(16):
            frames.append({
                "start_sec": round(i * 0.25, 3),
                "end_sec": round((i + 1) * 0.25, 3),
                "rms_db": -70.0 if i == 0 else -20.0,
                "bands": {"bass": 0.4, "mid": 0.5, "treble": 0.1},
                "onset": i in (4, 6),
            })
        beats = [1.0, 1.44]
        sections = [{"start_sec": 0.0, "end_sec": 4.0, "label": "steady"}]
        freqs = [50.0 * (160.0 ** (i / 63.0)) for i in range(64)]
        rows = []
        for i in range(16):
            row = [-20.0] * 64
            row[0 if i == 1 else 32] = -10.0
            rows.append(row)
        unknowns, timeline = _build_unknowns(frames, 4.0, beats, 91, [0.0, 4.0], sections, freqs, rows)
        topics = [u["topic"] for u in unknowns]
        self.assertEqual(topics, ["tempo", "content", "fast_beats", "silent_windows", "picture_range", "sections", "stereo_space"])
        tempo = unknowns[0]
        self.assertIn("91 BPM is unverified", tempo["what"])
        self.assertIn("[0.0, 4.0]", tempo["evidence"])
        fast = unknowns[2]
        self.assertIn("1 of 1 gaps", fast["evidence"])
        silent = unknowns[3]
        self.assertIn("1 of 16 windows", silent["evidence"])
        self.assertEqual([t["start_sec"] for t in timeline], [0.0, 0.25, 1.25])
        self.assertEqual(timeline[0]["unknowns"], ["silent"])
        self.assertEqual(timeline[1]["unknowns"], ["picture_edge"])
        self.assertEqual(timeline[2]["unknowns"], ["floor_gap"])

    def test_cli_unknowns_present(self):
        # End to end: a clean analysis reports its Stage 1 unknowns —
        # tempo unknown on a steady tone, content always, and an empty
        # per-window timeline when no window carries an unknown.
        with tempfile.TemporaryDirectory() as directory:
            path = self.make_fixture(directory)
            result = analyze_audio(str(path))
        topics = [u["topic"] for u in result["unknowns"]]
        # REPORT integration adds the lossless encoder_discards
        # statement for the WAV fixture (additive, step 5).
        self.assertEqual(topics, ["tempo", "content", "fast_beats", "picture_range", "sections", "stereo_space", "encoder_discards"])
        self.assertEqual(result["unknowns"][0]["what"], "tempo unknown")
        self.assertEqual(result["unknowns_timeline"], [])

    def test_sections_mark_sustained_level_changes(self):
        # Annual exam 2026-12-09: quartile sections called a
        # quiet-then-loud file one "steady" section. A sustained
        # level change must cut a new section; silence and a steady
        # tone must stay one section each.
        self.assertEqual(
            _build_sections([-23.01] * 8 + [-10.97] * 8),
            [(0, 8, "quiet"), (8, 16, "peak")],
        )
        self.assertEqual(_build_sections([-140.0] * 8), [(0, 8, "quiet")])
        self.assertEqual(_build_sections([-12.13] * 8), [(0, 8, "steady")])
        self.assertEqual(_build_sections([]), [])
        # A brief 1 s loud burst inside quiet audio is not a section:
        # one section only. Its label is "steady", not "quiet", because
        # the burst lifts the section mean to -20.6 dB, within 12 dB
        # of the -11 dB peak — the label follows the section mean.
        self.assertEqual(
            _build_sections([-23.0] * 8 + [-11.0] * 4 + [-23.0] * 8),
            [(0, 20, "steady")],
        )

    def test_adjacent_same_label_sections_are_merged(self):
        # Owner-verified 2026-12-09: Kun's opening came back as three
        # quiet pieces because a near-silent start drags the running
        # section mean, so the detector cuts twice inside one quiet
        # stretch. Neighbours that land on the same label are one
        # stretch, not three; the peak section after it is untouched.
        self.assertEqual(
            _build_sections([-140.0, -131.0] + [-22.0] * 40 + [-10.0] * 16),
            [(0, 42, "quiet"), (42, 58, "peak")],
        )

    def test_slice_detector_separates_beats_043s_apart(self):
        # Z-perfection 2026-12-09: the old per-window detector dropped
        # the quieter of two beats in adjacent windows (140 BPM: 15
        # of 24). Detection now runs on the 31.25 ms slice stream:
        # two bursts 0.44 s apart are 14 slices apart, so both are
        # peaks; a burst split across a window boundary is one peak
        # walked back to its first loud slice. Silence is no onset,
        # and two bursts 0.30 s apart are one event (the documented
        # 0.40 s refractory: beats faster than 150 BPM read at half
        # rate). Slice RMS 0.566 is a 0.8-amplitude sine's RMS.
        def stream(bursts, windows=40):
            subs = [[0.0] * 8 for _ in range(windows)]
            for start_sec in bursts:
                first = int(start_sec / 0.03125)
                for slice_index in range(first, first + 3):
                    subs[slice_index // 8][slice_index % 8] = 0.566
            return [tuple(window) for window in subs], [index * 0.25 for index in range(windows)]

        subs, starts = stream([1.00, 1.44])
        beats, windows = _detect_onsets(subs, starts)
        self.assertEqual(len(beats), 2)
        self.assertAlmostEqual(beats[0], 1.00, places=3)
        self.assertAlmostEqual(beats[1], 1.4375, places=3)
        self.assertEqual(windows, {4, 5})
        subs, starts = stream([1.21])
        beats, windows = _detect_onsets(subs, starts)
        self.assertEqual(len(beats), 1)
        self.assertEqual(windows, {4})
        subs, starts = stream([])
        beats, windows = _detect_onsets(subs, starts)
        self.assertEqual(beats, [])
        self.assertEqual(windows, set())
        subs, starts = stream([1.00, 1.30])
        beats, _windows = _detect_onsets(subs, starts)
        self.assertEqual(len(beats), 1)
        # Swell guard (blind-spot hunt 2026-12-11): a slow steady
        # climb — slice RMS doubling every 2 s for 10 s — is not a
        # series of onsets. Every point on the climb sits above
        # the previous second's mean, so the old detector fired
        # repeatedly; the guard rejects peaks that neither decay
        # after nor rose sharply.
        climb = []
        for window_index in range(40):
            climb.append(tuple(0.001 * (2.0 ** ((window_index * 8 + i) / 64.0)) for i in range(8)))
        beats, _windows = _detect_onsets(climb, [index * 0.25 for index in range(40)])
        self.assertEqual(beats, [])
        # A sharp attack on top of the same climb still counts.
        climb[20] = tuple(list(climb[20])[:4] + [0.566] * 3 + [climb[20][7]])
        beats, _windows = _detect_onsets(climb, [index * 0.25 for index in range(40)])
        self.assertEqual(len(beats), 1)

    def test_timeline_stores_slice_rms_db(self):
        # D2 2026-12-10 (owner ruling): the timeline stores the
        # per-slice RMS — the 8 sub-window RMS values the onset
        # detector already builds — so a decoder can shape attacks.
        # A step inside one window must be visible in that window's
        # slices, and the RMS of the 8 slice values must equal the
        # window's rms_db (within the 0.01 dB rounding).
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "step.wav"
            sample_rate = 16_000
            frames = bytearray()
            for index in range(sample_rate):
                second = index / sample_rate
                value = 0
                if second >= 0.375:
                    value = int(0.35 * 32767 * math.sin(2 * math.pi * 440 * index / sample_rate))
                frames.extend(value.to_bytes(2, byteorder="little", signed=True))
            with wave.open(str(path), "wb") as output:
                output.setnchannels(1)
                output.setsampwidth(2)
                output.setframerate(sample_rate)
                output.writeframes(frames)
            result = analyze_audio(str(path))
        timeline = result["timeline"]
        self.assertEqual(len(timeline), 4)
        for frame in timeline:
            slices = frame["slice_rms_db"]
            self.assertEqual(len(slices), 8)
            self.assertTrue(all(-140.0 <= v <= 0.0 for v in slices))
            # The RMS of the 8 slice linear values is the window RMS.
            linear = [10.0 ** (v / 20.0) for v in slices]
            rms = math.sqrt(sum(v * v for v in linear) / 8)
            self.assertAlmostEqual(20.0 * math.log10(max(rms, 1e-7)), frame["rms_db"], delta=0.05)
        # Window 1 (0.25-0.50 s) straddles the step at 0.375 s: its
        # first four slices are silent (-140 dB floor) and its last
        # four are the loud sine (~-12 dB). The steady windows have
        # all eight slices near their window RMS.
        window1 = timeline[1]["slice_rms_db"]
        self.assertEqual(window1[:4], [-140.0] * 4)
        self.assertTrue(all(abs(v - (-12.1)) < 1.0 for v in window1[4:]))
        for frame in (timeline[0], timeline[2], timeline[3]):
            self.assertTrue(all(abs(v - frame["rms_db"]) < 0.6 for v in frame["slice_rms_db"]))

    def test_melody_tracker_in_tool(self):
        # Melody build 2026-12-11 (owner ruling D4, re-run through
        # Modder v4): the tool reports one tracked pitch per 50 ms
        # frame, from a Viterbi tracker over YIN anchors and
        # autocorrelation coverage, stdlib-only. A 1 s 440 Hz sine
        # must read ~440 Hz in every sounding frame, and the
        # distance transform must match a brute-force O(n^2) min-plus
        # convolution (its exactness is what makes the pure-Python
        # Viterbi fast enough). The self-check stays at seven
        # invariants (D2 precedent): the melody is covered by this
        # dedicated test, not an eighth check.
        import random
        random.seed(0)
        for _ in range(10):
            n = random.randint(2, 20)
            d = [random.uniform(-5, 5) for _ in range(n)]
            lam = random.uniform(0.1, 2.0)
            out, arg = _distance_transform_min(d, lam)
            for j in range(n):
                best = min(d[i] + lam * abs(j - i) for i in range(n))
                self.assertAlmostEqual(out[j], best, places=9)
                self.assertAlmostEqual(d[arg[j]] + lam * abs(j - arg[j]), best, places=9)
        # A 440 Hz sine reads ~440 Hz through _pitch_window (0.1 s
        # frame, the tool's pitch frame). The 0.1 s frame is the
        # prototype's; a 0.05 s frame is too short for pitch and a
        # 0.25 s window smears it.
        samples = [0.5 * math.sin(2 * math.pi * 440 * t / SAMPLE_RATE) for t in range(1600)]
        rms_db = 20.0 * math.log10(0.5 / math.sqrt(2))
        yin, ac = _pitch_window(samples, rms_db)
        self.assertIsNotNone(yin)
        self.assertIsNotNone(ac)
        self.assertAlmostEqual(12.0 * math.log2(yin / 440.0), 0.0, delta=0.5)
        self.assertAlmostEqual(12.0 * math.log2(ac / 440.0), 0.0, delta=0.5)
        # Silence reports (None, None).
        self.assertEqual(_pitch_window([0.0] * 4000, -140.0), (None, None))
        # The full tool output carries a melody: one pitch per 50 ms
        # frame, in range, with a valid source, and the 440 Hz fixture
        # reads ~440 Hz in its sounding frames.
        with tempfile.TemporaryDirectory() as directory:
            fixture = self.make_fixture(directory)
            result = analyze_audio(str(fixture))
        melody = result["melody"]
        self.assertEqual(melody["frame_sec"], 0.05)
        # 5 frames per window minus the final deferred frame, which
        # has no next window to complete it (4 + 5*(N-1) = 5N-1).
        self.assertEqual(len(melody["pitch_hz"]), 5 * len(result["timeline"]) - 1)
        self.assertEqual(len(melody["source"]), 5 * len(result["timeline"]) - 1)
        self.assertEqual(len(melody["contested"]), len(melody["pitch_hz"]))
        self.assertTrue(all(isinstance(c, bool) for c in melody["contested"]))
        self.assertEqual(melody["contested_frames"], sum(melody["contested"]))
        self.assertTrue(all(s in ("yin", "ac", "interp") for s in melody["source"]))
        self.assertTrue(all(50.0 <= p <= 1000.0 for p in melody["pitch_hz"]))
        for pitch in melody["pitch_hz"]:
            self.assertAlmostEqual(12.0 * math.log2(pitch / 440.0), 0.0, delta=1.0)
        self.assertEqual(len(result["self_check"]["checks"]), 7)

    def test_melody_lattice_gates(self):
        # Fixes job 3 gates (bars fixed before implementation):
        # alt-dominance switches <= 6 (halved; target 0), median
        # cents < 10 single + two-voice, 55 Hz sine not 800,
        # single-voice contested false rate 0.
        import statistics
        from ministries.melody import MelodyFramer

        def voice(f0, t, gain=0.3):
            return gain * sum(math.sin(2 * math.pi * f0 * k * t) / k
                              for k in range(1, 9))

        def run(fn, dur=6.0):
            samples = [fn(i / SAMPLE_RATE)
                       for i in range(int(dur * SAMPLE_RATE))]
            framer = MelodyFramer()
            for start in range(0, len(samples), 4000):
                framer.push_window(samples[start:start + 4000])
            return framer.finish()

        def median_cents(pitch, trues):
            return statistics.median(
                min(abs(1200.0 * math.log2(p / t)) for t in trues)
                for p in pitch)

        pitch, _src, contested = run(lambda t: voice(220.0, t))
        self.assertLess(median_cents(pitch, [220.0]), 10.0)
        self.assertEqual(sum(contested), 0)
        pitch, _src, contested = run(
            lambda t: voice(220.0, t) + voice(330.0, t))
        self.assertLess(median_cents(pitch, [220.0, 330.0]), 10.0)
        self.assertTrue(all(contested))
        pitch, _src, _c = run(
            lambda t: 0.5 * math.sin(2 * math.pi * 55.0 * t))
        self.assertTrue(all(abs(p - 55.0) < 1.0 for p in pitch))
        seg = [0.5 * math.sin(2 * math.pi * 55.0 * i / SAMPLE_RATE)
               for i in range(1600)]
        yin, ac = _pitch_window(seg, -9.0)
        self.assertNotEqual(ac, 800.0)
        pitch, _src, _c = run(
            lambda t: voice(220.0, t, 0.15 + 0.3 * (
                0.5 + 0.5 * math.sin(2 * math.pi * t)))
            + voice(330.0, t, 0.15 + 0.3 * (
                0.5 - 0.5 * math.sin(2 * math.pi * t))), dur=12.0)
        switches = sum(
            1 for a, b in zip(pitch, pitch[1:])
            if abs(1200.0 * math.log2(b / a)) > 200.0)
        self.assertLessEqual(switches, 6)
        self.assertLess(median_cents(pitch, [220.0, 330.0]), 10.0)

    def test_separation_measurement_in_tool(self):
        # Separation build 2026-12-11 (owner ruling: settle the past,
        # step 1; Option A, the separation as a measurement). The tool
        # reports, per window, the fraction of the picture energy that
        # is holding (harmonic) vs hitting (percussive), from median
        # filters along time and frequency with soft Wiener masks.
        # A held tone must read mostly harmonic; irregular clicks
        # (bursts with silence between) must read mostly percussive.
        # The self-check stays at seven invariants (D2 precedent).
        import random

        def write_wav(path, samples):
            frames = bytearray()
            for value in samples:
                frames.extend(
                    int(max(-1.0, min(1.0, value)) * 32767).to_bytes(
                        2, byteorder="little", signed=True
                    )
                )
            with wave.open(str(path), "wb") as output:
                output.setnchannels(1)
                output.setsampwidth(2)
                output.setframerate(SAMPLE_RATE)
                output.writeframes(bytes(frames))

        # Held tone: 440 Hz with harmonics, 4 s. Steady across
        # windows, narrowband: holding.
        held = [
            0.6 * (
                0.5 * math.sin(2 * math.pi * 440 * i / SAMPLE_RATE)
                + 0.25 * math.sin(2 * math.pi * 880 * i / SAMPLE_RATE)
                + 0.125 * math.sin(2 * math.pi * 1320 * i / SAMPLE_RATE)
            )
            for i in range(SAMPLE_RATE * 4)
        ]
        # Irregular clicks: 5 ms broadband bursts with silence
        # between, ~2 per second, 8 s. Bursting across frequencies,
        # not steady: hitting.
        random.seed(1)
        clicks = [0.0] * (SAMPLE_RATE * 8)
        t = 0.1
        while t < 7.9:
            start = int(t * SAMPLE_RATE)
            burst = int(SAMPLE_RATE * 0.005)
            for j in range(burst):
                if start + j < len(clicks):
                    clicks[start + j] += random.uniform(-0.8, 0.8) * (1 - j / burst)
            t += random.uniform(0.3, 0.7)

        with tempfile.TemporaryDirectory() as directory:
            held_path = Path(directory) / "held.wav"
            clicks_path = Path(directory) / "clicks.wav"
            write_wav(held_path, held)
            write_wav(clicks_path, clicks)
            held_result = analyze_audio(str(held_path))
            clicks_result = analyze_audio(str(clicks_path))

        for result in (held_result, clicks_result):
            separation = result["separation"]
            self.assertEqual(separation["window_sec"], 0.25)
            self.assertEqual(
                len(separation["harmonic_fraction"]), len(result["timeline"])
            )
            self.assertTrue(
                all(0.0 <= f <= 1.0 for f in separation["harmonic_fraction"])
            )
            self.assertIsNotNone(separation["overall_harmonic_fraction"])
            self.assertTrue(0.0 <= separation["overall_harmonic_fraction"] <= 1.0)
            self.assertEqual(len(result["self_check"]["checks"]), 7)

        # The held tone is almost entirely holding; the clicks are
        # mostly hitting. (Prototype 2026-12-11: held 0.999, clicks
        # 0.32 mean-of-fractions / 0.17 energy-weighted.)
        self.assertGreater(
            held_result["separation"]["overall_harmonic_fraction"], 0.9
        )
        self.assertLess(
            clicks_result["separation"]["overall_harmonic_fraction"], 0.5
        )
        # Silence has nothing to split: fractions 0.5, overall None.
        fractions, overall = _separation([[-140.0] * PICTURE_BINS] * 4)
        self.assertEqual(fractions, [0.5] * 4)
        self.assertIsNone(overall)
        self.assertEqual(_separation([]), ([], None))

    def test_timbre_measurement_in_tool(self):
        # Timbre build 2026-12-11 (owner ruling: settle the past,
        # step 2). The tool reports, per window, a spectral
        # fingerprint from the picture: centroid, flatness, rolloff,
        # plus the file's medians. A held tone must read tonal (low
        # flatness); a noise burst must read noisy (high flatness).
        # Silent windows are null. The self-check stays at seven
        # invariants (D2 precedent).
        import random

        def write_wav(path, samples):
            frames = bytearray()
            for value in samples:
                frames.extend(
                    int(max(-1.0, min(1.0, value)) * 32767).to_bytes(
                        2, byteorder="little", signed=True
                    )
                )
            with wave.open(str(path), "wb") as output:
                output.setnchannels(1)
                output.setsampwidth(2)
                output.setframerate(SAMPLE_RATE)
                output.writeframes(bytes(frames))

        # Held tone: 440 Hz with harmonics, 4 s. Tonal.
        held = [
            0.6 * (
                0.5 * math.sin(2 * math.pi * 440 * i / SAMPLE_RATE)
                + 0.25 * math.sin(2 * math.pi * 880 * i / SAMPLE_RATE)
                + 0.125 * math.sin(2 * math.pi * 1320 * i / SAMPLE_RATE)
            )
            for i in range(SAMPLE_RATE * 4)
        ]
        # White noise, 4 s. Noise-like across the whole picture.
        random.seed(2)
        noise = [random.uniform(-0.5, 0.5) for _ in range(SAMPLE_RATE * 4)]

        with tempfile.TemporaryDirectory() as directory:
            held_path = Path(directory) / "held.wav"
            noise_path = Path(directory) / "noise.wav"
            write_wav(held_path, held)
            write_wav(noise_path, noise)
            held_result = analyze_audio(str(held_path))
            noise_result = analyze_audio(str(noise_path))

        for result in (held_result, noise_result):
            timbre = result["timbre"]
            self.assertEqual(timbre["window_sec"], 0.25)
            for key in ("centroid_hz", "flatness", "rolloff_hz"):
                self.assertEqual(len(timbre[key]), len(result["timeline"]))
            self.assertTrue(all(50.0 <= v <= 8000.0 for v in timbre["centroid_hz"]))
            self.assertTrue(all(0.0 <= v <= 1.0 for v in timbre["flatness"]))
            self.assertTrue(all(50.0 <= v <= 8000.0 for v in timbre["rolloff_hz"]))
            self.assertIsNotNone(timbre["median_centroid_hz"])
            self.assertIsNotNone(timbre["median_flatness"])
            self.assertIsNotNone(timbre["median_rolloff_hz"])
            self.assertEqual(len(result["self_check"]["checks"]), 7)

        # The held tone is tonal; the noise is noise-like.
        self.assertLess(held_result["timbre"]["median_flatness"], 0.05)
        self.assertGreater(noise_result["timbre"]["median_flatness"], 0.3)
        # The noise is brighter than the held tone.
        self.assertGreater(
            noise_result["timbre"]["median_centroid_hz"],
            held_result["timbre"]["median_centroid_hz"],
        )
        # Silence has no texture: nulls, medians None.
        freqs = _picture_frequencies()
        silent = _timbre([[-140.0] * PICTURE_BINS] * 4, freqs)
        self.assertEqual(silent["centroid_hz"], [None] * 4)
        self.assertEqual(silent["flatness"], [None] * 4)
        self.assertEqual(silent["rolloff_hz"], [None] * 4)
        self.assertIsNone(silent["median_centroid_hz"])
        self.assertIsNone(silent["median_flatness"])
        self.assertIsNone(silent["median_rolloff_hz"])
        empty = _timbre([], freqs)
        self.assertEqual(empty["centroid_hz"], [])
        self.assertIsNone(empty["median_flatness"])

    def test_peakiness_measurement_in_tool(self):
        # Peakiness build 2026-12-12 (owner ruling). Per window and
        # picture bin, peak/mean power inside the bin interval.
        # A held tone concentrates energy (high peakiness in its
        # bins); white noise is flat (peakiness near 1). Paired
        # Monte Carlo evidence: the channel carries picture and
        # melody harvest together.
        import random

        def write_wav(path, samples):
            frames = bytearray()
            for value in samples:
                frames.extend(
                    int(max(-1.0, min(1.0, value)) * 32767).to_bytes(
                        2, byteorder="little", signed=True
                    )
                )
            with wave.open(str(path), "wb") as output:
                output.setnchannels(1)
                output.setsampwidth(2)
                output.setframerate(SAMPLE_RATE)
                output.writeframes(bytes(frames))

        held = [
            0.6 * math.sin(2 * math.pi * 440 * i / SAMPLE_RATE)
            for i in range(SAMPLE_RATE * 4)
        ]
        random.seed(3)
        noise = [random.uniform(-0.5, 0.5) for _ in range(SAMPLE_RATE * 4)]

        with tempfile.TemporaryDirectory() as directory:
            held_path = Path(directory) / "held.wav"
            noise_path = Path(directory) / "noise.wav"
            write_wav(held_path, held)
            write_wav(noise_path, noise)
            held_result = analyze_audio(str(held_path))
            noise_result = analyze_audio(str(noise_path))

        for result in (held_result, noise_result):
            peakiness = result["peakiness"]
            self.assertEqual(peakiness["window_sec"], 0.25)
            self.assertEqual(len(peakiness["windows"]), len(result["timeline"]))
            self.assertTrue(
                all(len(row) == PICTURE_BINS for row in peakiness["windows"]))
            self.assertTrue(
                all(v >= 1.0 for row in peakiness["windows"] for v in row))
            self.assertIsNotNone(peakiness["median"])
            self.assertEqual(len(result["self_check"]["checks"]), 7)

        # The held tone's peak bin concentrates far more than noise.
        held_peak = max(v for row in held_result["peakiness"]["windows"] for v in row)
        noise_peak = max(v for row in noise_result["peakiness"]["windows"] for v in row)
        self.assertGreater(held_peak, 3.0 * noise_peak)

    def test_cli_140_bpm_onsets_pass_the_strict_exam_case(self):
        # Harder exam 2026-12-09: 140 BPM, 10 s, 24 bursts of an
        # 80 ms 1 kHz sine at 0.8 amplitude; the strict case expects
        # 24 +- 2 onsets and 140 +- 5 BPM. The old detector gave 15.
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "beats140.wav"
            samples = [0.0] * int(SAMPLE_RATE * 10.0)
            beat_time, count = 0.0, 0
            while beat_time < 10.0 - 0.01:
                start = int(beat_time * SAMPLE_RATE)
                for index in range(int(0.08 * SAMPLE_RATE)):
                    if start + index < len(samples):
                        samples[start + index] = 0.8 * math.sin(2 * math.pi * 1000 * index / SAMPLE_RATE)
                count += 1
                beat_time += 60.0 / 140
            self.assertEqual(count, 24)
            frames = bytearray()
            for value in samples:
                frames.extend(int(max(-1.0, min(1.0, value)) * 32767).to_bytes(2, byteorder="little", signed=True))
            with wave.open(str(path), "wb") as output:
                output.setnchannels(1)
                output.setsampwidth(2)
                output.setframerate(SAMPLE_RATE)
                output.writeframes(bytes(frames))
            result = subprocess.run(
                ["python3", str(SCRIPT), str(path)],
                check=True, capture_output=True, text=True,
            )
            payload = json.loads(result.stdout)
            self.assertGreaterEqual(payload["summary"]["onset_count"], 22)
            self.assertLessEqual(payload["summary"]["onset_count"], 26)
            self.assertIsNotNone(payload["summary"]["estimated_tempo_bpm"])
            self.assertLessEqual(abs(payload["summary"]["estimated_tempo_bpm"] - 140), 5)

    def test_dynamic_range_is_peak_minus_5th_percentile_of_sounding_windows(self):
        # Z-perfection 2026-12-09: the old number was peak minus the
        # file average (Kun: 8.85 dB), which understates a song that
        # builds from quiet to loud; peak minus the quietest window
        # is worse (Kun: 132.26 dB, because digital silence clamps
        # at -140 dB). Only windows above -60 dB count as sounding
        # and the floor is their 5th percentile: Kun 21.56 dB.
        self.assertEqual(_dynamic_range_db([-23.01] * 8 + [-10.97] * 8), 12.04)
        self.assertEqual(_dynamic_range_db([-23.01] * 8 + [-10.97] * 8 + [-23.01] * 8), 12.04)
        self.assertEqual(_dynamic_range_db([-12.13] * 8), 0.0)
        self.assertEqual(_dynamic_range_db([-140.0] * 12 + [-11.0] * 4), 0.0)
        self.assertEqual(_dynamic_range_db([-140.0] * 8), 0.0)
        self.assertEqual(_dynamic_range_db([]), 0.0)

    def test_cli_dynamic_range_matches_quiet_then_loud_levels(self):
        # A 440 Hz sine at amplitude 0.1 (-23.01 dB) for 2 s, then
        # 0.4 (-10.97 dB) for 2 s: the range must be the 12.04 dB
        # level difference, not peak-minus-average and not inflated
        # by any silence.
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "step.wav"
            frames = bytearray()
            for index in range(int(SAMPLE_RATE * 4.0)):
                amplitude = 0.1 if index < SAMPLE_RATE * 2 else 0.4
                value = int(amplitude * 32767 * math.sin(2 * math.pi * 440 * index / SAMPLE_RATE))
                frames.extend(value.to_bytes(2, byteorder="little", signed=True))
            with wave.open(str(path), "wb") as output:
                output.setnchannels(1)
                output.setsampwidth(2)
                output.setframerate(SAMPLE_RATE)
                output.writeframes(bytes(frames))
            result = subprocess.run(
                ["python3", str(SCRIPT), str(path)],
                check=True, capture_output=True, text=True,
            )
            payload = json.loads(result.stdout)
            self.assertAlmostEqual(payload["summary"]["dynamic_range_db"], 12.04, delta=0.1)

    def test_tempo_is_unknown_when_windows_disagree(self):
        # Z-perfection 2026-12-09: Kun Faya Kun's whole-file median
        # gave 60 BPM while the published tempo is ~88 and the
        # loudest minute gives 91. Tempo is reported only when
        # 60 s windows agree on one tight beat; when they disagree
        # it is unknown, never a blend.
        beats_120 = [i * 0.5 for i in range(20)]  # 10 s at 120 BPM
        self.assertEqual(_estimate_tempo(beats_120, 10.0), (120, (0.0, 10.0)))
        beats_60 = [i * 1.0 for i in range(10)]  # 10 s at 60 BPM
        self.assertEqual(_estimate_tempo(beats_60, 10.0), (60, (0.0, 10.0)))
        beats_90 = [i * (60.0 / 90.0) for i in range(18)]  # 12 s at 90 BPM
        self.assertEqual(_estimate_tempo(beats_90, 12.0), (90, (0.0, 12.0)))
        self.assertEqual(_estimate_tempo([], 10.0), (None, None))
        # Too few gaps to support a tempo: sparse onsets, unknown.
        self.assertEqual(_estimate_tempo([0.0, 3.0, 7.0, 12.0], 15.0), (None, None))
        # Two tempos in one file, each tight in its own minute:
        # 120 BPM for 0-60 s, 60 BPM for 70-130 s. The windows
        # disagree, so the tempo is unknown.
        mixed = [i * 0.5 for i in range(120)] + [70.0 + i * 1.0 for i in range(60)]
        self.assertEqual(_estimate_tempo(mixed, 130.0), (None, None))
        # One tempo held for the whole long file: the windows agree.
        steady = [i * 0.5 for i in range(260)]  # 130 s at 120 BPM
        self.assertEqual(_estimate_tempo(steady, 130.0), (120, (0.0, 60.0)))
        # Blind-spot hunt 2026-12-11: a solo voice (adhan) with 8
        # onsets clustered in the first 7.25 s of a 60 s file
        # invented 110 BPM under the old 5-gap minimum. Clustered
        # beats do not describe the window they sit in: a window
        # now needs at least 8 kept gaps and beats spanning at
        # least half the window, else the tempo is unknown.
        clustered = [0.094, 0.688, 1.156, 1.719, 2.188, 3.25, 3.781, 7.25]
        self.assertEqual(_estimate_tempo(clustered, 60.0), (None, None))
        # The same beat count spread across the window at a steady
        # interval does support its tempo.
        spread = [i * 1.0 for i in range(40)]  # 40 s of 60 BPM in a 60 s file
        self.assertEqual(_estimate_tempo(spread, 60.0), (60, (0.0, 60.0)))

    def make_tempo_fixture(self, directory: str, segments) -> Path:
        # Bursts of 1 kHz, 80 ms, at the given BPM for each
        # (bpm, start_sec, end_sec) segment; silence elsewhere.
        path = Path(directory) / "tempo_fixture.wav"
        duration = max(end for _, _, end in segments)
        samples = [0.0] * int(SAMPLE_RATE * duration)
        for bpm, start, end in segments:
            t = float(start)
            while t < end - 0.01:
                base = int(t * SAMPLE_RATE)
                for i in range(int(0.08 * SAMPLE_RATE)):
                    if base + i < len(samples):
                        samples[base + i] = 0.8 * math.sin(2 * math.pi * 1000 * i / SAMPLE_RATE)
                t += 60.0 / bpm
        frames = bytearray()
        for value in samples:
            frames.extend(int(max(-1.0, min(1.0, value)) * 32767).to_bytes(2, byteorder="little", signed=True))
        with wave.open(str(path), "wb") as output:
            output.setnchannels(1)
            output.setsampwidth(2)
            output.setframerate(SAMPLE_RATE)
            output.writeframes(bytes(frames))
        return path

    def test_cli_tempo_unknown_for_two_tempo_file_and_known_for_steady_long_file(self):
        with tempfile.TemporaryDirectory() as directory:
            mixed = self.make_tempo_fixture(directory, [(120, 0, 65), (60, 65, 130)])
            result = subprocess.run(
                ["python3", str(SCRIPT), str(mixed)],
                check=True, capture_output=True, text=True,
            )
            payload = json.loads(result.stdout)
            self.assertIsNone(payload["summary"]["estimated_tempo_bpm"])
            self.assertIsNone(payload["summary"]["tempo_window_sec"])
            steady = self.make_tempo_fixture(directory, [(120, 0, 130)])
            result = subprocess.run(
                ["python3", str(SCRIPT), str(steady)],
                check=True, capture_output=True, text=True,
            )
            payload = json.loads(result.stdout)
            self.assertEqual(payload["summary"]["estimated_tempo_bpm"], 120)
            # The best window is a 60 s window on the 10 s stride;
            # which one wins depends on detection detail (the burst
            # at t=0 is not detected, so [0, 60) has one fewer gap
            # than [10, 70)), so assert the shape, not the exact start.
            window = payload["summary"]["tempo_window_sec"]
            self.assertIsNotNone(window)
            self.assertEqual(window[1] - window[0], 60.0)
            self.assertEqual(window[0] % 10.0, 0.0)

    def test_split_ministry_holding_hitting(self):
        # Split ministry 2026-12-12 (owner direction): past HPSS
        # method as a part of the tool, pure Python. Held tone
        # energy lands mostly in holding; layers sum to original.
        from ministries.split import split_samples

        n = SAMPLE_RATE * 4
        samples = [
            0.5 * math.sin(2 * math.pi * 220 * i / SAMPLE_RATE)
            for i in range(n)
        ]
        for start in range(0, n, SAMPLE_RATE // 2):
            for k in range(80):
                samples[start + k] += 0.8 * (1 - k / 80)
        holding, hitting = split_samples(samples)
        e_hold = sum(v * v for v in holding)
        e_hit = sum(v * v for v in hitting)
        self.assertGreater(e_hold / (e_hold + e_hit), 0.8)
        err = max(
            abs(holding[i] + hitting[i] - samples[i])
            for i in range(2000, n - 2000)
        )
        self.assertLess(err, 1e-6)

    def test_full_setup_ministries(self):
        # Full setup 2026-12-12: partials, lattice, listening
        # ministries in the tool, pure Python.
        from ministries.partials import partials_reconstruct_adaptive
        from ministries.lattice import lattice_layers
        from ministries.listening import VOLUME_DEFAULT, listening_filters

        n = SAMPLE_RATE * 2
        samples = [
            0.5 * math.sin(2 * math.pi * 220 * i / SAMPLE_RATE)
            + 0.25 * math.sin(2 * math.pi * 440 * i / SAMPLE_RATE)
            for i in range(n)
        ]
        # Stereo partials + residual (owner ear pass on Weight
        # of Reason and Kun, 2026-12-12) replaces mono partials.
        sr = 44100
        left = [0.5 * math.sin(2 * math.pi * 220 * i / sr)
                + 0.25 * math.sin(2 * math.pi * 440 * i / sr)
                for i in range(sr)]
        right = [0.4 * math.sin(2 * math.pi * 330 * i / sr)
                 for i in range(sr)]
        rec_l, rec_r, stats = partials_reconstruct_adaptive(left, right)
        # Adaptive frame: one choice bit per 1 s block.
        self.assertEqual(stats["adaptive_blocks"], 1)
        self.assertEqual(stats["short_blocks"] + stats["long_blocks"], 1)
        self.assertEqual(len(rec_l), sr)
        self.assertEqual(len(rec_r), sr)
        self.assertGreater(stats["mean_partials"], 0)
        self.assertEqual(stats["channels"], 2)
        self.assertEqual(stats["sample_rate"], 44100)
        # Tonal input: partials must hold most of the energy and
        # the rebuild must stay close to the input level.
        self.assertGreater(stats["partial_energy_frac"], 0.8)
        rms_in = math.sqrt(sum(v * v for v in left) / sr)
        rms_out = math.sqrt(sum(v * v for v in rec_l) / sr)
        self.assertAlmostEqual(rms_out / rms_in, 1.0, delta=0.2)
        layers, lstats = lattice_layers(samples)
        self.assertEqual(len(layers), 3)
        self.assertTrue(all(len(layer) == n for layer in layers))
        self.assertAlmostEqual(sum(lstats["assigned_fraction"]), 1.0, places=2)
        self.assertEqual(VOLUME_DEFAULT, 1.01)
        # Owner ruling 2026-12-12 evening: default EQ removed;
        # the listening render must stay clean (volume + limiter
        # only, no equalizer/bass/hiss/lowpass colouring).
        # Naming ministry: texture names, evidence-labelled.
        from ministries.naming import name_from_features, naming_features
        import random as _random
        rng = _random.Random(3)
        noise = [rng.gauss(0, 0.3) for _ in range(44100 * 3)]
        named_noise = name_from_features(naming_features(noise))
        self.assertIn("noise-like", named_noise["name"])
        self.assertEqual(named_noise["name_label"], "INFERRED")
        self.assertEqual(named_noise["unknown_label"], "UNKNOWN")
        tone = [0.5 * math.sin(2 * math.pi * 220 * i / 44100)
                + 0.25 * math.sin(2 * math.pi * 440 * i / 44100)
                for i in range(44100 * 3)]
        named_tone = name_from_features(naming_features(tone))
        self.assertIn("pitched source", named_tone["name"])
        # Naming timeline: windows + merged segments.
        from ministries.naming import naming_timeline
        timeline = naming_timeline(noise + tone, window_sec=3.0)
        self.assertEqual(len(timeline["windows"]), 2)
        self.assertIn("noise-like", timeline["windows"][0]["name"])
        self.assertEqual(timeline["segments"][0]["start_sec"], 0.0)
        self.assertEqual(timeline["windows"][0]["name_label"],
                         "INFERRED")
        # Saved partials data: roundtrip through .ttp file only.
        from ministries.partials_data import (
            decode_partials, encode_partials, load_partials,
            save_partials)
        left = [0.4 * math.sin(2 * math.pi * 220 * i / 44100)
                for i in range(44100 * 2)]
        right = [0.3 * math.sin(2 * math.pi * 330 * i / 44100)
                 for i in range(44100 * 2)]
        data = encode_partials(left, right)
        ttp = Path(tempfile.mkdtemp()) / "tone-partials.ttp"
        size = save_partials(data, ttp)
        self.assertGreater(size, 0)
        rec_l, rec_r = decode_partials(load_partials(ttp))
        err = sum((a - b) ** 2 for a, b in zip(left, rec_l))
        sig = sum(a * a for a in left)
        self.assertGreater(10 * math.log10(sig / err), 10)
        # Stereo ministry: mono reads corr 1/width 0, wide reads low.
        from ministries.stereo import stereo_fields
        mono = stereo_fields(left, left)
        self.assertAlmostEqual(
            mono["windows"][0]["correlation"], 1.0, places=2)
        self.assertAlmostEqual(
            mono["windows"][0]["width_side_share"], 0.0, places=2)
        wide = stereo_fields(left, right)
        self.assertLess(wide["windows"][0]["correlation"], 0.5)
        self.assertIn("above_8k_share", wide["windows"][0])
        # Fingerprint ministry: pure-ish tone, H2/H1 near 0.5.
        from ministries.fingerprint import fingerprint
        fp = fingerprint(tone)
        self.assertEqual(fp["pitch_hz"], 220)
        self.assertAlmostEqual(fp["h2_h1"], 0.5, delta=0.15)
        self.assertEqual(fp["evidence_label"], "OBSERVED")
        # Confidence ministry: weak tempo exposed, loudness high.
        from ministries.confidence import build_confidence
        fake = {
            "source": {"duration_sec": 100.0,
                       "decoder": "tinytunes-wav", "discards": [],
                       "decoder_report": {"decoder": "tinytunes-wav",
                                          "channels": 2,
                                          "discards": []}},
            "summary": {"estimated_tempo_bpm": 60,
                        "tempo_window_sec": [80.0, 100.0],
                        "tempo_support_fraction": 1.0},
            "melody": {"pitch_hz": [440.0] * 10,
                       "source": ["yin"] * 10},
            "timeline": [{"end_sec": 50.0, "rms_db": -20.0},
                         {"end_sec": 100.0, "rms_db": -10.0}],
            "sections": [{"start_sec": 0.0}, {"start_sec": 50.0}],
            "self_check": {"checks": [{"passed": True}]},
        }
        conf = build_confidence(fake)
        self.assertEqual(conf["tempo"]["level"], "low")
        self.assertEqual(conf["loudness_bands"]["level"], "high")
        self.assertIn("basis", conf["melody_pitch"])
        # Eye ministry: page renders picture/confidence/segments.
        from ministries.eye import render_eye_html
        page = render_eye_html({
            "source": {"duration_sec": 10.0, "file_name": "x.wav"},
            "summary": {"estimated_tempo_bpm": 60},
            "confidence": conf,
            "naming": {"timeline": {"segments": [
                {"start_sec": 0.0, "end_sec": 10.0,
                 "name": "dense bass-heavy sound"}]}},
            "picture": {"windows_db": [[-40.0] * 64]},
            "timeline": [{"end_sec": 10.0, "rms_db": -12.0}],
        })
        self.assertIn("TinyTunes eye", page)
        self.assertIn("dense bass-heavy sound", page)
        chain = ",".join(listening_filters())
        for colouring in ("equalizer", "bass=", "afftdn", "lowpass"):
            self.assertNotIn(colouring, chain)
        self.assertIn("volume=1.01", chain)

    def test_stdio_returns_machine_readable_success(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = self.make_fixture(directory)
            request = json.dumps({"tool": "analyze_audio", "audio_path": str(fixture), "max_seconds": 1})
            result = subprocess.run(
                ["python3", str(SCRIPT), "--stdio"],
                input=request + "\n",
                check=True,
                capture_output=True,
                text=True,
            )
            payload = json.loads(result.stdout)
            self.assertTrue(payload["ok"])
            self.assertEqual(payload["result"]["schema_version"], "tinytunes.audio-perception/v2")


    def test_tempo_sweep_fast_and_sections_story(self):
        # v0.28.1.0 job 2 bars: sweep 60-240 within 2 BPM or null;
        # sections carry loudness basis + naming story.
        from ministries.rhythm import _detect_onsets as detect
        for bpm in range(60, 241, 20):
            rms = [0.001] * 640; t = 0.5
            while t < 19.5:
                i = int(round(t / 0.03125)); rms[i] = 0.5; rms[i + 1] = 0.1
                t += 60 / bpm
            sub = [tuple(rms[i:i + 8]) for i in range(0, 640, 8)]
            starts = [i * 0.25 for i in range(len(sub))]
            beats, _ = detect(sub, starts)
            fast, _ = detect(sub, starts, min_gap_sec=0.20)
            tempo, _w = _estimate_tempo(beats, 20.0, fast)
            self.assertTrue(tempo is None or abs(tempo - bpm) <= 2,
                            f"{bpm} -> {tempo}")
        from ministries.structure import join_naming_story
        sections = [{"start_sec": 0.0, "end_sec": 10.0, "label": "quiet"}]
        join_naming_story(sections, {"timeline": {"segments": [
            {"start_sec": 0.0, "end_sec": 10.0,
             "name": "tonal layered sound with rhythmic layer",
             "name_label": "INFERRED"}]}})
        self.assertEqual(sections[0]["section_basis"], "loudness")
        self.assertIn("musical structure UNKNOWN", sections[0]["story"])
        self.assertTrue(sections[0]["naming_story"])
        from ministries.naming import name_from_features
        named = name_from_features({
            "crest": 1.4, "partial_frac": 0.43, "pitch_confidence": 0.0,
            "residual_frac": 0.57, "onset_rate_per_sec": 0.0,
            "env_cv": 0.02, "pitch_median_hz": None,
            "bands": {"bass": 0.01}, "centroid_hz": 11022,
            "flatness": 0.85})
        self.assertIn("confidence", named)
        self.assertEqual(named["confidence"]["proof_state"],
                         "uncalibrated")


if __name__ == "__main__":
    unittest.main()
