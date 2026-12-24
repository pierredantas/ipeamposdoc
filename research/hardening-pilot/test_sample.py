import random
import unittest
from collections import Counter

from sample import draw_pairs, draw_statements, exclusion, problems


def row(number, cue):
    return {"statement_id": f"C1-{number:02d}", "cue_type": cue}


class SampleTest(unittest.TestCase):
    def test_problems(self):
        docs = {"a.md": "It is\nassessed  that X.", "b.md": "X is so."}
        good = {"cue_type": "explicit", "file": "a.md", "quote": "is assessed that X", "confirmed_elsewhere": None}
        self.assertEqual(problems(good, docs), [])
        self.assertEqual(problems({**good, "quote": "is assessed X"}, docs), ["quote not in document"])
        self.assertEqual(problems({**good, "quote": " "}, docs), ["quote not in document"])
        self.assertEqual(problems({**good, "file": "c.md"}, docs), ["quote not in document"])
        self.assertEqual(problems({**good, "cue_type": "x"}, docs), ["cue type"])
        self.assertEqual(problems({**good, "confirmed_elsewhere": {"file": "b.md", "quote": "Y"}}, docs),
                         ["confirming quote not in document"])

    def test_exclusion(self):
        good = {"statement": "X is so.", "quote": "X is assessed", "cue": "assessed", "confirmed_elsewhere": None}
        self.assertIsNone(exclusion(good))
        self.assertIsNone(exclusion({**good, "cue": "MODERATE", "quote": "HIGH risk of X (MODERATE)"}))
        self.assertIsNone(exclusion({**good, "statement": "The May 2026 event was X."}))
        self.assertIsNone(exclusion({**good, "cue": "alleged; reported"}))
        for change, reason in (({"cue": "assesses with HIGH confidence"}, "high confidence"),
                               ({"quote": "assessed, high confidence"}, "high confidence"),
                               ({"cue": "Est. strength"}, "estimate or report only"),
                               ({"cue": "have been reported"}, "estimate or report only"),
                               ({"statement": "X could be so."}, "claim still hedged"),
                               ({"confirmed_elsewhere": {"file": "a"}}, "confirmed elsewhere")):
            self.assertEqual(exclusion({**good, **change}), reason)

    def test_statements_keep_two_of_each_cue(self):
        rows = [row(i, "explicit") for i in range(30)] + [row(i, "soft") for i in range(30, 32)]
        for seed in range(20):
            chosen = draw_statements(rows, random.Random(seed))
            self.assertEqual(len({r["statement_id"] for r in chosen}), 5)
            self.assertEqual(sum(r["cue_type"] == "soft" for r in chosen), 2)
        only_one = [row(i, "explicit") for i in range(9)] + [row(9, "soft")]
        self.assertEqual(len(draw_statements(only_one, random.Random(1))), 5)

    def test_each_model_appears_once_and_each_statement_four_times(self):
        briefs = [{"brief_id": f"m{m}s{s}", "model": f"m{m}"} for m in range(20) for s in range(3)]
        pairs = list(draw_pairs([row(i, "soft") for i in range(5)], briefs, random.Random(1)))
        self.assertEqual(set(Counter(p["model"] for p in pairs).values()), {1})
        self.assertEqual(set(Counter(p["statement_id"] for p in pairs).values()), {4})
        self.assertEqual(len(pairs), 20)


if __name__ == "__main__":
    unittest.main()
