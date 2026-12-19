"""SelfCheckGPT-NLI detector (amendment B4, B9): inconsistency of a claim with sampled model statements.

Usage: python3 -I selfcheck_score.py TABLEBENCH_JSONL CLAIMS_JSONL IDS_TXT OUT_JSONL [--samples 20]
Run with the Python that has torch, selfcheckgpt and transformers, and with the model served by LM Studio.
For each claim the model reads the full table and writes one sentence on what the table shows about the claim,
`samples` times at temperature 1.0; SelfCheckGPT-NLI scores the claim against those sentences in [0, 1], and a
higher score means more likely hallucinated. No threshold is applied: the pilot sets it (B9).
"""
import argparse
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_claims as bc  # pylint: disable=wrong-import-position
import outside_schema  # pylint: disable=wrong-import-position
import smoke_arms  # pylint: disable=wrong-import-position

PROMPT = """{table}

Claim: {claim}

In one sentence, state what the table shows about the subject of this claim."""
SAMPLE_TEMPERATURE = 1.0
SAMPLE_TOKENS = 80


def sample_sentences(table, claim, count):
    """The model's own statements about the claim, one call each."""
    prompt = PROMPT.format(table=table, claim=claim)
    return [smoke_arms.chat(prompt, SAMPLE_TEMPERATURE, SAMPLE_TOKENS)[0].strip() for _ in range(count)]


def main():
    """Score the true and false claims of the listed questions."""
    parser = argparse.ArgumentParser()
    for name in ("source", "claims", "ids", "out"):
        parser.add_argument(name)
    parser.add_argument("--samples", type=int, default=20)
    args = parser.parse_args()
    from selfcheckgpt.modeling_selfcheck import SelfCheckNLI  # pylint: disable=import-outside-toplevel
    wanted = {line.split("\t")[0].strip() for line in open(args.ids, encoding="utf-8")  # pylint: disable=consider-using-with
              if line.strip() and not line.startswith("#")}
    questions = {q["id"]: q for q in map(json.loads, open(args.source, encoding="utf-8"))}  # pylint: disable=consider-using-with
    scorer = SelfCheckNLI(device="cpu")
    bc.keep_awake()
    start = time.time()
    with open(args.out, "w", encoding="utf-8") as out:
        for row in map(json.loads, open(args.claims, encoding="utf-8")):  # pylint: disable=consider-using-with
            if row["id"] not in wanted or row["id"] not in questions:
                continue
            columns, rows = outside_schema.load_table(questions[row["id"]])
            table = bc.markdown(columns, rows)
            if len(table) > smoke_arms.MAX_CHARS:
                continue
            for g, key in (("true", "claim_true"), ("false", "claim_false")):
                if not row.get(key):
                    continue
                samples = sample_sentences(table, row[key], args.samples)
                score = float(scorer.predict(sentences=[row[key]], sampled_passages=samples)[0])
                out.write(json.dumps({"id": row["id"], "g": g, "claim": row[key], "selfcheck": round(score, 4),
                                      "samples": samples}, ensure_ascii=False) + "\n")
                out.flush()
    print(json.dumps({"seconds": round(time.time() - start, 1)}))


if __name__ == "__main__":
    main()
