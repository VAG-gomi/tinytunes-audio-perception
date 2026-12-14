"""A5 shared decode contract (job 5): one decode per
(path, rate, channels, limit) inside a scope; ministries
hearing identical views get identical samples; the full
report is unchanged. Pass bar: decode count <= 3 (from 8+
ministry decode calls) and byte-identical JSON."""
import argparse
import contextlib
import io
import json
import math
import shutil
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path
from unittest import mock

import audio_perception
from ministries import decoder
from ministries.decoder import (
    active_decode_cache, decode_audio, decode_plan,
    shared_decode_cache)


def _write_stereo(path: Path, seconds: float = 1.2,
                  rate: int = 44100) -> Path:
    n = int(rate * seconds)
    left = [0.4 * math.sin(2 * math.pi * 440 * i / rate)
            + 0.2 * math.sin(2 * math.pi * 1320 * i / rate)
            for i in range(n)]
    right = [0.4 * math.sin(2 * math.pi * 554 * i / rate)
             for i in range(n)]
    decoder.write_wav(path, [left, right], rate)
    return path


class SharedDecodeCacheTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.wav = _write_stereo(self.tmp / "s.wav", 0.5)

    def test_identical_view_decodes_once_identical_samples(self):
        with shared_decode_cache() as cache:
            s1, r1 = decode_audio(self.wav, 44100, 1, None)
            s2, r2 = decode_audio(self.wav, 44100, 1, None)
            self.assertIs(s1, s2)  # identical samples, not copies
            self.assertEqual(r1, r2)
            self.assertEqual(cache.stats()["decodes"], 1)
            self.assertEqual(cache.stats()["hits"], 1)
            self.assertEqual(cache.stats()["requests"], 2)

    def test_report_mutation_does_not_poison_cache(self):
        with shared_decode_cache():
            _s1, r1 = decode_audio(self.wav, 16000, 1, None)
            r1["discards"] = [{"kind": "poison"}]
            r1["decoder"] = "poison"
            _s2, r2 = decode_audio(self.wav, 16000, 1, None)
            self.assertNotEqual(r2["decoder"], "poison")
            self.assertNotIn({"kind": "poison"}, r2["discards"])

    def test_different_view_decodes_separately(self):
        with shared_decode_cache() as cache:
            decode_audio(self.wav, 44100, 1, None)
            decode_audio(self.wav, 44100, 2, None)     # channels
            decode_audio(self.wav, 16000, 1, None)     # rate
            decode_audio(self.wav, 44100, 1, 0.25)     # limit
            other = _write_stereo(self.tmp / "other.wav", 0.5)
            decode_audio(other, 44100, 1, None)        # path
            self.assertEqual(cache.stats()["decodes"], 5)
            self.assertEqual(cache.stats()["hits"], 0)

    def test_replaced_file_is_not_served_stale(self):
        with shared_decode_cache() as cache:
            s1, _ = decode_audio(self.wav, 44100, 1, None)
            _write_stereo(self.wav, 0.25)  # same path, new file
            s2, _ = decode_audio(self.wav, 44100, 1, None)
            self.assertEqual(cache.stats()["decodes"], 2)
            self.assertLess(len(s2), len(s1))

    def test_no_scope_no_cache(self):
        self.assertIsNone(active_decode_cache())
        s1, _ = decode_audio(self.wav, 44100, 1, None)
        s2, _ = decode_audio(self.wav, 44100, 1, None)
        self.assertEqual(s1, s2)
        self.assertIsNot(s1, s2)

    def test_nested_scope_reuses_outer(self):
        with shared_decode_cache() as outer:
            decode_audio(self.wav, 44100, 1, None)
            with shared_decode_cache() as inner:
                self.assertIs(inner, outer)
                decode_audio(self.wav, 44100, 1, None)
            self.assertEqual(outer.stats()["decodes"], 1)
            self.assertEqual(outer.stats()["hits"], 1)

    def test_plan_evicts_after_last_planned_use(self):
        plan = decode_plan(str(self.wav),
                           [(44100, 1, None), (44100, 1, None)])
        with shared_decode_cache(plan) as cache:
            decode_audio(self.wav, 44100, 1, None)
            self.assertEqual(cache.stats()["views_retained"], 1)
            decode_audio(self.wav, 44100, 1, None)
            self.assertEqual(cache.stats()["views_retained"], 0)
            # Beyond the plan: honest re-decode, never stale.
            decode_audio(self.wav, 44100, 1, None)
            self.assertEqual(cache.stats()["decodes"], 2)

    def test_concurrent_same_view_decodes_once(self):
        real = decoder._decode_audio_uncached
        calls = []

        def counting(path, rate, channels, max_seconds=None):
            calls.append((rate, channels))
            return real(path, rate, channels, max_seconds)

        with mock.patch.object(decoder, "_decode_audio_uncached",
                               counting):
            with shared_decode_cache():
                # Context does not cross threads by itself;
                # run inside copied contexts like the API's
                # per-request scope would be entered per thread.
                import contextvars
                errors = []

                def run(ctx):
                    try:
                        ctx.run(decode_audio, self.wav,
                                44100, 1, None)
                    except Exception as error:  # noqa: BLE001
                        errors.append(error)

                threads = [threading.Thread(
                    target=run,
                    args=(contextvars.copy_context(),))
                    for _ in range(4)]
                for t in threads:
                    t.start()
                for t in threads:
                    t.join()
                self.assertEqual(errors, [])
        self.assertEqual(len(calls), 1)


