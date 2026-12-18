"""Feasibility check: translate claims to SMT-LIB with the local model and decide them with Z3.

Usage: python3 -I feasibility_translate.py TABLEBENCH_JSONL CLAIMS_JSONL OUT_JSONL [--n 30] [--seed 1]
Picks n questions that have both a true and a false claim, translates both claims from the schema only,
builds the table as SMT-LIB definitions, and asks Z3 whether the claim and its negation are satisfiable.
Exploratory: it does not touch the claim set and is not the G4 pilot.
"""
import argparse
import collections
import json
import random
import re
import subprocess
import sys
import tempfile
import urllib.request
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_claims as bc  # pylint: disable=wrong-import-position

PROMPTS = Path(__file__).resolve().parents[1] / "prompts"
PROMPT = ""
Z3 = "/opt/homebrew/bin/z3"
HELPERS = """(define-fun approx ((x Real) (v Real) (h Real)) Bool (and (>= x (- v h)) (< x (+ v h))))
(define-fun-rec sumif_rec ((p (Array Int Bool)) (f (Array Int Real)) (i Int)) Real
  (ite (> i n_rows) 0.0 (+ (ite (select p i) (select f i) 0.0) (sumif_rec p f (+ i 1)))))
(define-fun sumif ((p (Array Int Bool)) (f (Array Int Real))) Real (sumif_rec p f 1))
(define-fun-rec countif_rec ((p (Array Int Bool)) (i Int)) Int
  (ite (> i n_rows) 0 (+ (ite (select p i) 1 0) (countif_rec p (+ i 1)))))
(define-fun countif ((p (Array Int Bool))) Int (countif_rec p 1))"""


def clean(name):
    """Lowercase column name with underscores."""
    return re.sub(r"[^a-z0-9]+", "_", str(name).lower()).strip("_") or "c"


def string_lit(text):
    """SMT-LIB string literal."""
    return '"' + str(text).lower().replace('"', '""') + '"'


def real_lit(value):
    """Exact real literal for an int or float."""
    frac = Fraction(str(value))
    if frac < 0:
        return f"(- {real_lit(-value)})"
    return f"(/ {frac.numerator}.0 {frac.denominator}.0)"


def int_lit(value):
    """Integer literal, negative values wrapped."""
    return str(value) if value >= 0 else f"(- {-value})"


def column_sort(values):
    """Int when every cell is an int, Real when numeric, else String."""
    if all(isinstance(v, int) for v in values):
        return "Int"
    if all(isinstance(v, (int, float)) for v in values):
        return "Real"
    return "String"


def table_smt(columns, rows):
    """Return (schema text, SMT-LIB definitions) for the table."""
    names, schema, lines = [], [], [f"(define-fun n_rows () Int {len(rows)})"]
    for i, col in enumerate(columns):
        name = clean(col)
        while name in names:
            name += "_"
        names.append(name)
        values = [r[i] for r in rows]
        sort = column_sort(values)
        schema.append(f"{name} {sort}")
        lit = {"Int": int_lit, "Real": real_lit, "String": string_lit}[sort]
        body = lit(values[-1])
        for pos in range(len(rows) - 1, 0, -1):
            body = f"(ite (= r {pos}) {lit(values[pos - 1])} {body})"
        lines.append(f"(define-fun col_{name} ((r Int)) {sort} {body})")
        lines.append("(define-fun count_%s ((v %s)) Int (+ %s))" % (
            name, sort, " ".join(f"(ite (= {c} v) 1 0)" for c in
                                 (f"(col_{name} {k})" for k in range(1, len(rows) + 1)))))
        if sort != "String":
            nums = list(values)
            total = sum(Fraction(str(v)) for v in nums)
            conv = int_lit if sort == "Int" else real_lit
            lines.append(f"(define-fun sum_{name} () {sort} {conv(sum(nums))})")
            lines.append(f"(define-fun min_{name} () {sort} {conv(min(nums))})")
            lines.append(f"(define-fun max_{name} () {sort} {conv(max(nums))})")
            lines.append(f"(define-fun avg_{name} () Real {real_lit(float(total / len(nums)))})")
            for tag, op in (("max", "<="), ("min", ">=")):
                lines.append(f"(define-fun is_{tag}_{name} ((r Int)) Bool (forall ((s Int)) "
                             f"(=> (<= 1 s n_rows) ({op} (col_{name} s) (col_{name} r)))))")
    return "; ".join(schema), "\n".join(lines + [HELPERS])


def z3_sat(defs, formula, negate):
    """Run Z3 on the table plus the claim or its negation; return sat, unsat, unknown, or error."""
    goal = "(not CLAIM)" if negate else "CLAIM"
    text = f"{defs}\n{formula}\n(assert {goal})\n(check-sat)\n"
    with tempfile.NamedTemporaryFile("w", suffix=".smt2", delete=False) as handle:
        handle.write(text)
    try:
        done = subprocess.run([Z3, "-T:10", "-smt2", handle.name], capture_output=True, text=True,
                              timeout=20, check=False)
    except subprocess.TimeoutExpired:
        return "timeout"
    finally:
        Path(handle.name).unlink()
    first = done.stdout.strip().splitlines()[:1]
    return first[0] if first and first[0] in ("sat", "unsat", "unknown") else "error"


