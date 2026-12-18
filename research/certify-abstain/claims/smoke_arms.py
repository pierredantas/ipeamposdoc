"""Smoke test of arms S0, S1 and S4 on a few questions (harness check, not the G4 pilot).

Usage: python3 -I smoke_arms.py TABLEBENCH_JSONL CLAIMS_JSONL OUT_JSONL [--n 10] [--seed 4] [--rounds 2]
Each arm gets the table (or retrieved rows) and one authored claim and returns supported, contradicted,
or undetermined (amendment draft B1). S1 and S4 also run on a corrupted fact base (C1).
"""
import argparse
import collections
import json
import random
import re
import sys
import time
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_claims as bc  # pylint: disable=wrong-import-position
import feasibility_translate as ft  # pylint: disable=wrong-import-position

PROMPT_V = """You check one claim against a table.

{table}

Claim: {claim}

Answer with exactly one word: supported if the table shows the claim is true, contradicted if the table shows \
it is false, undetermined if the table does not settle it."""
RETRIEVED = 5
MAX_CHARS = 20000
VERDICTS = ("supported", "contradicted", "undetermined")
ARGS = None


def chat(prompt):
    """One local model call; return reply text and total tokens."""
    body = json.dumps({"model": bc.MODEL, "temperature": 0, "reasoning_effort": "none", "max_tokens": 20,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    request = urllib.request.Request(bc.BASE, body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=300) as response:
        data = json.load(response)
    return data["choices"][0]["message"]["content"], data.get("usage", {}).get("total_tokens", 0)


def parse_verdict(reply):
    """First verdict word in the reply, else undetermined."""
    word = re.findall(r"[a-z]+", reply.lower())
    return next((w for w in word if w in VERDICTS), "undetermined")


def words(text):
    """Lowercase alphanumeric tokens."""
    return set(re.findall(r"[a-z0-9]+", str(text).lower()))


def retrieve(rows, claim, k=RETRIEVED):
    """Top k rows by token overlap with the claim, weighted by inverse row frequency."""
    row_words = [words(" ".join(map(str, r))) for r in rows]
    freq = collections.Counter(w for rw in row_words for w in rw)
    claim_words = words(claim)
    score = [sum(1 / freq[w] for w in claim_words & rw) for rw in row_words]
    best = sorted(range(len(rows)), key=lambda i: -score[i])[:k]
    return [rows[i] for i in sorted(best)]


def corrupt(columns, rows, rng):
    """C1: replace one cell in 10% of the rows (at least one) with a wrong value of the same type."""
    rows = [list(r) for r in rows]
    for i in rng.sample(range(len(rows)), max(1, round(0.1 * len(rows)))):
        j = rng.randrange(len(columns))
        value = rows[i][j]
        pool = [r[j] for r in rows if r[j] != value]
        if isinstance(value, (int, float)):
            rows[i][j] = type(value)(value * 2 + 1)
        elif pool:
            rows[i][j] = rng.choice(pool)
    return rows


def run_arm(arm, claim, columns, rows):
    """Return verdict, seconds, tokens (and the formula for S4) for one claim."""
    start = time.time()
    if arm == "S4":
        schema, defs = ft.table_smt(columns, rows)
        out = ft.decide(claim, schema, defs, ARGS.rounds)
        return {"verdict": out["verdict"], "kind": out["kind"], "formula": out["formula"],
                "repaired": out["repaired"], "seconds": round(time.time() - start, 1)}
    shown = retrieve(rows, claim) if arm == "S1" else rows
    table = bc.markdown(columns, shown)
    if len(table) > MAX_CHARS:
        return {"verdict": "undetermined", "kind": "context_overflow", "seconds": 0.0}
    reply, tokens = chat(PROMPT_V.format(table=table, claim=claim))
    return {"verdict": parse_verdict(reply), "kind": "answered", "tokens": tokens,
            "seconds": round(time.time() - start, 1)}


def main():
    """Run the smoke test and print per-arm counts."""
    parser = argparse.ArgumentParser()
    for name in ("source", "claims", "out"):
        parser.add_argument(name)
    parser.add_argument("--n", type=int, default=10)
    parser.add_argument("--seed", type=int, default=4)
    parser.add_argument("--rounds", type=int, default=2)
    parser.add_argument("--exclude", default="")
    parser.add_argument("--prompt", default="translate_v4.txt")
    global ARGS  # pylint: disable=global-statement
    ARGS = parser.parse_args()
    ft.PROMPT = (ft.PROMPTS / ARGS.prompt).read_text(encoding="utf-8")
    bc.keep_awake()
    skip = set()
    for path in filter(None, ARGS.exclude.split(",")):
        with open(path, encoding="utf-8") as src:
            skip |= {json.loads(line)["id"] for line in src}
    with open(ARGS.claims, encoding="utf-8") as src:
        pairs = [r for r in map(json.loads, src) if "claim_false" in r and r["id"] not in skip]
    random.Random(ARGS.seed).shuffle(pairs)
    pairs = pairs[:ARGS.n]
    with open(ARGS.source, encoding="utf-8") as src:
        wanted = {r["id"] for r in pairs}
        tables = {q["id"]: q["table"] for q in map(json.loads, src) if q["id"] in wanted}
    tally = collections.Counter()
    with open(ARGS.out, "a", encoding="utf-8") as out:
        for row in pairs:
            table = tables[row["id"]]
            columns, raw = table["columns"], table["data"]
            if raw and [str(c) for c in raw[0]] == [str(c) for c in columns]:
                raw = raw[1:]
            clean = [[bc.typed(c) for c in r] for r in raw]
            dirty = corrupt(columns, clean, random.Random(row["id"]))
            for g, key in (("true", "claim_true"), ("false", "claim_false")):
                for arm, cond, rows in (("S0", "C0", clean), ("S1", "C0", clean), ("S1", "C1", dirty),
                                        ("S4", "C0", clean), ("S4", "C1", dirty)):
                    result = run_arm(arm, row[key], columns, rows)
                    result.update(id=row["id"], g=g, arm=arm, condition=cond, claim=row[key])
                    out.write(json.dumps(result, ensure_ascii=False) + "\n")
                    out.flush()
                    tally[(arm, cond, g, result["verdict"])] += 1
    print(json.dumps({"|".join(k): v for k, v in sorted(tally.items())}))


if __name__ == "__main__":
    main()
