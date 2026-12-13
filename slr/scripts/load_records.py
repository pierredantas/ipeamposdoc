"""Load the exports into records.csv, write dup and auto rows into screening.csv, and fill n_added.

Rule: prompts/dedup_v1.md. Run from the slr/ folder: python3 scripts/load_records.py [--write]
"""
import collections
import csv
import glob
import re
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from xml.sax.saxutils import escape

EX = "exports/"
MODEL = "claude-sonnet-5-5"
PRIORITY = ["ACM Digital Library", "IEEE Xplore", "Scopus", "Web of Science", "ACL Anthology", "arXiv"]
RETRIEVED = {"Q2": "2026-12-03", "Q3": "2026-12-03"}
rows = []


def add(q, src, f, title, authors, year, venue, doi, abstract, extid=""):
    rows.append(dict(query_id=q, source=src, export_file=f, title=" ".join(str(title).split()),
                     authors=" ".join(str(authors).split()), year=str(year).strip(),
                     venue=" ".join(str(venue).split()), doi=str(doi).strip(),
                     abstract=" ".join(str(abstract).split()), extid=str(extid)))


def rd(p):
    return list(csv.DictReader(open(p, encoding="utf-8-sig")))


def bib(path):
    t = open(path, encoding="utf-8").read()
    pat = (r'(\w+)\s*=\s*(?:\{((?:[^{}]|\{(?:[^{}]|\{[^{}]*\})*\})*)\}|"((?:[^"\\]|\\.)*)"|(\w+))\s*,?\s*(?=\n|\Z|\})')
    for e in [e for e in re.split(r"\n(?=@\w+\{)", t) if e.strip().startswith("@")]:
        d = {}
        for m in re.finditer(pat, e, re.S):
            d[m.group(1).lower()] = next(g for g in m.groups()[1:] if g is not None)
        yield d


def load_sources():
    for r in rd(EX + "scopus_2026-12-04_protocol.csv"):
        add("Q4", "Scopus", "scopus_2026-12-04_protocol.csv", r["Title"], r["Authors"], r["Year"], r["Source title"], r["DOI"], r["Abstract"], r["EID"])
    for p in sorted(glob.glob(EX + "wos_2026-12-04_p*.csv")):
        for r in rd(p):
            add("Q5", "Web of Science", p.split("/")[-1], r["Article Title"], r["Authors"], r["Publication Year"], r["Source Title"], r["DOI"], r["Abstract"], r["UT (Unique WOS ID)"])
    for q, pat in (("Q6", "ieee_2026-12-04_title.csv"), ("Q7", "ieee_2026-12-04_abstract_s*.csv"), ("Q8", "ieee_2026-12-04_keywords.csv")):
        for p in sorted(glob.glob(EX + pat)):
            for r in rd(p):
                add(q, "IEEE Xplore", p.split("/")[-1], r["Document Title"], r["Authors"], r["Publication Year"], r["Publication Title"], r["DOI"], r["Abstract"])
    for p in sorted(glob.glob(EX + "acm_2026-12-04_p*.bib")):
        for d in bib(p):
            add("Q9", "ACM Digital Library", p.split("/")[-1], d.get("title", ""), d.get("author", ""), d.get("year", ""), d.get("journal") or d.get("booktitle", ""), d.get("doi", ""), d.get("abstract", ""))
    for d in bib(EX + "acl_anthology_2026-12-03.bib"):
        add("Q2", "ACL Anthology", "acl_anthology_2026-12-03.bib", d.get("title", ""), d.get("author", ""), d.get("year", ""), d.get("booktitle") or d.get("journal", ""), d.get("doi", ""), d.get("abstract", ""), d.get("url", ""))
    ns = {"a": "http://www.w3.org/2005/Atom", "x": "http://arxiv.org/schemas/atom"}
    seen = set()
    for p in sorted(glob.glob(EX + "arxiv_v2_2026-12-03_*.xml")):
        for e in ET.parse(p).getroot().findall("a:entry", ns):
            base = re.sub(r"v\d+$", "", e.find("a:id", ns).text.strip().split("/abs/")[-1])
            if base in seen:
                continue
            seen.add(base)
            au = "; ".join(x.find("a:name", ns).text for x in e.findall("a:author", ns))
            doi, jr = e.find("x:doi", ns), e.find("x:journal_ref", ns)
            add("Q3", "arXiv", p.split("/")[-1], escape(e.find("a:title", ns).text), au, e.find("a:published", ns).text[:4],
                jr.text if jr is not None else "arXiv", doi.text if doi is not None else "", e.find("a:summary", ns).text, base)


