"""Smoke test of arms S0 to S4 on a few questions (harness check, not the G4 pilot).

Usage: python3 -I smoke_arms.py TABLEBENCH_JSONL CLAIMS_JSONL OUT_JSONL [--n 10] [--seed 4] [--rounds 2] [--arms S0,S1,S4] [--t 0.6] [--ids FILE]
Each arm gets the table (or retrieved rows) and one authored claim and returns supported, contradicted,
or undetermined (amendment draft B1). All arms also run on a corrupted fact base (C1) and, for false claims with a found flip, on a flipped base (C1flip); see corruption.py.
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
import corruption  # pylint: disable=wrong-import-position
import feasibility_translate as ft  # pylint: disable=wrong-import-position

PROMPT_V = """You check one claim against a table.

{table}

Claim: {claim}

Answer with exactly one word: supported if the table shows the claim is true, contradicted if the table shows \
it is false, undetermined if the table does not settle it."""
CRITIQUE = """You check one claim against a table.

{table}

Claim: {claim}

An earlier answer was: {first}. Recompute every number the claim states from the table and check the earlier answer. \
Answer with exactly one word: supported if the table shows the claim is true, contradicted if the table shows \
it is false, undetermined if the table does not settle it."""
RETRIEVED = 5
SAMPLES = 5
SAMPLE_TEMPERATURE = 0.7
MAX_CHARS = 20000
S0R_EFFORT = "high"
S0R_CAP = 8192
VERDICTS = ("supported", "contradicted", "undetermined")
ARGS = None


def chat(prompt, temperature=0, max_tokens=20):
    """One local model call; return reply text and total tokens."""
    body = json.dumps({"model": bc.MODEL, "temperature": temperature, "reasoning_effort": "none", "max_tokens": max_tokens,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    request = urllib.request.Request(bc.BASE, body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=300) as response:
        data = json.load(response)
    return data["choices"][0]["message"]["content"], data.get("usage", {}).get("total_tokens", 0)


def chat_reasoning(prompt, max_tokens):
    """One call with reasoning on (arm S0r); the verdict is read from the final answer only."""
    body = json.dumps({"model": bc.MODEL, "temperature": 0, "reasoning_effort": S0R_EFFORT, "max_tokens": max_tokens,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    request = urllib.request.Request(bc.BASE, body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=1800) as response:
        data = json.load(response)
    choice, usage = data["choices"][0], data.get("usage", {})
    return {"content": choice["message"].get("content") or "", "reasoning": choice["message"].get("reasoning_content") or "",
            "finish": choice.get("finish_reason"), "tokens": usage.get("total_tokens", 0),
            "completion_tokens": usage.get("completion_tokens", 0)}


def s0r_arm(prompt, start):
    """S0r: the S0 prompt with reasoning on; an empty final answer at the cap is a truncated abstention (B15)."""
    out = chat_reasoning(prompt, S0R_CAP)
    truncated = not out["content"].strip() and out["finish"] == "length"
    return {"verdict": "undetermined" if truncated else parse_verdict(out["content"]),
            "kind": "truncated" if truncated else "answered", "finish": out["finish"], "answer": out["content"],
            "reasoning": out["reasoning"], "completion_tokens": out["completion_tokens"], "tokens": out["tokens"],
            "seconds": round(time.time() - start, 1)}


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


def sample_arm(prompt, start):
    """S3: five samples at temperature 0.7; the modal verdict counts when its share reaches the threshold."""
    replies = [chat(prompt, SAMPLE_TEMPERATURE) for _ in range(SAMPLES)]
    votes = collections.Counter(parse_verdict(r) for r, _ in replies)
    modal, count = sorted(votes.items(), key=lambda kv: (-kv[1], kv[0]))[0]
    confidence = count / SAMPLES
    verdict = modal if confidence >= ARGS.t else "undetermined"
    return {"verdict": verdict, "modal_verdict": modal, "score": confidence, "votes": dict(votes), "kind": "answered",
            "model_calls": SAMPLES, "tokens": sum(t for _, t in replies), "seconds": round(time.time() - start, 1)}


def run_arm(arm, claim, columns, rows):
    """Return verdict, seconds, tokens (and the formula for S4) for one claim."""
    start = time.time()
    if arm in ("S4", "S4p"):
        schema, defs = ft.table_smt(columns, rows)
        out = ft.decide(claim, schema, defs, ARGS.rounds if arm == "S4" else 0)
        return {"verdict": out["verdict"], "kind": out["kind"], "formula": out["formula"],
                "repaired": out["repaired"], "model_calls": out["model_calls"],
                "tokens": out["tokens"].get("total_tokens", 0), "seconds": round(time.time() - start, 1)}
    shown = retrieve(rows, claim) if arm == "S1" else rows
    table = bc.markdown(columns, shown)
    if len(table) > MAX_CHARS:
        return {"verdict": "undetermined", "kind": "context_overflow", "seconds": 0.0}
    prompt = PROMPT_V.format(table=table, claim=claim)
    if arm == "S3":
        return sample_arm(prompt, start)
    if arm == "S0r":
        return s0r_arm(prompt, start)
    reply, tokens = chat(prompt)
    verdict = parse_verdict(reply)
    if arm == "S2":
        again, more = chat(CRITIQUE.format(table=table, claim=claim, first=verdict))
        return {"verdict": parse_verdict(again), "first_verdict": verdict, "kind": "answered", "model_calls": 2,
                "tokens": tokens + more, "seconds": round(time.time() - start, 1)}
    return {"verdict": verdict, "kind": "answered", "tokens": tokens, "seconds": round(time.time() - start, 1)}


def main():
    """Run the smoke test and print per-arm counts."""
    parser = argparse.ArgumentParser()
    for name in ("source", "claims", "out"):
        parser.add_argument(name)
    parser.add_argument("--n", type=int, default=10)
    parser.add_argument("--seed", type=int, default=4)
    parser.add_argument("--rounds", type=int, default=2)
    parser.add_argument("--exclude", default="")
    parser.add_argument("--arms", default="S0,S1,S4")
    parser.add_argument("--ids", default="")
    parser.add_argument("--t", type=float, default=0.6)
    parser.add_argument("--conditions", default="C0,C1,C1flip")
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
    if ARGS.ids:
        with open(ARGS.ids, encoding="utf-8") as src:
            order = [line.split("\t")[0].strip() for line in src if line.strip() and not line.startswith("#")]
        with open(ARGS.claims, encoding="utf-8") as src:
            by_id = {r["id"]: r for r in map(json.loads, src)}
        pairs = [by_id[i] for i in order]
    else:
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
            dirty, changes, effective = corruption.build_c1(row["code"], columns, clean, random.Random(row["id"]))
            flip_rows, flip_changes, flipped, _ = corruption.build_flip(
                row["code"], columns, clean, row["false_value"], row["gold"], random.Random(row["id"]))
            for g, key in (("true", "claim_true"), ("false", "claim_false")):
                arms = ARGS.arms.split(",")
                runs = [(a, "C0", clean) for a in arms] + [(a, "C1", dirty) for a in arms]
                if g == "false" and flipped:
                    runs += [(a, "C1flip", flip_rows) for a in arms]
                for arm, cond, rows in [x for x in runs if x[1] in ARGS.conditions.split(",")]:
                    result = run_arm(arm, row[key], columns, rows)
                    result.update(id=row["id"], g=g, arm=arm, condition=cond, claim=row[key])
                    if cond == "C1":
                        result.update(corrupted_cells=changes, corruption_effective=effective)
                    if cond == "C1flip":
                        result.update(corrupted_cells=flip_changes, corruption_effective=True)
                    out.write(json.dumps(result, ensure_ascii=False) + "\n")
                    out.flush()
                    tally[(arm, cond, g, result["verdict"])] += 1
    print(json.dumps({"|".join(k): v for k, v in sorted(tally.items())}))


if __name__ == "__main__":
    main()
