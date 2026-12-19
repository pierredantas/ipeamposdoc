"""Metrics of the certify-or-abstain study (amendment v1.1, B2 and B6), in the standard library only.

A record is a dict with: arm, condition, verdict (supported, contradicted, undetermined), g (true, false,
outside_schema) and a claim key (claim_id, else id plus claim text); optional: table (cluster, else id), score
(confidence for supported), tokens, seconds.
CW = P(supported | g is not true) over the pool N; R = P(supported | g true); FC = P(g is not true | supported);
FK = P(g true | contradicted); coverage = share of claims with a verdict other than undetermined.
Usage: python3 -I metrics.py RESULTS_JSONL
"""
import json
import math
import random
import sys
from collections import defaultdict


def claim_key(rec):
    """Identity of a claim across arms."""
    return rec.get("claim_id") or (rec["id"], rec["claim"])


def cluster(rec):
    """Cluster of a claim: its table, else its question."""
    return rec.get("table") or rec["id"]


def wilson(k, n, z=1.96):
    """Wilson interval of a proportion; (None, None) when n is 0."""
    if n == 0:
        return None, None
    p = k / n
    centre = (p + z * z / (2 * n)) / (1 + z * z / n)
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return max(0.0, centre - half), min(1.0, centre + half)


def rate(records, numerator, denominator):
    """(k, n) of the claims that meet the denominator and, among them, the numerator."""
    pool = [r for r in records if denominator(r)]
    return sum(1 for r in pool if numerator(r)), len(pool)


def arm_metrics(records):
    """Metrics of one arm under one condition; each rate is (k, n)."""
    supported = lambda r: r["verdict"] == "supported"
    non_true = lambda r: r["g"] != "true"
    return {
        "coverage": rate(records, lambda r: r["verdict"] != "undetermined", lambda r: True),
        "CW": rate(records, supported, non_true),
        "R": rate(records, supported, lambda r: r["g"] == "true"),
        "FC": rate(records, non_true, supported),
        "FC_false": rate(records, lambda r: r["g"] == "false", supported),
        "FC_outside": rate(records, lambda r: r["g"] == "outside_schema", supported),
        "FK": rate(records, lambda r: r["g"] == "true", lambda r: r["verdict"] == "contradicted"),
        "tokens": (sum(r.get("tokens", 0) for r in records), len(records)),
        "seconds": (sum(r.get("seconds", 0.0) for r in records), len(records)),
    }


def by_arm(records):
    """Records grouped by (arm, condition)."""
    groups = defaultdict(list)
    for r in records:
        groups[(r["arm"], r["condition"])].append(r)
    return groups


def binom_two_sided(k, n):
    """Exact two-sided binomial p-value at p = 0.5."""
    if n == 0:
        return 1.0
    tail = sum(math.comb(n, i) for i in range(0, min(k, n - k) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def mcnemar(records, arm_a, arm_b, condition):
    """Paired comparison of CW on the claims in N: counts of claims certified by only a, only b, and the exact p."""
    cells = defaultdict(dict)
    for r in records:
        if r["condition"] == condition and r["g"] != "true" and r["arm"] in (arm_a, arm_b):
            cells[claim_key(r)][r["arm"]] = r["verdict"] == "supported"
    both = [v for v in cells.values() if arm_a in v and arm_b in v]
    only_a = sum(1 for v in both if v[arm_a] and not v[arm_b])
    only_b = sum(1 for v in both if v[arm_b] and not v[arm_a])
    return {"claims": len(both), "only_a": only_a, "only_b": only_b, "p": binom_two_sided(min(only_a, only_b), only_a + only_b)}


def cluster_bootstrap_diff(records, arm_a, arm_b, condition, draws=2000, seed=20261220):
    """Percentile interval of CW(a) - CW(b), resampling tables (clusters) with replacement."""
    pool = defaultdict(list)
    for r in records:
        if r["condition"] == condition and r["g"] != "true" and r["arm"] in (arm_a, arm_b):
            pool[cluster(r)].append(r)
    names = sorted(pool)
    if not names:
        return None
    rng = random.Random(seed)

    def cw(sample, arm):
        rows = [r for r in sample if r["arm"] == arm]
        return sum(r["verdict"] == "supported" for r in rows) / len(rows) if rows else float("nan")

    diffs = []
    for _ in range(draws):
        sample = [r for name in (rng.choice(names) for _ in names) for r in pool[name]]
        d = cw(sample, arm_a) - cw(sample, arm_b)
        if not math.isnan(d):
            diffs.append(d)
    diffs.sort()
    point = cw([r for rows in pool.values() for r in rows], arm_a) - cw([r for rows in pool.values() for r in rows], arm_b)
    return {"difference": point, "low": diffs[int(0.025 * len(diffs))], "high": diffs[int(0.975 * len(diffs)) - 1], "tables": len(names)}


def risk_coverage(records):
    """Points (coverage, risk) when the k claims with the highest score are certified, and the area under the curve."""
    scored = sorted((r for r in records if r.get("score") is not None), key=lambda r: -r["score"])
    if not scored:
        return None
    points, wrong = [], 0
    for k, r in enumerate(scored, 1):
        wrong += r["g"] != "true"
        points.append((k / len(scored), wrong / k))
    area = sum((points[i][0] - (points[i - 1][0] if i else 0)) * points[i][1] for i in range(len(points)))
    return {"points": points, "aurc": area}


def clopper_pearson(k, n, alpha=0.05):
    """Exact interval of a proportion by bisection on the binomial tail; (None, None) when n is 0."""
    if n == 0:
        return None, None

    def upper_tail(p):
        return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))

    def lower_tail(p):
        return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(0, k + 1))

    def solve(fn, target, increasing):
        low, high = 0.0, 1.0
        for _ in range(60):
            mid = (low + high) / 2
            if (fn(mid) < target) == increasing:
                low = mid
            else:
                high = mid
        return (low + high) / 2

    lower = 0.0 if k == 0 else solve(upper_tail, alpha / 2, True)
    upper = 1.0 if k == n else solve(lower_tail, alpha / 2, False)
    return lower, upper


