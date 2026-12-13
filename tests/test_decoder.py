"""Decoder ministry tests: owned WAV vs FFmpeg identity."""
import math
import os
import shutil
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

from ministries import decoder


def _ffmpeg_ref(path, rate=None, channels=None):
    cmd = ["ffmpeg", "-v", "error", "-i", str(path)]
    if channels:
        cmd += ["-ac", str(channels)]
    if rate:
        cmd += ["-ar", str(rate)]
    cmd += ["-f", "f32le", "pipe:1"]
    out = subprocess.run(cmd, capture_output=True, check=True).stdout
    return list(struct.unpack(f"<{len(out) // 4}f", out))


@unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg needed as reference")
class DecoderWavTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def _make(self, name, codec, rate=44100, channels=2, dur=1.0,
              freq=440):
        p = self.tmp / name
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
             f"sine=frequency={freq}:sample_rate={rate}:duration={dur}",
             "-ac", str(channels), "-c:a", codec, str(p)], check=True)
        return p

    def test_native_sample_identity_all_depths(self):
        for codec in ("pcm_u8", "pcm_s16le", "pcm_s24le",
                      "pcm_s32le", "pcm_f32le", "pcm_f64le"):
            for channels in (1, 2):
                p = self._make(f"{codec}-{channels}.wav", codec,
                               channels=channels)
                info = decoder.probe_wav(p)
                ours = decoder.decode_wav_native(p, info)
                ref = _ffmpeg_ref(p)
                self.assertEqual(len(ours), len(ref), codec)
                worst = max(abs(a - b) for a, b in zip(ours, ref))
                self.assertEqual(worst, 0.0, f"{codec} ch={channels}")

    def test_probe(self):
        p = self._make("probe.wav", "pcm_s16le", rate=22050,
                       channels=2, dur=2.0)
        report = decoder.probe_report(p)
        self.assertEqual(report["decoder"], "tinytunes-wav")
        self.assertEqual(report["sample_rate_hz"], 22050)
        self.assertEqual(report["channels"], 2)
        self.assertEqual(report["bits_per_sample"], 16)
        self.assertAlmostEqual(report["duration_sec"], 2.0, places=3)
        self.assertEqual(report["discards"], [])

    def test_resample_error_bounded_vs_ffmpeg(self):
        p = self._make("rs.wav", "pcm_s16le", rate=44100,
                       channels=2, dur=2.0)
        ours, report = decoder.decode_audio(p, 16000, 1)
        ref = _ffmpeg_ref(p, rate=16000, channels=1)
        self.assertEqual(report["decoder"], "tinytunes-wav")
        self.assertLessEqual(abs(len(ours) - len(ref)), 2)
        n = min(len(ours), len(ref))
        # Interior (edges differ by kernel padding): SNR > 60 dB.
        seg_o, seg_r = ours[500:n - 500], ref[500:n - 500]
        err = math.sqrt(sum((a - b) ** 2
                            for a, b in zip(seg_o, seg_r)) / len(seg_o))
        sig = math.sqrt(sum(b * b for b in seg_r) / len(seg_r))
        self.assertGreater(20 * math.log10(sig / err), 60.0)

    def test_streaming_equals_whole(self):
        mono = [math.sin(i * 0.01) + 0.3 * math.sin(i * 0.11)
                for i in range(44100)]
        sr = decoder.StreamingResampler(44100, 16000)
        out = []
        for i in range(0, len(mono), 5000):
            out += sr.push(mono[i:i + 5000])
        out += sr.finish()
        whole = decoder.resample_channel(mono, 44100, 16000)
        self.assertEqual(len(out), len(whole))
        self.assertEqual(max(abs(a - b) for a, b in zip(out, whole)),
                         0.0)

    def test_render_wav_volume_and_limiter(self):
        p = self.tmp / "loud.wav"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
             "sine=frequency=440:sample_rate=22050:duration=1,"
             "volume=16", "-ac", "1", "-c:a", "pcm_s16le", str(p)],
            check=True)
        out = self.tmp / "out.wav"
        result = decoder.render_listening_wav(str(p), str(out))
        self.assertEqual(result["decoder"], "tinytunes-wav")
        info = decoder.probe_wav(out)
        self.assertEqual(info.sample_rate, 44100)
        samples = decoder.decode_wav_native(out, info)
        self.assertLessEqual(max(abs(v) for v in samples), 0.9501)
        self.assertGreater(max(abs(v) for v in samples), 0.9)

    def test_wav_analysis_without_ffmpeg(self):
        # Coordinator + naming on WAV with ffmpeg hidden from PATH
        # must match the ffmpeg-available run except decoder field
        # (and probed duration source).
        p = self._make("song.wav", "pcm_s16le", rate=44100,
                       channels=2, dur=3.0)
        import audio_perception
        with_ffmpeg = audio_perception.analyze_audio(str(p))
        old_path = os.environ.get("PATH", "")
        os.environ["PATH"] = str(self.tmp)  # no ffmpeg here
        try:
            without = audio_perception.analyze_audio(str(p))
            from ministries.naming import naming_audio_file
            named = naming_audio_file(str(p))
        finally:
            os.environ["PATH"] = old_path
        self.assertEqual(without["source"]["decoder"],
                         "tinytunes-wav")
        self.assertEqual(without["source"]["discards"], [])
        for key in ("summary", "timeline", "sections", "melody"):
            self.assertEqual(with_ffmpeg[key], without[key], key)
        self.assertIn("name", named)

    def test_unowned_format_honest_error_without_ffmpeg(self):
        p = self.tmp / "fake.mp3"
        p.write_bytes(b"not audio at all")
        old_path = os.environ.get("PATH", "")
        os.environ["PATH"] = str(self.tmp)
        try:
            with self.assertRaises(ValueError) as ctx:
                decoder.decode_audio(p, 16000, 1)
        finally:
            os.environ["PATH"] = old_path
        self.assertIn("not owned", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
