"""Draw a random calibration sample of included records for the classification codebook (protocol v12, item 9).

Usage from slr/: python3 scripts/draw_calibration.py <seed> <n> <prefix>
Included = records whose resolved title and abstract decision leaves them in the map (outcome pending_retrieval).
Writes <prefix>_ids.csv (ids, tracked) and handoff/<prefix>_set.csv (abstracts, gitignored).
"""
import csv
import os
import random
import sys

sys.path.insert(0, os.path.expanduser("~/.claude/skills/slr/scripts"))
import flow_counts as fc  # noqa: E402

csv.field_size_limit(sys.maxsize)
seed, n, prefix = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
rows = list(csv.DictReader(open("screening.csv", encoding="utf-8")))
records = list(csv.DictReader(open("records.csv", encoding="utf-8")))
final, _ = fc.resolve(rows, [])
screened = {s: True for s in {r["stream"] for r in records}}
included = sorted(r["id"] for r in records if fc.classify(r, final, screened)[0] == "pending_retrieval")
chosen = sorted(random.Random(seed).sample(included, n))
text = {}
for path in ("screening_input.csv", "citation_input.csv"):
    for r in csv.DictReader(open(path, encoding="utf-8")):
        text.setdefault(r["id"], r)
by_id = {r["id"]: r for r in records}
missing = [i for i in chosen if i not in text]
for i in missing:
    text[i] = {**by_id[i], "abstract": "[no abstract]"}
if missing:
    print(f"{len(missing)} records are absent from the screening inputs; they keep title, year and venue with abstract '[no abstract]'")
with open(f"{prefix}_ids.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["id"])
    w.writerows([[i] for i in chosen])
with open(f"handoff/{prefix}_set.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["id", "year", "venue", "title", "abstract"], lineterminator="\n")
    w.writeheader()
    w.writerows({k: text[i][k] for k in w.fieldnames} for i in chosen)
print(f"drew {n} of {len(included)} included records with seed {seed}")