def ndoi(d):
    return re.sub(r"^https?://(dx\.)?doi\.org/", "", d.lower().strip())


def ntitle(t):
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\\['\"`^~=.]\{?\w\}?", "", t.lower()))


def main(write):
    load_sources()
    short = [r for r in rows if len(ntitle(r["title"])) < 12]
    rows[:] = [r for r in rows if len(ntitle(r["title"])) >= 12]
    for r in short:
        print("not loaded, title under 12 letters or digits:", r["query_id"], r["year"], repr(r["title"]))
    counter = collections.Counter()
    for r in rows:
        counter[r["query_id"]] += 1
        r["id"] = f"{r['query_id']}-{counter[r['query_id']]:05d}"
        r["nt"] = ntitle(r["title"])
        r["y"] = int(r["year"])
    n = len(rows)
    dup_par, study_par = list(range(n)), list(range(n))

    def find(par, x):
        while par[x] != x:
            par[x] = par[par[x]]
            x = par[x]
        return x

    def union(par, a, b):
        par[find(par, a)] = find(par, b)

    by_doi, by_ext, by_ty, by_t = {}, {}, collections.defaultdict(list), collections.defaultdict(list)
    match = {}
    for i, r in enumerate(rows):
        d = ndoi(r["doi"])
        if d:
            if d in by_doi:
                union(dup_par, i, by_doi[d]); match[i] = "doi"
            else:
                by_doi[d] = i
        if r["extid"] and r["source"] != "ACL Anthology":
            k = (r["source"], r["extid"])
            if k in by_ext:
                union(dup_par, i, by_ext[k]); match.setdefault(i, "source_id")
            else:
                by_ext[k] = i
        by_ty[(r["nt"], r["y"])].append(i)
        by_t[r["nt"]].append(i)
    for idx in by_ty.values():
        for a in idx:
            for b in idx:
                if a < b and rows[a]["source"] != rows[b]["source"] and find(dup_par, a) != find(dup_par, b):
                    union(dup_par, a, b); match.setdefault(b, "title_year")
    near = 0
    for i in range(n):
        union(study_par, i, find(dup_par, i))
    for t, idx in by_t.items():
        if len(t) < 30:
            continue
        for a in idx:
            for b in idx:
                if a < b and rows[a]["source"] != rows[b]["source"] and 1 <= abs(rows[a]["y"] - rows[b]["y"]) <= 3 and find(study_par, a) != find(study_par, b):
                    union(study_par, a, b); near += 1
    studies = {}
    for i in range(n):
        studies.setdefault(find(study_par, i), len(studies) + 1)
        rows[i]["study_id"] = f"S{studies[find(study_par, i)]:05d}"
    groups = collections.defaultdict(list)
    for i in range(n):
        groups[find(dup_par, i)].append(i)
    pre = {i for i, r in enumerate(rows) if r["y"] < 2018}
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    screening, dups = [], 0
    rank = lambda i: (PRIORITY.index(rows[i]["source"]), 0 if rows[i]["abstract"] else 1, rows[i]["id"])
    for g in groups.values():
        if any(i in pre for i in g):
            continue
        keep = min(g, key=rank)
        for i in g:
            if i != keep:
                dups += 1
                screening.append([rows[i]["id"], "dup", "remove", "", "claude", "ai", MODEL, "dedup_v1", now, rows[keep]["id"], "", "", "", f"script load_records.py, match {match.get(i, 'doi')}"])
    for i in sorted(pre):
        screening.append([rows[i]["id"], "auto", "remove", "R6", "claude", "ai", MODEL, "dedup_v1", now, "", "", "", "", "tool: scripts/load_records.py; publication year before 2018"])
    print(f"records {n}; studies {len(studies)}; dup rows {dups}; pre-2018 auto rows {len(pre)}; near matches grouped by study {near}")
    print("per query:", dict(counter))
    print("short titles (<12 characters):", sum(1 for r in rows if len(r["nt"]) < 12))
    if not write:
        return
    with open("records.csv", "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        for r in rows:
            w.writerow([r["id"], r["study_id"], r["title"], r["authors"], r["year"], r["venue"], r["doi"], r["source"], "database", "db", r["query_id"], RETRIEVED.get(r["query_id"], "2026-12-04"), r["export_file"]])
    with open("screening.csv", "a", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(screening)
    with open("searches.csv", newline="", encoding="utf-8") as f:
        srch = list(csv.reader(f))
    col = srch[0].index("n_added")
    for s in srch[1:]:
        s[col] = str(counter.get(s[0], 0))
    with open("searches.csv", "w", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(srch)


if __name__ == "__main__":
    main("--write" in sys.argv)
