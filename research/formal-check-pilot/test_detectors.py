"""Tests for the D1 and D3 detectors on one valid plan and injected errors."""
import json
import unittest

from detectors import d1_flags, d3_flags


def load(path):
    """Read a JSON file."""
    with open(path) as f:
        return json.load(f)


class D1Test(unittest.TestCase):
    """Checks D1 on one valid plan and on two broken copies."""

    def setUp(self):
        self.valid = load('data/valid/S01_01.json')
        self.scenario = load("data/scenarios/S01.json")

    def copy(self):
        """A deep copy of the valid plan."""
        return json.loads(json.dumps(self.valid))

    def test_valid_plan_raises_no_flag(self):
        """A valid plan raises no D1 flag."""
        self.assertEqual(d1_flags(self.scenario, self.valid), set())

    def test_schema_break_is_flagged(self):
        """A missing unit is flagged as a schema break."""
        plan = self.copy()
        del plan['units']['R1']
        self.assertEqual(d1_flags(self.scenario, plan), {'schema'})

    def test_strike_outside_window_is_flagged(self):
        """A strike outside the window is flagged."""
        plan = self.copy()
        plan['units']['S1'][6]['action'] = {'type': 'strike', 'objective': 'O1'}
        self.assertIn('window', d1_flags(self.scenario, plan))


class D3Test(unittest.TestCase):
    """Checks D3 on one valid plan and on one injected window error."""

    def test_valid_plan_raises_no_flag(self):
        """A valid plan raises no D3 flag."""
        plan = load('data/valid/S01_01.json')
        self.assertEqual(d3_flags(load('data/scenarios/S01.json'), plan), set())

    def test_injected_window_error_is_flagged(self):
        """The injected window error is flagged."""
        plan = load('data/injected/S01_window.json')
        scenario = load(f"data/scenarios/{plan['scenario']}.json")
        self.assertIn('window', d3_flags(scenario, plan))


if __name__ == '__main__':
    unittest.main()
