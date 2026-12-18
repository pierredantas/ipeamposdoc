"""Draw 40 fresh true claims for the second label check, from held-out questions the cross-check agrees with.

Usage: python3 -I build_true_recheck.py TABLEBENCH_JSONL OUT_DIR
Excludes every question and table already in annotation/key.json. Items are R001 to R040.
"""
import csv
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_annotation_sample as base  # pylint: disable=wrong-import-position
import outside_schema  # pylint: disable=wrong-import-position

HERE = Path(__file__).resolve().parent
SEED = 20261219
QUOTA = 40


def main():
    """Draw the sample and write the sheet, answer templates, and key."""
    source, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    claims = base.read(HERE / "claims_v0.jsonl")
    status = {r["id"]: r["status"] for r in base.read(HERE / "crosscheck_qwen25_14b.jsonl")}
    with open(HERE / "development_ids.txt", encoding="utf-8") as src:
        dev = {line.split("\t")[0] for line in src if not line.startswith("#")}
    used = {k["question_id"] for k in json.load(open(HERE.parent / "annotation" / "key.json", encoding="utf-8"))}  # pylint: disable=consider-using-with
    questions = {q["id"]: q for q in base.read(source)}
    hashes = {qid: outside_schema.table_hash(*base.raw_table(q)) for qid, q in questions.items()}
    taken_tables = {hashes[qid] for qid in used}
    pool = [r for r in claims if r["id"] not in dev and r["id"] not in used and status[r["id"]] == "agree"]
    random.Random(SEED).shuffle(pool)
    picked = []
    for r in pool:
        if len(picked) == QUOTA:
            break
        if hashes[r["id"]] in taken_tables:
            continue
        taken_tables.add(hashes[r["id"]])
        picked.append(r)
    key, sheet = [], ["# Label check: read each table and decide the label of the claim\n"]
    for n, r in enumerate(picked, 1):
        item_id = f"R{n:03d}"
        columns, data = base.raw_table(questions[r["id"]])
        sheet += [f"## {item_id}\n", f"**Claim:** {r['claim_true']}\n", base.markdown(columns, data), ""]
        key.append({"item": item_id, "question_id": r["id"], "stratum": "true", "g": "true",
                    "cross_check_disagreed": False, "outside_claim_id": None})
    (out_dir / "recheck_sheet.md").write_text("\n".join(sheet) + "\n", encoding="utf-8")
    (out_dir / "recheck_key.json").write_text(json.dumps(key, indent=1) + "\n", encoding="utf-8")
    for who in ("annotator_1", "annotator_2"):
        with open(out_dir / f"recheck_{who}.csv", "w", newline="", encoding="utf-8") as dst:
            writer = csv.writer(dst)
            writer.writerow(["item", "label", "complete_list", "note"])
            writer.writerows([[k["item"], "", "", ""] for k in key])
    print(json.dumps({"items": len(key), "pool": len(pool), "seed": SEED}))


if __name__ == "__main__":
    main()
