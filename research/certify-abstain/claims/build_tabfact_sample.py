"""Draw the TabFact part of the label check (set H) and write the blind annotation files.

Usage: python3 -I build_tabfact_sample.py TABFACT_RAW_DIR OUT_DIR
TABFACT_RAW_DIR holds the files fetched from github.com/wenhuchen/Table-Fact-Checking (MIT license):
collected_data/r1_training_all.json (simple channel), collected_data/r2_training_all.json (complex channel),
data/test_id.json. Tables are fetched from data/all_csv. Sample: 15 entailed and 15 refuted statements from
each channel, test split only, one statement per table, tables with at most 50 rows and rectangular rows.
"""
import csv
import hashlib
import json
import random
import sys
import urllib.request
from pathlib import Path

SEED = 20261218
BASE = "https://raw.githubusercontent.com/wenhuchen/Table-Fact-Checking/master/data/all_csv/"
PER_CELL = 15
SOURCES = ("collected_data/r1_training_all.json", "collected_data/r2_training_all.json", "data/test_id.json",
           "LICENSE")


def fetch_table(table_id):
    """Columns and rows of a TabFact table (cells separated by '#'), or None when ragged or too long."""
    with urllib.request.urlopen(BASE + table_id, timeout=60) as response:
        lines = response.read().decode("utf-8").splitlines()
    cells = [line.split("#") for line in lines if line.strip()]
    if len(cells) < 3 or len(cells) > 51 or len({len(c) for c in cells}) != 1:
        return None
    return cells[0], cells[1:]


def markdown(columns, rows):
    """Markdown table of the raw cells."""
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    return "\n".join(lines + ["| " + " | ".join(r) + " |" for r in rows])


def main():
    """Draw the sample, fetch its tables, and write the sheet, answer templates, and key."""
    raw, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    channels = {"simple": json.loads((raw / SOURCES[0]).read_text()), "complex": json.loads((raw / SOURCES[1]).read_text())}
    test = set(json.loads((raw / SOURCES[2]).read_text()))
    rng = random.Random(SEED)
    picked = []
    for channel, data in channels.items():
        for label, name in ((1, "tabfact_true"), (0, "tabfact_false")):
            pool = [(t, s) for t, (sts, labs, _) in sorted(data.items()) if t in test
                    for s, lab in zip(sts, labs) if lab == label]
            rng.shuffle(pool)
            taken = {p[0] for p in picked}
            got = 0
            for table_id, statement in pool:
                if got == PER_CELL:
                    break
                if table_id in taken:
                    continue
                table = fetch_table(table_id)
                if table is None:
                    continue
                taken.add(table_id)
                picked.append((table_id, statement, name, channel, data[table_id][2], table))
                got += 1
            print(channel, name, got, file=sys.stderr)
    rng.shuffle(picked)
    key, sheet = [], ["# Label check, set H: read each table and decide the label of the claim\n"]
    for n, (table_id, statement, name, channel, caption, (columns, rows)) in enumerate(picked, 1):
        item = f"T{n:03d}"
        sheet += [f"## {item}\n", f"**Table caption:** {caption}\n", f"**Claim:** {statement}\n", markdown(columns, rows), ""]
        key.append({"item": item, "table_id": table_id, "stratum": name, "channel": channel,
                    "g": "true" if name == "tabfact_true" else "false"})
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "tabfact_sheet.md").write_text("\n".join(sheet) + "\n", encoding="utf-8")
    (out_dir / "tabfact_key.json").write_text(json.dumps(key, indent=1) + "\n", encoding="utf-8")
    hashes = [f"{hashlib.sha256((raw / s).read_bytes()).hexdigest()}  {s}" for s in SOURCES]
    (out_dir / "tabfact_source_hashes.txt").write_text("\n".join(hashes) + "\n", encoding="utf-8")
    for who in ("annotator_1", "annotator_2"):
        with open(out_dir / f"tabfact_{who}.csv", "w", newline="", encoding="utf-8") as dst:
            writer = csv.writer(dst)
            writer.writerow(["item", "label", "complete_list", "note"])
            writer.writerows([[k["item"], "", "", ""] for k in key])
    print(json.dumps({"items": len(key)}))


if __name__ == "__main__":
    main()
