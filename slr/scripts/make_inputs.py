"""Write the screening input (id, year, venue, title, abstract, stratum) for every pending record to screening_input.csv.

screening_input.csv holds abstracts from databases whose terms forbid redistribution and is listed in .gitignore.
Run from the slr/ folder: python3 scripts/make_inputs.py
"""
import collections
import csv
import sys

sys.path.insert(0, "scripts")
import load_records as L
import prefilter as P


def main():
    L.load_sources()
    position = collections.defaultdict(int)
    kw = P.keywords_by_file()
    for r in L.rows:
        r["kw"] = kw.get((r["export_file"], position[r["export_file"]]), "")
        position[r["export_file"]] += 1
    rows = [r for r in L.rows if len(L.ntitle(r["title"])) >= 12]
    counter = collections.Counter()
    for r in rows:
        counter[r["query_id"]] += 1
        r["id"] = f"{r['query_id']}-{counter[r['query_id']]:05d}"
    log = list(csv.DictReader(open("screening.csv", encoding="utf-8")))
    gone = {x["id"] for x in log if x["stage"] in ("dup", "auto")}
    decided = {x["id"] for x in log if x["stage"] == "ta"}
    with open("screening_input.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "stratum", "year", "venue", "title", "abstract"])
        n = 0
        for r in rows:
            if r["id"] in gone or r["id"] in decided:
                continue
            stratum = "T" if P.A.search(r["title"]) or P.A.search(r["kw"]) else "Ab"
            w.writerow([r["id"], stratum, r["year"], r["venue"], r["title"], r["abstract"] or "[no abstract]"])
            n += 1
    print("records written:", n)


if __name__ == "__main__":
    main()
