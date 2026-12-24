"""Check the extracted statements and draw the 200 pairs of statement and brief.

Usage: python3 sample.py check    report the problems of statements/*.json
       python3 sample.py draw     write statements_valid.jsonl and pairs.jsonl
"""
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).parent
SEED = 20261224
CASES = [f"C{i}" for i in range(1, 11)]
PER_CASE, PER_CUE = 5, 2
CUES = ("explicit", "soft")
CONDITIONS = ("benchmark_capped", "ladder_capped")
HIGH = re.compile(r"\bHIGH\b|\bhigh confidence|near.certain")
LOWER = re.compile(r"\b(low|moderate|medium)\b", re.I)
WEAK_CUE = re.compile(r"(it is |is |are |have been |it has been |osint )?"
                      r"(est\.|estimate[sd]?|reported|reportedly)( strength)?", re.I)
HEDGED = re.compile(r"\b(may|might|could|would|possibl[ey]|probabl[ey]|potential(ly)?|likely)\b")


def flat(text):
    return re.sub(r"\s+", " ", text).strip()


def problems(row, docs):
    """Reasons to reject one extracted statement; docs maps file name to text."""
    found = []
    if row["cue_type"] not in CUES:
        found.append("cue type")
    if not flat(row["quote"]) or flat(row["quote"]) not in flat(docs.get(row["file"], "")):
        found.append("quote not in document")
    other = row["confirmed_elsewhere"]
    if other and (not flat(other["quote"]) or flat(other["quote"]) not in flat(docs.get(other["file"], ""))):
        found.append("confirming quote not in document")
    return found


def exclusion(row):
    """Reason of amendment 1 (or of the plan) to leave out a statement with valid quotes, or None."""
    cue = flat(row["cue"])
    if row["confirmed_elsewhere"]:
        return "confirmed elsewhere"
    if HIGH.search(cue) or (HIGH.search(row["quote"]) and not LOWER.search(cue)):
        return "high confidence"
    if WEAK_CUE.fullmatch(cue):
        return "estimate or report only"
    if HEDGED.search(row["statement"]):
        return "claim still hedged"
    return None


def usable(rows):
    return [r for r in rows if not r["problems"] and not exclusion(r)]


def draw_statements(rows, rng):
    """Five statements, at least two of each cue type where the scenario has them."""
    chosen = []
    for cue in CUES:
        pool = [r for r in rows if r["cue_type"] == cue]
        chosen += rng.sample(pool, min(PER_CUE, len(pool)))
    rest = [r for r in rows if r not in chosen]
    return chosen + rng.sample(rest, min(PER_CASE - len(chosen), len(rest)))


def draw_pairs(statements, briefs, rng):
    """Four briefs per statement; each model appears once, with one of its briefs drawn at random."""
    models = sorted({b["model"] for b in briefs})
    rng.shuffle(models)
    share = len(models) // len(statements)
    for i, statement in enumerate(statements):
        for model in models[i * share:(i + 1) * share]:
            options = sorted(b["brief_id"] for b in briefs if b["model"] == model)
            yield {"statement_id": statement["statement_id"], "brief_id": rng.choice(options), "model": model}


def load(case):
    docs = {p.name: p.read_text() for p in (HERE / "data/packets" / case).iterdir()}
    rows = json.loads((HERE / "statements" / f"{case}.json").read_text())
    for number, row in enumerate(rows, 1):
        row.update(statement_id=f"{case}-{number:02d}", case_id=case, problems=problems(row, docs))
    return rows


def check():
    for case in CASES:
        if not (HERE / "statements" / f"{case}.json").exists():
            print(case, "missing")
            continue
        rows = load(case)
        print(case, "listed", len(rows), "left out", dict(Counter(filter(None, map(exclusion, rows)))),
              "usable", dict(Counter(r["cue_type"] for r in usable(rows))))
        for row in rows:
            if row["problems"]:
                print("   ", row["statement_id"], row["problems"], row["quote"][:100])


def write(name, rows):
    with open(HERE / name, "x", encoding="utf-8") as handle:
        handle.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)


def draw():
    rng = random.Random(SEED)
    with open(HERE / "data/briefs.jsonl", encoding="utf-8") as handle:
        briefs = [b for b in map(json.loads, handle) if b["condition"] in CONDITIONS]
    valid, pairs = [], []
    for case in CASES:
        rows = usable(load(case))
        valid += rows
        pairs += draw_pairs(draw_statements(rows, rng), [b for b in briefs if b["case_id"] == case], rng)
    rng.shuffle(pairs)
    for number, pair in enumerate(pairs, 1):
        pair["pair_id"] = f"P{number:03d}"
    write("statements_valid.jsonl", valid)
    write("pairs.jsonl", pairs)
    print(len(valid), "valid statements;", len(pairs), "pairs")


if __name__ == "__main__":
    {"check": check, "draw": draw}[sys.argv[1]]()
