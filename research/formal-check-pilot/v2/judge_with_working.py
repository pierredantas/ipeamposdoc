"""Exploratory: the one-rule judge may show its working.

Same cases as judge_per_rule.py; a subset unless --all is given.

Usage: python3 v2/judge_with_working.py MODEL_ID OUT_CSV [--all]
"""
import csv
import json
import os
import re
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import judge_per_rule as base  # pylint: disable=wrong-import-position,import-error

ASK = 'Answer with JSON only, in this form: {"violated": true} or {"violated": false}.'
WORK = ('Check the plan hour by hour and show the arithmetic briefly. '
        'Then give your answer on the last line as JSON: '
        '{"violated": true} or {"violated": false}.')


def ask(model, prompt, max_tokens=3000, temperature=0, seed=None):
    """One request; temperature 0 unless a sampled repeat asks otherwise."""
    body = {'model': model, 'temperature': temperature, 'max_tokens': max_tokens,
            'reasoning_effort': 'none',
            'messages': [{'role': 'user', 'content': prompt}]}
    if seed is not None:
        body['seed'] = seed
    body = json.dumps(body).encode()
    request = urllib.request.Request(base.llm_d2.URL, data=body,
                                     headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=900) as response:
        return json.load(response)['choices'][0]


def subset():
    """3 injected plans per rule and the first valid plan of scenarios S01 to S06."""
    seen = {}
    for path, name, truth in base.cases():
        if truth == 'violated':
            seen[name] = seen.get(name, 0) + 1
            if seen[name] <= 3:
                yield path, name, truth
        elif re.search(r'S0[1-6]_01', path):
            yield path, name, truth


def judged(model, path, name):
    """[verdict, finish reason, reply] for one rule on one plan."""
    plan = base.load(path)
    scenario = base.load(f"data/scenarios/{plan['scenario']}.json")
    plan.pop('injected', None)
    prompt = base.TEMPLATE.format(name=name, text=base.RULES[name],
                                  scenario=json.dumps(scenario), plan=json.dumps(plan))
    choice = ask(model, prompt.replace(ASK, WORK))
    reply = choice['message']['content']
    found = re.findall(r'"violated"\s*:\s*(true|false)', reply)
    return [found[-1] if found else 'unreadable', choice['finish_reason'], reply]


def main(model, out):
    """Run the subset, or every case with --all."""
    start = time.time()
    number = 0
    with open(out, 'w', newline='') as handle:
        writer = csv.writer(handle)
        writer.writerow(['plan', 'rule', 'truth', 'verdict', 'finish', 'reply'])
        cases = base.cases() if '--all' in sys.argv else subset()
        for number, (path, name, truth) in enumerate(cases, 1):
            writer.writerow([path, name, truth] + judged(model, path, name))
            handle.flush()
            if number % 10 == 0:
                print(number, 'cases', round(time.time() - start), 's', flush=True)
    print('done', number, round(time.time() - start), 's')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