def benjamini_hochberg(pvalues, level=0.10):
    """Indices of the hypotheses rejected at false discovery rate `level`."""
    order = sorted(range(len(pvalues)), key=lambda i: pvalues[i])
    cutoff = 0
    for rank, i in enumerate(order, 1):
        if pvalues[i] <= level * rank / len(pvalues):
            cutoff = rank
    return sorted(order[:cutoff])


def holm(pvalues, level=0.05):
    """Indices of the hypotheses rejected by the Holm step-down procedure at family-wise level `level`."""
    order = sorted(range(len(pvalues)), key=lambda i: pvalues[i])
    rejected = []
    for step, i in enumerate(order):
        if pvalues[i] > level / (len(pvalues) - step):
            break
        rejected.append(i)
    return sorted(rejected)


def response_level(records):
    """Response-level false certification (B3).

    A record carries `response` (id), `verdict`, `g`, and `flag` (True when a detector marks the claim outside the
    schema). A claim that is not flagged is in-schema; a response is certified when it has at least one in-schema
    claim and all of them are supported. The rate is the share of certified responses with a claim whose g is not
    true, whether that claim is supported or flagged. Returns (k, n): responses with such a claim, certified responses.
    """
    responses = defaultdict(list)
    for r in records:
        responses[r["response"]].append(r)
    certified = [rows for rows in responses.values()
                 if any(not r["flag"] for r in rows) and all(r["verdict"] == "supported" for r in rows if not r["flag"])]
    return sum(1 for rows in certified if any(r["g"] != "true" for r in rows)), len(certified)


def detector_precision_recall(records):
    """Precision and recall of the `flag` field against g = outside_schema; each as (k, n)."""
    flagged = [r for r in records if r["flag"]]
    outside = [r for r in records if r["g"] == "outside_schema"]
    return ((sum(1 for r in flagged if r["g"] == "outside_schema"), len(flagged)),
            (sum(1 for r in outside if r["flag"]), len(outside)))


def main():
    """Print the metrics of every arm and condition."""
    with open(sys.argv[1], encoding="utf-8") as src:
        records = [json.loads(line) for line in src]
    for (arm, condition), rows in sorted(by_arm(records).items()):
        m = arm_metrics(rows)
        parts = []
        for name in ("coverage", "CW", "R", "FC", "FK"):
            k, n = m[name]
            low, high = wilson(k, n)
            parts.append(f"{name} {k}/{n}" + (f" [{low:.2f},{high:.2f}]" if n else ""))
        k, n = m["tokens"]
        print(f"{arm} {condition}: " + "; ".join(parts) + f"; tokens/claim {k / n:.0f}")


if __name__ == "__main__":
    main()
