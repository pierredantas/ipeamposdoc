"""Analysis of the scale run (plan_v3a_scale.md). No model is called.

Usage: python3 v3/analyze_v3.py DATA_DIR
"""
import csv
import os
import random
import sys
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, 'v2'))
import bootstrap  # pylint: disable=wrong-import-position,import-error
import gate_analysis  # pylint: disable=wrong-import-position,import-error
import simulator  # pylint: disable=wrong-import-position,import-error,wrong-import-order

JUDGES = gate_analysis.JUDGES
CONDITIONS = ('direct', 'working')
INJECTED = 360
VALID = 480


def load(data, judge, condition):
    """(set, plan, rule) to row, refusing a run that is missing or repeats a check."""
    csv.field_size_limit(10**7)
    path = Path(data) / 'judge' / f'{JUDGES[judge]}_{condition}.csv'
    with open(path, newline='') as handle:
        listed = list(csv.DictReader(handle))
    rows = {(r['set'], os.path.basename(r['plan']), r['rule']): r for r in listed}
    sizes = tuple(sum(k[0] == kind for k in rows) for kind in ('injected', 'valid'))
    if len(rows) != len(listed) or sizes != (INJECTED, VALID):
        raise SystemExit(f'{path}: {len(listed)} rows, {sizes} checks, expected '
                         f'{(INJECTED, VALID)}')
    return rows


def line(rows, kind, truth, per_plan=False):
    """Count with Wilson and scenario-bootstrap intervals."""
    counts = bootstrap.by_scenario(rows, kind, truth, per_plan)
    wrong, total = (sum(c[i] for c in counts.values()) for i in (0, 1))
    low, high = bootstrap.interval(counts, random.Random(bootstrap.SEED))
    return f'{gate_analysis.interval(wrong, total)}  scenarios [{100 * low:.0f}, {100 * high:.0f}]'


def rate(rows, kind, truth, per_plan=False):
    """Share of wrong checks or plans."""
    counts = bootstrap.by_scenario(rows, kind, truth, per_plan)
    return sum(c[0] for c in counts.values()) / sum(c[1] for c in counts.values())


def hypotheses(direct, working):
    """(E1 holds, E2 holds): a drop of 15 points in misses; over 5% of valid plans rejected."""
    drop = rate(direct, 'injected', 'violated') - rate(working, 'injected', 'violated')
    return drop >= 0.15 - 1e-9, rate(working, 'valid', 'valid', True) > 0.05 + 1e-9


def by_rule(rows, rule):
    """Missed over cases for main and top-up scenarios, then valid checks flagged."""
    cells = []
    for prefix in 'ST':
        missed = [not gate_analysis.flagged(r) for k, r in rows.items()
                  if k[0] == 'injected' and k[2] == rule and k[1].startswith(prefix)]
        cells.append(f'{sum(missed)}/{len(missed)}')
    flagged = sum(gate_analysis.flagged(r) for (kind, _, name), r in rows.items()
                  if kind == 'valid' and name == rule)
    return f'{cells[0]} {cells[1]} {flagged}'


def caught_by_one(direct, working):
    """Violations only working caught, only direct caught, and the exact McNemar p."""
    return gate_analysis.mcnemar(direct, working)


def main(data):
    """Print every planned analysis."""
    runs = {(j, c): load(data, j, c) for j in JUDGES for c in CONDITIONS}
    for (judge, condition), rows in runs.items():
        print(f'{judge:<5}{condition:<8} missed         {line(rows, "injected", "violated")}')
        print(f'{judge:<5}{condition:<8} valid flagged  {line(rows, "valid", "valid")}')
        print(f'{judge:<5}{condition:<8} plans rejected {line(rows, "valid", "valid", True)}')
    for judge in JUDGES:
        e1, e2 = hypotheses(runs[judge, 'direct'], runs[judge, 'working'])
        working_only, direct_only, p = caught_by_one(runs[judge, 'direct'], runs[judge, 'working'])
        verdicts = ['not rejected' if held else 'rejected' for held in (e1, e2)]
        print(f'{judge}: E1 {verdicts[0]}, E2 {verdicts[1]}, McNemar working only {working_only}, '
              f'direct only {direct_only}, p = {p:.2g}')
    print('\nBY RULE, working: missed main / top-up, valid flagged of 40')
    for rule in simulator.RULES:
        cells = [f'{judge} {by_rule(runs[judge, "working"], rule)}' for judge in JUDGES]
        print(f'{rule:<11}', ' | '.join(cells))


if __name__ == '__main__':
    main(sys.argv[1])
