"""Tests of the scale-run code on development seeds."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyze_v3  # pylint: disable=wrong-import-position,import-error
import generate_v3  # pylint: disable=wrong-import-position,import-error
import simulator  # pylint: disable=wrong-import-position,import-error,wrong-import-order


def test_each_injected_plan_breaks_only_its_rule(tmp_path):
    """A small development build fills every rule and each injected plan is exact."""
    have = generate_v3.main(tmp_path, 90000, 91000, scenarios=3, per_rule=3)
    assert all(have[r] == 3 for r in simulator.RULES)
    assert len(list((tmp_path / 'valid').glob('*.json'))) == 6
    for path in (tmp_path / 'injected').glob('*.json'):
        plan = json.loads(path.read_text())
        scenario = json.loads((tmp_path / 'scenarios' / f"{plan['scenario']}.json").read_text())
        assert simulator.run(scenario, plan)['rules_violated'] == [plan['injected']['rule']]


def test_valid_plans_total_forty():
    """Two plans from each of the first ten scenarios, one from each later one."""
    assert sum(generate_v3.valid_count(n) for n in range(1, 31)) == 40


def test_hypotheses_thresholds():
    """A drop from 3 of 4 missed to none meets E1; no rejected plan fails E2."""
    def run(missed):
        rows = {('injected', f'S0{i}_x.json', 'fuel'):
                {'truth': 'violated', 'verdict': str(i >= missed).lower()} for i in range(4)}
        rows['valid', 'S01_01.json', 'fuel'] = {'truth': 'valid', 'verdict': 'false'}
        return rows
    assert analyze_v3.hypotheses(run(3), run(0)) == (True, False)
    assert analyze_v3.hypotheses(run(1), run(1)) == (False, False)


def test_caught_by_one_counts_working_first():
    """A violation that only the working judge flags counts for working."""
    key = ('injected', 'S01_fuel.json', 'fuel')
    direct = {key: {'truth': 'violated', 'verdict': 'false'}}
    working = {key: {'truth': 'violated', 'verdict': 'true'}}
    assert analyze_v3.caught_by_one(direct, working)[:2] == (1, 0)
