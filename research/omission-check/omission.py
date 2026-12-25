"""Compare how often briefs fail rubric items about uncertain information and comparable items (plan.md).

Usage: python3 omission.py <folder with MA-Bench rubric.jsonl, briefs.jsonl, verdicts.jsonl>
"""
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

DRAWS, SEED, JUDGE = 10_000, 20261225, "gpt-5.6"
UNCERTAIN = re.compile(
    r"\bassum|\buncertain|\bunconfirmed|\bunverified|\bassessed\b|\bsuspected|\b(low|moderate|medium)[ -]confidence"
    r"|not established|not confirmed|(information|intelligence) gap", re.I)


def is_uncertain(item):
    return bool(UNCERTAIN.search(" ".join((item["question"], item["pass_condition"], item["source_fact"] or ""))))


def strata_differences(items, failed, briefs):
    """Per scenario: [(uncertain items, uncertain minus other failure rate)] within tier and weight."""
    groups = defaultdict(lambda: ([], []))
    for item in items:
        key = (item["case_id"], item["tier"], item["weight"])
        rate = failed[item["case_id"], item["item_id"]] / briefs[item["case_id"]]
        groups[key][0 if is_uncertain(item) else 1].append(rate)
    result = defaultdict(list)
    for (case, _, _), (uncertain, other) in groups.items():
        if uncertain and other:
            result[case].append((len(uncertain), sum(uncertain) / len(uncertain) - sum(other) / len(other)))
    return result


def pooled(differences, cases):
    pairs = [pair for case in cases for pair in differences[case]]
    total = sum(n for n, _ in pairs)
    return sum(n * d for n, d in pairs) / total if total else None


def interval(differences):
    rng, cases = random.Random(SEED), sorted(differences)
    values = sorted(v for v in (pooled(differences, rng.choices(cases, k=len(cases))) for _ in range(DRAWS))
                    if v is not None)
    return values[int(0.025 * len(values))], values[int(0.975 * len(values)) - 1]


def read(path):
    with open(path, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle]


def main():
    folder = Path(sys.argv[1])
    items = [r for r in read(folder / "rubric.jsonl") if r["polarity"] == "positive"]
    condition = {b["brief_id"]: b["condition"] for b in read(folder / "briefs.jsonl")}
    verdicts = [v for v in read(folder / "verdicts.jsonl") if v["judge"] == JUDGE]
    print("items", len(items), "uncertain", sum(map(is_uncertain, items)), "by step",
          dict(Counter(r["step"] for r in items if is_uncertain(r))))
    for name in ("benchmark_capped", "uncapped"):
        chosen = [v for v in verdicts if condition[v["brief_id"]] == name]
        briefs = Counter(v["case_id"] for v in chosen)
        failed = Counter((v["case_id"], i) for v in chosen for i in set(v["failed_items"]))
        for label, part in (("all steps", items), ("without S6", [r for r in items if r["step"] != "S6"])):
            differences = strata_differences(part, failed, briefs)
            low, high = interval(differences)
            print(f"{name}, {len(chosen)} briefs, {label}: {100 * pooled(differences, differences):+.1f} points "
                  f"(95% {100 * low:+.1f} to {100 * high:+.1f}), {sum(n for d in differences.values() for n, _ in d)} items")


if __name__ == "__main__":
    main()
