"""Owned MP4 demux + AAC-LC decoder tests (step 4).

Synthetic files are generated with FFmpeg when available
(the decoder under test never calls it); SNR is measured
against FFmpeg decode. Owner video is not in the repo.
"""
import math
import shutil
import struct
import subprocess
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

from ministries.aac import decode_aac_native, is_owned_aac
from ministries.aac_tables import BOOKS, BOOKSF
from ministries.decoder import decode_audio, probe_report
from ministries.mp4 import iter_aac_frames, scan_mp4


def _ffmpeg_decode(path, channels, rate=44100):
    proc = subprocess.run(
        ["ffmpeg", "-v", "error", "-i", str(path), "-ac",
         str(channels), "-ar", str(rate), "-f", "f32le",
         "pipe:1"], capture_output=True, check=True)
    return list(struct.unpack(
        f"<{len(proc.stdout) // 4}f", proc.stdout))


def _snr(samples, ref):
    n = min(len(samples), len(ref))
    err = sum((samples[i] - ref[i]) ** 2 for i in range(n))
    sig = sum(ref[i] ** 2 for i in range(n))
    return 10 * math.log10(sig / err) if err else 999.0


@unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg needed to generate")
class AacMp4Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)
        # Stereo tones with transients: exercises long/short
        # windows, M/S, TNS, intensity (defaults on).
        cls.stereo = cls.dir / "stereo.m4a"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
             "aevalsrc=0.4*sin(2*PI*220*t)*exp(-3*mod(t\\,0.5))"
             "+0.2*sin(2*PI*3300*t)|0.3*sin(2*PI*554*t)"
             ":s=44100:d=3",
             "-ac", "2", "-c:a", "aac", "-b:a", "128k",
             str(cls.stereo)], check=True, capture_output=True)
        cls.mono = cls.dir / "mono.m4a"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
             "sine=frequency=440:sample_rate=44100:duration=2",
             "-ac", "1", "-c:a", "aac", "-b:a", "96k",
             "-aac_pns", "0", "-aac_tns", "0", str(cls.mono)],
            check=True, capture_output=True)
        # Video container: AAC track inside MP4 with video.
        cls.video = cls.dir / "video.mp4"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
             "testsrc=duration=2:size=128x96:rate=10",
             "-f", "lavfi", "-i",
             "sine=frequency=660:sample_rate=44100:duration=2",
             "-ac", "2", "-c:v", "mpeg4", "-c:a", "aac",
             "-b:a", "128k", "-shortest", str(cls.video)],
            check=True, capture_output=True)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def test_huffman_tables_complete_prefix_codes(self):
        for book in BOOKS + [BOOKSF]:
            kraft = sum(Fraction(1, 1 << bits)
                        for _code, bits, _idx in book)
            self.assertEqual(kraft, 1)
            self.assertEqual(sorted(i for _c, _b, i in book),
                             list(range(len(book))))

    def test_demux_probe(self):
        info = scan_mp4(self.stereo)
        self.assertIsNotNone(info)
        self.assertIsNone(info.fallback_reason)
        self.assertEqual(info.sample_rate, 44100)
        self.assertEqual(info.channels, 2)
        self.assertEqual(info.object_type, 2)  # AAC LC
        self.assertGreater(info.frames, 100)
        frames = list(iter_aac_frames(self.stereo, info))
        self.assertEqual(len(frames), info.frames)
        self.assertEqual([len(f) for f in frames],
                         list(info.sample_sizes))

    def test_decode_snr_vs_ffmpeg(self):
        for path, channels in ((self.stereo, 2), (self.mono, 1),
                               (self.video, 2)):
            samples, info, stats = decode_aac_native(path)
            ref = _ffmpeg_decode(path, channels)
            self.assertEqual(len(samples), len(ref), path.name)
            self.assertGreater(_snr(samples, ref), 60.0, path.name)
            self.assertEqual(stats.frames_decoded, info.frames)

    def test_decoder_contract_and_report(self):
        samples, report = decode_audio(self.video, 16000, 1)
        self.assertTrue(samples)
        self.assertEqual(report["decoder"], "tinytunes-aac")
        kinds = [d["kind"] for d in report["discards"]]
        self.assertIn("bitrate", kinds)
        self.assertIn("encoder-bandwidth", kinds)
        probe = probe_report(self.video)
        self.assertEqual(probe["decoder"], "tinytunes-aac")
        self.assertIsNotNone(is_owned_aac(self.video))

    def test_non_mp4_is_not_owned(self):
        other = self.dir / "not.mp4"
        other.write_bytes(b"hello world, not a container")
        self.assertIsNone(scan_mp4(other))
        self.assertIsNone(is_owned_aac(other))


if __name__ == "__main__":
    unittest.main()
