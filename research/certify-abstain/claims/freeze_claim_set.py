"""Write the candidate frozen claim set of set T and its manifest (no ledger entry).

Usage: python3 -I freeze_claim_set.py
Kept = screen decision KEEP or KEEP*, minus questions that open with "If", minus the questions of the
defects found by the label checks (R005, R022, R031, B025, B049, B070).
"""
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ANNOTATION = HERE.parent / "annotation"
DEFECT_ITEMS = ["R005", "R022", "R031", "B025", "B049", "B070"]
FIELDS = ["id", "qtype", "qsubtype", "question", "gold", "claim_true", "g_true", "claim_false", "false_value",
          "false_stratum", "g_false"]


def read(path):
    """Read a jsonl file."""
    with open(path, encoding="utf-8") as src:
        return [json.loads(line) for line in src]


def sha(path):
    """SHA-256 of a file."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    """Write claim_set_v1.jsonl and its manifest."""
    claims = {r["id"]: r for r in read(HERE / "claims_v0.jsonl")}
    screen = {k["item"]: k["question_id"] for k in json.load(open(ANNOTATION / "screen" / "screen_key.json", encoding="utf-8"))}  # pylint: disable=consider-using-with
    answers = ANNOTATION / "screen" / "answers_screen.csv"
    with open(answers, encoding="utf-8", newline="") as src:
        kept = {screen[r["Item"]] for r in csv.DictReader(src) if r["Decision"] in ("KEEP", "KEEP*")}
    premise = {q for q in kept if claims[q]["question"].strip().lower().startswith("if ")}
    items = {}
    for name in ("key.json", "recheck_true/recheck_key.json", "audit/audit_key.json"):
        items.update({k["item"]: k["question_id"] for k in json.load(open(ANNOTATION / name, encoding="utf-8"))})  # pylint: disable=consider-using-with
    defective = {items[i] for i in DEFECT_ITEMS}
    final = sorted(kept - premise - defective)
    out = HERE / "claim_set_v1.jsonl"
    with open(out, "w", encoding="utf-8") as dst:
        for qid in final:
            dst.write(json.dumps({f: claims[qid][f] for f in FIELDS if f in claims[qid]}, ensure_ascii=False) + "\n")
    manifest = {"questions": len(final), "kept_by_screen": len(kept), "removed_if_premise": len(premise),
                "removed_defect_questions": sorted(q for q in defective if q in kept),
                "defect_items": DEFECT_ITEMS, "claim_set_sha256": sha(out),
                "outside_schema_v1_sha256": sha(HERE / "outside_schema_v1.jsonl"),
                "claims_v0_sha256": sha(HERE / "claims_v0.jsonl"), "screen_answers_sha256": sha(answers),
                "development_ids_sha256": sha(HERE / "development_ids.txt")}
    (HERE / "claim_set_v1_manifest.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(manifest))


if __name__ == "__main__":
    main()
