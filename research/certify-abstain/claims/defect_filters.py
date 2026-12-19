"""Draft claim filters from the defect types seen in the label checks. Read-only: prints counts and flags.

Usage: python3 -I defect_filters.py TABLEBENCH_JSONL
Each filter flags a claim for review; nothing is dropped here.
"""
import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal, InvalidOperation
from pathlib import Path

HERE = Path(__file__).resolve().parent
SUMMARY_KEY = re.compile(r"^(total|totals|overall|all|sum|average|mean|grand total|world|national)\b|\btotal$", re.I)
KNOWN = {"A018": "ties in top N", "A083": "total vs average", "A094": "sign of change", "B049": "premise dropped", "B070": "premise dropped", "A061": "gold error",
         "A076": "gold error", "A093": "gold error", "R005": "summary row", "R018": "rounding, summary row",
         "R022": "measure not in a column", "R031": "non-unique team"}


def read(path):
    """Read a jsonl file."""
    with open(path, encoding="utf-8") as src:
        return [json.loads(line) for line in src]


def decimals(text):
    """Number of decimals of a numeric string, or None."""
    return len(text.split(".")[1]) if re.fullmatch(r"-?\d+\.\d+", text.strip()) else None


def rounding(claim):
    """True when the executed value does not round half up to the gold text at its precision."""
    places = decimals(str(claim["gold"]))
    if places is None:
        return False
    try:
        value = Decimal(str(claim["executed"]))
    except InvalidOperation:
        return False
    return str(value.quantize(Decimal(1).scaleb(-places), ROUND_HALF_UP)) != str(claim["gold"]).strip()


def total_and_average(claim):
    """The question asks for both a total and an average."""
    text = claim["question"].lower()
    return "total" in text and ("average" in text or "mean" in text)


def top_n(claim):
    """The question asks for the top N of a ranked list, where ties can change the set."""
    return re.search(r"\btop \d+\b", claim["question"].lower()) is not None


def if_premise(claim):
    """The question opens with "If" and states a premise that the claim sentence may drop."""
    return claim["question"].strip().lower().startswith("if ")


def derived_measure(claim, columns):
    """The question uses a per-unit measure that no header names and the question does not define."""
    text = claim["question"].lower()
    if "calculated as" in text or "is defined as" in text:
        return False
    match = re.search(r"per (capita|square|unit|cap)\b", text)
    return bool(match) and not any(match.group(0) in str(c).lower() for c in columns)


def summary_row(table):
    """A first-column key that names a total or summary row."""
    return any(SUMMARY_KEY.search(str(row[0]).strip()) for row in table["data"] if row)


def main():
    """Count flags over the claim set and show which known defects each filter catches."""
    questions = {q["id"]: q for q in read(sys.argv[1])}
    claims = read(HERE / "claims_v0.jsonl")
    key = {k["item"]: k["question_id"] for name in ("annotation/key.json", "annotation/recheck_true/recheck_key.json", "annotation/audit/audit_key.json")
           for k in json.load(open(HERE.parent / name, encoding="utf-8"))}  # pylint: disable=consider-using-with
    filters = {"rounding": lambda c, q: rounding(c), "total_and_average": lambda c, q: total_and_average(c),
               "top_n": lambda c, q: top_n(c), "if_premise": lambda c, q: if_premise(c),
               "derived_measure": lambda c, q: derived_measure(c, q["table"]["columns"]),
               "summary_row": lambda c, q: summary_row(q["table"])}
    flags = {c["id"]: [n for n, f in filters.items() if f(c, questions[c["id"]])] for c in claims}
    print("claims", len(claims), {n: sum(n in v for v in flags.values()) for n in filters},
          "any", sum(bool(v) for v in flags.values()))
    for item, why in KNOWN.items():
        print(item, why, "->", flags.get(key[item], "?"))


if __name__ == "__main__":
    main()
