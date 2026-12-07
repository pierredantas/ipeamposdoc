"""Mark records that lack a block A or block B term in title, abstract, and author keywords (protocol v5, item 8).

Run from the slr/ folder: python3 scripts/prefilter.py [--write]
"""
import csv
import glob
import re
import sys
import collections
from datetime import datetime, timezone

sys.path.insert(0, "scripts")
import load_records as L

A = re.compile(r"hallucinat|factual[\s-]error|factual[\s-]consistency|factuality|unfaithful|unsupported[\s-]claim|confabulat", re.I)
B = re.compile(r"language[\s-]model|\bLLM|text[\s-]generation|generative[\s-]AI", re.I)
KEYWORD_COLUMNS = {
    "scopus_2026-12-04_protocol.csv": "Author Keywords",
    "ieee_2026-12-04_*.csv": "Author Keywords",
    "wos_2026-12-04_p*.csv": "Author Keywords",
}


def keywords_by_file():
    """Map (export file, row position) to the author keywords of that row."""
    out = {}
    for pattern, col in KEYWORD_COLUMNS.items():
        for path in sorted(glob.glob(L.EX + pattern)):
            for n, r in enumerate(L.rd(path)):
                out[(path.split("/")[-1], n)] = r.get(col, "")
    for path in sorted(glob.glob(L.EX + "acm_2026-12-04_p*.bib")):
        for n, d in enumerate(L.bib(path)):
            out[(path.split("/")[-1], n)] = d.get("keywords", "")
    return out


def main(write):
    L.load_sources()
    position = collections.defaultdict(int)
    kw = keywords_by_file()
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
    anchors = {x["kept_id"] for x in log if x["stage"] == "dup"}
    decided = {x["id"] for x in log if x["stage"] == "ta"}
    pending = [r for r in rows if r["id"] not in gone]
    kept_for_screening = anchors | decided
    out, reasons = [], collections.Counter()
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    for r in pending:
        text = f"{r['title']} {r['abstract']} {r['kw']}"
        missing = [n for n, pat in (("A", A), ("B", B)) if not pat.search(text)]
        if missing and r["id"] in kept_for_screening:
            reasons["not removed: anchor of a duplicate or already screened"] += 1
        elif missing:
            reasons["+".join(missing)] += 1
            out.append([r["id"], "auto", "remove", "", "claude", "ai", L.MODEL, "prefilter_v1", now, "", "", "", "",
                        f"tool: scripts/prefilter.py; no block {' or '.join(missing)} term in title, abstract, or author keywords"])
    print(f"pending {len(pending)}; removed {len(out)}; {dict(reasons)}; remaining {len(pending) - len(out)}")
    print("removed by source:", dict(collections.Counter(next(r["source"] for r in pending if r["id"] == o[0]) for o in out)))
    if write:
        with open("screening.csv", "a", newline="", encoding="utf-8") as f:
            csv.writer(f, lineterminator="\n").writerows(out)
    return out


if __name__ == "__main__":
    main("--write" in sys.argv)