class CoreSharedDecodeEqualityTest(unittest.TestCase):
    """Core inside a scope (shared decode) must produce the
    byte-identical report to the streaming core outside it."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def _assert_core_equal(self, path, limit=None):
        plain = audio_perception.analyze_audio(str(path), limit)
        core_limit = (max(1.0, float(limit))
                      if limit is not None else None)
        with shared_decode_cache(decode_plan(
                str(path), [(16000, 1, core_limit)])):
            cached = audio_perception.analyze_audio(
                str(path), limit)
        self.assertEqual(json.dumps(plain, indent=2),
                         json.dumps(cached, indent=2))

    def test_wav_stereo_and_limit(self):
        p = _write_stereo(self.tmp / "s.wav", 1.2)
        self._assert_core_equal(p)
        self._assert_core_equal(p, 1.0)

    def test_wav_more_than_two_channels(self):
        # decode_audio adds a channel-conversion discard the
        # streaming core never emitted; core must not gain it.
        n = 44100
        chan = [[0.3 * math.sin(2 * math.pi * f * i / 44100)
                 for i in range(n)]
                for f in (440, 554, 660, 880)]
        p = self.tmp / "quad.wav"
        decoder.write_wav(p, chan, 44100)
        self._assert_core_equal(p)

    @unittest.skipUnless(shutil.which("ffmpeg"), "ffmpeg needed")
    def test_flac_and_mp3(self):
        src = _write_stereo(self.tmp / "s.wav", 1.2)
        for name, codec in (("s.flac", "flac"),
                            ("s.mp3", "libmp3lame")):
            p = self.tmp / name
            subprocess.run(
                ["ffmpeg", "-v", "error", "-y", "-i", str(src),
                 "-c:a", codec, str(p)], check=True)
            self._assert_core_equal(p)
            self._assert_core_equal(p, 1.0)


class CoordinatorDecodeCountTest(unittest.TestCase):
    """Full-report dispatch/API: <= 3 real decodes."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.wav = _write_stereo(self.tmp / "s.wav", 1.2)

    def _counting(self):
        real = decoder._decode_audio_uncached
        calls = []

        def counting(path, rate, channels, max_seconds=None):
            calls.append((rate, channels))
            return real(path, rate, channels, max_seconds)

        return calls, mock.patch.object(
            decoder, "_decode_audio_uncached", counting)

    def test_cli_dispatch_three_decodes(self):
        args = argparse.Namespace(
            stdio=False, decode_partials=None, decode_out="x.wav",
            audio_path=str(self.wav), max_seconds=None,
            split_prefix=str(self.tmp / "o"),
            partials_prefix=None, partials_data_prefix=None,
            stereo=True, fingerprint=True, naming=True,
            lattice_prefix=str(self.tmp / "o"), evidence=False,
            ml_export_prefix=None, eye_prefix=None, listen=False)
        calls, patcher = self._counting()
        buf = io.StringIO()
        with patcher, contextlib.redirect_stdout(buf):
            rc = audio_perception._dispatch(
                args, argparse.ArgumentParser())
        self.assertEqual(rc, 0)
        # core+split+lattice (16k mono), stereo (44.1k stereo),
        # fingerprint+naming (44.1k mono): 6 requests, 3 decodes.
        self.assertEqual(sorted(calls),
                         [(16000, 1), (44100, 1), (44100, 2)])
        result = json.loads(buf.getvalue())
        for key in ("split", "stereo", "fingerprint", "naming",
                    "lattice"):
            self.assertIn(key, result)

    def test_api_full_parity_three_decodes(self):
        import api_server
        options = dict(api_server.OPTION_DEFAULTS)
        options["ml_export"] = True
        calls, patcher = self._counting()
        with patcher:
            result = api_server.analyze_with_options(
                str(self.wav), None, options, str(self.tmp / "o"))
        # core (16k mono), stereo+ML (44.1k stereo),
        # fingerprint+naming+evidence (44.1k mono).
        self.assertEqual(sorted(calls),
                         [(16000, 1), (44100, 1), (44100, 2)])
        for key in ("stereo", "fingerprint", "naming",
                    "instrument_evidence", "voice_presence",
                    "ml_export"):
            self.assertIn(key, result)


if __name__ == "__main__":
    unittest.main()