def z3_error(defs, formula):
    """Return Z3's first error message for the formula, or an empty string."""
    with tempfile.NamedTemporaryFile("w", suffix=".smt2", delete=False) as handle:
        handle.write(f"{defs}\n{formula}\n(assert CLAIM)\n(check-sat)\n")
    try:
        done = subprocess.run([Z3, "-T:10", "-smt2", handle.name], capture_output=True, text=True,
                              timeout=20, check=False)
    finally:
        Path(handle.name).unlink()
    found = re.search(r'\(error "line \d+ column \d+: (.*?)"\)', done.stdout, re.S)
    return found.group(1)[:400] if found else done.stdout.strip()[:400]


def ask_chat(messages):
    """Send a multi-turn conversation to the local model; return its reply and the call's token usage."""
    body = json.dumps({"model": bc.MODEL, "temperature": 0, "reasoning_effort": "none", "max_tokens": 1500,
                       "messages": messages}).encode()
    request = urllib.request.Request(bc.BASE, body, {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=300) as response:
        data = json.load(response)
    return data["choices"][0]["message"]["content"], data.get("usage", {})


TOKEN_KEYS = ("prompt_tokens", "completion_tokens", "total_tokens")
REPAIR = ("Z3 rejected that formula with this error: {error}\n"
          "Output a corrected formula in the same one-line format, or UNSUPPORTED.")


def first_formula(reply):
    """Return the CLAIM line of a reply, UNSUPPORTED, or None."""
    if reply.strip() == "UNSUPPORTED":
        return "UNSUPPORTED"
    return next((x.strip() for x in reply.splitlines() if x.strip().startswith("(define-fun CLAIM")), None)


def verdict(pos, neg):
    """Map the two Z3 answers to a verdict."""
    if pos == "sat" and neg == "unsat":
        return "supported"
    if pos == "unsat" and neg == "sat":
        return "contradicted"
    return "undetermined"


def decide(claim, schema, defs, rounds=0):
    """Translate one claim, optionally repair once on a Z3 error, and return a result record."""
    messages = [{"role": "user", "content": PROMPT.replace("{schema}", schema).replace("{claim}", claim)}]
    reply, usage = ask_chat(messages)
    reply = reply.strip()
    line, record = first_formula(reply), {"repaired": False, "model_calls": 1}
    tokens = {k: usage.get(k, 0) for k in TOKEN_KEYS}
    for attempt in range(rounds + 1):
        if line == "UNSUPPORTED":
            record.update(formula=line, kind="unsupported", verdict="undetermined", tokens=tokens)
            return record
        if line is None:
            record.update(formula=reply[:300], kind="no_formula", verdict="undetermined", tokens=tokens)
            return record
        pos, neg = z3_sat(defs, line, False), z3_sat(defs, line, True)
        record.update(formula=line, z3=[pos, neg], verdict=verdict(pos, neg),
                      kind="decided" if verdict(pos, neg) != "undetermined" else f"z3_{pos}_{neg}")
        record["tokens"] = tokens
        if "error" not in (pos, neg) or attempt == rounds:
            return record
        record.update(first_formula=line, repaired=True)
        messages += [{"role": "assistant", "content": reply},
                     {"role": "user", "content": REPAIR.format(error=z3_error(defs, line))}]
        reply, usage = ask_chat(messages)
        reply = reply.strip()
        line = first_formula(reply)
        record["model_calls"] += 1
        tokens = {k: tokens[k] + usage.get(k, 0) for k in TOKEN_KEYS}
    return record


def main():
    """Run the feasibility sample and print a JSON summary."""
    parser = argparse.ArgumentParser()
    for name in ("source", "claims", "out"):
        parser.add_argument(name)
    parser.add_argument("--n", type=int, default=30)
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--prompt", default="translate_v1.txt")
    parser.add_argument("--exclude", default="")
    parser.add_argument("--true-only", action="store_true")
    parser.add_argument("--repair", action="store_true")
    args = parser.parse_args()
    global PROMPT  # pylint: disable=global-statement
    PROMPT = (PROMPTS / args.prompt).read_text(encoding="utf-8")
    bc.keep_awake()
    skip = set()
    if args.exclude:
        for path in args.exclude.split(","):
            with open(path, encoding="utf-8") as src:
                skip |= {json.loads(line)["id"] for line in src}
    with open(args.claims, encoding="utf-8") as src:
        pairs = [r for r in map(json.loads, src) if ("claim_false" in r or args.true_only) and r["id"] not in skip]
    if not args.true_only:
        random.Random(args.seed).shuffle(pairs)
    with open(args.source, encoding="utf-8") as src:
        wanted = {r["id"] for r in pairs[:args.n]}
        tables = {q["id"]: q["table"] for q in map(json.loads, src) if q["id"] in wanted}
    tally = collections.Counter()
    with open(args.out, "a", encoding="utf-8") as out:
        for row in pairs[:args.n]:
            table = tables[row["id"]]
            columns, raw = table["columns"], table["data"]
            if raw and [str(c) for c in raw[0]] == [str(c) for c in columns]:
                raw = raw[1:]
            rows = [[bc.typed(c) for c in r] for r in raw]
            schema, defs = table_smt(columns, rows)
            kinds = (("true", "claim_true"),) if args.true_only else (("true", "claim_true"), ("false", "claim_false"))
            for label, key in kinds:
                result = decide(row[key], schema, defs, 1 if args.repair else 0)
                result.update(id=row["id"], label=label, claim=row[key], stratum=row.get("false_stratum"))
                out.write(json.dumps(result, ensure_ascii=False) + "\n")
                out.flush()
                tally[(label, result["verdict"], result["kind"] if result["verdict"] == "undetermined" else "")] += 1
    print(json.dumps({f"{a}|{b}|{c}": v for (a, b, c), v in sorted(tally.items())}))


if __name__ == "__main__":
    main()
