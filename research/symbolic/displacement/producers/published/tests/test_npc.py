import json
import tempfile
import unittest
from pathlib import Path

from tinytunes_npc import npc_rebuild


class NpcTests(unittest.TestCase):
    def test_refuses_original_audio(self):
        with self.assertRaises(ValueError):
            npc_rebuild("song.mp3", "out")

    def test_rebuilds_from_json_information_only(self):
        with tempfile.TemporaryDirectory() as tmp:
            info = Path(tmp) / "info.json"
            info.write_text(json.dumps({"picture": {
                "frequencies_hz": [100.0, 200.0, 400.0],
                "window_sec": 0.25,
                "rows": [[-20.0, -30.0, -40.0]] * 4,
            }}), encoding="utf-8")
            report = npc_rebuild(str(info), str(Path(tmp) / "proof"))
            self.assertTrue(Path(report["rebuilt_wav"]).is_file())
            self.assertTrue((Path(tmp) / "proof-npc-proof.md").is_file())
            self.assertIn("original audio refused",
                          report["proof_boundary"])


if __name__ == "__main__":
    unittest.main()
