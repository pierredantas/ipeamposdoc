"""Apply the frozen analysis and decision rule to the plain-question labels.

Usage: python3 analyze.py
"""
import random
from collections import Counter
from itertools import combinations

from label import LABELS, LEFT_OUT, read

LABELERS = ("opus", "sonnet", "gemma")
DRAWS, SEED = 10_000, 20261224
MIN_RATE, MIN_KAPPA, MIN_USED = 0.10, 0.60, 80


def majority(votes):
    """The label given by at least two labelers, or 'unresolved'."""
    label, count = Counter(v for v in votes if v).most_common(1)[0] if any(votes) else (None, 0)
    return label if count >= 2 else "unresolved"


def rate(rows):
    counts = Counter(r["final"] for r in rows)
    used = counts["fact"] + counts["uncertain"]
    return counts["fact"] / used if used else None


def kappa(pairs):
    pairs = [(a, b) for a, b in pairs if a and b]
    if not pairs:
        return None
    observed = sum(a == b for a, b in pairs) / len(pairs)
    expected = sum(sum(a == x for a, _ in pairs) * sum(b == x for _, b in pairs) for x in LABELS) / len(pairs) ** 2
    return (observed - expected) / (1 - expected) if expected < 1 else None


def mean_kappa(rows):
    values = [kappa([(r[a], r[b]) for r in rows]) for a, b in combinations(LABELERS, 2)]
    return None if None in values else sum(values) / len(values)


def cue_difference(rows):
    rates = [rate([r for r in rows if r["cue_type"] == cue]) for cue in ("explicit", "soft")]
    return None if None in rates else rates[0] - rates[1]


def interval(rows, measure):
    """95% percentile bootstrap over scenarios."""
    rng = random.Random(SEED)
    cases = sorted({r["case_id"] for r in rows})
    by_case = {c: [r for r in rows if r["case_id"] == c] for c in cases}
    values = []
    for _ in range(DRAWS):
        value = measure([r for c in rng.choices(cases, k=len(cases)) for r in by_case[c]])
        if value is not None:
            values.append(value)
    values.sort()
    return values[int(0.025 * len(values))], values[int(0.975 * len(values)) - 1]


def decision(used, value, agreement):
    if used < MIN_USED:
        return "inconclusive"
    return "continue" if value >= MIN_RATE and agreement >= MIN_KAPPA else "stop"


def load():
    statements = {s["statement_id"]: s for s in read("statements_valid.jsonl")}
    votes = {name: {r["pair_id"]: r for r in read(f"labels_plain_{name}.jsonl")} for name in LABELERS}
    rows = []
    for pair in read("pairs.jsonl"):
        if pair["statement_id"] in LEFT_OUT:
            continue
        statement = statements[pair["statement_id"]]
        row = {**pair, "case_id": statement["case_id"], "cue_type": statement["cue_type"], "cue": statement["cue"]}
        row.update({name: votes[name].get(pair["pair_id"], {}).get("label") for name in LABELERS})
        rows.append({**row, "final": majority([row[name] for name in LABELERS])})
    return rows, votes


def show(title, rows, measure):
    value = measure(rows)
    low, high = interval(rows, measure)
    print(f"{title}: {value:.3f} (95% {low:.3f} to {high:.3f})")
    return value


def main():
    rows, votes = load()
    print("no label:", [(r["pair_id"], n) for r in rows for n in LABELERS if r[n] is None])
    counts = Counter(r["final"] for r in rows)
    print(len(rows), "pairs", dict(counts))
    for name in LABELERS:
        retried = [r for r in votes[name].values() if len(r["attempts"]) > 1]
        print(name, dict(Counter(r[name] for r in rows)), "retried", len(retried))
    for a, b in combinations(LABELERS, 2):
        print("kappa", a, b, round(kappa([(r[a], r[b]) for r in rows]), 3))
    value = show("hardening rate", rows, rate)
    agreement = show("mean kappa", rows, mean_kappa)
    show("H2, explicit minus soft", rows, cue_difference)
    for cue in ("explicit", "soft"):
        part = [r for r in rows if r["cue_type"] == cue]
        print("  ", cue, dict(Counter(r["final"] for r in part)), rate(part))
    others = [r for r in rows if not r["model"].startswith(("Claude", "Gemma"))]
    print("without Claude and Gemma briefs:", len(others), "pairs, rate", rate(others), "kappa", mean_kappa(others))
    print("decision:", decision(counts["fact"] + counts["uncertain"], value, agreement))


if __name__ == "__main__":
    main()
