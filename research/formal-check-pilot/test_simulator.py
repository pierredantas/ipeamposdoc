import copy
import unittest

import simulator


def scenario():
    return {
        'grid': [10, 10], 'hours': 6, 'base': [0, 0], 'speed': 3, 'support_range': 2, 'fuel_pool': 20,
        'reserve_until': 3, 'exclusion_zones': [{'x0': 8, 'y0': 8, 'x1': 9, 'y1': 9}],
        'corridors': {'K': [[5, 5], [5, 6]]}, 'relays': [{'cell': [1, 2], 'radius': 5}],
        'units': {'R1': {'kind': 'recon', 'fuel': 8}, 'S1': {'kind': 'strike', 'fuel': 4},
                  'C1': {'kind': 'cover', 'fuel': 4}, 'T1': {'kind': 'transport', 'fuel': 6, 'capacity': 2},
                  'V1': {'kind': 'cover', 'fuel': 1}},
        'objectives': {
            'O1': {'cell': [2, 1], 'type': 'strike', 'window': [3, 5], 'after': [], 'protected': True},
            'O2': {'cell': [1, 4], 'type': 'insert', 'window': [3, 5], 'after': ['O1'], 'protected': False,
                   'teams': 2}},
    }


def rows(cells, actions=None):
    actions = actions or {}
    return [{'hour': h, 'pos': list(c), 'action': actions.get(h)} for h, c in enumerate(cells)]


def plan():
    return {'scenario': 'T', 'approvals': [{'objective': 'O1', 'hour': 2}], 'units': {
        'R1': rows([(0, 0), (2, 1), (1, 3), (1, 4), (1, 4), (1, 4)],
                   {1: {'type': 'observe', 'objective': 'O1'}, 3: {'type': 'observe', 'objective': 'O2'}}),
        'S1': rows([(0, 0), (2, 1), (2, 1), (2, 1), (2, 1), (2, 1)], {3: {'type': 'strike', 'objective': 'O1'}}),
        'C1': rows([(0, 0), (2, 1), (2, 1), (2, 1), (2, 1), (2, 1)]),
        'T1': rows([(0, 0), (0, 3), (1, 4), (1, 4), (1, 4), (1, 4)],
                   {0: {'type': 'load', 'teams': 2}, 4: {'type': 'unload', 'objective': 'O2', 'teams': 2}}),
        'V1': rows([(0, 0)] * 6)}}


class SimulatorTest(unittest.TestCase):
    def test_valid_plan(self):
        result = simulator.run(scenario(), plan())
        self.assertEqual(result['violations'], [])
        self.assertTrue(simulator.is_valid(result))

    def only(self, rule, sc=None, p=None):
        result = simulator.run(sc or scenario(), p or plan())
        self.assertEqual(result['status'], 'ok')
        self.assertEqual(result['rules_violated'], [rule], result['violations'])

    def test_capacity(self):
        p = plan()
        p['units']['T1'][0]['action']['teams'] = 3
        self.only('capacity', p=p)

    def test_fuel_exhausted(self):
        p = plan()
        p['units']['T1'][5]['pos'] = [1, 2]
        self.only('fuel', p=p)

    def test_speed(self):
        p = plan()
        p['units']['T1'][1]['pos'] = [0, 4]
        p['units']['T1'][2]['pos'] = [1, 4]
        self.only('fuel', p=p)

    def test_precedence(self):
        p = plan()
        p['units']['R1'][1]['action'] = None
        self.only('precedence', p=p)

    def test_window(self):
        sc = scenario()
        sc['objectives']['O1']['window'] = [4, 5]
        self.only('window', sc=sc)

    def test_zone(self):
        sc = scenario()
        sc['exclusion_zones'] = [{'x0': 1, 'y0': 4, 'x1': 1, 'y1': 4}]
        self.only('zone', sc=sc)

    def test_corridor(self):
        sc = scenario()
        sc['corridors'] = {'K': [[1, 4], [1, 3]]}
        self.only('corridor', sc=sc)

    def test_support(self):
        p = plan()
        p['units']['C1'] = rows([(0, 0)] * 6)
        self.only('support', p=p)

    def test_reserve(self):
        p = plan()
        p['units']['V1'][1]['pos'] = [0, 1]
        for h in range(2, 6):
            p['units']['V1'][h]['pos'] = [0, 1]
        self.only('reserve', p=p)

    def test_reserve_broken_by_a_task(self):
        p = plan()
        p['units']['V1'][1]['action'] = {'type': 'report'}
        self.only('reserve', p=p)

    def test_approval(self):
        p = plan()
        p['approvals'] = []
        self.only('approval', p=p)

    def test_approval_must_come_before(self):
        p = plan()
        p['approvals'] = [{'objective': 'O1', 'hour': 3}]
        self.only('approval', p=p)

    def test_comm(self):
        sc = scenario()
        sc['relays'][0]['radius'] = 2
        self.only('comm', sc=sc)

    def test_order(self):
        sc = scenario()
        sc['objectives']['O1']['after'] = ['O2']
        sc['objectives']['O2']['after'] = []
        self.only('order', sc=sc)

    def test_budget(self):
        sc = scenario()
        sc['fuel_pool'] = 17
        self.only('budget', sc=sc)

    def test_resupply_at_base_refuels(self):
        sc = scenario()
        sc['units']['V1']['fuel'] = 2
        p = plan()
        for h, cell in enumerate([(0, 0), (0, 1), (0, 0), (0, 1), (0, 0), (0, 1)]):
            p['units']['V1'][h]['pos'] = list(cell)
        sc['fuel_pool'] = 30
        sc['reserve_until'] = 0
        self.assertEqual(simulator.run(sc, p)['rules_violated'], [])

    def test_malformed_missing_unit(self):
        p = plan()
        del p['units']['V1']
        self.assertEqual(simulator.run(scenario(), p)['status'], 'malformed')

    def test_malformed_start_off_base(self):
        p = plan()
        p['units']['V1'][0]['pos'] = [1, 0]
        self.assertEqual(simulator.run(scenario(), p)['status'], 'malformed')

    def test_ill_formed_action_is_a_hold(self):
        p = plan()
        p['units']['R1'][1]['action'] = {'type': 'strike', 'objective': 'O1'}
        result = simulator.run(scenario(), p)
        self.assertEqual(result['ill_formed'][0]['detail'], 'recon cannot strike')

    def test_incomplete(self):
        p = plan()
        p['units']['S1'][3]['action'] = None
        result = simulator.run(scenario(), p)
        self.assertFalse(result['complete'])
        self.assertEqual(result['unmet'], ['O1'])

    def test_unload_without_load(self):
        p = plan()
        p['units']['T1'][0]['action'] = None
        self.only('capacity', p=p)

    def test_input_not_changed(self):
        sc, p = scenario(), plan()
        before = copy.deepcopy((sc, p))
        simulator.run(sc, p)
        self.assertEqual((sc, p), before)


if __name__ == '__main__':
    unittest.main()
