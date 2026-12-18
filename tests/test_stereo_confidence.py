"""Stereo_space confidence classes (STEREO-CALIBRATION-PLAN).

Lossless placement-fidelity cap fitted on fit half; shared /
AAC / no-joint classes cap 0.65 and park uncalibrated in basis;
absent stereo UNKNOWN.  Expected values hand-computed:
value = class_cap * sharing_factor * (0.85 + 0.15*sounding_share),
rounded to 2 dp.
"""
import unittest

from ministries.confidence import LOSSLESS_STEREO_CAP, build_confidence


def _shape(source, rms=(-20.0, -10.0), windows=None):
    result = {
        "source": dict(source, duration_sec=10.0),
        "summary": {},
        "melody": {"pitch_hz": [440.0], "source": ["yin"]},
        "picture": {"windows_db": [[-20.0] * 64]},
        "separation": {"overall_harmonic_fraction": 0.9},
        "timeline": [{"start_sec": i * 0.25, "end_sec": (i + 1) * 0.25,
                      "rms_db": v} for i, v in enumerate(rms)],
        "sections": [{"start_sec": 0.0}],
        "self_check": {"checks": [{"passed": True}]},
    }
    if windows is not None:
        result["stereo"] = {"windows": windows}
    return result


LOSSLESS = {"decoder": "tinytunes-wav", "discards": [],
            "decoder_report": {"decoder": "tinytunes-wav",
                               "channels": 2, "discards": []}}
SHARED = {"decoder": "tinytunes-mp3",
          "discards": [{"kind": "joint-stereo",
                        "joint_frame_share": 0.5,
                        "ms_frame_share": 0.4,
                        "intensity_frame_share": 0.1}],
          "decoder_report": {"decoder": "tinytunes-mp3",
                             "channels": 2}}
AAC_SHARING = {"decoder": "tinytunes-aac",
               "discards": [{"kind": "aac-tools", "ms_bands": 12,
                             "intensity_bands": 3}],
               "decoder_report": {"decoder": "tinytunes-aac",
                                  "channels": 2}}
AAC_CLEAN = {"decoder": "tinytunes-aac",
             "discards": [{"kind": "aac-tools", "ms_bands": 0,
                           "intensity_bands": 0}],
             "decoder_report": {"decoder": "tinytunes-aac",
                                "channels": 2}}
NO_JOINT = {"decoder": "tinytunes-mp3", "discards": [],
            "decoder_report": {"decoder": "tinytunes-mp3",
                               "channels": 2}}


class StereoConfidenceTests(unittest.TestCase):
    def test_lossless_cap_and_basis(self):
        entry = build_confidence(_shape(LOSSLESS))["stereo_space"]
        # sounding share 1.0 -> evidence factor 1.0
        self.assertEqual(entry["confidence"],
                         round(LOSSLESS_STEREO_CAP, 2))
        self.assertEqual(entry["basis_token"], "stereo-lossless")
        self.assertIn("sample-identical", entry["basis"])
        self.assertIn("sounding share 100%", entry["basis"])
        self.assertEqual(entry["proof_state"], "uncalibrated")

    def test_sounding_share_evidence_factor(self):
        # 1 of 2 frames sounding -> factor 0.925
        entry = build_confidence(
            _shape(LOSSLESS, rms=(-20.0, -120.0)))["stereo_space"]
        self.assertEqual(
            entry["confidence"],
            round(LOSSLESS_STEREO_CAP * 0.925, 2))
        self.assertIn("sounding share 50%", entry["basis"])

    def test_shared_cap_sharing_and_uncalibrated_basis(self):
        entry = build_confidence(_shape(SHARED))["stereo_space"]
        # 0.65 * (1 - 0.5*0.4 - 0.5*0.1) * 1.0 = 0.4875 -> 0.49
        self.assertEqual(entry["confidence"], 0.49)
        self.assertIn("mid/side", entry["basis"])
        self.assertIn("shared class uncalibrated", entry["basis"])

    def test_aac_branches(self):
        sharing = build_confidence(_shape(AAC_SHARING))["stereo_space"]
        clean = build_confidence(_shape(AAC_CLEAN))["stereo_space"]
        # 0.65*0.75=0.4875 -> 0.49 ; 0.65*1.0=0.65
        self.assertEqual(sharing["confidence"], 0.49)
        self.assertEqual(clean["confidence"], 0.65)
        self.assertIn("AAC class uncalibrated", sharing["basis"])

    def test_no_joint_mp3_uncalibrated_class(self):
        entry = build_confidence(_shape(NO_JOINT))["stereo_space"]
        self.assertEqual(entry["confidence"], 0.65)
        self.assertIn("no-joint class uncalibrated", entry["basis"])

    def test_absent_stereo_unknown(self):
        silent = build_confidence(
            _shape(LOSSLESS, rms=(-120.0, -120.0)))["stereo_space"]
        self.assertIsNone(silent["confidence"])
        dual = build_confidence(_shape(LOSSLESS, windows=[
            {"correlation": 1.0, "width_side_share": 0.0,
             "balance": 0.0}]))["stereo_space"]
        self.assertIsNone(dual["confidence"])
        self.assertEqual(dual["basis_token"],
                         "dual-mono-no-stereo-evidence")
        one = build_confidence(_shape(LOSSLESS, windows=[
            {"correlation": 0.0, "width_side_share": 0.5,
             "balance": -1.0}]))["stereo_space"]
        self.assertIsNone(one["confidence"])
        self.assertEqual(
            one["basis_token"],
            "one-channel-silent-no-stereo-evidence")


if __name__ == "__main__":
    unittest.main()
