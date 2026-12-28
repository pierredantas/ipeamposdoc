"""The judge run of the judge-only study (plan_v2_judge.md). It skips checks already in OUT_CSV.

Usage: python3 v2/run_judge.py MODEL_ID direct|working DATA_DIR NATURAL_DIR OUT_CSV
"""
import csv
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
sys.path.insert(0, HERE)
import judge_per_rule as base  # pylint: disable=wrong-import-position,import-error
import judge_with_working  # pylint: disable=wrong-import-position,import-error
import natural_plans  # pylint: disable=wrong-import-position,import-error
import simulator  # pylint: disable=wrong-import-position,import-error,wrong-import-order

FIELDS = ['model', 'mode', 'set', 'plan', 'rule', 'truth', 'verdict', 'finish', 'reply']
MAX_TOKENS = {'direct': 300, 'working': 3000, 'budget': 3000, 'working_s1': 3000, 'working_s2': 3000}
SAMPLED_SEEDS = {'working_s1': 1, 'working_s2': 2}
NO_WORKING = ('Do not show any working. Give your answer on one line as JSON: '
              '{"violated": true} or {"violated": false}.')


def rules():
    """Rule name to version 2 rule text."""
    return dict(re.findall(r'^\d+\. (\w+): (.+)$', natural_plans.rules_text(), re.M))


def cases(data, natural, model):
    """(set, path, rule, truth) for every check this judge runs."""
    for path in sorted(glob.glob(f'{data}/injected/*.json')):
        yield 'injected', path, base.load(path)['injected']['rule'], 'violated'
    for path in sorted(glob.glob(f'{data}/valid/*_0[1-4].json')):
        for name in simulator.RULES:
            yield 'valid', path, name, 'valid'
    for path in sorted(glob.glob(f'{natural}/*.json')):
        plan = base.load(path)
        if plan['writer'] == model:
            continue
        scenario = base.load(f"{data}/scenarios/{plan['scenario']}.json")
        broken = simulator.run(scenario, plan)['rules_violated']
        for name in simulator.RULES:
            yield 'natural', path, name, 'violated' if name in broken else 'valid'


def build_prompt(mode, name, text, scenario, plan):
    """The judge sees neither the labels nor who wrote the plan."""
    seen = {k: v for k, v in plan.items() if k not in ('injected', 'writer')}
    prompt = base.TEMPLATE.format(name=name, text=text, scenario=json.dumps(scenario),
                                  plan=json.dumps(seen))
    if mode == 'direct':
        return prompt
    if mode == 'budget':
        return prompt.replace(judge_with_working.ASK, NO_WORKING)
    return prompt.replace(judge_with_working.ASK, judge_with_working.WORK)


def ask(model, mode, prompt):
    """One judge request; the conditions differ in the reply budget and sampling."""
    if mode in SAMPLED_SEEDS:
        return judge_with_working.ask(model, prompt, MAX_TOKENS[mode], 0.7, SAMPLED_SEEDS[mode])
    return judge_with_working.ask(model, prompt, MAX_TOKENS[mode])


def verdict(reply, finish='stop'):
    """The last verdict in the reply; a cut-off reply has none."""
    found = re.findall(r'"violated"\s*:\s*(true|false)', reply)
    return found[-1] if found and finish != 'length' else 'unreadable'


def key(kind, path, rule):
    """A check's identity, independent of how the data folder was spelled."""
    return kind, os.path.basename(path), rule


def read_rows(out):
    """Complete rows of a run file; a last row cut short by a crash is left out."""
    if not os.path.exists(out):
        return []
    csv.field_size_limit(10**7)
    with open(out, newline='') as handle:
        text = handle.read()
    rows = list(csv.DictReader(text.splitlines(keepends=True)))
    return rows if text.endswith('\r\n') else rows[:-1]


def resume(model, mode, out):
    """Rewrite OUT with its complete rows and return the checks they answer."""
    rows = read_rows(out)
    if any((r['model'], r['mode']) != (model, mode) for r in rows):
        raise SystemExit(f'{out} belongs to another model or condition')
    with open(f'{out}.tmp', 'w', newline='') as handle:
        writer = csv.DictWriter(handle, FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    os.replace(f'{out}.tmp', out)
    return {key(r['set'], r['plan'], r['rule']) for r in rows}


# pylint: disable-next=too-many-arguments,too-many-positional-arguments
def check(model, mode, data, case, text, ask_fn):
    """One output row."""
    kind, path, name, truth = case
    plan = base.load(path)
    scenario = base.load(f"{data}/scenarios/{plan['scenario']}.json")
    choice = ask_fn(model, mode, build_prompt(mode, name, text, scenario, plan))
    reply, finish = choice['message']['content'], choice['finish_reason']
    return {'model': model, 'mode': mode, 'set': kind, 'plan': path, 'rule': name, 'truth': truth,
            'verdict': verdict(reply, finish), 'finish': finish, 'reply': reply}


# pylint: disable-next=too-many-arguments,too-many-positional-arguments
def main(model, mode, data, natural, out, ask_fn=ask):
    """Run the remaining checks, appending one row per check."""
    text, done = rules(), resume(model, mode, out)
    with open(out, 'a', newline='') as handle:
        writer = csv.DictWriter(handle, FIELDS)
        for number, case in enumerate(cases(data, natural, model), 1):
            if key(case[0], case[1], case[2]) in done:
                continue
            writer.writerow(check(model, mode, data, case, text[case[2]], ask_fn))
            handle.flush()
            if number % 25 == 0:
                print(number, 'checks', flush=True)
    print('done')


if __name__ == '__main__':
    main(*sys.argv[1:6])
