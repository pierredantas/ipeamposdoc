"""Agreement of a screener's output with Pierre's decisions on the calibration batch.

Usage from slr/: python3 scripts/calibrate.py <model_out_csv> <pierre_csv>
Also reports the Claude screening_v6 rows in screening.csv for the same ids, when present.
"""
import csv
import sys


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in ("include", "exclude"))
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")


def decisions(path):
    return {r["id"]: r["decision"] for r in csv.DictReader(open(path, encoding="utf-8"))}


pier = {i: d for i, d in decisions(sys.argv[2]).items() if d}
log = list(csv.DictReader(open("screening.csv", encoding="utf-8")))
claude = {r["id"]: r["decision"] for r in log if r["stage"] == "ta" and r["screener"] == "claude" and r["prompt_id"] == "screening_v6"}
for name, d in (("model", decisions(sys.argv[1])), ("claude v6", claude)):
    k = [i for i in pier if i in d]
    if not k:
        print(f"{name}: no overlapping ids")
        continue
    a, b = [pier[i] for i in k], [d[i] for i in k]
    print(f"{name}: n={len(k)} of {len(pier)} agree={sum(x == y for x, y in zip(a, b))} kappa={kappa(a, b):.3f} include={b.count('include')}")
