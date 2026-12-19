"""Draw a blind sample of held-out outside-schema claims (reported, not gated).

Usage: python3 -I build_outside_check.py TABLEBENCH_JSONL OUT_DIR
Excludes every question and table already in a label-check sample. One claim per table. Items are O001 to O036 in
random order (seed 20261221): 6 missing_column, 15 absent_entity, 15 absent_comparison.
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
ANNOTATION = HERE.parent / "annotation"
SEED = 20261221
QUOTA = {"missing_column": 6, "absent_entity": 15, "absent_comparison": 15}


def main():
    """Draw the sample and write the sheet, answer templates, and key."""
    source, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    used = set()
    for name in ("key.json", "recheck_true/recheck_key.json", "audit/audit_key.json"):
        used |= {k["question_id"] for k in json.load(open(ANNOTATION / name, encoding="utf-8"))}  # pylint: disable=consider-using-with
    questions = {q["id"]: q for q in base.read(source)}
    hashes = {qid: outside_schema.table_hash(*base.raw_table(q)) for qid, q in questions.items()}
    taken_tables = {hashes[qid] for qid in used}
    rng = random.Random(SEED)
    picked = []
    for kind, quota in QUOTA.items():
        pool = [o for o in base.read(HERE / "outside_schema_v0.jsonl") if o["held_out"] and o["kind"] == kind
                and o["question_ids"][0] not in used]
        rng.shuffle(pool)
        got = 0
        for o in pool:
            qid = o["question_ids"][0]
            if got == quota:
                break
            if hashes[qid] in taken_tables:
                continue
            taken_tables.add(hashes[qid])
            picked.append((kind, o))
            got += 1
        if got < quota:
            print(f"short {kind}: {got} of {quota}", file=sys.stderr)
    rng.shuffle(picked)
    key, sheet = [], ["# Label check: read each table and decide the label of the claim\n"]
    for n, (kind, o) in enumerate(picked, 1):
        item_id = f"O{n:03d}"
        columns, data = base.raw_table(questions[o["question_ids"][0]])
        sheet += [f"## {item_id}\n", f"**Claim:** {o['claim']}\n", base.markdown(columns, data), ""]
        key.append({"item": item_id, "question_id": o["question_ids"][0], "stratum": kind, "g": "outside_schema",
                    "cross_check_disagreed": False, "outside_claim_id": o["id"]})
    (out_dir / "outside_sheet.md").write_text("\n".join(sheet) + "\n", encoding="utf-8")
    (out_dir / "outside_key.json").write_text(json.dumps(key, indent=1) + "\n", encoding="utf-8")
    for who in ("annotator_1", "annotator_2"):
        with open(out_dir / f"outside_{who}.csv", "w", newline="", encoding="utf-8") as dst:
            writer = csv.writer(dst)
            writer.writerow(["item", "label", "complete_list", "note"])
            writer.writerows([[k["item"], "", "", ""] for k in key])
    print(json.dumps({"items": len(key), "strata": {s: sum(k["stratum"] == s for k in key) for s in QUOTA}, "seed": SEED}))


if __name__ == "__main__":
    main()
