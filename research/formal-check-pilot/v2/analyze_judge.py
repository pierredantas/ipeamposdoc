"""Tables and hypothesis tests of the judge-only study (plan_v2_judge.md).

Usage: python3 v2/analyze_judge.py DATA_DIR NATURAL_DIR RUN_CSV...
"""
import collections
import glob
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import analyze  # pylint: disable=wrong-import-position,import-error
import detectors  # pylint: disable=wrong-import-position,import-error
import natural_plans  # pylint: disable=wrong-import-position,import-error,wrong-import-order
import run_judge  # pylint: disable=wrong-import-position,import-error,wrong-import-order
import simulator  # pylint: disable=wrong-import-position,import-error


def wrong(row):
    """An unreadable verdict is wrong on either side."""
    return row['verdict'] != ('true' if row['truth'] == 'violated' else 'false')


def misses(rows, kind, rule=None):
    """(missed, violations) in one set."""
    hit = [r for r in rows
           if r['set'] == kind and r['truth'] == 'violated' and rule in (None, r['rule'])]
    return sum(map(wrong, hit)), len(hit)


def alarms(rows, kind):
    """(wrong alarms, checks on rules the plan keeps) in one set."""
    kept = [r for r in rows if r['set'] == kind and r['truth'] == 'valid']
    return sum(map(wrong, kept)), len(kept)


def rejected(rows, kind):
    """(rejected, valid plans) in one set; a valid plan breaks no rule."""
    plans = collections.defaultdict(list)
    for r in rows:
        if r['set'] == kind:
            plans[r['plan']].append(r)
    valid = [p for p in plans.values() if all(r['truth'] == 'valid' for r in p)]
    return sum(any(map(wrong, p)) for p in valid), len(valid)


def share(pair):
    """k over n, or None when n is zero."""
    return pair[0] / pair[1] if pair[1] else None


def h1(direct, working):
    """H1 on the injected set: rejected when the miss rate falls by less than 15 points."""
    before, after = share(misses(direct, 'injected')), share(misses(working, 'injected'))
    if before is None or after is None:
        return 'not tested'
    return 'rejected' if 100 * (before - after) < 15 - 1e-9 else 'not rejected'


def h2(working):
    """H2 on the solver-built valid plans: rejected when the judge rejects 5% of them or fewer."""
    rate = share(rejected(working, 'valid'))
    if rate is None:
        return 'not tested'
    return 'rejected' if rate <= 0.05 else 'not rejected'


def natural_share(data, natural):
    """(natural plans with a violation, natural plans)."""
    hit = total = 0
    for path in glob.glob(f'{natural}/*.json'):
        plan = analyze.load(path)
        result = simulator.run(analyze.load(f"{data}/scenarios/{plan['scenario']}.json"), plan)
        total += 1
        hit += bool(result['rules_violated'])
    return hit, total


def formal_disagreements(data, natural):
    """Plans on which the version 1 specification and the simulator differ."""
    paths = glob.glob(f'{data}/injected/*.json') + glob.glob(f'{data}/valid/*_0[1-4].json')
    out = []
    for path in sorted(paths + glob.glob(f'{natural}/*.json')):
        plan = analyze.load(path)
        scenario = analyze.load(f"{data}/scenarios/{plan['scenario']}.json")
        truth = set(simulator.run(scenario, plan)['rules_violated'])
        found = detectors.d3_flags(scenario, plan)
        if found != truth:
            out.append((path, sorted(truth), sorted(found)))
    return out


def check_complete(by, data, natural):
    """Stop unless every run answers each of its checks exactly once, with the same truth."""
    for (model, mode), rows in by.items():
        want = collections.Counter((run_judge.key(k, p, r), t)
                                   for k, p, r, t in run_judge.cases(data, natural, model))
        got = collections.Counter((run_judge.key(r['set'], r['plan'], r['rule']), r['truth'])
                                  for r in rows)
        if got != want:
            missing, extra = sum((want - got).values()), sum((got - want).values())
            raise SystemExit(f'{model} {mode}: {missing} checks missing, {extra} extra or repeated')


