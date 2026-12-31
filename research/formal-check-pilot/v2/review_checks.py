"""Sensitivity analyses added after an internal review of the paper. No model is called.

Usage: python3 v2/review_checks.py
"""
import collections
import csv
import itertools
import json
import os
import random
import sys

import bootstrap
import gate_analysis
from gate_analysis import CONDITIONS, JUDGES, ROOT, flagged, mcnemar

sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'v3'))
import analyze_v3  # pylint: disable=wrong-import-position,import-error


BUDGET = {'12B': 'budget_gemma4_12b', '26B': 'budget_gemma4_26b', 'Qwen': 'budget_qwen25_14b'}


def load_budget(judge):
    """The budget control of the first run."""
    csv.field_size_limit(10**7)
    with open(os.path.join(ROOT, 'logs_v2', BUDGET[judge] + '.csv'), newline='', encoding='utf-8') as handle:
        return {(r['set'], os.path.basename(r['plan']), r['rule']): r for r in csv.DictReader(handle)}


def runs():
    """Both runs as (run, judge, condition) to rows."""
    out = {(1, j, c): gate_analysis.load(j, c) for j in JUDGES for c in CONDITIONS}
    out.update({(1, j, 'budget'): load_budget(j) for j in JUDGES})
    data = os.path.join(ROOT, 'data_v3')
    out.update({(2, j, c): analyze_v3.load(data, j, c) for j in JUDGES for c in CONDITIONS})
    return out


def injected(rows):
    """(plan, rule) to missed."""
    return {(k[1], k[2]): not flagged(r) for k, r in rows.items() if k[0] == 'injected'}


def drop_interval(direct, working):
    """Miss drop in points with a percentile interval over resampled scenarios."""
    cells = collections.defaultdict(lambda: [0, 0])
    before, after = injected(direct), injected(working)
    for key in before:
        cell = cells[key[0].split('_')[0]]
        cell[0] += before[key] - after[key]
        cell[1] += 1
    listed = [cells[s] for s in sorted(cells)]
    rng = random.Random(bootstrap.SEED)
    shares = []
    for _ in range(bootstrap.RESAMPLES):
        draw = rng.choices(listed, k=len(listed))
        shares.append(100 * sum(c[0] for c in draw) / sum(c[1] for c in draw))
    shares.sort()
    point = 100 * sum(c[0] for c in listed) / sum(c[1] for c in listed)
    return point, shares[int(0.025 * len(shares))], shares[int(0.975 * len(shares)) - 1]


def rule_balanced(direct, working):
    """Miss drop in points with every rule type weighted equally."""
    cells = collections.defaultdict(list)
    before, after = injected(direct), injected(working)
    for key in before:
        cells[key[1]].append(before[key] - after[key])
    return 100 * sum(sum(v) / len(v) for v in cells.values()) / len(cells)


def readable(row):
    """Did the reply carry a verdict?"""
    return row['verdict'] in ('true', 'false')


def counts(rows, kind, truth, keep=lambda key, row: True):
    """Wrong and total checks of one set and truth."""
    chosen = [r for k, r in rows.items() if k[0] == kind and r['truth'] == truth and keep(k, r)]
    return sum(flagged(r) != (truth == 'violated') for r in chosen), len(chosen)


def not_comm(key, _row):
    """Keep every rule type but comm."""
    return key[2] != 'comm'


def has_reply(_key, row):
    """Keep replies that carry a verdict."""
    return readable(row)


def order_by_text(scenario_id, plan_name):
    """Does the plan break the order rule as the judges read it?"""
    with open(os.path.join(ROOT, 'data_v2/scenarios', scenario_id + '.json'), encoding='utf-8') as handle:
        scenario = json.load(handle)
    with open(os.path.join(ROOT, 'data_v2/natural', plan_name), encoding='utf-8') as handle:
        plan = json.load(handle)
    done = {row['action'].get('objective') for rows in plan['units'].values() for row in rows
            if row.get('action') and row['action'].get('type') in ('strike', 'unload')}
    return any(pre not in done for o in scenario['objectives'].values() for pre in o.get('after', []))


def relabel_order(rows):
    """Natural rows with order truth taken from the rule text."""
    out, changed = {}, set()
    for key, row in rows.items():
        kind, plan, rule = key
        if kind == 'natural' and rule == 'order' and row['truth'] == 'valid' \
                and order_by_text(plan.split('_')[0], plan):
            row = dict(row, truth='violated')
            changed.add(plan)
        out[key] = row
    return out, changed


def report_combinations(data):
    """The first run's combinations of working judges, repeated on the second run."""
    flags = {j: {k: flagged(r) for k, r in data[2, j, 'working'].items()} for j in JUDGES}
    for a, b in itertools.combinations(JUDGES, 2):
        for word, join in (('or', lambda x, y: x or y), ('and', lambda x, y: x and y)):
            print(f'run 2 {a} {word} {b}:', gate_analysis.score({k: join(flags[a][k], flags[b][k]) for k in flags[a]}))
    print('run 2 two of three:', gate_analysis.score({k: sum(flags[j][k] for j in JUDGES) >= 2 for k in flags['12B']}))


def main():
    """Print every sensitivity analysis."""
    data = runs()
    for run in (1, 2):
        for judge in JUDGES:
            direct, working = data[run, judge, 'direct'], data[run, judge, 'working']
            point, low, high = drop_interval(direct, working)
            print(f'run {run} {judge:<5} miss drop {point:.1f} [{low:.1f}, {high:.1f}] '
                  f'rule-balanced {rule_balanced(direct, working):.1f}')
            both = {k for k in direct if k[0] == 'injected' and readable(direct[k]) and readable(working[k])}
            pair = [sum(not flagged(rows[k]) for k in both) for rows in (direct, working)]
            only = mcnemar({k: direct[k] for k in both}, {k: working[k] for k in both})
            print(f'    readable pairs {len(both)}: missed {pair[0]} to {pair[1]}, McNemar p = {only[2]:.3g}')
            for name, rows in (('direct', direct), ('working', working)):
                print(f'    {name:<8}without comm: missed {counts(rows, "injected", "violated", not_comm)}; '
                      f'valid flagged, readable only {counts(rows, "valid", "valid", has_reply)}')
        if run == 1:
            for judge in JUDGES:
                only = mcnemar(data[1, judge, 'budget'], data[1, judge, 'working'])
                print(f'budget vs working {judge}: working only {only[1]}, budget only {only[0]}, p = {only[2]:.3g}')
                point, low, high = drop_interval(data[1, judge, 'budget'], data[1, judge, 'working'])
                print(f'    drop {point:.1f} [{low:.1f}, {high:.1f}]')
    report_order(data)
    report_combinations(data)


def report_order(data):
    """Natural rows relabeled by the order rule text, and the length of budget replies."""
    for judge in JUDGES:
        for condition in CONDITIONS:
            rows, changed = relabel_order(data[1, judge, condition])
            print(f'order by text {judge:<5}{condition:<8} plans changed {len(changed)} '
                  f'missed {counts(rows, "natural", "violated")} flagged {counts(rows, "natural", "valid")}')
    replies = [len(r['reply']) for j in JUDGES for r in data[1, j, 'budget'].values()]
    print('budget reply length, median and max', sorted(replies)[len(replies) // 2], max(replies))


if __name__ == '__main__':
    main()
