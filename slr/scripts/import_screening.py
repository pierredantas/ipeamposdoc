"""Append validated subagent decisions (T_out_NN.csv or Ab_out_NN.csv) to screening.csv.

Usage from slr/: python3 scripts/import_screening.py <prompt_id> <out_dir> <batch_prefix> <first> <last> [width] [screener] [actor_type] [model]

Defaults: width 2, screener claude, actor_type ai, model claude-sonnet-5-5. For a third party pass
e.g. `3 acme human ""` so the ledger does not credit the decisions to Claude.
"""
import csv
import sys
from datetime import datetime, timezone

prompt, d, prefix, first, last = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
width = int(sys.argv[6]) if len(sys.argv) > 6 else 2
screener = sys.argv[7] if len(sys.argv) > 7 else "claude"
actor = sys.argv[8] if len(sys.argv) > 8 else "ai"
model = sys.argv[9] if len(sys.argv) > 9 else "claude-sonnet-5-5"
done = {r["id"] for r in csv.DictReader(open("screening.csv", encoding="utf-8")) if r["stage"] == "ta" and r["screener"] == screener}
now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
out = []
for n in range(first, last + 1):
    batch = {r["id"] for r in csv.DictReader(open(f"{d}/{prefix}_batch_{n:0{width}d}.csv", encoding="utf-8"))}
    rows = list(csv.DictReader(open(f"{d}/{prefix}_out_{n:0{width}d}.csv", encoding="utf-8")))
    ids = [r["id"] for r in rows]
    ok = set(ids) == batch and len(ids) == len(batch) and all(
        r["stage"] == "ta" and ((r["decision"] == "include" and not r["reason_code"]) or (r["decision"] == "exclude" and r["reason_code"])) for r in rows)
    if not ok or batch & done:
        sys.exit(f"batch {n} invalid or already imported")
    out += [[r["id"], "ta", r["decision"], r["reason_code"], screener, actor, model, prompt, now, "", "", "", "", r["note"]] for r in rows]
with open("screening.csv", "a", newline="", encoding="utf-8") as f:
    csv.writer(f, lineterminator="\n").writerows(out)
print("imported", len(out))
