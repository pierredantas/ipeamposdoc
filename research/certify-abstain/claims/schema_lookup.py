"""Schema lookup (amendment B4): flag a claim that names a word the table does not contain.

Usage: python3 -I schema_lookup.py TABLEBENCH_JSONL CLAIMS_JSONL OUTSIDE_JSONL DEV_IDS_TXT
The lookup compares the claim's words with the table's vocabulary (header and cell words). A word that is in
neither the table nor the generic list is unknown, and a claim with an unknown word is outside the schema. The
generic list holds the words that development-set claims use without the table containing them (aggregate and
comparison words) and is built from the development questions only, so the held-out claims score the lookup.
"""
import collections
import json
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import outside_schema  # pylint: disable=wrong-import-position

GENERIC_MIN_QUESTIONS = 2
TRIVIAL = frozenset("the and for are was were with that this has have had not but from its their than then also".split())


def fold(text):
    """Lowercase and strip accents."""
    decomposed = unicodedata.normalize("NFKD", str(text).lower())
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch))


def stem(word):
    """First five letters: matches 'executive' with 'executives' and 'flight' with 'flights'."""
    return word[:5]


def words(text):
    """Alphabetic words of a text, folded and stemmed."""
    return {stem(w) for w in re.findall(r"[a-z]{3,}", fold(text))}


def vocabulary(columns, rows):
    """Words of the header and all cells."""
    return words(" ".join(map(str, columns)) + " " + " ".join(str(c) for r in rows for c in r))


def generic_words(questions, claims):
    """Words that claims of at least GENERIC_MIN_QUESTIONS development questions use and their tables lack."""
    count = collections.Counter()
    for q in questions:
        columns, rows = outside_schema.load_table(q)
        vocab = vocabulary(columns, rows)
        seen = set()
        for key in ("claim_true", "claim_false"):
            seen |= words(claims[q["id"]].get(key, "")) - vocab
        count.update(seen)
    return {w for w, n in count.items() if n >= GENERIC_MIN_QUESTIONS}


def lookup(claim, columns, rows, generic):
    """Return the unknown words of the claim; outside the schema when there is at least one."""
    unknown = sorted(words(claim) - vocabulary(columns, rows) - generic - {stem(w) for w in TRIVIAL})
    return {"outside": bool(unknown), "unknown": unknown}


def main():
    """Score the lookup on in-schema claims and on the outside-schema claims."""
    source, claims_path, outside_path, dev_path = sys.argv[1:5]
    dev = {line.split("\t")[0].strip() for line in open(dev_path, encoding="utf-8")  # pylint: disable=consider-using-with
           if line.strip() and not line.startswith("#")}
    questions = {q["id"]: q for q in map(json.loads, open(source, encoding="utf-8"))}  # pylint: disable=consider-using-with
    claims = {c["id"]: c for c in map(json.loads, open(claims_path, encoding="utf-8")) if c["id"] in questions}  # pylint: disable=consider-using-with
    generic = generic_words([questions[i] for i in claims if i in dev], claims)
    tally = collections.Counter()
    for qid, row in claims.items():
        if qid in dev:
            continue
        columns, rows = outside_schema.load_table(questions[qid])
        for g, key in (("true", "claim_true"), ("false", "claim_false")):
            if row.get(key):
                tally[(g, lookup(row[key], columns, rows, generic)["outside"])] += 1
    for o in map(json.loads, open(outside_path, encoding="utf-8")):  # pylint: disable=consider-using-with
        qid = o["question_ids"][0]
        if o["held_out"] and qid in questions:
            columns, rows = outside_schema.load_table(questions[qid])
            tally[(o["kind"], lookup(o["claim"], columns, rows, generic)["outside"])] += 1
    print(json.dumps({"generic_words": len(generic), **{f"{k[0]}|flagged={k[1]}": v for k, v in sorted(tally.items())}}))


if __name__ == "__main__":
    main()
