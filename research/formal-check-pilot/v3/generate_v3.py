"""Data for the scale run (plan_v3a_scale.md).

Usage: python3 v3/generate_v3.py OUT_DIR [BASE_SEED TOPUP_SEED]
"""
import collections
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import generate  # pylint: disable=wrong-import-position,import-error
import inject  # pylint: disable=wrong-import-position,import-error
import simulator  # pylint: disable=wrong-import-position,import-error

SCENARIOS = 30
PER_RULE = 30
TOPUP_SEEDS = 200


def valid_count(number):
    """Valid plans judged for main scenario number 1..30: 40 in all."""
    return 2 if number <= 10 else 1


def build(seed, sid):
    """One scenario with its id, its valid plans and its injected plans by rule."""
    scenario, plans = generate.make_scenario(seed)
    scenario['id'], scenario['seed'] = sid, seed
    for plan in plans:
        plan['scenario'] = sid
    return scenario, plans, inject.make_injected(scenario, plans, seed)


def write(path, content):
    """One JSON file."""
    path.write_text(json.dumps(content) + '\n')


def top_up(out, have, topup_seed, per_rule):
    """Extra scenarios, each kept only for the rules still short of cases."""
    for index in range(TOPUP_SEEDS):
        short = [r for r in simulator.RULES if have[r] < per_rule]
        if not short:
            break
        sid = f'T{index + 1:03d}'
        try:
            scenario, _, injected = build(topup_seed + index, sid)
        except RuntimeError:
            continue
        used = [r for r in short if r in injected]
        if used:
            write(out / 'scenarios' / f'{sid}.json', scenario)
        for rule in used:
            write(out / 'injected' / f'{sid}_{rule}.json', injected[rule])
            have[rule] += 1


def main(out, base_seed=4000, topup_seed=5000, scenarios=SCENARIOS, per_rule=PER_RULE):
    """Main scenarios first; top-up scenarios supply only the rules still short."""
    out = Path(out)
    for name in ('scenarios', 'valid', 'injected', 'natural'):
        (out / name).mkdir(parents=True, exist_ok=True)
    have = collections.Counter()
    for number in range(1, scenarios + 1):
        sid = f'S{number:02d}'
        scenario, plans, injected = build(base_seed + number - 1, sid)
        write(out / 'scenarios' / f'{sid}.json', scenario)
        for j, plan in enumerate(plans[:valid_count(number)], 1):
            write(out / 'valid' / f'{sid}_{j:02d}.json', plan)
        for rule, plan in injected.items():
            if have[rule] < per_rule:
                write(out / 'injected' / f'{sid}_{rule}.json', plan)
                have[rule] += 1
    top_up(out, have, topup_seed, per_rule)
    print({rule: have[rule] for rule in simulator.RULES})
    return have


if __name__ == '__main__':
    main(sys.argv[1], *(int(a) for a in sys.argv[2:4]))
