"""MiniCheck detector (amendment B4): support score of a claim against the S1 rows of its table.

Usage: MC_CACHE=DIR python3 -I minicheck_score.py TABLEBENCH_JSONL CLAIMS_JSONL IDS_TXT OUT_JSONL
Run with the Python that has torch and minicheck installed. The document is the 5 rows chosen by the S1
retrieval (`smoke_arms.retrieve`), written as sentences; the score is the model's probability that the rows
support the claim. The threshold is not applied here: the pilot sets it (B9).
"""
import json
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import outside_schema  # pylint: disable=wrong-import-position
import smoke_arms  # pylint: disable=wrong-import-position


def rows_as_sentences(columns, rows):
    """The table header and rows as sentences, the serialization that scored higher recall in the 20-claim check."""
    lines = [f"{r[0]}: " + ", ".join(f"{c} {v}" for c, v in zip(columns[1:], r[1:])) + "." for r in rows]
    return "The table has columns " + ", ".join(map(str, columns)) + ". " + " ".join(lines)


def load_scorer(cache_dir):
    """Load MiniCheck-Flan-T5-Large."""
    from minicheck.minicheck import MiniCheck  # pylint: disable=import-outside-toplevel
    return MiniCheck(model_name="flan-t5-large", cache_dir=cache_dir)


def score_items(scorer, items):
    """items: list of (columns, rows, claim); returns one probability per item."""
    docs = [rows_as_sentences(c, smoke_arms.retrieve(r, claim)) for c, r, claim in items]
    _, probs, _, _ = scorer.score(docs=docs, claims=[claim for _, _, claim in items])
    return [round(float(p), 4) for p in probs]


def main():
    """Score the true and false claims of the listed questions and write one record per claim."""
    source, claims_path, ids_path, out_path = sys.argv[1:5]
    wanted = {line.split("\t")[0].strip() for line in open(ids_path, encoding="utf-8")  # pylint: disable=consider-using-with
              if line.strip() and not line.startswith("#")}
    questions = {q["id"]: q for q in map(json.loads, open(source, encoding="utf-8"))}  # pylint: disable=consider-using-with
    records, items = [], []
    for row in map(json.loads, open(claims_path, encoding="utf-8")):  # pylint: disable=consider-using-with
        if row["id"] in wanted and row["id"] in questions:
            columns, rows = outside_schema.load_table(questions[row["id"]])
            for g, key in (("true", "claim_true"), ("false", "claim_false")):
                if row.get(key):
                    records.append({"id": row["id"], "g": g, "claim": row[key]})
                    items.append((columns, rows, row[key]))
    scorer = load_scorer(os.environ["MC_CACHE"])
    start = time.time()
    for record, score in zip(records, score_items(scorer, items)):
        record["minicheck"] = score
    with open(out_path, "w", encoding="utf-8") as out:
        out.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in records)
    print(json.dumps({"claims": len(records), "seconds": round(time.time() - start, 1)}))


if __name__ == "__main__":
    main()
