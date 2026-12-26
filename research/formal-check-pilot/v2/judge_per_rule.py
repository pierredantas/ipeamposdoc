"""Exploratory: the model judge applies one rule per call to version 1 plans.

Usage: python3 v2/judge_per_rule.py MODEL_ID OUT_CSV
"""
import csv
import glob
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import llm_d2  # pylint: disable=wrong-import-position,import-error

with open(llm_d2.PROMPT) as f:
    RULES = dict(re.findall(r'^\d+\. (\w+): (.+)$', f.read(), re.M))

TEMPLATE = """You check a plan against one rule. The scenario and the plan are JSON.

Rule ({name}): {text}

Distance between cells is the Manhattan distance.

Answer with JSON only, in this form: {{"violated": true}} or {{"violated": false}}.

Scenario:
{scenario}

Plan:
{plan}
"""


def load(path):
    """Read a JSON file."""
    with open(path) as handle:
        return json.load(handle)


def verdict(reply):
    """The verdict in the reply."""
    found = re.search(r'"violated"\s*:\s*(true|false)', reply)
    return found.group(1) if found else 'unreadable'


def cases():
    """Every injected plan for its own rule, and 2 valid plans per scenario for all rules."""
    for path in sorted(glob.glob('data/injected/*.json')):
        yield path, load(path)['injected']['rule'], 'violated'
    for path in sorted(glob.glob('data/valid/*_0[12].json')):
        for name in RULES:
            yield path, name, 'valid'


def main(model, out):
    """Run every case."""
    llm_d2.MODEL = model
    start = time.time()
    number = 0
    with open(out, 'w', newline='') as handle:
        writer = csv.writer(handle)
        writer.writerow(['plan', 'rule', 'truth', 'verdict'])
        for number, (path, name, truth) in enumerate(cases(), 1):
            plan = load(path)
            scenario = load(f"data/scenarios/{plan['scenario']}.json")
            plan.pop('injected', None)
            prompt = TEMPLATE.format(name=name, text=RULES[name], scenario=json.dumps(scenario),
                                     plan=json.dumps(plan))
            writer.writerow([path, name, truth, verdict(llm_d2.ask(prompt))])
            handle.flush()
            if number % 25 == 0:
                print(number, 'cases', round(time.time() - start), 's', flush=True)
    print('done', number, round(time.time() - start), 's')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
