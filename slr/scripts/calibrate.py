"""Agreement of a screener's output with Pierre's decisions on the calibration batch.

Usage from slr/: python3 scripts/calibrate.py <out_csv> [other_screener]
Compares each id in <out_csv> with Pierre's rows in screening.csv; other_screener defaults to claude (screening_v6 rows).
"""
import csv
import sys


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in ("include", "exclude"))
    return (po - pe) / (1 - pe)


log = list(csv.DictReader(open("screening.csv", encoding="utf-8")))
pier = {r["id"]: r["decision"] for r in log if r["stage"] == "ta" and r["screener"] == "pierre"}
other = sys.argv[2] if len(sys.argv) > 2 else "claude"
ref = {r["id"]: r["decision"] for r in log if r["stage"] == "ta" and r["screener"] == other and r["prompt_id"] == "screening_v6"}
out = {r["id"]: r["decision"] for r in csv.DictReader(open(sys.argv[1], encoding="utf-8"))}
ids = [i for i in out if i in pier]
for name, d in (("model", out), (other + " v6", ref)):
    k = [i for i in ids if i in d]
    a, b = [pier[i] for i in k], [d[i] for i in k]
    print(f"{name}: n={len(k)} agree={sum(x == y for x, y in zip(a, b))} kappa={kappa(a, b):.3f} include={b.count('include')}")
