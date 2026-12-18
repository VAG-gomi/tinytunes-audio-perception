"""Tests for integrity.py on synthetic fixture metadata.

Synthetic evidence only: proves checker logic and refusals, proves
nothing about audio, naming, or any real pool.
Run: python3 -m unittest test_integrity -v   (from this directory)
"""
import hashlib
import unittest

from integrity import (HashChain, IntegrityError, burned_collision,
                       cache_key, checkpoint_reusable, pool_admission,
                       producer_fingerprint)


def sha(text):
    return hashlib.sha256(text.encode()).hexdigest()


AUDIO, CONFIG = sha("audio"), sha("config")
FP1 = producer_fingerprint([("prog.py", sha("v1")),
                            ("lib.py", sha("lib"))])
FP2 = producer_fingerprint([("prog.py", sha("v2")),
                            ("lib.py", sha("lib"))])


def clip(cid, stratum="bark", **over):
    base = dict(clip_id=cid, stratum=stratum, licence="CC0-1.0",
                tier="A", audio_sha256=sha(cid),
                recording_id=f"rec-{cid}", session_id=f"ses-{cid}",
                uploader_id=f"up-{cid}", duration_sec=3.0,
                fingerprint_tokens=[f"t{cid}-{i}" for i in range(10)],
                licence_evidence_sha256=sha("lic-" + cid),
                checked_by="pool-builder-1")
    base.update(over)
    return base


class TestProducerAndCache(unittest.TestCase):
    def test_fingerprint_order_free_and_change_sensitive(self):
        again = producer_fingerprint([("lib.py", sha("lib")),
                                      ("prog.py", sha("v1"))])
        self.assertEqual(FP1, again)
        self.assertNotEqual(FP1, FP2)

    def test_empty_producer_refused(self):
        with self.assertRaises(IntegrityError):
            producer_fingerprint([])

    def test_cache_key_changes_with_producer(self):
        k1 = cache_key(AUDIO, FP1, CONFIG, "v1", "predict")
        k2 = cache_key(AUDIO, FP2, CONFIG, "v1", "predict")
        self.assertNotEqual(k1, k2)  # audio-only hit impossible

    def test_cache_key_refuses_missing_components(self):
        for bad in (("", FP1, CONFIG), (AUDIO, "", CONFIG),
                    (AUDIO, FP1, ""), (AUDIO, "xyz", CONFIG)):
            with self.assertRaises(IntegrityError):
                cache_key(bad[0], bad[1], bad[2], "v1", "predict")
        with self.assertRaises(IntegrityError):
            cache_key(AUDIO, FP1, CONFIG, "", "predict")

    def test_checkpoint_reuse_requires_same_producer(self):
        self.assertTrue(checkpoint_reusable(FP1, FP1))
        self.assertFalse(checkpoint_reusable(FP1, FP2))


class TestBurned(unittest.TestCase):
    def setUp(self):
        self.burned = [clip("old", duration_sec=4.0,
                            fingerprint_tokens=[f"x{i}"
                                                for i in range(10)])]

    def test_exact_hash_excluded(self):
        cand = clip("new", audio_sha256=sha("old"))
        self.assertEqual(burned_collision(cand, self.burned)[0],
                         "exact-hash")

    def test_shared_uploader_excluded(self):
        cand = clip("new", uploader_id="up-old")
        self.assertEqual(burned_collision(cand, self.burned)[0],
                         "shared-uploader_id")

    def test_near_duplicate_crop_excluded(self):
        cand = clip("new", duration_sec=4.2,  # different crop
                    fingerprint_tokens=[f"x{i}" for i in range(9)]
                    + ["other"])
        self.assertEqual(burned_collision(cand, self.burned)[0],
                         "near-duplicate")

    def test_distinct_clip_admitted(self):
        self.assertIsNone(burned_collision(clip("new"), self.burned))

    def test_similar_fingerprint_but_different_duration_admitted(self):
        cand = clip("new", duration_sec=9.0,
                    fingerprint_tokens=[f"x{i}" for i in range(10)])
        self.assertIsNone(burned_collision(cand, self.burned))


