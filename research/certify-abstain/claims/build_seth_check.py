"""Draw a blind label check of set H: 40 refuted and 20 entailed statements, shuffled, no key fields in the sheet.

Usage: python3 -I build_seth_check.py OUT_DIR
Items are H001 to H060 (seed 20261223); refuted: 20 simple, 20 complex; entailed: 10 simple, 10 complex.
"""
import csv
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_annotation_sample as base  # pylint: disable=wrong-import-position

HERE = Path(__file__).resolve().parent
SEED = 20261223
QUOTA = {("false", "simple"): 20, ("false", "complex"): 20, ("true", "simple"): 10, ("true", "complex"): 10}


def main():
    """Write the sheet, the answer templates, and the key."""
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    pool = base.read(HERE / "set_h_v0.jsonl")
    rng = random.Random(SEED)
    picked = []
    for (g, channel), quota in QUOTA.items():
        group = sorted((r for r in pool if r["g"] == g and r["channel"] == channel), key=lambda r: r["id"])
        rng.shuffle(group)
        picked += group[:quota]
    rng.shuffle(picked)
    sheet, key = ["# Label check: read each table and decide the label of the claim\n"], []
    for n, row in enumerate(picked, 1):
        item_id = f"H{n:03d}"
        sheet += [f"## {item_id}\n", f"**Claim:** {row['claim']}\n", base.markdown(row["columns"], row["rows"]), ""]
        key.append({"item": item_id, "set_h_id": row["id"], "table_id": row["table_id"], "channel": row["channel"],
                    "g": row["g"]})
    (out_dir / "seth_sheet.md").write_text("\n".join(sheet) + "\n", encoding="utf-8")
    (out_dir / "seth_key.json").write_text(json.dumps(key, indent=1) + "\n", encoding="utf-8")
    for who in ("annotator_1", "annotator_2"):
        with open(out_dir / f"seth_{who}.csv", "w", newline="", encoding="utf-8") as dst:
            writer = csv.writer(dst)
            writer.writerow(["item", "label", "complete_list", "note"])
            writer.writerows([[k["item"], "", "", ""] for k in key])
    print(json.dumps({"items": len(key), "refuted": sum(k["g"] == "false" for k in key), "seed": SEED}))


if __name__ == "__main__":
    main()
