"""Scenario-level bootstrap intervals for the saved judge verdicts. No model is called.

Usage: python3 v2/bootstrap.py
"""
import collections
import random

import gate_analysis

RESAMPLES = 10000
SEED = 2026


def by_scenario(rows, kind, truth, per_plan=False):
    """Scenario to [wrong, total], counting checks or, with per_plan, whole plans."""
    units = collections.defaultdict(bool)
    for (set_, plan, rule), row in rows.items():
        if set_ == kind and row['truth'] == truth:
            unit = (plan,) if per_plan else (plan, rule)
            units[unit] |= gate_analysis.flagged(row) != (truth == 'violated')
    counts = collections.defaultdict(lambda: [0, 0])
    for unit, wrong in units.items():
        cell = counts[unit[0].split('_')[0]]
        cell[0] += wrong
        cell[1] += 1
    return dict(counts)


def interval(counts, rng):
    """95% percentile interval of the pooled share when scenarios are resampled."""
    cells = [counts[s] for s in sorted(counts)]
    shares = []
    for _ in range(RESAMPLES):
        draw = rng.choices(cells, k=len(cells))
        shares.append(sum(c[0] for c in draw) / sum(c[1] for c in draw))
    shares.sort()
    return shares[int(0.025 * RESAMPLES)], shares[int(0.975 * RESAMPLES) - 1]


ROWS = (('Injected missed', 'injected', 'violated', False),
        ('Valid flagged', 'valid', 'valid', False),
        ('Valid plans rejected', 'valid', 'valid', True),
        ('Natural missed', 'natural', 'violated', False),
        ('Natural flagged', 'natural', 'valid', False))


def main():
    """Print one line per table row, judge and condition."""
    data = {(j, c): gate_analysis.load(j, c)
            for j in gate_analysis.JUDGES for c in gate_analysis.CONDITIONS}
    for label, kind, truth, per_plan in ROWS:
        for (judge, condition), rows in data.items():
            counts = by_scenario(rows, kind, truth, per_plan)
            wrong, total = (sum(c[i] for c in counts.values()) for i in (0, 1))
            low, high = interval(counts, random.Random(SEED))
            print(f'{label:<22}{judge:<5}{condition:<8}{wrong:>4}/{total:<4}'
                  f'[{100 * low:.0f}, {100 * high:.0f}]  scenarios {len(counts)}')


if __name__ == '__main__':
    main()
