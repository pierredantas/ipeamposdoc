"""Natural-set check on Qwen's blanked plans: raw replies versus saved plans."""
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, 'v2')]
os.chdir(ROOT)

import natural_plans  # pylint: disable=wrong-import-position,import-error
import simulator  # pylint: disable=wrong-import-position,import-error


def load(path):
    with open(path, encoding='utf-8') as handle:
        return json.load(handle)


def scenario(sid):
    return load(f'data_v2/scenarios/{sid}.json')


def main():
    qwen = [e for e in natural_plans.attempts('data_v2/natural')
            if 'qwen' in e['writer'] and e['status'] == 'ok']
    raw_hits = blank_hits = changed = 0
    for entry in qwen:
        sc = scenario(entry['name'].split('_')[0])
        raw = natural_plans.parse_plan(entry['reply'])
        for rows in raw['units'].values():
            rows.sort(key=lambda row: row['hour'])
        as_raw = simulator.run(sc, raw)['rules_violated']
        as_saved = simulator.run(sc, load(f"data_v2/natural/{entry['name']}.json"))['rules_violated']
        raw_hits += bool(as_raw)
        blank_hits += bool(as_saved)
        changed += as_raw != as_saved
    others = [p for p in glob.glob('data_v2/natural/*.json') if 'qwen' not in p]
    other_hits = sum(bool(simulator.run(scenario(load(p)['scenario']), load(p))['rules_violated'])
                     for p in others)
    print(f'Qwen plans parsed: {len(qwen)}')
    print(f'Qwen with a violation, saved (blanked): {blank_hits}/{len(qwen)}')
    print(f'Qwen with a violation, raw: {raw_hits}/{len(qwen)}')
    print(f'Qwen plans whose violated rules change with blanking: {changed}')
    print(f'Other natural plans with a violation: {other_hits}/{len(others)}')


if __name__ == '__main__':
    main()
