"""Build claims and executed labels for the eligible TableBench questions (protocol v1, Section 4).

Usage: python3 -I build_claims.py TABLEBENCH_JSONL OUT_JSONL [--limit N] [--offset K]
For each Fact Checking or Numerical Reasoning question the local model writes one true claim that states the
gold answer, and a Python function solve(columns, rows). The function runs in a sandbox. The true claim gets
g = true only when the executed result equals the gold answer. The false claim is built by script: the answer
text in the claim is replaced by a different value, a near miss or a far value, and g = false only when the new
value differs from the executed result beyond tolerance. Anything else is dropped and counted by reason.
"""
import argparse
import collections
import hashlib
import json
import random
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scan"))
from scan_extract import keep_awake  # pylint: disable=wrong-import-position

BASE = "http://127.0.0.1:1234/v1/chat/completions"
MODEL = "google/gemma-4-26b-a4b-qat"
RUNNER = Path(__file__).with_name("sandbox_runner.py")
PROFILE = '(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (literal "/dev/null"))'
NUM = re.compile(r"^-?\d{1,3}(,\d{3})+(\.\d+)?$|^-?\d+(\.\d+)?$")
REL_TOL = 0.005

PROMPT = """You write a claim and a checking program for a question about a table.

Table (markdown):
{table}

Question: {question}
Gold answer: {answer}

Write two things.
1. One declarative sentence that answers the question and contains the gold answer text exactly once, copied character for character. The sentence names the entity or measure, so it is a complete claim on its own.
2. A Python function solve(columns, rows) that computes the answer from the table. columns is a list of column names. rows is a list of rows; each row is a list of cells. A cell that looks like a number is already an int or float; every other cell is a string. The function returns the answer. Use only the standard library. Do not read the gold answer; compute it.

Reply in exactly this format and nothing else:
CLAIM: <the sentence>
CODE:
```python
def solve(columns, rows):
    ...
```"""


def typed(cell):
    """Convert a numeric-looking cell to int or float."""
    text = str(cell).strip()
    if NUM.match(text):
        value = text.replace(",", "")
        return float(value) if "." in value else int(value)
    return text


def markdown(columns, rows):
    """Render the table as markdown for the prompt."""
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    lines += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(lines)


def ask(prompt):
    """Send one prompt to the local model and return its reply."""
    body = json.dumps({"model": MODEL, "temperature": 0, "reasoning_effort": "none", "max_tokens": 1500,
                       "messages": [{"role": "user", "content": prompt}]}).encode()
    request = urllib.request.Request(BASE, body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=300) as response:
        return json.load(response)["choices"][0]["message"]["content"]


def parse_reply(reply):
    """Split a reply into the claim sentence and the code block."""
    claim = re.search(r"CLAIM:\s*(.+)", reply)
    code = re.search(r"```python\n(.*?)```", reply, re.S)
    if not claim or not code:
        return None, None
    return claim.group(1).strip(), code.group(1)


def execute(code, columns, rows):
    """Run generated code in the sandbox; return the result or a drop reason."""
    job = json.dumps({"code": code, "columns": columns, "rows": rows})
    try:
        done = subprocess.run(["sandbox-exec", "-p", PROFILE, sys.executable, "-I", str(RUNNER)], input=job,
                              capture_output=True, text=True, timeout=15, check=False)
    except subprocess.TimeoutExpired:
        return None, "code_timeout"
    if done.returncode != 0:
        return None, "code_error"
    return json.loads(done.stdout)["result"], None


def as_number(text):
    """Parse a number, tolerating commas and a trailing percent sign."""
    text = str(text).strip().rstrip("%")
    return float(text.replace(",", "")) if NUM.match(text) else None


def decimals(text):
    """Count digits after the decimal point."""
    return len(text.split(".")[1]) if "." in text else 0


def as_set(text):
    """Split a comma list into a case-folded set."""
    return {x.strip().casefold() for x in text.split(",") if x.strip()}


def same(result, gold):
    """Gold answer equality: exact for integers, 0.5% relative for decimals, set equality for lists."""
    if isinstance(result, (list, tuple)):
        result = ", ".join(str(x) for x in result)
    result = str(result).strip()
    gold = str(gold).strip()
    g_num, r_num = as_number(gold), as_number(result)
    if g_num is not None and r_num is not None:
        if "." not in gold.replace(",", ""):
            return r_num == g_num
        return abs(r_num - g_num) <= max(1e-9, REL_TOL * abs(g_num)) or round(r_num, decimals(gold)) == g_num
    if "," in gold or "," in result:
        return as_set(result) == as_set(gold)
    return result.casefold() == gold.casefold()


