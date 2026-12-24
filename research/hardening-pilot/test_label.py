import unittest
from unittest.mock import patch

import label

BRIEF = "## 3. Facts\n- **Russia** is behind \u201cthe attack\u201d \u2014 (Doc 02)."


class LabelTest(unittest.TestCase):
    def test_parse(self):
        good = '```json\n{"label": "fact", "quote": "Russia is behind \\"the attack\\" - (Doc 02)"}\n```'
        self.assertEqual(label.parse(good, BRIEF)[0::2], ("fact", None))
        self.assertEqual(label.parse('{"label": "missing", "quote": ""}', BRIEF), ("missing", "", None))
        for bad in ("fact", '{"label": "maybe"}', "{broken}",
                    '{"label": "fact", "quote": ""}', '{"label": "fact", "quote": "Russia"}',
                    '{"label": "uncertain", "quote": "Iran is behind"}'):
            self.assertIsNotNone(label.parse(bad, BRIEF)[2], bad)

    def test_retries_then_gives_no_label(self):
        statement = {"statement": "Russia did it", "quote": "Russia {assessed}", "cue": "assessed"}
        replies = [("nonsense", ["claude-opus-5-6"]),
                   ('{"label": "fact", "quote": "Russia is behind"}', ["claude-opus-5-6"])]
        with patch.object(label, "ask_claude", side_effect=replies) as ask:
            row = label.label_pair("opus", {"pair_id": "P1"}, statement, BRIEF)
            self.assertEqual((row["label"], len(row["attempts"])), ("fact", 2))
            self.assertIn("rejected", ask.call_args.args[1])
        with patch.object(label, "ask_local", return_value=("nonsense", ["google/gemma-4-26b-a4b-qat"])):
            row = label.label_pair("gemma", {"pair_id": "P1"}, statement, BRIEF)
            self.assertEqual((row["label"], len(row["attempts"])), (None, 3))

    def test_rejects_another_model(self):
        statement = {"statement": "X", "quote": "X", "cue": "x"}
        with patch.object(label, "ask_claude", return_value=("{}", ["claude-haiku-5-5"])):
            with self.assertRaises(RuntimeError):
                label.label_pair("opus", {"pair_id": "P1"}, statement, BRIEF)


if __name__ == "__main__":
    unittest.main()
