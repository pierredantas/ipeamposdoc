"""Per-value and per-field Cohen kappa between two classification CSVs (codebook_v1 calibration rule).

Usage from slr/: python3 scripts/calibration_kappa.py <reference_csv> <other_csv>
Multi-valued fields: the field kappa is the mean of binary kappas over values the reference assigns at least 10 times.
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from codebook_values import MULTI, SINGLE  # noqa: E402

MIN_COUNT = 10


def kappa(a, b):
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in set(a) | set(b))
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)


def load(path):
    return {r["id"]: r for r in csv.DictReader(open(path, encoding="utf-8"))}


def vals(row, field):
    return set(row[field].split("|")) if row[field] else set()


def compare(ref, oth, ids):
    out = {}
    for f, allowed in SINGLE.items():
        a, b = [ref[i][f] for i in ids], [oth[i][f] for i in ids]
        out[f] = (kappa(a, b), sum(x == y for x, y in zip(a, b)) / len(ids), {})
    for f, allowed in MULTI.items():
        per, agree = {}, sum(vals(ref[i], f) == vals(oth[i], f) for i in ids) / len(ids)
        for v in allowed:
            a, b = [v in vals(ref[i], f) for i in ids], [v in vals(oth[i], f) for i in ids]
            per[v] = (kappa(a, b), sum(a), sum(b))
        used = [k for k, c, _ in per.values() if c >= MIN_COUNT]
        used = [per[v][0] for v in per if per[v][1] >= MIN_COUNT]
        out[f] = (sum(used) / len(used) if used else float("nan"), agree, per)
    return out


if __name__ == "__main__":
    ref, oth = load(sys.argv[1]), load(sys.argv[2])
    ids = [i for i in ref if i in oth and oth[i].get("contribution_type")]
    print(f"{len(ids)} records compared ({len(ref) - len(ids)} without an answer in {sys.argv[2]})")
    for f, (k, agree, per) in compare(ref, oth, ids).items():
        print(f"{f:20s} kappa {k:6.3f}  exact-match {agree:5.2f}")
        for v, (kv, na, nb) in per.items():
            print(f"    {v:30s} kappa {kv:6.3f}  ref {na:3d}  other {nb:3d}{'' if na >= MIN_COUNT else '  (under 10, not in mean)'}")
