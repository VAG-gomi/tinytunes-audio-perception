"""Stage-2 consumer contract: schema v2 null-safe doors.

Covers consumers only (ml_export, eye, client, calibration
algebra, static TS/app/android contracts).  Core producer
honesty (floors, margins) is asserted by producer tests.
"""
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "research" / "tools"))

from client import AudioAnalysis
from ministries.eye import render_eye_html
from ministries.ml_export import (
    CONFIDENCE_NAMES, confidence_mask_state, ml_export_file,
    ml_tensors, read_confidence, read_safetensors, write_safetensors,
)
from confidence_calibration import score_rows

LEFT = [0.1] * 50000


def v2_analysis(**overrides):
    analysis = {
        "schema_version": "tinytunes.audio-perception/v2",
        "proof_state_schema": "tinytunes.proof-state/v2",
        "confidence": {
            "loudness_bands": {"confidence": 0.95, "level": "high",
                               "basis": "silence floor measured",
                               "proof_state": "calibrated-on-fixtures"},
            "tempo": {"confidence": None, "level": "unknown",
                      "basis": "no tempo evidence",
                      "proof_state": "unknown"},
            "picture": {"confidence": 0.0, "level": "low",
                        "basis": "measured zero",
                        "proof_state": "calibrated-on-fixtures"},
        },
        "naming": {"name": "silence",
                   "confidence": {"confidence": 0.9, "level": "high",
                                  "basis": "gate",
                                  "proof_state": "tuned-on-known",
                                  "content_confidence": None}},
    }
    analysis.update(overrides)
    return analysis


