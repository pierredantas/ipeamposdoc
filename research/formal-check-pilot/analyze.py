"""Detection and false-alarm rates per detector and rule type, with Wilson intervals."""
import collections
import csv
import glob
import json
import math

from detectors import COVERED, d1_flags, d3_flags

Z = 1.959964
D2_RUNS = {'D2 Gemma 4 26B (primary)': 'results/d2_raw.csv',
           'D2 Gemma 4 12B': 'results/d2_gemma4_12b.csv',
           'D2 Qwen 2.5 14B': 'results/d2_qwen25_14b.csv'}
RULES = ('capacity', 'fuel', 'precedence', 'window', 'zone', 'corridor', 'support', 'reserve',
         'approval', 'comm', 'order', 'budget')
PRIMARY = 'D2 Gemma 4 26B (primary)'
HEADER = '| Detector | Injected errors detected | Valid plans flagged | Status |'


def wilson(k, n):
    """Wilson 95% interval for k successes in n trials."""
    if n == 0:
        return 0.0, 1.0
    p = k / n
    denom = 1 + Z * Z / n
    centre = (p + Z * Z / (2 * n)) / denom
    half = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / denom
    return max(0.0, centre - half), min(1.0, centre + half)


def pct(k, n):
    """Count with share and Wilson 95% interval."""
    lo, hi = wilson(k, n)
    share = f'{100 * k / n:.0f}%' if n else 'n/a'
    return f'{k}/{n} ({share}; 95% CI {100 * lo:.0f} to {100 * hi:.0f})'


def load(path):
    """Read a JSON file."""
    with open(path) as f:
        return json.load(f)


def plans():
    """Yield (set, target, scenario, plan, path) for every valid and injected plan."""
    paths = sorted(glob.glob('data/valid/*.json')) + sorted(glob.glob('data/injected/*.json'))
    for path in paths:
        plan = load(path)
        scenario = load(f"data/scenarios/{plan['scenario']}.json")
        if 'valid' in path:
            yield 'valid', None, scenario, plan, path
        else:
            yield 'injected', plan['injected']['rule'], scenario, plan, path


def saved_flags(path):
    """Flags a saved D2 run reports, keyed by plan path."""
    with open(path) as f:
        return {r['plan']: set(r['d2'].split(';')) - {''} for r in csv.DictReader(f)}


def detector_outputs():
    """Map each detector name to a function of (scenario, plan, path) that returns its flags."""
    out = {'D0 none': lambda s, p, path: set(),
           'D1 ad hoc': lambda s, p, path: d1_flags(s, p),
           'D3 formal': lambda s, p, path: d3_flags(s, p)}
    for name, csv_path in D2_RUNS.items():
        table = saved_flags(csv_path)
        out[name] = lambda s, p, path, table=table: table[path]
    return out


def measure(fn, rows):
    """Per rule type and overall detection on injected plans, and false alarms on valid plans."""
    hit, total = collections.Counter(), collections.Counter()
    fa, valid = 0, 0
    for kind, target, scenario, plan, path in rows:
        flags = fn(scenario, plan, path)
        if kind == 'valid':
            valid += 1
            fa += bool(flags)
        else:
            total[target] += 1
            hit[target] += target in flags
    return hit, total, fa, valid


def overall_table(results):
    """Markdown table of overall detection and false alarms."""
    lines = [HEADER, '|---|---|---|---|']
    for name, (hit, total, fa, valid) in results.items():
        status = 'fails the 5% false-alarm limit' if fa / valid > 0.05 else 'passes'
        injected = pct(sum(hit.values()), sum(total.values()))
        lines.append(f'| {name} | {injected} | {pct(fa, valid)} | {status} |')
    return lines


def rule_table(results):
    """Markdown table of detection per rule type."""
    names = list(results)
    header = '| Rule | Covered by D1 | ' + ' | '.join(names) + ' |'
    lines = [header, '|---|---|' + '---|' * len(names)]
    for rule in RULES:
        cells = [pct(results[n][0][rule], results[n][1][rule]) for n in names]
        covered = 'yes' if rule in COVERED else 'no'
        lines.append(f'| {rule} | {covered} | ' + ' | '.join(cells) + ' |')
    return lines


def hypothesis_table(results):
    """Markdown table of H1 to H4 with the verdicts the plan allows."""
    d1_hit, d1_total = results['D1 ad hoc'][0], results['D1 ad hoc'][1]
    uncovered = [r for r in RULES if r not in COVERED]
    uncovered_hit = sum(d1_hit[r] for r in uncovered)
    uncovered_total = sum(d1_total[r] for r in uncovered)
    d3_hit = sum(results['D3 formal'][0].values())
    d3_total = sum(results['D3 formal'][1].values())
    d2_hit = sum(results[PRIMARY][0].values())
    d2_total = sum(results[PRIMARY][1].values())
    gap = 100 * (d3_hit / d3_total - d2_hit / d2_total)
    h2 = 'rejected' if gap < 15 else 'not rejected'
    h3 = 'rejected' if uncovered_hit / uncovered_total > 0.5 else 'not rejected'
    lines = ['| | Hypothesis | Result | Verdict |', '|---|---|---|---|',
             '| H1 | A model can write the specification | not run | not tested |',
             f'| H2 | Formal check beats a second model | D3 minus D2 primary: {gap:.0f} points | '
             f'{h2}; D2 fails its false-alarm limit, so the gap is not a fair comparison |',
             f'| H3 | Ad hoc rules miss what formal rules catch | D1 detects '
             f'{pct(uncovered_hit, uncovered_total)} of the uncovered types | {h3} |',
             '| H4 | Natural plans contain errors to catch | not run | not tested |']
    return lines


def main():
    """Run every detector on every plan and write results.md."""
    rows = list(plans())
    n_injected = sum(1 for row in rows if row[0] == 'injected')
    n_valid = len(rows) - n_injected
    results = {name: measure(fn, rows) for name, fn in detector_outputs().items()}
    lines = ['# Pilot results: detection and false alarms', '',
             f'Generated by `analyze.py` from the frozen plan. Injected plans: {n_injected}. '
             f'Valid plans: {n_valid}.',
             'Natural plans were not generated, so H4 is not run. H1 is not run.', '',
             '## Overall', ''] + overall_table(results) + [
             '', '## By rule type (injected errors detected)', ''] + rule_table(results) + [
             '', '## Hypotheses', ''] + hypothesis_table(results) + [
             '', '## Reading the results', '',
             'D1 and D3 are checked against the rules they implement, so their detection of '
             'injected errors is close to certain by design. D3 uses the gold specification, which '
             'Pierre has not yet reviewed. The three D2 runs flag every valid plan, so their '
             'detection '
             'is not a fair measure of a working detector.', '',
             'The injected set has fewer plans than the plan asks for. Order (3 plans) and '
             'corridor (4) are too small to read as rates; see the injection shortfall in '
             'amendments.md. Read their rows as counts only.', '']
    with open('results.md', 'w') as f:
        f.write('\n'.join(lines))
    print('\n'.join(lines[:14]))


if __name__ == '__main__':
    main()