class TestHashChain(unittest.TestCase):
    def full_chain(self):
        chain = HashChain()
        for stage in ("manifest", "pool", "seed", "sealed_labels",
                      "prediction", "ear", "score"):
            chain.append(stage, sha(stage), FP1)
        return chain

    def test_full_chain_verifies(self):
        self.assertTrue(self.full_chain().verify(require_complete=True))

    def test_prediction_before_sealed_labels_refused(self):
        chain = HashChain()
        chain.append("manifest", sha("m"), FP1)
        with self.assertRaises(IntegrityError):
            chain.append("prediction", sha("p"), FP1)

    def test_reveal_before_prediction_refused(self):
        chain = HashChain()
        for stage in ("manifest", "pool", "seed", "sealed_labels"):
            chain.append(stage, sha(stage), FP1)
        with self.assertRaises(IntegrityError):
            chain.append("score", sha("s"), FP1)  # score = reveal

    def test_duplicate_stage_refused(self):
        chain = HashChain()
        chain.append("manifest", sha("m"), FP1)
        with self.assertRaises(IntegrityError):
            chain.append("manifest", sha("m2"), FP1)

    def test_tampered_entry_detected(self):
        chain = self.full_chain()
        chain.entries[4]["artifact_sha256"] = sha("forged-prediction")
        with self.assertRaises(IntegrityError):
            chain.verify()

    def test_incomplete_chain_not_complete(self):
        chain = HashChain()
        chain.append("manifest", sha("m"), FP1)
        with self.assertRaises(IntegrityError):
            chain.verify(require_complete=True)


class TestPoolAdmission(unittest.TestCase):
    def test_admits_clean_and_reconciles(self):
        clips = [clip(f"c{i}") for i in range(3)]
        out = pool_admission(clips, [], {"bark": 3})
        self.assertEqual(len(out["admitted"]), 3)
        self.assertEqual(out["not_established"], [])
        self.assertTrue(out["counts_reconciled"])

    def test_nc_licence_excluded(self):
        out = pool_admission([clip("c", licence="CC-BY-NC-4.0")],
                             [], {"bark": 1})
        self.assertEqual(out["excluded"]["c"], "licence-not-cc0-ccby")
        self.assertEqual(out["not_established"], ["bark"])

    def test_tier_b_excluded(self):
        out = pool_admission([clip("c", tier="B")], [], {"bark": 1})
        self.assertEqual(out["excluded"]["c"], "label-tier-not-A")

    def test_asserted_not_checked_excluded(self):
        out = pool_admission([clip("c", checked_by=None)], [],
                             {"bark": 1})
        self.assertEqual(out["excluded"]["c"], "asserted-not-checked")
        out = pool_admission(
            [clip("c", licence_evidence_sha256="hand-written")], [],
            {"bark": 1})
        self.assertEqual(out["excluded"]["c"],
                         "licence-evidence-not-a-hash")

    def test_missing_fingerprint_excluded(self):
        out = pool_admission([clip("c", fingerprint_tokens=[])], [],
                             {"bark": 1})
        self.assertEqual(out["excluded"]["c"], "asserted-not-checked")

    def test_burned_and_duplicate_recording_excluded(self):
        burned = [clip("old")]
        clips = [clip("a", uploader_id="up-old"),
                 clip("b"), clip("c", recording_id="rec-b")]
        out = pool_admission(clips, burned, {"bark": 2})
        self.assertEqual(out["excluded"]["a"], "burned:shared-uploader_id")
        self.assertEqual(out["excluded"]["c"],
                         "duplicate-recording-in-pool")
        self.assertTrue(out["counts_reconciled"])

    def test_below_minima_declared_not_established(self):
        clips = [clip("a"), clip("b", stratum="music")]
        out = pool_admission(clips, [], {"bark": 20, "music": 20,
                                         "words": 20})
        self.assertEqual(out["not_established"],
                         ["bark", "music", "words"])
        self.assertEqual(out["stratum_counts"], {"bark": 1, "music": 1})


if __name__ == "__main__":
    unittest.main()
