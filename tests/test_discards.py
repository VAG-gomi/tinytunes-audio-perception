"""REPORT integration tests: discards bound unknowns/confidence."""
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from audio_perception import analyze_audio
from ministries.confidence import build_confidence
from ministries.discards import (discard_bounds, discard_unknowns,
                                 discards_summary_line,
                                 encoder_shaped_note)
from ministries.eye import render_eye_html
from ministries.naming import naming_audio_file

KUN = Path.home() / "workspace/your_files/kun-full-original.mp3"


def _fake_result(source):
    return {
        "source": dict(source, duration_sec=100.0),
        "summary": {"estimated_tempo_bpm": 60,
                    "tempo_window_sec": [80.0, 100.0],
                    "tempo_support_fraction": 1.0},
        "melody": {"pitch_hz": [440.0] * 10,
                   "source": ["yin"] * 10},
        "picture": {"windows_db": [[-20.0] * 64]},
        "separation": {"overall_harmonic_fraction": 0.9},
        "timeline": [{"end_sec": 50.0, "rms_db": -20.0},
                     {"end_sec": 100.0, "rms_db": -10.0}],
        "sections": [{"start_sec": 0.0}, {"start_sec": 50.0}],
        "self_check": {"checks": [{"passed": True}]},
    }


MP3_SOURCE = {
    "decoder": "tinytunes-mp3",
    "discards": [
        {"kind": "bitrate", "detail": "CBR 32 kbps",
         "histogram_kbps": {"32": 100}},
        {"kind": "joint-stereo", "joint_frame_share": 1.0,
         "ms_frame_share": 0.8, "intensity_frame_share": 0.0},
        {"kind": "encoder-bandwidth", "bandwidth_p50_hz": 4200,
         "bandwidth_p95_hz": 4900, "nyquist_hz": 22050},
    ],
    "decoder_report": {"decoder": "tinytunes-mp3", "channels": 2},
}


class DiscardBoundsTest(unittest.TestCase):
    def test_mp3_bounds_unknowns_and_confidence(self):
        topics = [u["topic"] for u in discard_unknowns(MP3_SOURCE)]
        self.assertEqual(
            topics,
            ["encoder_bandwidth", "joint_stereo", "low_bitrate"])
        conf = build_confidence(_fake_result(MP3_SOURCE))
        plain = build_confidence(_fake_result(
            {"decoder": "tinytunes-wav", "discards": [],
             "decoder_report": {"channels": 2}}))
        self.assertLess(conf["loudness_bands"]["confidence"],
                        plain["loudness_bands"]["confidence"])
        self.assertIn("encoder bandwidth p95 4900 Hz",
                      conf["loudness_bands"]["basis"])
        self.assertIn("low bitrate", conf["picture"]["basis"])
        self.assertLess(conf["stereo_space"]["confidence"], 0.65)
        self.assertIn("mid/side", conf["stereo_space"]["basis"])
        self.assertIsNotNone(encoder_shaped_note(MP3_SOURCE))

    def test_lossless_no_false_bounds(self):
        for decoder in ("tinytunes-wav", "tinytunes-flac"):
            source = {"decoder": decoder, "discards": [],
                      "decoder_report": {"channels": 2}}
            unknowns = discard_unknowns(source)
            self.assertEqual(len(unknowns), 1)
            self.assertIn("lossless", unknowns[0]["what"])
            conf = build_confidence(_fake_result(source))
            self.assertEqual(
                conf["loudness_bands"]["confidence"], 0.95)
            self.assertIsNone(encoder_shaped_note(source))
            self.assertIn("lossless", discards_summary_line(source))

    def test_ffmpeg_fallback_unknown_discards(self):
        source = {"decoder": "ffmpeg", "discards": None,
                  "decoder_report": {"decoder": "ffmpeg",
                                     "discards": None}}
        unknowns = discard_unknowns(source)
        self.assertEqual(unknowns[0]["topic"], "encoder_discards")
        self.assertIn("unknown", unknowns[0]["what"])
        conf = build_confidence(_fake_result(source))
        self.assertIn("discards unknown",
                      conf["loudness_bands"]["basis"])
        self.assertIsNone(conf["stereo_space"]["confidence"])
        self.assertEqual(conf["stereo_space"]["level"], "unknown")
        # Owned-bound fallback record: reason named, still unknown.
        bound = {"decoder": "ffmpeg",
                 "discards": [{"kind": "owned-decoder-fallback",
                               "detail": "intensity stereo"}],
                 "decoder_report": {
                     "decoder": "ffmpeg",
                     "fallback_reason": "intensity stereo"}}
        self.assertTrue(discard_bounds(bound)["unknown_discards"])
        self.assertIn("intensity stereo",
                      discard_unknowns(bound)[0]["evidence"])


@unittest.skipUnless(shutil.which("ffmpeg"),
                     "ffmpeg needed to make fixtures")
class DiscardIntegrationTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def _make(self, name, codec_args, dur=3.0):
        p = self.tmp / name
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
             "aevalsrc=0.3*sin(2*PI*440*t)+0.2*sin(2*PI*3000*t)"
             f":sample_rate=44100:duration={dur}",
             "-ac", "2"] + codec_args + [str(p)], check=True)
        return p

    def test_32k_mp3_strong_bounds_end_to_end(self):
        p = self._make("low.mp3", ["-c:a", "libmp3lame",
                                   "-b:a", "32k"])
        result = analyze_audio(str(p))
        topics = [u["topic"] for u in result["unknowns"]]
        self.assertIn("encoder_bandwidth", topics)
        self.assertIn("low_bitrate", topics)
        conf = result["confidence"]
        self.assertLess(conf["loudness_bands"]["confidence"], 0.95)
        self.assertIn("encoder bandwidth",
                      conf["loudness_bands"]["basis"])
        named = naming_audio_file(str(p))
        self.assertIn("encoder_bound", named)
        self.assertIn("encoder-shaped", named["evidence"])
        page = render_eye_html(result)
        self.assertIn("tinytunes-mp3", page)
        self.assertIn("encoder bandwidth p95", page)

    def test_wav_lossless_end_to_end(self):
        p = self._make("tone.wav", ["-c:a", "pcm_s16le"])
        result = analyze_audio(str(p))
        topics = [u["topic"] for u in result["unknowns"]]
        self.assertIn("encoder_discards", topics)
        self.assertNotIn("encoder_bandwidth", topics)
        self.assertEqual(
            result["confidence"]["loudness_bands"]["confidence"],
            0.95)

    @unittest.skipUnless(KUN.exists(),
                         "owner Kun file not present (local only)")
    def test_kun_segment_bandwidth_unknown(self):
        seg = self.tmp / "kun-seg.mp3"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-ss", "120", "-t",
             "30", "-i", str(KUN), "-c", "copy", str(seg)],
            check=True)
        result = analyze_audio(str(seg))
        self.assertEqual(result["source"]["decoder"],
                         "tinytunes-mp3")
        bw = [u for u in result["unknowns"]
              if u["topic"] == "encoder_bandwidth"]
        self.assertEqual(len(bw), 1)
        self.assertIn("discarded by the encoder", bw[0]["what"])
        # Kun p95 ~15.96 kHz is above the measured 8 kHz ceiling:
        # unknown stated, but no confidence reduction for bands.
        self.assertNotIn(
            "cuts into measured",
            result["confidence"]["loudness_bands"]["basis"])
        self.assertIn(
            "mid/side",
            result["confidence"]["stereo_space"]["basis"])


if __name__ == "__main__":
    unittest.main()
