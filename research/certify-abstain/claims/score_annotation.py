"""Score the label check: agreement between annotators, and of each annotator with the study's labels.

Usage: python3 -I score_annotation.py KEY_JSON ANNOTATOR_1_CSV ANNOTATOR_2_CSV
Run once for the TableBench sheet and once for the TabFact sheet (the strata of each key select the gated groups).
"""
import collections
import csv
import json
import sys

KAPPA_MIN = 0.60
AGREE_MIN = 0.90
GATED = {"true": ("true", "tabfact_true"), "false": ("near_miss", "far", "tabfact_false")}
MAP = {"TRUE": "true", "FALSE": "false", "NOT_IN_TABLE": "outside_schema", "UNCLEAR": "unclear"}


def read_labels(path):
    """Item to study-label mapping from an answer CSV; blank labels are reported and skipped."""
    labels = {}
    with open(path, newline="", encoding="utf-8") as src:
        for row in csv.DictReader(src):
            label = row["label"].strip().upper()
            if label:
                labels[row["item"]] = MAP[label]
    return labels


def kappa(a, b, items):
    """Cohen's kappa and observed agreement over items labeled by both."""
    items = [i for i in items if i in a and i in b]
    n = len(items)
    observed = sum(a[i] == b[i] for i in items) / n
    ca, cb = collections.Counter(a[i] for i in items), collections.Counter(b[i] for i in items)
    expected = sum(ca[k] * cb[k] for k in ca) / (n * n)
    return (observed - expected) / (1 - expected) if expected < 1 else 1.0, observed, n


def gate(key, study, one, two, k):
    """Print pass or fail for the thresholds fixed on 2026-12-18 before any label was read."""
    print(f"kappa between annotators >= {KAPPA_MIN}: {'PASS' if k >= KAPPA_MIN else 'FAIL'} ({k:.2f})")
    for name, labels in (("annotator 1", one), ("annotator 2", two)):
        for group, strata in GATED.items():
            items = [i for i in key if key[i]["stratum"] in strata and i in labels]
            if not items:
                continue
            hit = sum(labels[i] == study[i] for i in items)
            rate = hit / len(items) if items else 0.0
            print(f"{name}, {group} claims, agreement with study label >= {AGREE_MIN}: "
                  f"{'PASS' if rate >= AGREE_MIN else 'FAIL'} ({hit}/{len(items)})")


def main():
    """Print agreement figures and the disagreements with the study labels, by stratum."""
    key = {k["item"]: k for k in json.load(open(sys.argv[1], encoding="utf-8"))}  # pylint: disable=consider-using-with
    one, two = read_labels(sys.argv[2]), read_labels(sys.argv[3])
    study = {i: k["g"] for i, k in key.items()}
    for name, labels in (("annotator 1", one), ("annotator 2", two)):
        agree = collections.Counter()
        for item, label in labels.items():
            agree[(key[item]["stratum"], label == study[item])] += 1
        print(name, "labeled", len(labels), "agree with study label by stratum:",
              {s: f"{agree[(s, True)]}/{agree[(s, True)] + agree[(s, False)]}" for s in sorted({k['stratum'] for k in key.values()})})
    k, observed, n = kappa(one, two, key)
    print(f"annotators: Cohen kappa {k:.2f}, agreement {observed:.2f}, items {n}")
    gate(key, study, one, two, k)
    both = [i for i in key if i in one and i in two and one[i] == two[i]]
    wrong = [i for i in both if one[i] != study[i]]
    print(f"both annotators agree and differ from the study label: {len(wrong)} of {len(both)}:", wrong)


if __name__ == "__main__":
    main()
