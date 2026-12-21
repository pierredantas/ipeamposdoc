"""Score the human audit of verdicts (amendment B10), standard library only.

Usage: python3 -I score_verdict_audit.py KEY_JSON ANSWERS_A ANSWERS_B ANSWERS_C
Rules fixed before the files were read for results:
- The human label of a claim is the majority of the three annotators (the third settles a disagreement of the first
  two); a claim with three different labels is unresolved and left out of the comparisons.
- Kappa is Cohen's kappa; the prevalence-adjusted kappa is (k * p_o - 1) / (k - 1) for k categories.
- B10 stop rule: kappa between annotators a and b below 0.60 stops the audit and triggers an amendment.
- A claim agrees with its study label g strictly when TRUE matches true, FALSE matches false and NOT_IN_TABLE matches
  outside_schema, and agrees on being non-true when g is false or outside_schema and the label is FALSE or NOT_IN_TABLE.
"""
import csv
import itertools
import json
import sys
from collections import Counter, defaultdict

LABELS = ("TRUE", "FALSE", "NOT_IN_TABLE", "UNCLEAR")
STRICT = {"true": "TRUE", "false": "FALSE", "outside_schema": "NOT_IN_TABLE"}
NON_TRUE = ("FALSE", "NOT_IN_TABLE")


def read_answers(path):
    """Label per item from an exported answer file."""
    with open(path, encoding="utf-8") as src:
        return {r["item"]: r["label"].strip() for r in csv.DictReader(src)}


def kappa(first, second, categories):
    """Cohen's kappa, percent agreement and prevalence-adjusted kappa of two label lists."""
    n = len(first)
    observed = sum(a == b for a, b in zip(first, second)) / n
    expected = sum((first.count(c) / n) * (second.count(c) / n) for c in categories)
    value = (observed - expected) / (1 - expected) if expected < 1 else float("nan")
    k = len(categories)
    return {"n": n, "agreement": observed, "kappa": value, "pabak": (k * observed - 1) / (k - 1)}


def collapse(label):
    """TRUE against everything else."""
    return "TRUE" if label == "TRUE" else "NOT_TRUE"


def majority(labels):
    """The label at least two annotators gave, else None."""
    top, count = Counter(labels).most_common(1)[0]
    return top if count >= 2 else None


def pair_table(answers, items):
    """Agreement statistics for each pair of annotators, on four labels and on TRUE against the rest."""
    rows = []
    for x, y in itertools.combinations(sorted(answers), 2):
        a, b = [answers[x][i] for i in items], [answers[y][i] for i in items]
        full, two = kappa(a, b, LABELS), kappa([collapse(v) for v in a], [collapse(v) for v in b], ("TRUE", "NOT_TRUE"))
        rows.append({"pair": f"{x}{y}", "n": full["n"], "agreement": full["agreement"], "kappa": full["kappa"],
                     "pabak": full["pabak"], "kappa_true_vs_rest": two["kappa"], "agreement_true_vs_rest": two["agreement"]})
    return rows


def consensus(answers, items):
    """Majority label of each item, None when unresolved."""
    return {i: majority([answers[x][i] for x in sorted(answers)]) for i in items}


def study_agreement(key, human):
    """Counts of the human label against g, with strict and non-true agreement."""
    table, strict, non_true, total = Counter(), 0, 0, 0
    for row in key:
        label = human[row["item"]]
        if label is None:
            continue
        total += 1
        table[(row["g"], label)] += 1
        strict += STRICT[row["g"]] == label
        non_true += (row["g"] == "true") == (label == "TRUE") if label != "UNCLEAR" else 0
    return {"counts": table, "strict": strict, "non_true_agree": non_true, "resolved": total}


def arm_table(key, human):
    """Per arm: sampled verdicts, certifications, and CW and R on the sample by g and by the human label."""
    stats = defaultdict(Counter)
    for row in key:
        label = human[row["item"]]
        for v in row["verdicts"]:
            s = stats[v["arm"]]
            s["verdicts"] += 1
            if label is None:
                s["unresolved"] += 1
                continue
            human_non_true = label in NON_TRUE
            s["supported"] += v["verdict"] == "supported"
            s["g_non_true"] += row["g"] != "true"
            s["g_non_true_supported"] += row["g"] != "true" and v["verdict"] == "supported"
            s["g_true"] += row["g"] == "true"
            s["g_true_supported"] += row["g"] == "true" and v["verdict"] == "supported"
            s["h_non_true"] += human_non_true
            s["h_non_true_supported"] += human_non_true and v["verdict"] == "supported"
            s["h_true"] += label == "TRUE"
            s["h_true_supported"] += label == "TRUE" and v["verdict"] == "supported"
            s["differ"] += (row["g"] != "true") != human_non_true if label != "UNCLEAR" else 0
    return stats


def show(title, rows):
    """Print dicts as a table."""
    print(f"\n## {title}")
    cols = list(rows[0])
    print("| " + " | ".join(cols) + " |\n|" + "---|" * len(cols))
    for r in rows:
        print("| " + " | ".join(f"{r[c]:.3f}" if isinstance(r[c], float) else str(r[c]) for c in cols) + " |")


def main():
    """Print the audit tables and the B10 stop rule."""
    with open(sys.argv[1], encoding="utf-8") as src:
        key = json.load(src)
    answers = {name: read_answers(path) for name, path in zip("abc", sys.argv[2:5])}
    items = [row["item"] for row in key]
    for name, rows in answers.items():
        assert set(rows) == set(items), f"annotator {name} does not cover the key"
    pairs = pair_table(answers, items)
    show("annotator agreement", pairs)
    ab = next(p for p in pairs if p["pair"] == "ab")
    print(f"\n## B10 stop rule: kappa(a,b) = {ab['kappa']:.3f}; " + ("below 0.60, the audit stops and an amendment is due" if ab["kappa"] < 0.60 else "at or above 0.60"))
    human = consensus(answers, items)
    print("\n## consensus labels", dict(Counter(human.values())))
    result = study_agreement(key, human)
    print(f"\n## human label against g: resolved {result['resolved']} of {len(items)}; strict agreement {result['strict']}; "
          f"agreement on non-true {result['non_true_agree']}")
    show("g by consensus label", [{"g": g, **{lab: result["counts"][(g, lab)] for lab in LABELS}} for g in STRICT])
    stats = arm_table(key, human)
    rows = [{"arm": arm, **{k: s[k] for k in ("verdicts", "unresolved", "supported", "g_non_true", "g_non_true_supported",
                                               "h_non_true", "h_non_true_supported", "g_true", "g_true_supported",
                                               "h_true", "h_true_supported", "differ")}} for arm, s in sorted(stats.items())]
    show("arms on the sample (counts)", rows)


if __name__ == "__main__":
    main()
