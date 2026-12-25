"""Run detector D2 on every plan with one model served by LM Studio and save the replies.

Usage: python3 run_d2.py MODEL_ID OUT_CSV
"""
import csv
import glob
import json
import sys

import llm_d2


def load(path):
    """Read a JSON file."""
    with open(path) as f:
        return json.load(f)


def main(model, out):
    """Write one row per plan: its set, injected target, and the flags D2 reports."""
    llm_d2.MODEL = model
    rows = []
    for path in sorted(glob.glob('data/valid/*.json')) + sorted(glob.glob('data/injected/*.json')):
        plan = load(path)
        scenario = load(f"data/scenarios/{plan['scenario']}.json")
        target = plan['injected']['rule'] if isinstance(plan.get('injected'), dict) else ''
        flags = llm_d2.d2_flags(scenario, plan)
        rows.append({'plan': path, 'set': 'valid' if 'valid' in path else 'injected', 'target': target,
                     'd2': 'UNREADABLE' if flags is None else ';'.join(sorted(flags))})
    with open(out, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(model, 'rows', len(rows), 'unreadable', sum(r['d2'] == 'UNREADABLE' for r in rows), flush=True)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
