"""Load the OpenAlex citation exports into records.csv, searches.csv, and screening.csv (dup, auto rows).

Rules: prompts/dedup_v1.md for duplicates against existing records and within the stream, prompts/prefilter_v2.md for removal.
Run from slr/: python3 scripts/load_citations.py [--write]
"""
import collections
import csv
import glob
import json
import sys
from datetime import datetime, timezone

sys.path.insert(0, "scripts")
import load_records as L
import prefilter as P

QUERIES = [("ji2023", "backward"), ("ji2023", "forward"), ("huang2025", "backward"), ("huang2025", "forward"),
           ("alansari2026", "backward"), ("alansari2026", "forward"), ("li2026", "backward"), ("li2026", "forward")]
SEEDS = {"ji2023": "Ji et al. 2023 (doi 10.1145/3571730)", "huang2025": "Huang et al. 2025 (doi 10.1145/3703155)",
         "alansari2026": "Alansari and Luqman (doi 10.1016/j.cosrev.2026.100970; arXiv 2510.06265)",
         "li2026": "Li et al. (doi 10.1109/tcss.2026.3661295; arXiv 2507.02870)"}
FIRST_QUERY = 10


def abstract(w):
    ii = w.get("abstract_inverted_index")
    if not ii:
        return ""
    return " ".join(word for _, word in sorted((p, word) for word, ps in ii.items() for p in ps))


def main(write):
    existing = list(csv.DictReader(open("records.csv", encoding="utf-8")))
    log = list(csv.DictReader(open("screening.csv", encoding="utf-8")))
    kept_of = {x["id"]: x["kept_id"] for x in log if x["stage"] == "dup"}
    removed = {x["id"] for x in log if x["stage"] == "auto"}

    def survivor(rid):
        while rid in kept_of:
            rid = kept_of[rid]
        return None if rid in removed else rid

    live = {r["id"] for r in existing if survivor(r["id"]) == r["id"]}
    existing_all = existing
    existing = [r for r in existing_all if r["id"] in live]
    by_doi, by_ty, by_t, studies = {}, {}, collections.defaultdict(list), 0
    for r in existing_all:
        studies = max(studies, int(r["study_id"][1:]))
    for r in existing:
        d = L.ndoi(r["doi"])
        if d:
            by_doi.setdefault(d, r)
        by_ty.setdefault((L.ntitle(r["title"]), r["year"]), r)
        by_t[L.ntitle(r["title"])].append(r)
        studies = max(studies, int(r["study_id"][1:]))
    new, short, hits, counter = [], [], collections.Counter(), collections.Counter()
    for k, (seed, kind) in enumerate(QUERIES):
        q = f"Q{FIRST_QUERY + k}"
        f = f"openalex_2026-12-04_{seed}_{kind}.txt"
        for line in open("exports/" + f, encoding="utf-8"):
            w = json.loads(line)
            hits[q] += 1
            title = " ".join((w.get("title") or "").split())
            if len(L.ntitle(title)) < 12:
                short.append((q, w.get("publication_year"), title))
                continue
            counter[q] += 1
            loc = (w.get("primary_location") or {}).get("source") or {}
            new.append(dict(q=q, f=f, id=f"{q}-{counter[q]:05d}", title=title, year=str(w.get("publication_year") or 0),
                            doi=(w.get("doi") or "").replace("https://doi.org/", ""), venue=loc.get("display_name") or "OpenAlex",
                            authors="; ".join(a["author"]["display_name"] for a in w.get("authorships", [])[:50]),
                            abstract=" ".join(abstract(w).split()), oa=w["id"]))
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    seen, screening, study_of, stats = {}, [], {}, collections.Counter()
    for r in new:
        r["removed"] = None
        if int(r["year"]) < 2018:
            r["removed"] = ("R6", "publication year before 2018", "pre-2018")
        elif not P.A.search(r["title"] + " " + r["abstract"]):
            r["removed"] = ("", "no block A term in title or abstract", "no block A")
        if r["removed"]:
            code, why, label = r["removed"]
            screening.append([r["id"], "auto", "remove", code, "claude", "ai", L.MODEL, "prefilter_v2", now, "", "", "", "", f"tool: scripts/load_citations.py; {why}"])
            stats[label] += 1
            studies += 1
            r["study_id"] = f"S{studies:05d}"
    for r in new:
        if r["removed"]:
            continue
        match = None
        d = L.ndoi(r["doi"])
        if d and d in by_doi:
            match, how = by_doi[d], "doi"
        elif (L.ntitle(r["title"]), r["year"]) in by_ty:
            match, how = by_ty[(L.ntitle(r["title"]), r["year"])], "title_year"
        else:
            first = (d and seen.get(("doi", d))) or seen.get(("ty", L.ntitle(r["title"]), r["year"]))
            if first:
                match, how = first, "doi" if d and ("doi", d) in seen else "title_year"
        if match is not None:
            r["study_id"] = match["study_id"]
            screening.append([r["id"], "dup", "remove", "", "claude", "ai", L.MODEL, "dedup_v1", now, match["id"], "", "", "", f"script load_citations.py, match {how}"])
            stats["duplicate"] += 1
            continue
        near = [x for x in by_t.get(L.ntitle(r["title"]), []) if 1 <= abs(int(x["year"]) - int(r["year"])) <= 3] if len(L.ntitle(r["title"])) >= 30 else []
        if near:
            r["study_id"] = near[0]["study_id"]
        else:
            studies += 1
            r["study_id"] = f"S{studies:05d}"
        if d:
            seen[("doi", d)] = r
        seen[("ty", L.ntitle(r["title"]), r["year"])] = r
        stats["pending"] += 1
        r["pending"] = True
    print("hits per query:", dict(hits)); print("loaded per query:", dict(counter)); print("not loaded, short title:", len(short), short[:3])
    print("outcomes:", dict(stats))
    if not write:
        return new
    with open("records.csv", "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        for r in new:
            w.writerow([r["id"], r["study_id"], r["title"], r["authors"], r["year"], r["venue"], r["doi"], "OpenAlex", "citation", "other", r["q"], "2026-12-04", r["f"]])
    with open("screening.csv", "a", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerows(screening)
    with open("searches.csv", "a", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        for k, (seed, kind) in enumerate(QUERIES):
            q = f"Q{FIRST_QUERY + k}"
            filt = "cites:<seed work id>, one request per publication year 2018 to 2027" if kind == "forward" else "openalex:<referenced work ids>, 50 per request"
            w.writerow([q, "other", "OpenAlex", f"OpenAlex API (api.openalex.org/works), {kind} citation search from {SEEDS[seed]}", "2026-12-04",
                        f"{'works citing' if kind == 'forward' else 'works referenced by'} the seed survey", filt, "none", "none", hits[q], counter[q], ""])
    with open("citation_new.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n"); w.writerow(["id", "year", "venue", "title", "abstract"])
        w.writerows([r["id"], r["year"], r["venue"], r["title"], r["abstract"] or "[no abstract]"] for r in new if r.get("pending"))


if __name__ == "__main__":
    main("--write" in sys.argv)
