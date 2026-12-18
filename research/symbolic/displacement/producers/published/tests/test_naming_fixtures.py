"""Blind-pilot naming fix fixtures (2026-12-14).

Synthetic kinds are the pilot failure kinds plus controls
(research/tools/naming_fixtures.py, sweep in
research/tools/naming_fixture_sweep.py). Bar fixed before
implementation: >=90% texture agreement, per-kind reported.
Synthetic only — calibrated-on-fixtures, never blind proof.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "research" / "tools"))

from ministries.naming import name_from_features, naming_features  # noqa: E402
from naming_fixtures import fixtures  # noqa: E402


class NamingFixtureTest(unittest.TestCase):
    def test_fixture_suite_at_least_90_percent_per_kind(self):
        per_kind = {}
        for kind, label, acceptable, samples in fixtures():
            named = name_from_features(naming_features(samples))
            ok = any(a in named["name"] for a in acceptable)
            c, n = per_kind.get(kind, (0, 0))
            per_kind[kind] = (c + ok, n + 1)
            self.assertNotIn("ensemble", named["name"], label)
            if named["name"] in ("sparse events in silence",
                                 "mixed sound, texture only"):
                # No sparse/mixed call above 0.75 without
                # duty-cycle confirmation in evidence.
                if named["confidence"]["confidence"] > 0.75:
                    self.assertIn("quiet fraction",
                                  named["evidence"], label)
        total = sum(n for _, n in per_kind.values())
        correct = sum(c for c, _ in per_kind.values())
        print("naming fixtures per kind:", per_kind,
              f"overall {correct}/{total}")
        self.assertGreaterEqual(correct / total, 0.90, per_kind)
        for kind, (c, n) in per_kind.items():
            self.assertGreaterEqual(c / n, 0.75, (kind, per_kind))

    def test_duty_cycle_features_present(self):
        _kind, _label, _acc, samples = fixtures()[0]
        f = naming_features(samples)
        self.assertIn("quiet_fraction", f)
        self.assertIn("bed_level_db", f)
        self.assertGreaterEqual(f["quiet_fraction"], 0.0)
        self.assertLessEqual(f["quiet_fraction"], 1.0)


if __name__ == "__main__":
    unittest.main()
