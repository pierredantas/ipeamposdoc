"""Draw the 50-question pilot from the frozen claim set and recount the pool of non-true claims.

Usage: python3 -I draw_pilot.py TABLEBENCH_JSONL
Writes pilot_ids.txt and main_ids.txt (one question id per line). Seed 20261220.
"""
import collections
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_annotation_sample as base  # pylint: disable=wrong-import-position
import outside_schema  # pylint: disable=wrong-import-position

HERE = Path(__file__).resolve().parent
SEED = 20261220
PILOT = 50


def main():
    """Draw the pilot and print the supply of the main pool."""
    frozen = [r["id"] for r in base.read(HERE / "claim_set_v1.jsonl")]
    questions = {q["id"]: q for q in base.read(sys.argv[1])}
    ids = sorted(frozen)
    random.Random(SEED).shuffle(ids)
    pilot, main_ids = sorted(ids[:PILOT]), sorted(ids[PILOT:])
    (HERE / "pilot_ids.txt").write_text("\n".join(pilot) + "\n", encoding="utf-8")
    (HERE / "main_ids.txt").write_text("\n".join(main_ids) + "\n", encoding="utf-8")
    pilot_tables = {outside_schema.table_hash(*base.raw_table(questions[i])) for i in pilot}
    outside = [o for o in base.read(HERE / "outside_schema_v1.jsonl") if o["held_out"]]
    left = [o for o in outside if outside_schema.table_hash(*base.raw_table(questions[o["question_ids"][0]])) not in pilot_tables]
    by_kind = collections.Counter(o["kind"] for o in left)
    print(json.dumps({"frozen": len(frozen), "pilot": len(pilot), "main": len(main_ids),
                      "false_claims_main": len(main_ids), "outside_held_out": len(outside),
                      "outside_after_pilot_tables": len(left), "by_kind": dict(by_kind),
                      "pool_n": len(main_ids) + len(left), "need": 632}))


if __name__ == "__main__":
    main()
