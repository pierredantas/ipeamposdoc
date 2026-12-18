"""Draw the 100-claim label check and write the blind annotation files.

Usage: python3 -I build_annotation_sample.py TABLEBENCH_JSONL OUT_DIR
Strata (planning values): 40 true claims, 20 false near-miss, 20 false far, 20 outside-schema (4 missing
column, 8 absent entity, 8 absent comparison). Held-out questions only; at most one claim per table and per
question; true claims come first from questions where the Qwen2.5-14B cross-check disagreed with the gold answer.
"""
import csv
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import outside_schema  # pylint: disable=wrong-import-position

HERE = Path(__file__).resolve().parent
SEED = 20261218
QUOTA = {"true": 40, "near_miss": 20, "far": 20, "missing_column": 4, "absent_entity": 8, "absent_comparison": 8}
LABELS = "TRUE, FALSE, NOT_IN_TABLE, UNCLEAR"


def read(path):
    """Read a jsonl file."""
    with open(path, encoding="utf-8") as src:
        return list(map(json.loads, src))


def raw_table(question):
    """Columns and raw cell text, without a repeated header row."""
    columns, data = question["table"]["columns"], question["table"]["data"]
    if data and [str(c) for c in data[0]] == [str(c) for c in columns]:
        data = data[1:]
    return columns, data


def markdown(columns, data):
    """Markdown table of the raw cells."""
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    return "\n".join(lines + ["| " + " | ".join(str(c) for c in r) + " |" for r in data])


def candidates(claims, outside, disagree, dev):
    """Candidate claims by stratum, each tagged with its question id, table hash, and text."""
    pools = {k: [] for k in QUOTA}
    for r in claims:
        if r["id"] in dev:
            continue
        pools["true"].append((r["id"], r["claim_true"], "true", r["id"] in disagree))
        if "claim_false" in r:
            pools[r["false_stratum"]].append((r["id"], r["claim_false"], "false", False))
    for o in outside:
        if o["held_out"]:
            pools[o["kind"]].append((o["question_ids"][0], o["claim"], "outside_schema", False, o["id"]))
    return pools


def main():
    """Draw the sample and write the annotation sheet, answer templates, and key."""
    source, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    claims = read(HERE / "claims_v0.jsonl")
    outside = read(HERE / "outside_schema_v0.jsonl")
    disagree = {r["id"] for r in read(HERE / "crosscheck_qwen25_14b.jsonl") if r["status"] == "disagree"}
    with open(HERE / "development_ids.txt", encoding="utf-8") as src:
        dev = {line.split("\t")[0] for line in src if not line.startswith("#")}
    questions = {q["id"]: q for q in read(source)}
    hashes = {}
    for qid, q in questions.items():
        columns, data = raw_table(q)
        hashes[qid] = outside_schema.table_hash(columns, data)
    rng = random.Random(SEED)
    pools = candidates(claims, outside, disagree, dev)
    taken_questions, taken_tables, picked = set(), set(), []
    for stratum, quota in QUOTA.items():
        pool = pools[stratum][:]
        rng.shuffle(pool)
        if stratum == "true":
            pool.sort(key=lambda c: not c[3])
        got = 0
        for item in pool:
            qid = item[0]
            if got == quota:
                break
            if qid in taken_questions or hashes[qid] in taken_tables:
                continue
            taken_questions.add(qid)
            taken_tables.add(hashes[qid])
            picked.append((stratum, item))
            got += 1
        if got < quota:
            print(f"short stratum {stratum}: {got} of {quota}", file=sys.stderr)
    rng.shuffle(picked)
    key, sheet = [], ["# Label check: read each table and decide the label of the claim\n"]
    for n, (stratum, item) in enumerate(picked, 1):
        item_id = f"A{n:03d}"
        columns, data = raw_table(questions[item[0]])
        sheet += [f"## {item_id}\n", f"**Claim:** {item[1]}\n", markdown(columns, data), ""]
        key.append({"item": item_id, "question_id": item[0], "stratum": stratum, "g": item[2],
                    "cross_check_disagreed": item[3], "outside_claim_id": item[4] if len(item) > 4 else None})
    (out_dir / "annotation_sheet.md").write_text("\n".join(sheet) + "\n", encoding="utf-8")
    (out_dir / "key.json").write_text(json.dumps(key, indent=1) + "\n", encoding="utf-8")
    for who in ("annotator_1", "annotator_2"):
        with open(out_dir / f"{who}.csv", "w", newline="", encoding="utf-8") as dst:
            writer = csv.writer(dst)
            writer.writerow(["item", "label", "complete_list", "note"])
            writer.writerows([[k["item"], "", "", ""] for k in key])
    print(json.dumps({"items": len(key), "true_from_disagreements": sum(k["cross_check_disagreed"] for k in key)}))


if __name__ == "__main__":
    main()
