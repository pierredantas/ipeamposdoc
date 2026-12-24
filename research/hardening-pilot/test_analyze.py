import unittest

from analyze import cue_difference, decision, interval, kappa, majority, rate


def rows(finals, cue="soft", case="C1"):
    return [{"final": f, "cue_type": cue, "case_id": case} for f in finals]


class AnalyzeTest(unittest.TestCase):
    def test_majority(self):
        self.assertEqual(majority(["fact", "missing", "fact"]), "fact")
        self.assertEqual(majority(["fact", "missing", "uncertain"]), "unresolved")
        self.assertEqual(majority(["fact", None, "fact"]), "fact")
        self.assertEqual(majority(["fact", None, "missing"]), "unresolved")
        self.assertEqual(majority([None, None, "fact"]), "unresolved")
        self.assertEqual(majority([None, None, None]), "unresolved")

    def test_rate_leaves_out_missing_and_unresolved(self):
        self.assertEqual(rate(rows(["fact", "uncertain", "uncertain", "uncertain", "missing", "unresolved"])), 0.25)
        self.assertIsNone(rate(rows(["missing"])))

    def test_kappa(self):
        agree = [("fact", "fact"), ("missing", "missing")]
        self.assertEqual(kappa(agree), 1)
        self.assertEqual(kappa(agree + [("fact", "missing"), ("missing", "fact"), (None, "fact")]), 0)
        # Cohen (1960)-style two-label table 20, 5, 10, 15: observed 0.70, expected 0.50.
        table = [("fact", "fact")] * 20 + [("fact", "missing")] * 5 + [("missing", "fact")] * 10
        self.assertAlmostEqual(kappa(table + [("missing", "missing")] * 15), 0.4)

    def test_difference_interval_and_decision(self):
        sample = rows(["fact", "uncertain"], "explicit") + rows(["fact"], "soft")
        self.assertEqual(cue_difference(sample), -0.5)
        self.assertEqual(interval(sample, rate), (2 / 3, 2 / 3))
        low, high = interval(rows(["fact"]) + rows(["uncertain"], case="C2"), rate)
        self.assertEqual((low, high), (0, 1))
        self.assertEqual(decision(79, 0.5, 0.9), "inconclusive")
        self.assertEqual(decision(80, 0.10, 0.60), "continue")
        self.assertEqual(decision(80, 0.09, 0.9), "stop")
        self.assertEqual(decision(80, 0.5, 0.59), "stop")


if __name__ == "__main__":
    unittest.main()
