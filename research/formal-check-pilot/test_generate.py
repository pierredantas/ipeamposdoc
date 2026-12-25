import json
import tempfile
import unittest
from pathlib import Path

import generate
import simulator


class GenerateTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.out = Path(tempfile.mkdtemp())
        generate.main(cls.out, n_scenarios=3, base_seed=2026)

    def scenarios(self):
        return [json.loads(p.read_text()) for p in sorted((self.out / 'scenarios').glob('*.json'))]

    def test_every_valid_plan_passes_the_oracle(self):
        for sc in self.scenarios():
            for p in sorted((self.out / 'valid').glob(f'{sc["id"]}_*.json')):
                result = simulator.run(sc, json.loads(p.read_text()))
                self.assertTrue(simulator.is_valid(result), (p.name, result))

    def test_ten_distinct_plans_per_scenario(self):
        for sc in self.scenarios():
            plans = [p.read_text() for p in (self.out / 'valid').glob(f'{sc["id"]}_*.json')]
            self.assertEqual(len(set(plans)), 10)

    def test_sizes_follow_the_plan(self):
        for sc in self.scenarios():
            self.assertTrue(4 <= len(sc['units']) <= 8)
            self.assertTrue(3 <= len(sc['objectives']) <= 6)
            self.assertEqual(sc['grid'], [10, 10])

    def test_every_rule_type_has_parameters(self):
        for sc in self.scenarios():
            self.assertTrue(sc['exclusion_zones'] and sc['corridors'] and sc['relays'])
            self.assertTrue(any(o['protected'] for o in sc['objectives'].values()))
            self.assertTrue(any(o['after'] for o in sc['objectives'].values()))
            self.assertTrue(any(o['type'] == 'insert' for o in sc['objectives'].values()))
            self.assertIn('fuel_pool', sc)
            self.assertIn('reserve_until', sc)
            self.assertTrue(all('fuel' in u for u in sc['units'].values()))

    def test_only_one_unit_stays_uncommitted(self):
        for sc in self.scenarios():
            plan = json.loads(next((self.out / 'valid').glob(f'{sc["id"]}_*.json')).read_text())
            idle = [n for n, rows in plan['units'].items()
                    if all(r['pos'] == [0, 0] and not r['action'] for r in rows[:sc['reserve_until']])]
            self.assertEqual(idle, ['V1'])

    def test_same_seed_same_scenario(self):
        a, plans_a = generate.make_scenario(7)
        b, plans_b = generate.make_scenario(7)
        self.assertEqual((a, plans_a), (b, plans_b))

    def test_step_respects_speed(self):
        self.assertEqual(generate.step((0, 0), (5, 5)), (3, 0))
        self.assertEqual(generate.step((3, 0), (5, 5)), (5, 1))
        self.assertEqual(generate.step((4, 4), (4, 4)), (4, 4))


if __name__ == '__main__':
    unittest.main()
