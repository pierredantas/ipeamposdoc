"""Expected cost of each judge setting from the saved judge-study results.

A setting's per-plan miss rate is the share of injected plans whose one check is
not flagged. Its per-plan rejection rate is the share of valid plans with at least
one flagged check. With violated and valid plans equally likely, the expected cost
per plan is miss * ratio + rejection, where ratio is the cost of a miss relative to
a rejected valid plan. The script prints the cheapest setting at each ratio.

Usage: python3 -I v2/cost_choice.py > logs_v2/cost_choice.txt
"""
import csv
import glob
import os
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RATIOS = [0.25, 0.5, 1, 2, 4, 8, 16]


def rows(path):
    with open(path, newline='', encoding='utf-8') as handle:
        return list(csv.DictReader(handle))


def rates(data):
    injected = [r for r in data if r['set'] == 'injected']
    valid = defaultdict(list)
    for r in data:
        if r['set'] == 'valid':
            valid[r['plan']].append(r['verdict'] == 'true')
    miss = sum(r['verdict'] != 'true' for r in injected) / len(injected)
    reject = sum(any(v) for v in valid.values()) / len(valid)
    return miss, reject, len(injected), len(valid)


def load_all():
    files = {
        ('Gemma 12B', 'direct'): 'data_v2/judge/google_gemma-4-12b-qat_direct.csv',
        ('Gemma 12B', 'working'): 'data_v2/judge/google_gemma-4-12b-qat_working.csv',
        ('Gemma 12B', 'budget'): 'logs_v2/budget_gemma4_12b.csv',
        ('Gemma 26B', 'direct'): 'data_v2/judge/google_gemma-4-26b-a4b-qat_direct.csv',
        ('Gemma 26B', 'working'): 'data_v2/judge/google_gemma-4-26b-a4b-qat_working.csv',
        ('Gemma 26B', 'budget'): 'logs_v2/budget_gemma4_26b.csv',
        ('Qwen 14B', 'direct'): 'data_v2/judge/qwen2_5-14b-instruct-mlx_direct.csv',
        ('Qwen 14B', 'working'): 'data_v2/judge/qwen2_5-14b-instruct-mlx_working.csv',
        ('Qwen 14B', 'budget'): 'logs_v2/budget_qwen25_14b.csv',
    }
    return {key: rates(rows(os.path.join(ROOT, path))) for key, path in files.items()}


def main():
    table = load_all()
    print('Per-plan rates by setting (injected n, valid n)')
    print(f'{"setting":<22}{"miss":>8}{"reject":>9}')
    for key, (miss, reject, ni, nv) in table.items():
        print(f'{key[0] + " " + key[1]:<22}{miss:>8.1%}{reject:>9.1%}   n={ni},{nv}')
    print()
    print('Cheapest setting by cost ratio (miss cost relative to a rejected valid plan)')
    print(f'{"ratio":>6}  {"cheapest setting":<24}{"cost":>8}')
    for r in RATIOS:
        costs = {k: v[0] * r + v[1] for k, v in table.items()}
        best = min(costs, key=costs.get)
        print(f'{r:>6}  {best[0] + " " + best[1]:<24}{costs[best]:>8.3f}')


if __name__ == '__main__':
    main()
