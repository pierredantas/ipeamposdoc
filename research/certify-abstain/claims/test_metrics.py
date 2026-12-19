"""Unit tests of metrics.py with hand-computed values. Run: python3 -I test_metrics.py"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metrics  # pylint: disable=wrong-import-position


def rec(arm, claim, verdict, g, **extra):
    """A record on condition C0."""
    return {"arm": arm, "condition": "C0", "id": claim, "claim": claim, "verdict": verdict, "g": g, **extra}


class MetricsTest(unittest.TestCase):
    """Checks of the rates, the paired test, the bootstrap, and the risk-coverage curve."""

    def setUp(self):
        self.rows = [rec("A", "c1", "supported", "true"), rec("A", "c2", "supported", "false"),
                     rec("A", "c3", "contradicted", "false"), rec("A", "c4", "undetermined", "outside_schema"),
                     rec("A", "c5", "contradicted", "true"), rec("A", "c6", "supported", "outside_schema")]

    def test_rates(self):
        m = metrics.arm_metrics(self.rows)
        self.assertEqual(m["coverage"], (5, 6))
        self.assertEqual(m["CW"], (2, 4))
        self.assertEqual(m["R"], (1, 2))
        self.assertEqual(m["FC"], (2, 3))
        self.assertEqual(m["FC_false"], (1, 3))
        self.assertEqual(m["FC_outside"], (1, 3))
        self.assertEqual(m["FK"], (1, 2))

    def test_wilson(self):
        low, high = metrics.wilson(0, 10)
        self.assertAlmostEqual(low, 0.0, places=6)
        self.assertAlmostEqual(high, 0.2775, places=3)
        self.assertEqual(metrics.wilson(0, 0), (None, None))

    def test_binomial(self):
        self.assertAlmostEqual(metrics.binom_two_sided(0, 5), 0.0625)
        self.assertAlmostEqual(metrics.binom_two_sided(2, 4), 1.0)

    def test_mcnemar_counts_only_non_true_claims(self):
        rows = []
        for name, a, b, g in [("c1", "supported", "contradicted", "false"), ("c2", "supported", "supported", "false"),
                              ("c3", "contradicted", "supported", "outside_schema"), ("c4", "supported", "contradicted", "true")]:
            rows += [rec("A", name, a, g), rec("B", name, b, g)]
        out = metrics.mcnemar(rows, "A", "B", "C0")
        self.assertEqual((out["claims"], out["only_a"], out["only_b"]), (3, 1, 1))
        self.assertEqual(out["p"], 1.0)

    def test_bootstrap_point_and_interval(self):
        rows = []
        for i in range(20):
            rows += [rec("A", f"c{i}", "supported" if i < 6 else "contradicted", "false", table=f"t{i // 2}"),
                     rec("B", f"c{i}", "supported" if i < 2 else "contradicted", "false", table=f"t{i // 2}")]
        out = metrics.cluster_bootstrap_diff(rows, "A", "B", "C0", draws=500)
        self.assertAlmostEqual(out["difference"], 0.2)
        self.assertLess(out["low"], 0.2)
        self.assertGreater(out["high"], 0.2)
        self.assertEqual(out["tables"], 10)

    def test_risk_coverage(self):
        rows = [rec("A", "c1", "supported", "true", score=0.9), rec("A", "c2", "supported", "false", score=0.8),
                rec("A", "c3", "supported", "true", score=0.7), rec("A", "c4", "supported", "false", score=0.1)]
        out = metrics.risk_coverage(rows)
        self.assertEqual([round(r, 4) for _, r in out["points"]], [0.0, 0.5, 0.3333, 0.5])
        self.assertAlmostEqual(out["aurc"], 1 / 3, places=4)
        self.assertIsNone(metrics.risk_coverage([rec("A", "c1", "supported", "true")]))


class DetectorAndMultiplicityTest(unittest.TestCase):
    """Checks of the B3 and B8 helpers with hand-computed values."""

    def test_clopper_pearson(self):
        low, high = metrics.clopper_pearson(0, 10)
        self.assertEqual(low, 0.0)
        self.assertAlmostEqual(high, 0.3085, places=3)
        low, high = metrics.clopper_pearson(5, 10)
        self.assertAlmostEqual(low, 0.1871, places=3)
        self.assertAlmostEqual(high, 0.8129, places=3)
        self.assertEqual(metrics.clopper_pearson(0, 0), (None, None))

    def test_benjamini_hochberg(self):
        self.assertEqual(metrics.benjamini_hochberg([0.001, 0.04, 0.03, 0.5], level=0.10), [0, 1, 2])
        self.assertEqual(metrics.benjamini_hochberg([0.5, 0.6], level=0.10), [])

    def test_holm(self):
        self.assertEqual(metrics.holm([0.01, 0.04, 0.03], level=0.05), [0])
        self.assertEqual(metrics.holm([0.001, 0.01, 0.02], level=0.05), [0, 1, 2])

    def test_response_level(self):
        def claim(response, verdict, g, flag):
            return {"response": response, "verdict": verdict, "g": g, "flag": flag}
        rows = [claim("r1", "supported", "true", False), claim("r1", "undetermined", "outside_schema", True),
                claim("r2", "supported", "false", False), claim("r2", "supported", "true", False),
                claim("r3", "contradicted", "false", False), claim("r3", "supported", "true", False),
                claim("r4", "undetermined", "outside_schema", True), claim("r5", "supported", "true", False),
                claim("r5", "undetermined", "true", True)]
        self.assertEqual(metrics.response_level(rows), (2, 3))

    def test_detector_precision_recall(self):
        rows = [{"flag": True, "g": "outside_schema"}, {"flag": True, "g": "false"},
                {"flag": False, "g": "outside_schema"}, {"flag": False, "g": "true"}]
        self.assertEqual(metrics.detector_precision_recall(rows), ((1, 2), (1, 2)))


if __name__ == "__main__":
    unittest.main()
