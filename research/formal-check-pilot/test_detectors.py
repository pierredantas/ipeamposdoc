import json
import unittest

from detectors import d1_flags


def load(path):
    with open(path) as f:
        return json.load(f)


class D1Test(unittest.TestCase):
    """Checks D1 on one valid plan and on two broken copies."""

    def setUp(self):
        self.valid = load('data/valid/S01_01.json')
        self.scenario = load("data/scenarios/S01.json")

    def copy(self):
        return json.loads(json.dumps(self.valid))

    def test_valid_plan_raises_no_flag(self):
        self.assertEqual(d1_flags(self.scenario, self.valid), set())

    def test_schema_break_is_flagged(self):
        plan = self.copy()
        del plan['units']['R1']
        self.assertEqual(d1_flags(self.scenario, plan), {'schema'})

    def test_strike_outside_window_is_flagged(self):
        plan = self.copy()
        plan['units']['S1'][6]['action'] = {'type': 'strike', 'objective': 'O1'}
        self.assertIn('window', d1_flags(self.scenario, plan))


if __name__ == '__main__':
    unittest.main()
