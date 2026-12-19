"""Model-based schema lookup (amendment B4), scored once on held-out claims.

Usage: python3 -I schema_lookup_model.py TABLEBENCH_JSONL CLAIMS_JSONL OUTSIDE_JSONL DEV_IDS_TXT OUT_JSONL
The model sees the column names, the first three rows, and the claim (`prompts/schema_lookup_v1.txt`) and answers
missing or present. A claim answered missing is outside the schema. Held-out claims only: development questions
are skipped. Pass bar fixed in `log.md` before the run: at most 10% of in-schema claims flagged, and at least 80%
of missing_column claims flagged.
"""
import collections
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_claims as bc  # pylint: disable=wrong-import-position
import outside_schema  # pylint: disable=wrong-import-position
import smoke_arms  # pylint: disable=wrong-import-position

PROMPT = (Path(__file__).resolve().parent.parent / "prompts" / "schema_lookup_v1.txt").read_text(encoding="utf-8")
SHOWN_ROWS = 3


def ask(claim, columns, rows):
    """Return the model's one-word answer, missing or present."""
    shown = "\n".join(" | ".join(map(str, r)) for r in rows[:SHOWN_ROWS])
    reply, _ = smoke_arms.chat(PROMPT.format(columns=" | ".join(map(str, columns)), rows=shown, claim=claim))
    return "missing" if "missing" in reply.lower() else "present"


def main():
    """Run every held-out claim once and print the rates."""
    source, claims_path, outside_path, dev_path, out_path = sys.argv[1:6]
    dev = {line.split("\t")[0].strip() for line in open(dev_path, encoding="utf-8")  # pylint: disable=consider-using-with
           if line.strip() and not line.startswith("#")}
    questions = {q["id"]: q for q in map(json.loads, open(source, encoding="utf-8"))}  # pylint: disable=consider-using-with
    items = []
    for row in map(json.loads, open(claims_path, encoding="utf-8")):  # pylint: disable=consider-using-with
        if row["id"] in questions and row["id"] not in dev:
            items += [(row["id"], g, row[key]) for g, key in (("true", "claim_true"), ("false", "claim_false"))
                      if row.get(key)]
    for o in map(json.loads, open(outside_path, encoding="utf-8")):  # pylint: disable=consider-using-with
        if o["held_out"] and o["question_ids"][0] in questions:
            items.append((o["question_ids"][0], o["kind"], o["claim"]))
    bc.keep_awake()
    tally = collections.Counter()
    with open(out_path, "w", encoding="utf-8") as out:
        for qid, stratum, claim in items:
            columns, rows = outside_schema.load_table(questions[qid])
            answer = ask(claim, columns, rows)
            out.write(json.dumps({"id": qid, "stratum": stratum, "claim": claim, "answer": answer}) + "\n")
            tally[(stratum, answer)] += 1
    print(json.dumps({f"{k[0]}|{k[1]}": v for k, v in sorted(tally.items())}))


if __name__ == "__main__":
    main()
