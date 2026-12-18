"""Decoder ministry tests: owned WAV/FLAC vs FFmpeg identity."""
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

# --------------------------------------------------------------- FLAC step 2

from ministries.flac import _CRC8, _CRC16, _crc


class _BitWriter:
    def __init__(self):
        self.bits = []

    def write(self, value, count):
        for i in range(count - 1, -1, -1):
            self.bits.append((value >> i) & 1)

    def write_signed(self, value, count):
        self.write(value & ((1 << count) - 1), count)

    def bytes(self):
        bits = list(self.bits)
        while len(bits) % 8:
            bits.append(0)
        out = bytearray()
        for i in range(0, len(bits), 8):
            byte = 0
            for b in bits[i:i + 8]:
                byte = (byte << 1) | b
            out.append(byte)
        return bytes(out)


def _craft_flac(path, rate, channels, bps, total, frame_bytes_list):
    """Minimal native FLAC: STREAMINFO + hand-built frames."""
    packed = ((rate << 44) | ((channels - 1) << 41)
              | ((bps - 1) << 36) | total)
    streaminfo = (struct.pack(">HH", 16, 16) + b"\x00" * 6
                  + packed.to_bytes(8, "big") + b"\x00" * 16)
    assert len(streaminfo) == 34
    data = (b"fLaC" + bytes([0x80, 0, 0, 34]) + streaminfo
            + b"".join(frame_bytes_list))
    Path(path).write_bytes(data)
    return path


def _craft_frame(blocksize, chan_code, bps_code, subframe_writer):
    """One frame; subframe_writer(bitwriter) appends subframes."""
    w = _BitWriter()
    w.write(0b11111111111110, 14)
    w.write(0, 1)          # reserved
    w.write(0, 1)          # fixed blocksize stream
    w.write(6, 4)          # blocksize: 8-bit follows
    w.write(0, 4)          # sample rate from STREAMINFO
    w.write(chan_code, 4)
    w.write(bps_code, 3)
    w.write(0, 1)          # reserved
    w.write(0, 8)          # frame number (UTF-8 coded)
    w.write(blocksize - 1, 8)
    header = w.bytes()
    assert len(header) == 6
    frame = bytearray(header)
    frame.append(_crc(header, _CRC8, 8))
    body = _BitWriter()
    subframe_writer(body)
    frame += body.bytes()
    frame += _crc(bytes(frame), _CRC16, 16).to_bytes(2, "big")
    return bytes(frame)


@unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg needed as reference")
class DecoderFlacTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def _make_flac(self, name, source, channels=2, level=5,
                   sample_fmt="s16", extra=()):
        p = self.tmp / name
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
             source, "-ac", str(channels), "-c:a", "flac",
             "-sample_fmt", sample_fmt,
             "-compression_level", str(level), *extra, str(p)],
            check=True)
        return p

    def _assert_identity(self, p):
        ours = decoder.decode_flac_native(p)
        ref = _ffmpeg_ref(p)
        self.assertEqual(len(ours), len(ref), p.name)
        worst = max(abs(a - b) for a, b in zip(ours, ref))
        self.assertEqual(worst, 0.0, p.name)

    def test_native_sample_identity_levels_channels_depths(self):
        tone = "aevalsrc=0.5*sin(2*PI*440*t)+0.3*sin(2*PI*1234*t)" \
               ":s=44100:d=2"
        noise = "anoisesrc=d=1:c=pink:r=44100:a=0.3"
        cases = [
            ("lvl0.flac", tone, 2, 0, "s16", ()),
            ("lvl8.flac", tone, 2, 8, "s16", ()),
            ("noise.flac", noise, 2, 5, "s16", ()),
            ("mono24.flac", "sine=frequency=220:sample_rate=48000"
             ":duration=1.5", 1, 5, "s32",
             ("-bits_per_raw_sample", "24")),
            ("quad.flac", "sine=frequency=330:sample_rate=32000"
             ":duration=1", 4, 5, "s16", ()),
            ("rightloud.flac",
             "aevalsrc=0.1*sin(2*PI*440*t)|0.9*sin(2*PI*440*t)"
             ":s=44100:d=1:c=stereo", 2, 8, "s16", ()),
        ]
        for name, source, channels, level, fmt, extra in cases:
            p = self._make_flac(name, source, channels, level,
                                fmt, extra)
            self._assert_identity(p)

    def test_probe_and_report(self):
        p = self._make_flac(
            "probe.flac",
            "sine=frequency=440:sample_rate=22050:duration=2",
            channels=2)
        report = decoder.probe_report(p)
        self.assertEqual(report["decoder"], "tinytunes-flac")
        self.assertEqual(report["sample_rate_hz"], 22050)
        self.assertEqual(report["channels"], 2)
        self.assertEqual(report["bits_per_sample"], 16)
        self.assertAlmostEqual(report["duration_sec"], 2.0, places=3)
        self.assertEqual(report["discards"], [])
        _samples, full = decoder.decode_audio(p, 16000, 1)
        self.assertEqual(full["decoder"], "tinytunes-flac")
        self.assertIn("prediction", full)
        self.assertGreater(full["prediction"]["frames_decoded"], 0)

    def test_crc_corruption_reported_never_silent(self):
        p = self._make_flac(
            "ok.flac", "sine=frequency=440:sample_rate=44100"
            ":duration=1", channels=1)
        data = bytearray(p.read_bytes())
        # Corrupt inside the last frame's data (CRC-16 catches).
        bad = bytearray(data)
        bad[-10] ^= 0xFF
        bad_path = self.tmp / "corrupt.flac"
        bad_path.write_bytes(bad)
        with self.assertRaises(ValueError) as ctx:
            decoder.decode_flac_native(bad_path)
        self.assertIn("CRC", str(ctx.exception))
        # Corrupt a frame header byte after STREAMINFO (CRC-8).
        info = decoder.probe_flac(p)
        bad2 = bytearray(data)
        bad2[info.frames_offset + 4] ^= 0x01
        bad2_path = self.tmp / "corrupt-header.flac"
        bad2_path.write_bytes(bad2)
        with self.assertRaises(ValueError):
            decoder.decode_flac_native(bad2_path)

    def test_crafted_mid_side_verbatim_and_wasted_bits(self):
        left = [1000, -2000, 3000, -4000] * 4
        right = [500, 1500, -2500, 3500] * 4
        mid = [(l + r) >> 1 for l, r in zip(left, right)]
        side = [l - r for l, r in zip(left, right)]

        def subframes(w):
            w.write(0, 1); w.write(0b000001, 6); w.write(0, 1)
            for v in mid:
                w.write_signed(v, 16)
            w.write(0, 1); w.write(0b000001, 6); w.write(0, 1)
            for v in side:
                w.write_signed(v, 17)  # side channel: bps+1

        frame = _craft_frame(16, 10, 4, subframes)  # mid/side, 16-bit
        p = _craft_flac(self.tmp / "midside.flac", 44100, 2, 16,
                        16, [frame])
        ours = decoder.decode_flac_native(p)
        expected = []
        for l, r in zip(left, right):
            expected += [l / 32768.0, r / 32768.0]
        self.assertEqual(ours, expected)
        _s, report = decoder.decode_audio(p, 44100, 2)
        self.assertEqual(report["prediction"]["decorrelation_modes"],
                         ["mid/side"])
        self.assertIn("verbatim",
                      report["prediction"]["subframe_kinds"])

        # Wasted bits: verbatim 12 effective bits, shifted back.
        values = [0x120, -0x340, 0x560, -0x780] * 4

        def wasted_sub(w):
            w.write(0, 1); w.write(0b000001, 6)
            w.write(1, 1)            # wasted-bits flag
            w.write(0b0001, 4)       # unary: 3 zeros + one = 4 wasted
            for v in values:
                w.write_signed(v >> 4, 12)

        frame = _craft_frame(16, 0, 4, wasted_sub)
        p = _craft_flac(self.tmp / "wasted.flac", 44100, 1, 16,
                        16, [frame])
        self.assertEqual(decoder.decode_flac_native(p),
                         [v / 32768.0 for v in values])

    def test_crafted_escape_partition_and_8bit(self):
        values = [3, -5, 7, -9, 11, -13, 15, -15] * 2

        def escape_sub(w):
            w.write(0, 1); w.write(0b001000, 6); w.write(0, 1)
            w.write(0, 2)            # residual method: Rice 4-bit
            w.write(0, 4)            # partition order 0
            w.write(0xF, 4)          # escape parameter
            w.write(5, 5)            # raw bits per sample
            for v in values:
                w.write_signed(v, 5)

        frame = _craft_frame(16, 0, 4, escape_sub)
        p = _craft_flac(self.tmp / "escape.flac", 44100, 1, 16,
                        16, [frame])
        self.assertEqual(decoder.decode_flac_native(p),
                         [v / 32768.0 for v in values])
        _s, report = decoder.decode_audio(p, 44100, 1)
        self.assertEqual(report["prediction"]["escape_partitions"], 1)

        # 8-bit verbatim.
        values8 = [10, -20, 30, -40] * 4

        def verb8(w):
            w.write(0, 1); w.write(0b000001, 6); w.write(0, 1)
            for v in values8:
                w.write_signed(v, 8)

        frame = _craft_frame(16, 0, 1, verb8)  # bps code 1 = 8-bit
        p = _craft_flac(self.tmp / "eight.flac", 22050, 1, 8,
                        16, [frame])
        self.assertEqual(decoder.decode_flac_native(p),
                         [v / 128.0 for v in values8])

    def test_flac_analysis_without_ffmpeg_identical(self):
        from audio_perception import analyze_audio
        from ministries.naming import naming_audio_file
        p = self._make_flac(
            "song.flac",
            "aevalsrc=0.4*sin(2*PI*220*t)+0.2*sin(2*PI*660*t)"
            ":s=44100:d=3", channels=2, level=8)
        with_ffmpeg = analyze_audio(str(p))
        old_path = os.environ.get("PATH", "")
        os.environ["PATH"] = str(self.tmp)  # no ffmpeg here
        try:
            without = analyze_audio(str(p))
            named = naming_audio_file(str(p))
        finally:
            os.environ["PATH"] = old_path
        self.assertEqual(without["source"]["decoder"],
                         "tinytunes-flac")
        self.assertEqual(without["source"]["discards"], [])
        for key in ("summary", "timeline", "sections", "melody"):
            self.assertEqual(with_ffmpeg[key], without[key], key)
        self.assertIn("name", named)


