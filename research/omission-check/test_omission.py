import unittest
from collections import Counter

from omission import interval, is_uncertain, pooled, strata_differences


def item(item_id, question, case="C1", tier=1, weight=5):
    return {"case_id": case, "item_id": item_id, "tier": tier, "weight": weight, "question": question,
            "pass_condition": "", "source_fact": None}


class OmissionTest(unittest.TestCase):
    def test_word_list(self):
        for text in ("States the assumption", "with MODERATE confidence", "is assessed as", "location not established"):
            self.assertTrue(is_uncertain(item("a", text)), text)
        for text in ("Assess the port", "HIGH confidence", "names the commander"):
            self.assertFalse(is_uncertain(item("a", text)), text)

    def test_compares_only_within_strata(self):
        items = [item("a", "assumed"), item("b", "port"), item("c", "port", tier=3), item("d", "assumed", case="C2"),
                 item("e", "port", case="C2")]
        failed = Counter({("C1", "a"): 8, ("C1", "b"): 2, ("C1", "c"): 10, ("C2", "d"): 1, ("C2", "e"): 1})
        differences = strata_differences(items, failed, {"C1": 10, "C2": 10})
        self.assertAlmostEqual(pooled(differences, ["C1", "C2"]), 0.3)
        low, high = interval(differences)
        self.assertAlmostEqual(low, 0)
        self.assertAlmostEqual(high, 0.6)


if __name__ == "__main__":
    unittest.main()
