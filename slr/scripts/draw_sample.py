"""Draw Pierre's human check for one stratum (protocol v5, item 8).

Usage from slr/: python3 scripts/draw_sample.py <stratum> <seed> <file_prefix> [prompt_id or results.csv] [input_file]
Writes <prefix>_ids.csv (ids and draw type, tracked), <prefix>_set.csv (abstracts, ignored), and a blank <prefix>_pierre.csv.
"""
import csv
import random
import sys

stratum, seed, prefix = sys.argv[1], int(sys.argv[2]), sys.argv[3]
prompt = sys.argv[4] if len(sys.argv) > 4 else "screening_v3"
source = sys.argv[5] if len(sys.argv) > 5 else "screening_input.csv"
inp = [r for r in csv.DictReader(open(source, encoding="utf-8")) if r["stratum"] == stratum]
claude = {}
decisions = csv.DictReader(open("screening.csv" if not prompt.endswith(".csv") else prompt, encoding="utf-8"))
for x in decisions:
    if prompt.endswith(".csv") or (x["stage"] == "ta" and x["screener"] == "claude" and x["prompt_id"] == prompt):
        claude[x["id"]] = x
ids = sorted(r["id"] for r in inp)
assert all(i in claude for i in ids)
rng = random.Random(seed)
random_part = sorted(rng.sample(ids, round(0.05 * len(ids))))
taken = set(random_part)
uncertain = [i for i in ids if "uncertain" in claude[i]["note"] and i not in taken]
unc_part = sorted(rng.sample(uncertain, round(0.10 * len(uncertain))))
draw = [(i, "random5") for i in random_part] + [(i, "uncertain10") for i in unc_part]
by_id = {r["id"]: r for r in inp}
with open(f"{prefix}_ids.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["id", "draw", "seed"])
    w.writerows([i, d, seed] for i, d in draw)
rows = sorted(draw)
with open(f"{prefix}_set.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["id", "year", "venue", "title", "abstract"])
    w.writerows([i, by_id[i]["year"], by_id[i]["venue"], by_id[i]["title"], by_id[i]["abstract"]] for i, _ in rows)
with open(f"{prefix}_pierre.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["id", "decision", "reason_code", "note"])
    w.writerows([i, "", "", ""] for i, _ in rows)
inc = sum(claude[i]["decision"] == "exclude" for i in random_part)
print(f"stratum {stratum}: {len(ids)} records; random {len(random_part)} (Claude excludes among them {inc}); uncertain pool {len(uncertain)}, drawn {len(unc_part)}; total {len(draw)}")
