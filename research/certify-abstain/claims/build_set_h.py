"""Draw the supply of set H: TabFact test statements with their tables.

Usage: python3 -I build_set_h.py TABFACT_RAW_DIR OUT_JSONL
Per channel (simple, complex) and label, PER_CELL statements from the test split, one per table, tables with at most 50
rows and rectangular rows, excluding the tables of the label-check sample (annotation/tabfact_key.json). Seed 20261222.
"""
import hashlib
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_tabfact_sample as tf  # pylint: disable=wrong-import-position

HERE = Path(__file__).resolve().parent
SEED = 20261222
PER_CELL = 75


def main():
    """Draw the statements, fetch the tables, and write the jsonl."""
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    channels = {"simple": json.loads((raw / tf.SOURCES[0]).read_text()), "complex": json.loads((raw / tf.SOURCES[1]).read_text())}
    test = set(json.loads((raw / tf.SOURCES[2]).read_text()))
    used = {k["table_id"] for k in json.load(open(HERE.parent / "annotation" / "tabfact_key.json", encoding="utf-8"))}  # pylint: disable=consider-using-with
    rng = random.Random(SEED)
    taken, rows = set(used), []
    for channel, data in channels.items():
        for label, g in ((1, "true"), (0, "false")):
            pool = [(t, s) for t, (sts, labs, _) in sorted(data.items()) if t in test and t not in taken
                    for s, lab in zip(sts, labs) if lab == label]
            rng.shuffle(pool)
            got = 0
            for table_id, statement in pool:
                if got == PER_CELL:
                    break
                if table_id in taken:
                    continue
                table = tf.fetch_table(table_id)
                taken.add(table_id)
                if table is None:
                    continue
                digest = hashlib.sha256(json.dumps([table_id, statement]).encode()).hexdigest()[:12]
                rows.append({"id": f"h-{digest}", "table_id": table_id, "channel": channel, "claim": statement,
                             "g": g, "columns": table[0], "rows": table[1]})
                got += 1
            print(channel, g, got, file=sys.stderr)
    rng.shuffle(rows)
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    print(json.dumps({"statements": len(rows), "g_true": sum(r["g"] == "true" for r in rows),
                      "g_false": sum(r["g"] == "false" for r in rows), "seed": SEED}))


if __name__ == "__main__":
    main()