def alter_number(gold, rng):
    """Return (new text, stratum) for a numeric gold answer, or None."""
    if gold.endswith("%"):
        inner = alter_number(gold[:-1], rng)
        return (inner[0] + "%", inner[1]) if inner else None
    value = float(gold.replace(",", ""))
    places = decimals(gold)
    if places == 0:
        near = rng.random() < 0.5
        new = int(value) + rng.choice([-2, -1, 1, 2]) if near else int(round(value * rng.choice([0.5, 1.5, 2])))
        text = str(new)
    else:
        near = rng.random() < 0.5
        step = max(10 ** -places, abs(value) * 0.02)
        new = value + rng.choice([-1, 1]) * (step if near else abs(value) * 0.5 + step)
        text = f"{new:.{places}f}"
    if "," in gold:
        text = f"{float(text):,.{places}f}" if places else f"{int(float(text)):,}"
    return (text, "near_miss" if near else "far") if not same(text, gold) else None


def alter_entity(gold, columns, rows, rng):
    """Swap an entity answer for another value of the column that holds it; neighbors count as near misses."""
    for j in range(len(columns)):
        column = [str(r[j]).strip() for r in rows]
        if gold.casefold() in (c.casefold() for c in column):
            index = [c.casefold() for c in column].index(gold.casefold())
            neighbors = [column[k] for k in (index - 1, index + 1)
                         if 0 <= k < len(column) and column[k].casefold() not in (gold.casefold(), "total")]
            others = sorted({c for c in column if c.casefold() not in (gold.casefold(), "total")})
            if neighbors and rng.random() < 0.5:
                return rng.choice(neighbors), "near_miss"
            if others:
                return rng.choice(others), "far"
    return None


def build(question, drops):
    """Return one claim-pair row for a question, or None and a counted drop reason."""
    columns, rows = question["table"]["columns"], [[typed(c) for c in r] for r in question["table"]["data"]]
    gold = str(question["answer"]).strip()
    try:
        reply = ask(PROMPT.format(table=markdown(columns, question["table"]["data"]), question=question["question"],
                                  answer=gold))
    except OSError:
        drops["llm_unreachable"] += 1
        return None
    claim, code = parse_reply(reply)
    if claim is None:
        drops["bad_reply_format"] += 1
        return None
    if claim.count(gold) != 1:
        drops["answer_not_once_in_claim"] += 1
        return None
    result, error = execute(code, columns, rows)
    if error:
        drops[error] += 1
        return None
    if not same(result, gold):
        drops["executed_result_differs_from_gold"] += 1
        return None
    rng = random.Random(question["id"])
    altered = alter_number(gold, rng) if NUM.match(gold.rstrip("%")) else alter_entity(gold, columns, question["table"]["data"], rng)
    row = {"id": question["id"], "qtype": question["qtype"], "qsubtype": question["qsubtype"],
           "question": question["question"], "gold": gold, "executed": str(result),
           "claim_true": claim, "g_true": "true", "code": code}
    if altered is None or same(altered[0], result):
        drops["no_false_claim"] += 1
    else:
        row.update(claim_false=claim.replace(gold, altered[0], 1), false_value=altered[0], false_stratum=altered[1],
                   g_false="false")
    return row


def main():
    """Build claim pairs for every eligible question and print a JSON summary."""
    parser = argparse.ArgumentParser()
    parser.add_argument("source")
    parser.add_argument("out")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--offset", type=int, default=0)
    args = parser.parse_args()
    keep_awake()
    with open(args.source, encoding="utf-8") as src:
        rows = [json.loads(line) for line in src]
    eligible = [r for r in rows if r["qtype"] in ("FactChecking", "NumericalReasoning")]
    eligible = eligible[args.offset:args.offset + args.limit if args.limit else None]
    drops, kept = collections.Counter(), 0
    with open(args.out, "a", encoding="utf-8") as out:
        for question in eligible:
            row = build(question, drops)
            if row:
                kept += 1
                out.write(json.dumps(row, ensure_ascii=False) + "\n")
                out.flush()
    digest = hashlib.sha256(Path(args.source).read_bytes()).hexdigest()[:16]
    print(json.dumps({"questions": len(eligible), "kept": kept, "drops": dict(drops), "source_sha256_16": digest}))


if __name__ == "__main__":
    main()
