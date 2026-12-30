"""Tests of the scenario bootstrap."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bootstrap  # pylint: disable=wrong-import-position,import-error


def test_plan_is_wrong_when_any_of_its_checks_is():
    """Per-plan counting marks a plan once."""
    rows = {('valid', 'S01_01.json', 'fuel'): {'truth': 'valid', 'verdict': 'false'},
            ('valid', 'S01_01.json', 'zone'): {'truth': 'valid', 'verdict': 'true'},
            ('valid', 'S02_01.json', 'fuel'): {'truth': 'valid', 'verdict': 'false'}}
    assert bootstrap.by_scenario(rows, 'valid', 'valid') == {'S01': [1, 2], 'S02': [0, 1]}
    assert bootstrap.by_scenario(rows, 'valid', 'valid', True) == {'S01': [1, 1], 'S02': [0, 1]}


def test_interval_spans_the_scenarios():
    """Identical scenarios give a point; opposite ones give the full range."""
    assert bootstrap.interval({'S01': [2, 4], 'S02': [2, 4]}, random.Random(1)) == (0.5, 0.5)
    assert bootstrap.interval({'S01': [0, 4], 'S02': [4, 4]}, random.Random(1)) == (0.0, 1.0)
