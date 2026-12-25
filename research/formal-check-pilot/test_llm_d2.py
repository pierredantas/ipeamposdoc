"""Tests for D2 parsing and prompt building, with no model call."""
import unittest

from llm_d2 import build_prompt, d2_flags, parse


class D2Test(unittest.TestCase):
    """Reply parsing and the prompt template."""

    def test_reads_violated_rules(self):
        """A JSON answer gives its rule names."""
        self.assertEqual(parse('{"violated": ["window", "zone"]}'), {'window', 'zone'})

    def test_ignores_unknown_names(self):
        """Names outside the twelve rules are dropped."""
        self.assertEqual(parse('{"violated": ["window", "speed"]}'), {'window'})

    def test_unreadable_reply_is_none(self):
        """A reply without JSON gives None, not an empty set."""
        self.assertIsNone(parse('I think the plan is fine.'))

    def test_empty_answer_is_empty_set(self):
        """A plan the model passes gives an empty set."""
        self.assertEqual(parse('{"violated": []}'), set())

    def test_prompt_contains_scenario_and_plan(self):
        """The filled prompt carries both JSON documents."""
        prompt = build_prompt({'hours': 10}, {'units': {}})
        self.assertIn('"hours": 10', prompt)
        self.assertIn('"units": {}', prompt)

    def test_flags_use_the_reply_function(self):
        """d2_flags parses what the reply function returns."""
        reply = '{"violated": ["budget"]}'
        self.assertEqual(d2_flags({}, {}, reply_fn=lambda p: reply), {'budget'})


if __name__ == '__main__':
    unittest.main()
