"""Validate and append decisions downloaded from a screening sheet (id,stage,decision,reason_code,note).

Usage from slr/: python3 scripts/import_sheet.py <sheet_csv> <prompt_id> <screener> <actor_type> <model> [--write]
Without --write it only validates and prints counts. Rejects blank decisions, an exclude without a code, an include with
a code, unknown ids, and duplicate ids. Ids that already hold a ta decision from the same screener are skipped, so
a later, longer download of the same sheet imports only its new rows.
"""
import csv
import glob
import sys
from datetime import datetime, timezone

path, prompt, screener, actor, model = sys.argv[1:6]
write = "--write" in sys.argv
known = {r["id"] for f in glob.glob("handoff/in/Ab_batch_*.csv") for r in csv.DictReader(open(f, encoding="utf-8"))}
done = {r["id"] for r in csv.DictReader(open("screening.csv", encoding="utf-8")) if r["stage"] == "ta" and r["screener"] == screener}
rows = list(csv.DictReader(open(path, encoding="utf-8")))
ids = [r["id"] for r in rows]
errors = []
if len(set(ids)) != len(ids):
    errors.append("duplicate ids")
for r in rows:
    ok = r["decision"] in ("include", "exclude") and ((r["decision"] == "include") == (not r["reason_code"])) and (
        not r["reason_code"] or r["reason_code"] in {f"R{n}" for n in range(1, 8)})
    if not ok:
        errors.append(f"bad decision or code: {r['id']}")
    if r["id"] not in known:
        errors.append(f"unknown id: {r['id']}")
if errors:
    sys.exit("rejected, nothing written:\n" + "\n".join(errors[:20]) + f"\n{len(errors)} problems")
skipped = sum(r["id"] in done for r in rows)
rows = [r for r in rows if r["id"] not in done]
print(f"skipped {skipped} already imported")
print(f"valid: {len(rows)} rows, include {sum(r['decision'] == 'include' for r in rows)}, exclude {sum(r['decision'] == 'exclude' for r in rows)}")
if write:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with open("screening.csv", "a", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(
            [r["id"], "ta", r["decision"], r["reason_code"], screener, actor, model, prompt, now, "", "", "", "", r["note"]] for r in rows)
    print("imported", len(rows))
