"""Post-hoc, exploratory: what S4 would add to S0r on the claims S0r truncated, and a veto by S4 (not in analysis_plan.md).
Usage: python3 -I analysis_hybrid_post_hoc.py   (run in the claims folder)
"""
import collections
import json


def read(path):
    """Records of a jsonl file."""
    with open(path, encoding="utf-8") as src:
        return [json.loads(line) for line in src]


def key(r):
    """Identity of a claim."""
    return r.get("claim_id") or r["id"] + "|" + r["claim"]


def truncated(d):
    """S0r reached the cap without an answer."""
    return (d["S0r"].get("arm_kind") or d["S0r"]["kind"]) == "truncated"


def stats(by, rule):
    """Certified non-true and true claims under a verdict rule."""
    non_true = [d for d in by.values() if d["S0"]["g"] != "true"]
    true = [d for d in by.values() if d["S0"]["g"] == "true"]
    return (sum(rule(d) == "supported" for d in non_true), len(non_true), sum(rule(d) == "supported" for d in true), len(true))


def main():
    """Print the S4 verdicts on S0r-truncated claims and the CW and R of two hybrids."""
    by = collections.defaultdict(dict)
    for f in ("main_T_run", "s0r_T_run", "main_outside_run", "s0r_outside_run", "main_seth_run", "s0r_seth_run"):
        for r in read(f + ".jsonl"):
            if r["condition"] == "C0":
                by[key(r)][r["arm"]] = r
    cut = [d for d in by.values() if truncated(d)]
    print("truncated", len(cut), collections.Counter(d["S0"]["g"] for d in cut))
    print("S4 verdict on S0r-truncated by g:", collections.Counter((d["S0"]["g"], d["S4"]["verdict"]) for d in cut))
    print("S0r (CW k, n, R k, n)", stats(by, lambda d: d["S0r"]["verdict"]))
    print("S0r, S4 when truncated", stats(by, lambda d: d["S4"]["verdict"] if truncated(d) else d["S0r"]["verdict"]))
    print("S0r certified and S4 not contradicted", stats(by, lambda d: "supported" if d["S0r"]["verdict"] == "supported" and d["S4"]["verdict"] != "contradicted" else "x"))
    print("S4", stats(by, lambda d: d["S4"]["verdict"]))


if __name__ == "__main__":
    main()
