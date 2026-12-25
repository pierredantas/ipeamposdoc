"""Tests for the gold specification against plans whose labels the oracle has checked."""
import json
import unittest

from spec_gold import check_plan


def load(path):
    """Read a JSON file."""
    with open(path) as f:
        return json.load(f)


class GoldSpecTest(unittest.TestCase):
    """Valid plans pass, and an injected rule type is found in its plan."""

    def test_valid_plan_has_no_violation(self):
        """A valid plan violates no rule."""
        plan = load('data/valid/S01_01.json')
        self.assertEqual(check_plan(load('data/scenarios/S01.json'), plan), [])

    def test_injected_window_error_is_found(self):
        """The injected window error is reported."""
        plan = load('data/injected/S01_window.json')
        scenario = load(f"data/scenarios/{plan['scenario']}.json")
        self.assertIn('window', check_plan(scenario, plan))


if __name__ == '__main__':
    unittest.main()
