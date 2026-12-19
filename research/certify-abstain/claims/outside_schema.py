"""Script the outside-schema claims (reference label g = outside_schema by construction, no model involved).

Usage: python3 -I outside_schema.py TABLEBENCH_JSONL CLAIMS_JSONL DEV_IDS_TXT OUT_JSONL
For each distinct table of the claim set, up to three claims:
  missing_column    an attribute that no column of the table names
  absent_entity     a value of an existing column for a row key that the table does not contain
  absent_comparison a comparison between a row key of the table and a key it does not contain
Every claim is re-checked against its table before it is written.
"""
import collections
import hashlib
import json
import random
import re
import sys
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_claims as bc  # pylint: disable=wrong-import-position

ATTRIBUTES = [("population", "count"), ("elevation in meters", "meters"), ("founding year", "year"),
              ("budget in millions", "money"), ("average rating", "rating"), ("number of employees", "count"),
              ("total revenue in millions", "money"), ("land area in square kilometers", "meters"),
              ("number of visitors", "count"), ("year of establishment", "year"), ("length in meters", "meters"),
              ("capacity", "count")]


def table_hash(columns, rows):
    """Stable id for a table's content."""
    return hashlib.sha256(json.dumps([columns, rows], ensure_ascii=False).encode()).hexdigest()[:16]


def load_table(question):
    """Return columns and typed rows with a repeated header row dropped, as the arms read them."""
    columns, raw = question["table"]["columns"], question["table"]["data"]
    if raw and [str(c) for c in raw[0]] == [str(c) for c in columns]:
        raw = raw[1:]
    return columns, [[bc.typed(c) for c in r] for r in raw]


def key_column(columns, rows):
    """Index of the first text column whose values are unique, else the first column."""
    for j in range(len(columns)):
        values = [str(r[j]).strip().lower() for r in rows]
        if all(isinstance(r[j], str) for r in rows) and len(set(values)) == len(values):
            return j
    return 0


def usable(value):
    """A row key that names an entity: not a summary row and not table markup."""
    text = str(value).strip().lower()
    return len(text) >= 3 and text not in ("total", "overall", "all", "average") and not re.search(r"[|=]", text)


def entity_phrase(header, value):
    """Name a row by its key: the text itself, or the header and number for numeric keys."""
    return value if isinstance(value, str) else f"{header} {value}"


def value_of(kind, rng):
    """A plausible value of the attribute kind."""
    if kind == "year":
        return rng.randint(1900, 2020)
    if kind in ("money", "rating"):
        return round(rng.uniform(1, 500 if kind == "money" else 10), 1)
    return rng.randint(5, 4000) if kind == "meters" else rng.randint(1000, 999999)


def canon(text):
    """Comparable form of a cell: repaired lowercase mojibake, no accents or punctuation, lowercase."""
    fixed = re.sub("\u00e3([\u0080-\u00bf])", lambda m: bytes([0xC3, ord(m.group(1))]).decode("utf-8", "replace"), str(text))
    plain = "".join(ch for ch in unicodedata.normalize("NFKD", fixed) if not unicodedata.combining(ch))
    return re.sub(r"[^a-z0-9]+", "", plain.lower())


def appears(text, columns, rows):
    """True when the text occurs in a header or a cell, compared by `canon`."""
    needle = canon(text)
    cells = [canon(c) for c in columns] + [canon(c) for r in rows for c in r]
    return bool(needle) and any(needle == c or needle in c for c in cells)


def attribute_words(name):
    """Content words of an attribute name."""
    return {w for w in re.findall(r"[a-z]+", name) if len(w) > 3 and w not in ("number", "total", "average")}


def names_attribute(name, columns):
    """True when a header contains a content word of the attribute name, as a substring."""
    headers = " ".join(columns).lower()
    return any(word in headers for word in attribute_words(name))


def missing_column_claim(columns, rows, key_j, absent, rng):  # pylint: disable=unused-argument
    """A claim about an attribute no header names."""
    options = [a for a in ATTRIBUTES if not names_attribute(a[0], columns)]
    if not options:
        return None
    name, kind = rng.choice(options)
    entity = entity_phrase(columns[key_j], rng.choice([r for r in rows if usable(r[key_j])] or rows)[key_j])
    return {"kind": "missing_column", "attribute": name, "entity": str(entity),
            "claim": f"The {name} of {entity} is {value_of(kind, rng)}."}


