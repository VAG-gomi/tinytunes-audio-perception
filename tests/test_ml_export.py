import math
import tempfile
import unittest
from pathlib import Path

from ministries.ml_export import ml_export_file, read_safetensors


class MlExportTests(unittest.TestCase):
    def test_tensors_and_construction_present(self):
        sr = 44100
        left = [0.4 * math.sin(2 * math.pi * 220 * i / sr) for i in range(sr)]
        right = [0.4 * math.sin(2 * math.pi * 330 * i / sr) for i in range(sr)]
        analysis = {
            "picture": {"frequencies_hz": [100.0, 200.0],
                        "windows_db": [[-20.0, -30.0]] * 4},
            "melody": {"pitch_hz": [220.0, 0.0]},
            "naming": {"timeline": {"windows": [{"name": "tonal"}]}},
            "confidence": {"picture": {"confidence": 0.6}},
        }
        with tempfile.TemporaryDirectory() as tmp:
            out = str(Path(tmp) / "x-ml.ttml")
            result = ml_export_file(analysis, left, right, out)
            self.assertGreater(result["file_bytes"], 0)
            meta, tensors = read_safetensors(out)
            self.assertEqual(meta["format"],
                             "tinytunes-ml/v3 safetensors-compatible")
            self.assertEqual(tensors["picture_db"][1], [4, 2])
            self.assertEqual(tensors["naming_label_ids"][2], [0])
            self.assertEqual(tensors["partial_bin"][1][1:], [2, 16])
            self.assertEqual(tensors["partial_neigh_q"][0], "I8")
            self.assertEqual(tensors["partial_neigh_q"][1][1:], [2, 16, 4])
            self.assertEqual(tensors["residual_band_q"][1][1:], [2, 24])
            self.assertEqual(tensors["confidence"][1], [8])
            self.assertEqual(tensors["confidence_unknown_mask"][1], [8])
            self.assertEqual(meta["confidence_mask_state"], "present")
            self.assertEqual(meta["naming_run"], "true")
            self.assertEqual(meta["top_k"], "16")
            self.assertEqual(meta["residual_bands"], "24")
            self.assertIn("quantization_discards", meta)


if __name__ == "__main__":
    unittest.main()


class ProofStateTests(unittest.TestCase):
    def test_proof_state_metadata(self):
        sr = 44100
        left = [0.4 * math.sin(2 * math.pi * 220 * i / sr) for i in range(sr)]
        analysis = {"naming": {"timeline": {"windows": [{"name": "tonal"}]}},
                    "confidence": {"picture": {"confidence": 0.6}}}
        with tempfile.TemporaryDirectory() as tmp:
            out = str(Path(tmp) / "x-ml.ttml")
            result = ml_export_file(analysis, left, left, out)
            meta, _ = read_safetensors(out)
            self.assertEqual(meta["label_proof_state"], "tuned-on-known")
            self.assertEqual(meta["confidence_calibration"], "uncalibrated")  # parked until stage-2 calibration earns it
            self.assertIn("naming_label_ids", meta["tensor_proof_states_json"])
            self.assertIn("partial_neigh_q", meta["tensor_proof_states_json"])
            self.assertEqual(result["proof_state"]["label_proof_state"],
                             "tuned-on-known")