class MlMaskTests(unittest.TestCase):
    def test_fixed8_mask_iff_null_measured_zero_distinct(self):
        tensors, meta = ml_tensors(v2_analysis(), LEFT, LEFT)
        self.assertEqual(meta["format"],
                         "tinytunes-ml/v3 safetensors-compatible")
        self.assertEqual(json.loads(meta["confidence_names_json"]),
                         list(CONFIDENCE_NAMES))
        self.assertEqual(tensors["confidence"][1], [8])
        self.assertEqual(tensors["confidence_unknown_mask"][0], "F32")
        self.assertEqual(tensors["confidence_unknown_mask"][1], [8])
        values = dict(zip(CONFIDENCE_NAMES, tensors["confidence"][2]))
        mask = dict(zip(CONFIDENCE_NAMES,
                        tensors["confidence_unknown_mask"][2]))
        self.assertEqual((values["tempo"], mask["tempo"]), (0.0, 1.0))
        self.assertEqual((values["picture"], mask["picture"]), (0.0, 0.0))
        self.assertEqual(mask["loudness_bands"], 0.0)
        self.assertEqual(mask["naming"], 0.0)  # gate numeric
        self.assertEqual(meta["naming_run"], "true")
        self.assertEqual(meta["naming_content_unknown"], "true")
        self.assertTrue(all(v in (0.0, 1.0) for v in mask.values()))
        self.assertFalse(any(math.isnan(v) for v in values.values()))
        rows = {r["name"]: r for r in read_confidence(meta, tensors)}
        self.assertIsNone(rows["tempo"]["confidence"])
        self.assertTrue(rows["tempo"]["unknown"])
        self.assertEqual(rows["picture"]["confidence"], 0.0)
        self.assertFalse(rows["picture"]["unknown"])

    def test_naming_not_run_masked_and_distinguished(self):
        analysis = v2_analysis()
        del analysis["naming"]
        tensors, meta = ml_tensors(analysis, LEFT, LEFT)
        mask = dict(zip(CONFIDENCE_NAMES,
                        tensors["confidence_unknown_mask"][2]))
        self.assertEqual(mask["naming"], 1.0)
        self.assertEqual(meta["naming_run"], "false")

    def test_nan_and_out_of_range_refused_not_zeroed(self):
        for bad in (float("nan"), float("inf"), 1.5, -0.1, True, "0.9"):
            analysis = v2_analysis()
            analysis["confidence"]["tempo"] = {"confidence": bad}
            with self.assertRaises(ValueError, msg=repr(bad)):
                ml_tensors(analysis, LEFT, LEFT)

    def test_proof_details_estimated_not_measured(self):
        _tensors, meta = ml_tensors(v2_analysis(), LEFT, LEFT)
        states = json.loads(meta["tensor_proof_states_json"])
        details = json.loads(meta["tensor_proof_details_json"])
        for name in ("melody_pitch_hz", "fingerprint_harmonics",
                     "partial_bin", "partial_neigh_q", "residual_band_q"):
            self.assertEqual(states[name], "estimated", name)
            self.assertIn(name, details)
        self.assertEqual(states["stereo"], "measured")
        self.assertEqual(meta["proof_state_schema"],
                         "tinytunes.proof-state/v2")

    def test_historical_v1_export_mask_unknown(self):
        analysis = {
            "schema_version": "tinytunes.audio-perception/v1",
            "confidence": {"picture": {"confidence": 0.86},
                           "melody_pitch": {"confidence": 0.30}},
        }
        tensors, meta = ml_tensors(analysis, LEFT, LEFT)
        self.assertEqual(meta["format"],
                         "tinytunes-ml/v2 safetensors-compatible")
        self.assertNotIn("confidence_unknown_mask", tensors)
        self.assertEqual(meta["confidence_mask_state"],
                         "unknown-historical-v1")
        self.assertEqual(meta["historical_v1"], "true")
        rows = read_confidence(meta, tensors)
        self.assertTrue(all(r["historical"] and r["mask_unknown"]
                            for r in rows))
        self.assertEqual({r["name"]: r["confidence"] for r in rows},
                         {"melody_pitch": 0.30, "picture": 0.86})

    def test_old_ttml_without_mask_reads_historical(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = str(Path(tmp) / "old-ml.ttml")
            write_safetensors(
                out,
                {"confidence": ("F32", [2], [0.86, 0.30])},
                {"format": "tinytunes-ml/v2 safetensors-compatible",
                 "confidence_names_json": json.dumps(
                     ["picture", "melody_pitch"])})
            meta, tensors = read_safetensors(out)
            self.assertEqual(confidence_mask_state(meta, tensors),
                             "unknown-historical-v1")
            rows = read_confidence(meta, tensors)
            self.assertTrue(all(r["mask_unknown"] for r in rows))

    def test_export_file_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = str(Path(tmp) / "x-ml.ttml")
            result = ml_export_file(v2_analysis(), LEFT, LEFT, out)
            self.assertEqual(result["confidence_mask_state"], "present")
            self.assertTrue(result["naming_run"])
            meta, tensors = read_safetensors(out)
            self.assertEqual(confidence_mask_state(meta, tensors),
                             "present")


class EyeClientTests(unittest.TestCase):
    def _result(self, schema="tinytunes.audio-perception/v2"):
        return {
            "schema_version": schema,
            "proof_state_schema": "tinytunes.proof-state/v2",
            "source": {"duration_sec": 1.0, "file_name": "x.wav"},
            "summary": {},
            "confidence": {
                "tempo": {"confidence": None, "level": "unknown",
                          "basis": "no <tempo> evidence",
                          "proof_state": "unknown"},
                "picture": {"confidence": 0.0, "level": "low",
                            "basis": "measured zero",
                            "proof_state": "calibrated-on-fixtures"},
            },
            "naming": {"timeline": {"segments": []}},
            "picture": {"windows_db": [[-80.0] * 64]},
            "timeline": [{"end_sec": 0.25, "rms_db": -60.0}],
        }

    def test_eye_renders_unknown_not_null_or_nan(self):
        page = render_eye_html(self._result())
        self.assertIn("UNKNOWN", page)
        self.assertIn(".unknown{background:#666}", page)
        self.assertIn("typeof entry.confidence==='number'", page)
        self.assertNotIn("v.confidence*100", page)
        self.assertIn("tinytunes.audio-perception/v2", page)

    def test_eye_historical_v1_labelled(self):
        page = render_eye_html(
            self._result("tinytunes.audio-perception/v1"))
        self.assertIn("historical v1", page)

    def test_client_unknown_and_historical(self):
        analysis = AudioAnalysis({
            "schema_version": "tinytunes.audio-perception/v2",
            "proof_state_schema": "tinytunes.proof-state/v2",
            "source": {}, "summary": {},
            "confidence": {"tempo": {"confidence": None},
                           "picture": {"confidence": 0.0}}})
        self.assertEqual(analysis.confidence_unknown_fields, ["tempo"])
        self.assertFalse(analysis.is_historical_v1)
        self.assertIn("UNKNOWN (absent evidence, not 0.0)",
                      analysis.agent_context())
        old = AudioAnalysis({
            "schema_version": "tinytunes.audio-perception/v1",
            "source": {}, "summary": {}, "confidence": {}})
        self.assertTrue(old.is_historical_v1)
        self.assertIn("Historical schema v1", old.agent_context())


class CalibrationAlgebraTests(unittest.TestCase):
    def _row(self, stated, correct, present=True, fixture="f"):
        return {"stated": stated, "correct": correct,
                "evidence_present": present, "fixture": fixture,
                "fixture_hash": "abc", "split": "score"}

    def test_unknown_on_present_scores_zero_and_coverage(self):
        rows = {"tempo": [self._row(0.9, True)] * 4
                + [self._row(None, True)] * 4}
        table, _scatter, failures = score_rows(rows)
        self.assertEqual(table["tempo"]["coverage"], 0.5)
        self.assertEqual(table["tempo"]["stated_mean"], 0.45)
        self.assertEqual(table["tempo"]["disposition"], "uncalibrated")
        self.assertEqual(failures, [])

    def test_numeric_on_absent_is_failure_excluded_from_mean(self):
        rows = {"stereo_space":
                [self._row(0.65, False, present=False, fixture="silence")]}
        table, _scatter, failures = score_rows(rows)
        self.assertEqual(len(failures), 1)
        self.assertIsNone(table["stereo_space"]["stated_mean"])
        self.assertEqual(table["stereo_space"]["disposition"],
                         "uncalibrated")

    def test_calibrated_requires_n_coverage_and_bar(self):
        rows = {"tempo": [self._row(0.9, True)] * 8}
        table, scatter, _f = score_rows(rows)
        self.assertEqual(table["tempo"]["disposition"],
                         "calibrated-on-fixtures")
        self.assertEqual(len(scatter), 8)
        rows = {"tempo": [self._row(0.9, True)] * 7}
        table, _s, _f = score_rows(rows)
        self.assertEqual(table["tempo"]["disposition"], "uncalibrated")

    def test_disposition_from_score_half_only_no_pool_rescue(self):
        # Fit half perfect + pooled inside bar, score half
        # outside: pooled must not rescue disposition.
        fit = [dict(self._row(0.6, True), split="fit")] * 24
        score = [dict(self._row(0.95, False), split="score")] * 8
        table, _s, _f = score_rows({"tempo": fit + score})
        self.assertTrue(table["tempo"]["pooled"]["within_0.15"])
        self.assertEqual(table["tempo"]["measured"], 0.0)
        self.assertEqual(table["tempo"]["fit"]["measured"], 1.0)
        self.assertEqual(table["tempo"]["disposition"],
                         "uncalibrated")

    def test_score_n_floor_fit_rows_do_not_count(self):
        rows = {"tempo": [dict(self._row(0.9, True), split="fit")] * 8
                + [self._row(0.9, True)] * 7}
        table, _s, _f = score_rows(rows)
        self.assertEqual(table["tempo"]["n_evidence_present"], 7)
        self.assertEqual(table["tempo"]["disposition"],
                         "uncalibrated")
        self.assertIn("score n=7", table["tempo"]
                      ["disposition_reason"])

    def test_unscorable_rows_park_and_never_count_correct(self):
        rows = {"stereo_space": [
            dict(self._row(0.5, None, fixture=f"fab{i}"),
                 input_class="shared-fabricated")
            for i in range(8)]}
        table, scatter, failures = score_rows(rows)
        group = table["stereo_space:shared-fabricated"]
        self.assertEqual(group["disposition"], "uncalibrated")
        self.assertEqual(group["n_unscorable"], 8)
        self.assertIsNone(group["measured"])
        self.assertIn("unscorable-only",
                      group["disposition_reason"])
        self.assertTrue(all(r["correct"] is None for r in scatter))
        self.assertEqual(failures, [])

    def test_split_missing_parks(self):
        rows = {"tempo": [dict(self._row(0.9, True), split=None)] * 8}
        table, _s, _f = score_rows(rows)
        self.assertEqual(table["tempo"]["disposition"],
                         "uncalibrated")
        self.assertIn("missing fit/score split",
                      table["tempo"]["disposition_reason"])

    def test_naming_min_score_n_is_eight(self):
        # Fixture-expansion plan: naming floor raised 4 -> 8.
        for n, expected in ((7, "uncalibrated"),
                            (8, "calibrated-on-fixtures")):
            rows = {"naming": [self._row(0.9, True)] * n}
            table, _s, _f = score_rows(rows)
            self.assertEqual(table["naming"]["disposition"],
                             expected)

    def test_class_groups_and_absent_failure_blocks_field(self):
        good = [dict(self._row(0.95, True, fixture=f"s{i}"),
                     input_class="lossless") for i in range(8)]
        absent_bad = [dict(
            self._row(0.65, False, present=False, fixture="dual"),
            input_class="lossless")]
        table, _s, failures = score_rows(
            {"stereo_space": good + absent_bad})
        self.assertEqual(len(failures), 1)
        self.assertEqual(
            table["stereo_space:lossless"]["disposition"],
            "uncalibrated")


class NamingEdgeShiftTests(unittest.TestCase):
    """Margin law at the fit-half-fitted edge shift delta:
    edge <= 0.75, decisive gap >= 0.10, cap <= 0.95, mixed
    bucket fixed.  Hand-computed from scaled(edge+delta,
    min(cap+delta, 0.95), margin)."""

    def test_edge_shift_bounds_and_margin_law(self):
        from ministries.naming import (NAMING_EDGE_SHIFT,
                                       _margin_confidence)
        d = NAMING_EDGE_SHIFT
        self.assertGreaterEqual(d, 0.0)
        self.assertLessEqual(d, 0.05)
        # Dense bass: edge 0.65+d, decisive cap 0.75+d.
        edge = _margin_confidence(
            "dense bass-heavy sound",
            {"partial_frac": 0.88, "bands": {"bass": 0.35}})[0]
        decisive = _margin_confidence(
            "dense bass-heavy sound",
            {"partial_frac": 0.98, "bands": {"bass": 0.85}})[0]
        self.assertEqual(edge, round(0.65 + d, 2))
        self.assertEqual(decisive, round(0.75 + d, 2))
        self.assertLessEqual(edge, 0.75)
        self.assertGreaterEqual(decisive - edge, 0.10 - 1e-9)
        # Tonal layered: edge 0.70+d, decisive 0.80+d.
        edge = _margin_confidence(
            "tonal layered sound with rhythmic layer",
            {"partial_frac": 0.88})[0]
        decisive = _margin_confidence(
            "tonal layered sound with rhythmic layer",
            {"partial_frac": 0.98})[0]
        self.assertEqual(edge, round(0.70 + d, 2))
        self.assertEqual(decisive, round(0.80 + d, 2))
        self.assertLessEqual(edge, 0.75)
        # Voice-like cap stays 0.95 at decisive margin.
        decisive = _margin_confidence(
            "sustained pitched source, voice-like",
            {"pitch_confidence": 1.0, "pitch_median_hz": 60,
             "partial_frac": 1.0, "onset_rate_per_sec": 0.0})[0]
        self.assertEqual(decisive, 0.95)
        # Mixed bucket unchanged by the shift.
        mixed = _margin_confidence("mixed sound, texture only",
                                   {})[0]
        self.assertEqual(mixed, 0.50)


class StaticDoorContractTests(unittest.TestCase):
    def _read(self, rel):
        return (ROOT / rel).read_text(encoding="utf-8")

    def test_schema_v2_doors(self):
        for rel in ("api_server.py", "app/src/server.ts",
                    "android/app/src/main/java/com/tinytunes/app/Server.java"):
            text = self._read(rel)
            self.assertIn("tinytunes.audio-perception/v2", text, rel)
            self.assertIn("tinytunes.proof-state/v2", text, rel)
            self.assertNotIn(
                'schema_version", "tinytunes.audio-perception/v1"', text)
            self.assertNotIn(
                'schema_version: "tinytunes.audio-perception/v1"', text)

    def test_ts_null_safe_types_and_tempo_support(self):
        text = self._read("ts/src/cli.ts")
        self.assertIn("confidence: number | null", text)
        self.assertIn('"unknown"', text)
        self.assertIn("tempo_support_fraction?: number | null", text)
        self.assertIn("content_confidence?: number | null", text)

    def test_app_android_tempo_support_and_naming_join(self):
        app = self._read("app/src/server.ts")
        self.assertIn("tempo_support_fraction", app)
        self.assertIn("confidence as Record<string, unknown>).naming", app)
        android = self._read(
            "android/app/src/main/java/com/tinytunes/app/Server.java")
        self.assertIn("tempo_support_fraction", android)
        self.assertIn('confidence.put("naming"', android)

    def test_html_unknown_rendering(self):
        for rel in ("app/public/index.html",
                    "android/app/src/main/assets/index.html"):
            text = self._read(rel)
            self.assertIn("confidenceText", text, rel)
            self.assertIn("'UNKNOWN'", text, rel)
            self.assertIn("typeof v.confidence === 'number'", text, rel)


if __name__ == "__main__":
    unittest.main()
