"""Post hoc analyses of the saved judge verdicts for the paper. No model is called.

Usage: python3 v2/gate_analysis.py
"""
import csv
import itertools
import math
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JUDGES = {'12B': 'google_gemma-4-12b-qat', '26B': 'google_gemma-4-26b-a4b-qat', 'Qwen': 'qwen2_5-14b-instruct-mlx'}
CONDITIONS = ('direct', 'working')


def load(judge, condition):
    """(set, plan, rule) to row."""
    csv.field_size_limit(10**7)
    with open(os.path.join(ROOT, 'data_v2/judge', f'{JUDGES[judge]}_{condition}.csv'), newline='') as handle:
        return {(r['set'], os.path.basename(r['plan']), r['rule']): r for r in csv.DictReader(handle)}


def flagged(row):
    """Did the judge flag the check? An unreadable reply counts as wrong."""
    if row['verdict'] in ('true', 'false'):
        return row['verdict'] == 'true'
    return row['truth'] == 'valid'


def interval(k, n):
    """Count, share and 95% Wilson interval."""
    z, share = 1.959964, k / n
    mid = (share + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(share * (1 - share) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    low, high = max(0.0, mid - half), min(1.0, mid + half)
    return f'{k}/{n} ({100 * k / n:.0f}%; {100 * low:.0f} to {100 * high:.0f})'


def plan_gate(rows, kind):
    """Broken plans accepted with no flag, broken plans with no broken rule flagged, valid plans rejected."""
    plans = {}
    for (set_, plan, _), row in rows.items():
        if set_ == kind:
            plans.setdefault(plan, []).append(row)
    broken = [p for p in plans.values() if any(r['truth'] == 'violated' for r in p)]
    clean = [p for p in plans.values() if p not in broken]
    accepted = sum(not any(flagged(r) for r in p) for p in broken)
    blind = sum(not any(flagged(r) and r['truth'] == 'violated' for r in p) for p in broken)
    rejected = sum(any(flagged(r) for r in p) for p in clean)
    return (accepted, len(broken)), (blind, len(broken)), (rejected, len(clean))


def mcnemar(direct, working):
    """Exact two-sided McNemar test on the injected checks."""
    keys = [k for k in direct if k[0] == 'injected']
    only_direct = sum(not flagged(direct[k]) and flagged(working[k]) for k in keys)
    only_working = sum(flagged(direct[k]) and not flagged(working[k]) for k in keys)
    n = only_direct + only_working
    tail = sum(math.comb(n, i) for i in range(min(only_direct, only_working) + 1)) / 2**n
    return only_direct, only_working, min(1.0, 2 * tail)


def score(verdicts):
    """Injected misses, valid flags and valid plans rejected for a dict of key to flag."""
    injected = [v for k, v in verdicts.items() if k[0] == 'injected']
    valid = {k: v for k, v in verdicts.items() if k[0] == 'valid'}
    rejected = len({k[1] for k, v in valid.items() if v})
    return (f'missed {interval(injected.count(False), len(injected))}  '
            f'flagged {interval(sum(valid.values()), len(valid))}  '
            f'plans rejected {interval(rejected, len({k[1] for k in valid}))}')


def report_plans(data):
    """Plan gate, paired test and unreadable replies."""
    print('PLAN GATE: accept a plan only if no rule is flagged')
    for (judge, condition), rows in data.items():
        for kind in ('injected', 'natural'):
            accepted, blind, rejected = plan_gate(rows, kind)
            extra = f'  valid rejected {rejected[0]}/{rejected[1]}' if rejected[1] else ''
            print(f'{judge:<5}{condition:<8}{kind:<9} broken accepted {interval(*accepted)}  '
                  f'no broken rule flagged {interval(*blind)}{extra}')
    print('\nPAIRED TEST, injected: caught by one condition only')
    for judge in JUDGES:
        only_direct, only_working, p = mcnemar(data[judge, 'direct'], data[judge, 'working'])
        print(f'{judge:<5} working only {only_direct}, direct only {only_working}, p = {p:.2g}')
    print('\nUNREADABLE replies by set')
    for key, rows in data.items():
        counts = {s: sum(r['verdict'] not in ('true', 'false') for k, r in rows.items() if k[0] == s)
                  for s in ('injected', 'valid', 'natural')}
        print(key, counts)


def report_checks(data):
    """Judge combinations and errors by rule type."""
    print('\nCOMBINATIONS of working judges (same injected and valid checks)')
    flags = {j: {k: flagged(r) for k, r in data[j, 'working'].items() if k[0] != 'natural'} for j in JUDGES}
    for a, b in itertools.combinations(JUDGES, 2):
        print(f'{a}+{b} either :', score({k: flags[a][k] or flags[b][k] for k in flags[a]}))
        print(f'{a}+{b} both   :', score({k: flags[a][k] and flags[b][k] for k in flags[a]}))
    print('majority      :', score({k: sum(flags[j][k] for j in JUDGES) >= 2 for k in flags['12B']}))
    print('\nBY RULE, working: injected missed / injected cases, valid flagged / 40')
    for rule in sorted({k[2] for k in data['12B', 'working']}):
        cells = []
        for judge in JUDGES:
            rows = data[judge, 'working']
            injected = [flagged(r) for k, r in rows.items() if k[0] == 'injected' and k[2] == rule]
            valid = [flagged(r) for k, r in rows.items() if k[0] == 'valid' and k[2] == rule]
            cells.append(f'{judge} {injected.count(False)}/{len(injected)} {sum(valid)}/{len(valid)}')
        print(f'{rule:<11}', ' | '.join(cells))


def report_hosted():
    """The hosted judge, with blocked checks counted as wrong and then left out."""
    csv.field_size_limit(10**7)
    with open(os.path.join(ROOT, 'logs_v2/opus_working.csv'), newline='') as handle:
        rows = {(r['set'], os.path.basename(r['plan']), r['rule']): r for r in csv.DictReader(handle)}
    blocked = [k for k, r in rows.items() if r['finish'] == 'refused']
    answered = {k: flagged(r) for k, r in rows.items() if k not in blocked}
    print(f'\nHOSTED judge: blocked {interval(len(blocked), len(rows))}')
    print('blocked as wrong:', score({k: flagged(r) for k, r in rows.items()}))
    print('answered only   :', score(answered))
    for judge in JUDGES:
        local = load(judge, 'working')
        print(f'{judge:<16}:', score({k: flagged(local[k]) for k in answered}))


def main():
    """Print every added analysis."""
    data = {(j, c): load(j, c) for j in JUDGES for c in CONDITIONS}
    report_plans(data)
    report_checks(data)
    report_hosted()


if __name__ == '__main__':
    main()
