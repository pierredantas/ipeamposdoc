"""Run the arms on outside-schema claims and on set H, condition C0 only (the main run beyond set T).

Usage: python3 -I run_items.py KIND TABLEBENCH_JSONL OUT_JSONL [--arms S0,S1,S2,S3,S4,S4p] [--limit N]
KIND is `outside` (held-out claims of outside_schema_v1.jsonl on tables outside the pilot) or `seth`
(claims/set_h_v0.jsonl). Set T runs through smoke_arms.py with --ids main_ids.txt. Records carry `claim_id` and
`table` so the metrics pair arms by claim and cluster by table.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import outside_schema  # pylint: disable=wrong-import-position
import smoke_arms  # pylint: disable=wrong-import-position
import feasibility_translate as ft  # pylint: disable=wrong-import-position

HERE = Path(__file__).resolve().parent


def read_ids(name):
    """Ids of a list file, comments skipped."""
    with open(HERE / name, encoding="utf-8") as src:
        return {line.split("\t")[0].strip() for line in src if line.strip() and not line.startswith("#")}


def outside_items(source):
    """Held-out outside-schema claims on tables that the pilot did not use."""
    pilot = read_ids("pilot_ids.txt")
    with open(source, encoding="utf-8") as src:
        questions = {q["id"]: q for q in map(json.loads, src)}
    pilot_tables = {outside_schema.table_hash(*outside_schema.load_table(questions[i])) for i in pilot}
    with open(HERE / "outside_schema_v1.jsonl", encoding="utf-8") as src:
        claims = [json.loads(line) for line in src]
    for o in claims:
        qid = o["question_ids"][0]
        if not o["held_out"] or qid in pilot or o["table_hash"] in pilot_tables:
            continue
        columns, rows = outside_schema.load_table(questions[qid])
        yield {"claim_id": o["id"], "id": qid, "table": o["table_hash"], "g": "outside_schema", "kind": o["kind"],
               "claim": o["claim"], "columns": columns, "rows": rows}


def seth_items():
    """Set H statements with their own tables."""
    with open(HERE / "set_h_v0.jsonl", encoding="utf-8") as src:
        for row in map(json.loads, src):
            yield {"claim_id": row["id"], "id": row["id"], "table": row["table_id"], "g": row["g"],
                   "channel": row["channel"], "claim": row["claim"], "columns": row["columns"], "rows": row["rows"]}


def main():
    """Run every item through every arm and write one record per arm."""
    parser = argparse.ArgumentParser()
    for name in ("kind", "source", "out"):
        parser.add_argument(name)
    parser.add_argument("--arms", default="S0,S1,S2,S3,S4,S4p")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--rounds", type=int, default=2)
    parser.add_argument("--t", type=float, default=0.6)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    smoke_arms.ARGS = args
    ft.PROMPT = (ft.PROMPTS / "translate_v4.txt").read_text(encoding="utf-8")
    items = list(outside_items(args.source) if args.kind == "outside" else seth_items())
    if args.limit:
        items = items[:args.limit]
    done = set()
    if args.resume and Path(args.out).exists():
        with open(args.out, encoding="utf-8") as src:
            done = {(r["claim_id"], r["arm"]) for r in map(json.loads, src)}
    with open(args.out, "a", encoding="utf-8") as out:
        for item in items:
            for arm in args.arms.split(","):
                if (item["claim_id"], arm) in done:
                    continue
                result = smoke_arms.run_arm(arm, item["claim"], item["columns"], item["rows"])
                meta = {k: v for k, v in item.items() if k not in ("columns", "rows")}
                out.write(json.dumps({**result, **meta, "arm": arm, "condition": "C0", "arm_kind": result["kind"]}, ensure_ascii=False) + "\n")
                out.flush()
    print(json.dumps({"items": len(items), "arms": args.arms}))


if __name__ == "__main__":
    main()