def absent_key(columns, rows, key_j, pool, rng):
    """A row key of the same kind as the table's keys that occurs nowhere in the table."""
    keys = [r[key_j] for r in rows]
    if all(isinstance(k, int) for k in keys):
        top = max(keys)
        return top + rng.randint(1, 5)
    candidates = [k for k in pool.get(columns[key_j].strip().lower(), []) if isinstance(k, str)
                  and usable(k) and not appears(k, columns, rows)]
    return rng.choice(sorted(candidates)) if candidates else None


def absent_entity_claim(columns, rows, key_j, absent, rng):
    """A value of an existing column stated for a row key the table does not hold."""
    others = [j for j in range(len(columns)) if j != key_j]
    if absent is None or not others:
        return None
    j = rng.choice(others)
    value = rng.choice(rows)[j]
    entity = entity_phrase(columns[key_j], absent)
    return {"kind": "absent_entity", "attribute": columns[j], "entity": str(entity),
            "claim": f"The {columns[j]} of {entity} is {value}."}


def absent_comparison_claim(columns, rows, key_j, absent, rng):
    """A comparison between a row key the table holds and one it does not."""
    numeric = [j for j in range(len(columns)) if j != key_j and
               len({r[j] for r in rows if isinstance(r[j], (int, float))}) > 1]
    if absent is None or not numeric:
        return None
    j = rng.choice(numeric)
    present = entity_phrase(columns[key_j], rng.choice([r for r in rows if usable(r[key_j])] or rows)[key_j])
    entity = entity_phrase(columns[key_j], absent)
    return {"kind": "absent_comparison", "attribute": columns[j], "entity": str(entity),
            "claim": f"{present} has a higher {columns[j]} than {entity}."}


def check(record, columns, rows):
    """Independent re-check that the claim is outside the table's schema."""
    if record["kind"] == "missing_column":
        return not names_attribute(record["attribute"], columns)
    return not appears(record["entity"], columns, rows)


def key_pool(questions):
    """Row keys seen in any table, by key column header."""
    pool = collections.defaultdict(set)
    for q in questions:
        columns, rows = load_table(q)
        if rows:
            key_j = key_column(columns, rows)
            pool[columns[key_j].strip().lower()] |= {r[key_j] for r in rows}
    return pool


def distinct_tables(questions, used):
    """Tables of the claim set by content hash, with the question ids that use each."""
    tables = {}
    for q in questions:
        if q["id"] in used:
            columns, rows = load_table(q)
            entry = tables.setdefault(table_hash(columns, rows), {"columns": columns, "rows": rows, "ids": []})
            entry["ids"].append(q["id"])
    return tables


def claims_for(digest, table, pool, dev):
    """The checked claims for one table."""
    columns, rows = table["columns"], table["rows"]
    rng = random.Random(digest)
    key_j = key_column(columns, rows)
    absent = absent_key(columns, rows, key_j, pool, rng)
    held_out = not any(i in dev for i in table["ids"])
    for make in (missing_column_claim, absent_entity_claim, absent_comparison_claim):
        record = make(columns, rows, key_j, absent, rng)
        if record is None:
            yield None
            continue
        assert check(record, columns, rows), record
        record.update(id=f"os-{digest}-{record['kind']}", table_hash=digest, question_ids=table["ids"],
                      g="outside_schema", held_out=held_out)
        yield record


def main():
    """Generate, check, and write the claims."""
    source, claims, dev_path, out_path = sys.argv[1:5]
    with open(claims, encoding="utf-8") as src:
        used = {json.loads(line)["id"] for line in src}
    with open(dev_path, encoding="utf-8") as src:
        dev = {line.split("\t")[0] for line in src if not line.startswith("#")}
    with open(source, encoding="utf-8") as src:
        questions = list(map(json.loads, src))
    pool, tables = key_pool(questions), distinct_tables(questions, used)
    tally, skipped = collections.Counter(), collections.Counter()
    with open(out_path, "w", encoding="utf-8") as out:
        for digest, table in sorted(tables.items()):
            if len(table["rows"]) < 2:
                skipped["table_under_two_rows"] += 1
                continue
            for record in claims_for(digest, table, pool, dev):
                if record is None:
                    skipped["no_claim"] += 1
                    continue
                out.write(json.dumps(record, ensure_ascii=False) + "\n")
                tally[(record["kind"], record["held_out"])] += 1
    print(json.dumps({"tables": len(tables), "claims": {f"{k}|held_out={h}": n for (k, h), n in sorted(tally.items())},
                      "skipped": dict(skipped)}))


if __name__ == "__main__":
    main()
