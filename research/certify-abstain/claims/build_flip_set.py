"""Search a flip corruption for every false claim of the claim set and record the outcome.

Usage: python3 -I build_flip_set.py TABLEBENCH_JSONL CLAIMS_JSONL OUT_JSONL
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import corruption  # pylint: disable=wrong-import-position
import outside_schema  # pylint: disable=wrong-import-position


def main():
    """Write one record per false claim: whether a flip was found, the changed cell, and the executions used."""
    source, claims, out_path = sys.argv[1:4]
    with open(claims, encoding="utf-8") as src:
        rows = [r for r in map(json.loads, src) if "claim_false" in r]
    wanted = {r["id"] for r in rows}
    with open(source, encoding="utf-8") as src:
        tables = {q["id"]: q["table"] for q in map(json.loads, src) if q["id"] in wanted}
    with open(out_path, "w", encoding="utf-8") as out:
        for row in rows:
            columns, data = outside_schema.load_table({"table": tables[row["id"]]})
            _, changes, flipped, executions = corruption.build_flip(
                row["code"], columns, data, row["false_value"], row["gold"], random.Random(row["id"]))
            out.write(json.dumps({"id": row["id"], "qsubtype": row["qsubtype"], "false_stratum": row["false_stratum"],
                                  "flipped": flipped, "changes": changes, "executions": executions},
                                 ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
