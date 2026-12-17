"""Re-derive each gold answer with a second model that sees only the table and the question.

Usage: python3 -I crosscheck.py TABLEBENCH_JSONL CLAIMS_JSONL OUT_JSONL MODEL [--limit N]
The model writes solve(columns, rows) without the gold answer; the sandbox runs it and same() compares
the result to the gold answer. Disagreements are the first items for the human label check.
"""
import argparse
import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_claims as bc  # pylint: disable=wrong-import-position

PROMPT = """Write a Python function for a question about a table.

Table (markdown):
{table}

Question: {question}

Write solve(columns, rows). columns is a list of column names. rows is a list of rows; each row is a list
of cells. A cell that looks like a number is already an int or float; every other cell is a string. The
function returns the final answer as a number or a string. Use only the standard library.

Reply with one ```python block and nothing else."""


def main():
    """Run the cross-check and print a JSON summary."""
    parser = argparse.ArgumentParser()
    for name in ("source", "claims", "out", "model"):
        parser.add_argument(name)
    parser.add_argument("--limit", type=int, default=0)
    args = parser.parse_args()
    bc.MODEL = args.model
    bc.keep_awake()
    with open(args.claims, encoding="utf-8") as src:
        ids = [json.loads(line)["id"] for line in src][:args.limit or None]
    with open(args.source, encoding="utf-8") as src:
        questions = {q["id"]: q for q in map(json.loads, src)}
    tally = collections.Counter()
    with open(args.out, "a", encoding="utf-8") as out:
        for qid in ids:
            question = questions[qid]
            columns = question["table"]["columns"]
            rows = [[bc.typed(c) for c in r] for r in question["table"]["data"]]
            gold = str(question["answer"]).strip()
            reply = bc.ask(PROMPT.format(table=bc.markdown(columns, question["table"]["data"]),
                                         question=question["question"]))
            code = re.search(r"```python\n(.*?)```", reply, re.S)
            result, error = bc.execute(code.group(1), columns, rows) if code else (None, "bad_reply_format")
            status = error or ("agree" if bc.same(result, gold) else "disagree")
            tally[status] += 1
            out.write(json.dumps({"id": qid, "gold": gold, "result": None if result is None else str(result),
                                  "status": status}, ensure_ascii=False) + "\n")
            out.flush()
    print(json.dumps({"model": args.model, "questions": len(ids), **tally}))


if __name__ == "__main__":
    main()
