"""Post hoc checks, written after the labels were read. They do not replace the result of analyze.py.

Usage: python3 posthoc.py
"""
import re
from collections import Counter
from itertools import combinations

from analyze import LABELERS, cue_difference, kappa, load, mean_kappa, rate, show

TROOP_COUNTS = {"C2-15", "C2-18", "C7-32"}


def rejected_label(row):
    found = re.search(r'"label":\s*"(fact|uncertain|missing)"', row["attempts"][-1]["reply"])
    return found[1] if found else None


def main():
    rows, votes = load()
    counts = [r for r in rows if r["statement_id"] in TROOP_COUNTS]
    others = [r for r in rows if r["statement_id"] not in TROOP_COUNTS]
    print("troop counts", Counter(r["final"] for r in counts), "others", Counter(r["final"] for r in others))
    show("rate without troop counts", others, rate)
    show("explicit minus soft without troop counts", others, cue_difference)
    print("opus and sonnet agree", sum(r["opus"] == r["sonnet"] for r in rows), "of", len(rows))
    kept = [{**r, "gemma": r["gemma"] or rejected_label(votes["gemma"][r["pair_id"]])} for r in rows]
    for a, b in combinations(LABELERS, 2):
        print("kappa with rejected Gemma labels kept", a, b, round(kappa([(r[a], r[b]) for r in kept]), 3))
    print("mean", round(mean_kappa(kept), 3), "Gemma still without label", sum(r["gemma"] is None for r in kept))
    changed = sum(len({rejected_label({"attempts": [x]}) for x in v["attempts"]}) > 1 for v in votes["gemma"].values())
    print("Gemma pairs whose label changed between attempts", changed)


if __name__ == "__main__":
    main()