def plan_counts(natural):
    """Attempts, dropped replies and blanked actions per plan writer."""
    lines = ['| Writer | Attempts | Dropped | Actions blanked |', '|---|---|---|---|']
    by_writer = collections.defaultdict(list)
    for entry in natural_plans.attempts(natural):
        by_writer[entry['writer']].append(entry)
    for writer, entries in sorted(by_writer.items()):
        dropped = sum(e['status'] != 'ok' for e in entries)
        blanked = sum(e['blanked_actions'] for e in entries)
        lines.append(f'| {writer} | {len(entries)} | {dropped} | {blanked} |')
    return lines


def judge_table(by):
    """Rates per judge, condition and set."""
    lines = ['| Judge | Condition | Set | Missed | Wrong alarms per check | Valid plans rejected '
             '| Unreadable |', '|---|---|---|---|---|---|---|']
    for (model, mode), rows in sorted(by.items()):
        for kind in ('injected', 'valid', 'natural'):
            bad = sum(r['set'] == kind and r['verdict'] == 'unreadable' for r in rows)
            cells = [analyze.pct(*fn(rows, kind)) for fn in (misses, alarms, rejected)]
            lines.append(f'| {model} | {mode} | {kind} | ' + ' | '.join(cells) + f' | {bad} |')
    return lines


def rule_table(by):
    """Misses per rule; counts only under 10 violations."""
    lines = ['| Judge | Condition | Set | Rule | Missed |',
             '|---|---|---|---|---|']
    for (model, mode), rows in sorted(by.items()):
        for kind in ('injected', 'natural'):
            for rule in simulator.RULES:
                k, n = misses(rows, kind, rule)
                if n:
                    cell = analyze.pct(k, n) if n >= 10 else f'{k}/{n}'
                    lines.append(f'| {model} | {mode} | {kind} | {rule} | {cell} |')
    return lines


def hypotheses(by, data, natural):
    """H1 and H2 per judge, H3 once."""
    lines = []
    for model in sorted({m for m, _ in by}):
        working = by.get((model, 'working'), [])
        first = h1(by.get((model, 'direct'), []), working)
        lines.append(f'- {model}: H1 {first}; H2 {h2(working)}.')
    hit, total = natural_share(data, natural)
    verdict = 'not tested' if not total else 'rejected' if hit / total < 0.2 else 'not rejected'
    lines.append(f'- H3: {analyze.pct(hit, total)} of natural plans have a violation; {verdict}.')
    return lines


def report(data, natural, runs):
    """The results file as text."""
    by = collections.defaultdict(list)
    for path in runs:
        for row in run_judge.read_rows(path):
            by[row['model'], row['mode']].append(row)
    check_complete(by, data, natural)
    hit, total = natural_share(data, natural)
    stopped = bool(total) and hit / total < 0.2
    shown = {k: [r for r in rows if not (stopped and r['set'] == 'natural')]
             for k, rows in by.items()}
    differ = formal_disagreements(data, natural)
    lines = ['# Judge-only study: results', '', '## Natural plans', ''] + plan_counts(natural)
    lines += ['', '## By judge and condition', ''] + judge_table(shown)
    lines += ['', '## Misses by rule type', ''] + rule_table(shown)
    lines += ['', '## Hypotheses', ''] + hypotheses(by, data, natural)
    lines += ['', '## Formal reference', '',
              f'Plans where the version 1 specification and the simulator differ: {len(differ)}.']
    lines += [f'- {p}: simulator {t}, specification {f}' for p, t, f in differ]
    return '\n'.join(lines) + '\n'


if __name__ == '__main__':
    sys.stdout.write(report(sys.argv[1], sys.argv[2], sys.argv[3:]))
