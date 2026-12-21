"""Unit tests of score_verdict_audit.py with hand-computed values. Run: python3 -I test_score_verdict_audit.py"""
import math
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score_verdict_audit as sv  # pylint: disable=wrong-import-position


class KappaTest(unittest.TestCase):
    """Agreement statistics against values worked by hand."""

    def test_two_categories(self):
        out = sv.kappa(["T", "T", "F", "F"], ["T", "F", "F", "F"], ("T", "F"))
        self.assertAlmostEqual(out["agreement"], 0.75)
        self.assertAlmostEqual(out["kappa"], 0.5)
        self.assertAlmostEqual(out["pabak"], 0.5)

    def test_four_categories_pabak(self):
        out = sv.kappa(["TRUE", "FALSE"], ["TRUE", "UNCLEAR"], sv.LABELS)
        self.assertAlmostEqual(out["pabak"], (4 * 0.5 - 1) / 3)

    def test_constant_labels_give_nan(self):
        self.assertTrue(math.isnan(sv.kappa(["T", "T"], ["T", "T"], ("T", "F"))["kappa"]))


class ConsensusTest(unittest.TestCase):
    """Majority rule and the comparison with g."""

    def test_majority(self):
        self.assertEqual(sv.majority(["TRUE", "TRUE", "FALSE"]), "TRUE")
        self.assertIsNone(sv.majority(["TRUE", "FALSE", "UNCLEAR"]))

    def test_study_agreement(self):
        key = [{"item": "V1", "g": "true"}, {"item": "V2", "g": "outside_schema"}, {"item": "V3", "g": "false"},
               {"item": "V4", "g": "true"}]
        human = {"V1": "TRUE", "V2": "FALSE", "V3": "FALSE", "V4": None}
        out = sv.study_agreement(key, human)
        self.assertEqual((out["resolved"], out["strict"], out["non_true_agree"]), (3, 2, 3))

    def test_arm_table(self):
        key = [{"item": "V1", "g": "false", "verdicts": [{"arm": "A", "verdict": "supported"}]},
               {"item": "V2", "g": "true", "verdicts": [{"arm": "A", "verdict": "supported"}, {"arm": "B", "verdict": "contradicted"}]}]
        stats = sv.arm_table(key, {"V1": "TRUE", "V2": "TRUE"})
        self.assertEqual((stats["A"]["g_non_true_supported"], stats["A"]["h_non_true_supported"], stats["A"]["differ"]), (1, 0, 1))
        self.assertEqual(stats["B"]["h_true"], 1)


if __name__ == "__main__":
    unittest.main()
