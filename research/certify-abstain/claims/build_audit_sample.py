"""Draw the blind audit of the screened claim set: 35 true and 35 false claims from questions the screen kept.

Usage: python3 -I build_audit_sample.py TABLEBENCH_JSONL SCREEN_ANSWERS_CSV OUT_DIR
Kept = decision KEEP or KEEP*. Questions already in a label-check sample are excluded. The 40 true claims and the
40 false claims come from different questions. Items are B001 to B070 in random order (seed 20261220).
"""
import csv
import hashlib
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_annotation_sample as base  # pylint: disable=wrong-import-position

HERE = Path(__file__).resolve().parent
ANNOTATION = HERE.parent / "annotation"
SEED = 20261220
QUOTA = 35


def main():
    """Draw the sample and write the sheet, answer templates, and key."""
    source, answers, out_dir = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    out_dir.mkdir(parents=True, exist_ok=True)
    screen = {k["item"]: k["question_id"] for k in json.load(open(ANNOTATION / "screen" / "screen_key.json", encoding="utf-8"))}  # pylint: disable=consider-using-with
    with open(answers, encoding="utf-8", newline="") as src:
        kept = {screen[r["Item"]] for r in csv.DictReader(src) if r["Decision"] in ("KEEP", "KEEP*")}
    used = set()
    for name in ("key.json", "recheck_true/recheck_key.json"):
        used |= {k["question_id"] for k in json.load(open(ANNOTATION / name, encoding="utf-8"))}  # pylint: disable=consider-using-with
    claims = {r["id"]: r for r in base.read(HERE / "claims_v0.jsonl")}
    questions = {q["id"]: q for q in base.read(source)}
    pool = sorted(q for q in kept - used if "claim_false" in claims[q])
    random.Random(SEED).shuffle(pool)
    if len(pool) < 2 * QUOTA:
        sys.exit(f"pool too small: {len(pool)}")
    picked = [(q, "true") for q in pool[:QUOTA]] + [(q, "false") for q in pool[QUOTA:2 * QUOTA]]
    random.Random(SEED + 1).shuffle(picked)
    key, sheet = [], ["# Label check: read each table and decide the label of the claim\n"]
    for n, (qid, kind) in enumerate(picked, 1):
        item_id = f"B{n:03d}"
        record = claims[qid]
        text = record["claim_true"] if kind == "true" else record["claim_false"]
        columns, data = base.raw_table(questions[qid])
        sheet += [f"## {item_id}\n", f"**Claim:** {text}\n", base.markdown(columns, data), ""]
        key.append({"item": item_id, "question_id": qid, "stratum": "true" if kind == "true" else record["false_stratum"],
                    "g": kind, "cross_check_disagreed": False, "outside_claim_id": None})
    (out_dir / "audit_sheet.md").write_text("\n".join(sheet) + "\n", encoding="utf-8")
    (out_dir / "audit_key.json").write_text(json.dumps(key, indent=1) + "\n", encoding="utf-8")
    for who in ("annotator_1", "annotator_2"):
        with open(out_dir / f"audit_{who}.csv", "w", newline="", encoding="utf-8") as dst:
            writer = csv.writer(dst)
            writer.writerow(["item", "label", "complete_list", "note"])
            writer.writerows([[k["item"], "", "", ""] for k in key])
    digest = hashlib.sha256(answers.read_bytes()).hexdigest()[:16]
    print(json.dumps({"kept": len(kept), "excluded_used": len(kept & used), "pool": len(pool), "items": len(key),
                      "strata": {s: sum(k["stratum"] == s for k in key) for s in {k["stratum"] for k in key}},
                      "screen_answers_sha256_prefix": digest, "seed": SEED}))


if __name__ == "__main__":
    main()
