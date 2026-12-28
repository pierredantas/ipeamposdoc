"""Sampled repeat of the working condition on a subset of the judge-study checks.

Injected: the first three plans of each rule type. Valid: the first valid plan of
scenarios S01 to S06. Usage: python3 v2/repeat_subset.py MODEL_ID working_s1|working_s2 OUT_CSV
"""
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run_judge as rj  # pylint: disable=wrong-import-position,import-error

DATA, NATURAL = 'data_v2', 'data_v2/natural'


def subset(model):
    """The subset checks, in the order the runner visits them."""
    seen = Counter()
    for case in rj.cases(DATA, NATURAL, model):
        kind, path, name, _ = case
        if kind == 'injected' and seen[name] < 3:
            seen[name] += 1
            yield case
        elif kind == 'valid' and re.search(r'S0[1-6]_01\.json$', path):
            yield case


def main(model, mode, out):
    """Run the subset checks in the sampled mode, resuming a partial file."""
    text, done = rj.rules(), rj.resume(model, mode, out)
    import csv  # pylint: disable=import-outside-toplevel
    with open(out, 'a', newline='') as handle:
        writer = csv.DictWriter(handle, rj.FIELDS)
        for case in subset(model):
            if rj.key(case[0], case[1], case[2]) in done:
                continue
            writer.writerow(rj.check(model, mode, DATA, case, text[case[2]], rj.ask))
            handle.flush()
    print('done')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3])
