"""Count tables for the mapping study (protocol v14, items 10a, 10b, 13a to 13f, 14).

Usage from slr/: python3 scripts/map_tables.py
Reads classification.csv, records.csv, included_studies.csv, screening_input.csv, citation_input.csv, second_screen_ids.csv.
Writes tables/*.csv. The unit is the study: a study takes the union of the values of its reports for a multi-valued
field, and for a single-valued field the first report that is not not_reported or unclear (metric plus mitigation
across reports gives both; text_only plus multimodal gives both).
"""
import csv
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(__file__))
from codebook_values import MULTI, SINGLE  # noqa: E402

csv.field_size_limit(sys.maxsize)
FIELDS = {**SINGLE, **MULTI}
rec = {r["id"]: r for r in csv.DictReader(open("records.csv", encoding="utf-8"))}
cls = {r["id"]: r for r in csv.DictReader(open("classification.csv", encoding="utf-8"))}
study_reports = {r["study_id"]: r["report_ids"].split(";") for r in csv.DictReader(open("included_studies.csv", encoding="utf-8"))}
stratum = {}
for path in ("screening_input.csv", "citation_input.csv"):
    for r in csv.DictReader(open(path, encoding="utf-8")):
        stratum.setdefault(r["id"], r["stratum"])
second = {r["id"] for r in csv.DictReader(open("second_screen_ids.csv", encoding="utf-8"))}

WEAK = {"not_reported", "unclear"}
PREPRINT = re.compile(r"arxiv|ssrn|preprint|biorxiv|researchsquare|openreview", re.I)
WORKSHOP = re.compile(r"workshop", re.I)
CONFERENCE = re.compile(r"conference|proceedings|symposium|congress|EMNLP|\bACL\b|NAACL|COLING|NeurIPS|Neural Information|ICML|ICLR|AAAI|IJCAI|CVPR|ICCV|ECCV|SIGIR|KDD|WWW|Lecture Notes|Machine Learning Research|\bCHI\b|ICASSP|Interspeech", re.I)


def source_type(r):
    text = f"{r['venue']} {r['source']}"
    if PREPRINT.search(text):
        return "preprint"
    if WORKSHOP.search(text):
        return "workshop"
    if CONFERENCE.search(text):
        return "conference"
    return "journal" if r["venue"].strip() else "unknown"


def merge_single(field, values):
    strong = [v for v in values if v not in WEAK]
    if field == "contribution_type" and {"metric", "mitigation"} <= set(strong):
        return "both"
    if field == "modality" and {"text_only", "multimodal"} <= set(strong):
        return "both"
    if strong:
        return strong[0]
    return "unclear" if "unclear" in values else "not_reported"


studies = {}
for sid, reports in study_reports.items():
    rows = [cls[i] for i in reports if i in cls]
    if not rows:
        studies[sid] = None
        continue
    entry = {}
    for f in SINGLE:
        entry[f] = {merge_single(f, [r[f] for r in rows])}
    for f in MULTI:
        vals = set().union(*[set(r[f].split("|")) for r in rows])
        vals = vals - WEAK if vals - WEAK else vals
        entry[f] = vals
    first = rec[reports[0]]
    entry["_year"] = first["year"]
    entry["_type"] = source_type(first)
    entry["_second"] = all(i in second for i in reports)
    entry["_T"] = any(stratum.get(i) == "T" for i in reports)
    entry["_source"] = sorted({rec[i]["source"] for i in reports})
    studies[sid] = entry

classified = {s: e for s, e in studies.items() if e}
os.makedirs("tables", exist_ok=True)
print(f"studies {len(studies)}, classified {len(classified)}, unclassified {len(studies) - len(classified)}")


def write(name, header, rows):
    with open(f"tables/{name}.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


variants = {
    "all": lambda e, f: True,
    "without_1480": lambda e, f: not e["_second"],
    "without_unclear": lambda e, f: "unclear" not in e[f],
    "stratum_T": lambda e, f: e["_T"],
}
for f, allowed in FIELDS.items():
    rows = []
    for v in allowed:
        rows.append([v] + [sum(1 for e in classified.values() if test(e, f) and v in e[f]) for test in variants.values()])
    rows.append(["studies in variant"] + [sum(1 for e in classified.values() if test(e, f)) for test in variants.values()])
    write(f"field_{f}", ["value", *variants], rows)

years = sorted({e["_year"] for e in classified.values()})
types = ["journal", "conference", "workshop", "preprint", "unknown"]
write("by_year", ["year", "studies", *types], [[y, sum(1 for e in classified.values() if e["_year"] == y),
      *[sum(1 for e in classified.values() if e["_year"] == y and e["_type"] == t) for t in types]] for y in years])

mit = [v for v in MULTI["mitigation_family"]]
met = [v for v in MULTI["metric_group"]]
write("matrix_mitigation_by_metric", ["mitigation_family", *met], [[m] + [sum(1 for e in classified.values() if m in e["mitigation_family"] and g in e["metric_group"]) for g in met] for m in mit])

for f in ("contribution_type", "mitigation_family", "metric_group", "task_type"):
    rows = []
    for v in FIELDS[f]:
        early = sum(1 for e in classified.values() if v in e[f] and int(e["_year"]) < 2023)
        late = sum(1 for e in classified.values() if v in e[f] and int(e["_year"]) >= 2023)
        rows.append([v, early, late])
    write(f"split_year_{f}", ["value", "before_2023", "from_2023"], rows)
    types_rows = [[v] + [sum(1 for e in classified.values() if v in e[f] and e["_type"] == t) for t in types] for v in FIELDS[f]]
    write(f"split_type_{f}", ["value", *types], types_rows)

for f in ("contribution_type", "mitigation_family"):
    tasks = list(MULTI["task_type"])
    write(f"split_task_{f}", ["value", *tasks], [[v] + [sum(1 for e in classified.values() if v in e[f] and t in e["task_type"]) for t in tasks] for v in FIELDS[f]])

n = len(classified)
src = Counter(s for e in classified.values() for s in e["_source"])
write("reporting_coverage", ["measure", "studies", "share"],
      [["preprint only (venue or source is a preprint server)", sum(1 for e in classified.values() if e["_type"] == "preprint"), round(sum(1 for e in classified.values() if e["_type"] == "preprint") / n, 4)]]
      + [[f"source {s}", k, round(k / n, 4)] for s, k in src.most_common()])
print({t: sum(1 for e in classified.values() if e["_type"] == t) for t in types})