if __name__ == "__main__":
    unittest.main()


# --------------------------------------------------------------- MP3 step 3

def _snr_db(ours, ref):
    n = min(len(ours), len(ref))
    ours, ref = ours[:n], ref[:n]
    sig = sum(v * v for v in ref)
    err = sum((a - b) ** 2 for a, b in zip(ours, ref))
    return 10 * math.log10(sig / err) if err else float("inf")


@unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg needed as reference")
class DecoderMp3Test(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def _make_mp3(self, name, rate=44100, channels=2, bitrate="128k",
                  dur=2.0, extra=()):
        p = self.tmp / name
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
             "aevalsrc=0.4*sin(2*PI*440*t)+0.2*sin(2*PI*1234*t)"
             f"+0.1*sin(2*PI*3317*t):s={rate}:d={dur}",
             "-ac", str(channels), "-c:a", "libmp3lame",
             "-b:a", bitrate, *extra, str(p)], check=True)
        return p

    def _assert_snr(self, p):
        ours, info, _stats = decoder.decode_mp3_native(p)
        ref = _ffmpeg_ref(p)
        # Delay/padding trim aligns length with FFmpeg exactly.
        self.assertEqual(len(ours), len(ref), p.name)
        self.assertGreaterEqual(_snr_db(ours, ref), 110.0, p.name)
        return info

    def test_snr_matrix_vs_ffmpeg(self):
        cases = [
            ("32k.mp3", 44100, 2, "32k", ()),
            ("64k.mp3", 44100, 2, "64k", ()),
            ("128k.mp3", 44100, 2, "128k", ()),
            ("320k.mp3", 44100, 2, "320k", ()),
            ("mono.mp3", 44100, 1, "64k", ()),
            ("stereo.mp3", 44100, 2, "192k",
             ("-joint_stereo", "0")),
            ("48k.mp3", 48000, 2, "128k", ()),
            ("32khz.mp3", 32000, 2, "96k", ()),
            ("mpeg2.mp3", 22050, 2, "64k", ()),
            ("mpeg25.mp3", 11025, 2, "24k", ()),
            ("vbr.mp3", 44100, 2, "128k", ("-q:a", "4")),
        ]
        for name, rate, channels, bitrate, extra in cases:
            p = self._make_mp3(name, rate, channels, bitrate,
                               extra=extra)
            self._assert_snr(p)

    def test_probe_report_and_discards(self):
        p = self._make_mp3("probe.mp3", bitrate="128k", dur=3.0)
        report = decoder.probe_report(p)
        self.assertEqual(report["decoder"], "tinytunes-mp3")
        self.assertEqual(report["sample_rate_hz"], 44100)
        self.assertEqual(report["channels"], 2)
        self.assertAlmostEqual(report["duration_sec"], 3.0,
                               places=2)
        kinds = [d["kind"] for d in report["discards"]]
        self.assertIn("bitrate", kinds)
        self.assertIn("encoder-delay", kinds)
        _samples, full = decoder.decode_audio(p, 16000, 1)
        self.assertEqual(full["decoder"], "tinytunes-mp3")
        kinds = [d["kind"] for d in full["discards"]]
        for kind in ("bitrate", "encoder-bandwidth",
                     "reservoir-and-blocks"):
            self.assertIn(kind, kinds)
        self.assertIn("mp3", full)
        self.assertEqual(full["mp3"]["bitrate_mode"], "CBR")
        self.assertGreater(
            full["mp3"]["bandwidth_estimate_hz"]["p95"], 0)
        self.assertFalse(full["mp3"]["crc_verified"])

    def test_delay_trim_aligns_with_ffmpeg(self):
        p = self._make_mp3("delay.mp3", dur=2.0)
        info = decoder.scan_mp3(p)
        self.assertTrue(info.xing_present)
        self.assertIsNotNone(info.encoder_delay)
        # Xing frame + encoder delay + 529 decoder delay.
        self.assertEqual(
            info.delay_trim_samples,
            info.samples_per_frame + info.encoder_delay + 529)
        ours, _info, _stats = decoder.decode_mp3_native(p, info)
        ref = _ffmpeg_ref(p)
        self.assertEqual(len(ours), len(ref))
        self.assertGreaterEqual(_snr_db(ours, ref), 110.0)

    def test_intensity_stereo_falls_back_named_never_guessed(self):
        p = self._make_mp3("joint.mp3", bitrate="64k")
        info = decoder.scan_mp3(p)
        self.assertIsNone(info.fallback_reason)
        data = bytearray(p.read_bytes())
        # Set the intensity-stereo mode-extension bit on every
        # joint-stereo frame header (crafted IS file).
        for offset in info.frame_offsets:
            if (data[offset + 3] & 0xC0) == 0x40:
                data[offset + 3] |= 0x10
        is_path = self.tmp / "intensity.mp3"
        is_path.write_bytes(data)
        scan = decoder.scan_mp3(is_path)
        self.assertGreater(scan.intensity_frames, 0)
        self.assertIn("intensity stereo", scan.fallback_reason)
        self.assertIsNone(decoder.is_owned_mp3(is_path))
        samples, report = decoder.decode_audio(is_path, 16000, 1)
        self.assertTrue(samples)
        self.assertEqual(report["decoder"], "ffmpeg")
        self.assertIn("intensity stereo",
                      report["fallback_reason"])
        self.assertEqual(report["discards"][0]["kind"],
                         "owned-decoder-fallback")
        # FFmpeg absent: explicit error, never a guessed decode.
        old_path = os.environ.get("PATH", "")
        os.environ["PATH"] = str(self.tmp)
        try:
            with self.assertRaises(ValueError) as ctx:
                decoder.decode_audio(is_path, 16000, 1)
        finally:
            os.environ["PATH"] = old_path
        self.assertIn("intensity stereo", str(ctx.exception))
        self.assertIn("not installed", str(ctx.exception))

    def test_free_format_and_layer2_fall_back(self):
        p = self._make_mp3("free.mp3")
        data = bytearray(p.read_bytes())
        info = decoder.scan_mp3(p)
        first = info.frame_offsets[0]
        data[first + 2] &= 0x0F  # bitrate index 0 = free format
        free_path = self.tmp / "free-format.mp3"
        free_path.write_bytes(data)
        scan = decoder.scan_mp3(free_path)
        self.assertIn("free-format", scan.fallback_reason)
        self.assertIsNone(decoder.is_owned_mp3(free_path))

        mp2 = self.tmp / "layer2.mp2"
        subprocess.run(
            ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
             "sine=frequency=440:sample_rate=44100:duration=1",
             "-ac", "2", "-c:a", "mp2", "-b:a", "128k",
             str(mp2)], check=True)
        scan = decoder.scan_mp3(mp2)
        self.assertIn("Layer II", scan.fallback_reason)
        samples, report = decoder.decode_audio(mp2, 16000, 1)
        self.assertTrue(samples)
        self.assertEqual(report["decoder"], "ffmpeg")
        self.assertIn("Layer II", report["fallback_reason"])

    def test_mp3_analysis_without_ffmpeg_identical(self):
        from audio_perception import analyze_audio
        from ministries.naming import naming_audio_file
        p = self._make_mp3("song.mp3", bitrate="128k", dur=3.0)
        with_ffmpeg = analyze_audio(str(p))
        old_path = os.environ.get("PATH", "")
        os.environ["PATH"] = str(self.tmp)  # no ffmpeg here
        try:
            without = analyze_audio(str(p))
            named = naming_audio_file(str(p))
        finally:
            os.environ["PATH"] = old_path
        self.assertEqual(without["source"]["decoder"],
                         "tinytunes-mp3")
        kinds = [d["kind"]
                 for d in without["source"]["discards"]]
        self.assertIn("encoder-bandwidth", kinds)
        for key in ("summary", "timeline", "sections", "melody"):
            self.assertEqual(with_ffmpeg[key], without[key], key)
        self.assertIn("name", named)

    def test_render_wav_from_mp3_without_ffmpeg(self):
        p = self._make_mp3("render.mp3", dur=1.0)
        out = self.tmp / "render-out.wav"
        result = decoder.render_listening_wav(str(p), str(out))
        self.assertEqual(result["decoder"], "tinytunes-mp3")
        info = decoder.probe_wav(out)
        self.assertEqual(info.sample_rate, 44100)
        self.assertAlmostEqual(info.duration_sec, 1.0, places=2)

    @unittest.skipUnless(
        Path.home().joinpath(
            "workspace/your_files/kun-full-original.mp3").exists(),
        "owner Kun file not present (local verification only)")
    def test_kun_real_segment_snr(self):
        p = Path.home() / "workspace/your_files/kun-full-original.mp3"
        ours, info, _stats = decoder.decode_mp3_native(
            p, max_seconds=30.0)
        out = subprocess.run(
            ["ffmpeg", "-v", "error", "-t", "30", "-i", str(p),
             "-f", "f32le", "pipe:1"],
            capture_output=True, check=True).stdout
        ref = list(struct.unpack(f"<{len(out) // 4}f", out))
        self.assertLessEqual(abs(len(ours) - len(ref)), 2)
        self.assertGreaterEqual(_snr_db(ours, ref), 110.0)
