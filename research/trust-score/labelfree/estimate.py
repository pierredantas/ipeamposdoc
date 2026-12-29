"""Label-free judge error rates from saved verdicts, compared with the simulator's truth."""
import collections
import csv
import itertools
import pathlib
import statistics

# pylint: disable=missing-function-docstring,too-many-locals

ROOT = pathlib.Path(__file__).resolve().parents[2] / 'formal-check-pilot'
MODELS = {'12B': 'google_gemma-4-12b-qat', '26B': 'google_gemma-4-26b-a4b-qat',
          'Qwen': 'qwen2_5-14b-instruct-mlx'}
BUDGET = {'12B': 'gemma4_12b', '26B': 'gemma4_26b', 'Qwen': 'qwen25_14b'}
VOTES = {'true': True, 'false': False}


def load(path):
    with open(path, newline='', encoding='utf-8') as f:
        rows = [r for r in csv.DictReader(f) if r['set'] in ('injected', 'valid')]
    out = {(r['set'], r['plan'], r['rule']): (r['truth'] == 'violated', VOTES.get(r['verdict']),
                                               r['finish']) for r in rows}
    assert len(out) == len(rows) == 581, path
    return out


def judges():
    runs = {}
    for name, stem in MODELS.items():
        for mode in ('working', 'direct'):
            runs[f'{name} {mode}'] = load(ROOT / 'data_v2' / 'judge' / f'{stem}_{mode}.csv')
        runs[f'{name} budget'] = load(ROOT / 'logs_v2' / f'budget_{BUDGET[name]}.csv')
    runs['Opus working'] = load(ROOT / 'logs_v2' / 'opus_working.csv')
    truths = [{k: v[0] for k, v in run.items()} for run in runs.values()]
    assert all(t == truths[0] for t in truths)
    return runs, truths[0]


def rates(run, label, skip=()):
    """(miss rate, false-alarm rate) of one run against a proxy or true label per check."""
    wrong, total = collections.Counter(), collections.Counter()
    for key, violated in label.items():
        if key in skip:
            continue
        total[violated] += 1
        wrong[violated] += run[key][1] is not violated
    return tuple(wrong[c] / total[c] if total[c] else float('nan') for c in (True, False))


def disagreement(panel, runs, keys, skip):
    out = {}
    for name in panel:
        proxy = {}
        for key in keys:
            votes = [runs[o][key][1] for o in panel if o != name and runs[o][key][1] is not None]
            yes = sum(votes)
            if 2 * yes != len(votes):
                proxy[key] = 2 * yes > len(votes)
        assert proxy
        out[name] = rates(runs[name], proxy, skip.get(name, ()))
    return out


def dawid_skene(panel, runs, keys, skip, iterations=200):
    votes = {k: {n: runs[n][k][1] for n in panel if runs[n][k][1] is not None} for k in keys}
    post = {k: sum(v.values()) / len(v) if v else 0.5 for k, v in votes.items()}
    for _ in range(iterations):
        prior = sum(post.values()) / len(post)
        err = {}
        for name in panel:
            seen = [(post[k], v[name]) for k, v in votes.items() if name in v]
            pos = sum(p for p, _ in seen)
            miss = (sum(p for p, x in seen if not x) + 0.01) / (pos + 0.02)
            alarm = (sum(1 - p for p, x in seen if x) + 0.01) / (len(seen) - pos + 0.02)
            err[name] = (miss, alarm)
        for key, vote in votes.items():
            yes, no = prior, 1 - prior
            for name, x in vote.items():
                miss, alarm = err[name]
                yes *= 1 - miss if x else miss
                no *= alarm if x else 1 - alarm
            post[key] = yes / (yes + no)
    out = {}
    for name in panel:
        kept = [k for k in post if k not in skip.get(name, ())]
        pos = sum(post[k] for k in kept)
        miss = sum(post[k] for k in kept if runs[name][k][1] is not True) / pos
        alarm = sum(1 - post[k] for k in kept if runs[name][k][1] is not False) / (len(kept) - pos)
        out[name] = (miss, alarm)
    return out


def estimates(panel, runs, truth):
    skip = {n: {k for k, v in runs[n].items() if v[2] == 'refused'} for n in panel if n.startswith('Opus')}
    true = {n: rates(runs[n], truth, skip.get(n, ())) for n in panel}
    return true, disagreement(panel, runs, truth, skip), dawid_skene(panel, runs, truth, skip)


def best(table, side):
    low = min(v[side] for v in table.values())
    return {n for n, v in table.items() if v[side] == low}


def passes(true, est):
    close = all(abs(est[n][i] - true[n][i]) <= 0.05 for n in true for i in (0, 1))
    return close and all(best(est, i) <= best(true, i) for i in (0, 1))


def show(title, panel, runs, truth):
    true, dis, skene = estimates(panel, runs, truth)
    print(f'\n## {title}\njudge | true miss / alarm | disagreement | Dawid-Skene  (percent)')
    for n in panel:
        cells = ' | '.join(f'{100 * t[n][0]:5.1f} / {100 * t[n][1]:5.1f}' for t in (true, dis, skene))
        print(f'{n:13} | {cells}')
    print(f'within 5 points and same best judge: disagreement {passes(true, dis)}, '
          f'Dawid-Skene {passes(true, skene)}')


def main():
    runs, truth = judges()
    named = {mode: [f'{m} {mode}' for m in MODELS] for mode in ('working', 'direct', 'budget')}
    show('P1 local, working', named['working'], runs, truth)
    show('P2 local, direct', named['direct'], runs, truth)
    show('P3 local, budget control', named['budget'], runs, truth)
    show('P4 local working plus Opus', named['working'] + ['Opus working'], runs, truth)
    show('P5 nine local configurations', [n for names in named.values() for n in names], runs, truth)

    errors = {'disagreement': [], 'Dawid-Skene': []}
    passed = collections.Counter()
    for panel in itertools.product(*[[f'{m} {c}' for c in named] for m in MODELS]):
        true, dis, skene = estimates(panel, runs, truth)
        for label, est in (('disagreement', dis), ('Dawid-Skene', skene)):
            passed[label] += passes(true, est)
            errors[label] += [100 * abs(est[n][i] - true[n][i]) for n in panel for i in (0, 1)]
    print('\n## P6 27 panels, one condition per model')
    for label, e in errors.items():
        print(f'{label}: passed {passed[label]}/27; absolute error median {statistics.median(e):.1f}, '
              f'max {max(e):.1f} points; within 5 points {sum(x <= 5 for x in e)}/{len(e)}')

    print('\n## Shared errors within each true class (both wrong: observed / expected if independent)')
    for mode in ('working', 'direct'):
        for a, b in itertools.combinations(named[mode], 2):
            cells = []
            for violated in (True, False):
                keys = [k for k, t in truth.items() if t is violated]
                wrong = [{k for k in keys if runs[n][k][1] is not violated} for n in (a, b)]
                expected = len(wrong[0]) * len(wrong[1]) / len(keys)
                label, both = 'violated' if violated else 'valid', len(wrong[0] & wrong[1])
                cells.append(f'{label} {both} / {expected:.1f}')
            print(f'{a} & {b}: {", ".join(cells)}')


if __name__ == '__main__':
    main()
