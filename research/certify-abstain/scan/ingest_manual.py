"""Match PDFs saved by hand to candidate records and add them to the scan corpus.

Usage from this folder: python3 -I ingest_manual.py [--dry-run] [folder]
Put the PDFs in manual/ (any file names). Each PDF is matched by the DOI printed on its first pages, then by title.
Matched files are copied to fulltext/<id>.pdf, converted to text, and logged in fulltext_manifest.csv (source
"institutional"). Files that do not match one candidate go to manual_unmatched.txt for a decision by hand.
"""
import argparse
import csv
import difflib
import hashlib
import json
import re
import shutil
import subprocess
import time
from pathlib import Path

FIELDS = ["id", "source", "url", "status", "bytes", "sha256", "chars", "fetched_at"]
DOI = re.compile(r"10\.\d{4,9}/[^\s\"<>]+", re.I)


def norm(text):
    return re.sub(r"[^a-z0-9]", "", text.lower())


def first_pages(pdf):
    out = subprocess.run(["pdftotext", "-q", "-l", "3", str(pdf), "-"], capture_output=True, text=True, check=False, timeout=60)
    return out.stdout


def candidates():
    cand = set(json.load(open("cand_ids.json")))
    rows = {}
    for row in csv.DictReader(open("../../../slr/records.csv", encoding="utf-8")):
        if row["id"] in cand:
            rows.setdefault(row["id"], row)
    return rows


def match(text, rows):
    found = {d.rstrip(".,;)").lower() for d in DOI.findall(text)}
    by_doi = [i for i, r in rows.items() if r["doi"].strip() and r["doi"].strip().lower().replace("https://doi.org/", "") in found]
    if len(by_doi) == 1:
        return by_doi[0], "doi"
    head = norm(text[:6000])
    by_title = [i for i, r in rows.items() if len(norm(r["title"])) > 15 and norm(r["title"]) in head]
    if len(by_title) == 1:
        return by_title[0], "title"
    scored = sorted(((difflib.SequenceMatcher(None, norm(r["title"]), head[:len(norm(r["title"])) + 80]).ratio(), i) for i, r in rows.items()), reverse=True)
    if scored and scored[0][0] > 0.9 and scored[0][0] - scored[1][0] > 0.1:
        return scored[0][1], "fuzzy"
    return None, "ambiguous" if len(by_doi) + len(by_title) > 1 else "none"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", nargs="?", default="manual")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    rows = candidates()
    done = {r["id"] for r in csv.DictReader(open("fulltext_manifest.csv", encoding="utf-8")) if r["status"] == "ok"}
    unmatched, counts = [], {}
    for pdf in sorted(Path(args.folder).glob("*.pdf")):
        paper_id, how = match(first_pages(pdf), rows)
        counts[how] = counts.get(how, 0) + 1
        if paper_id is None:
            unmatched.append(f"{pdf.name}\t{how}")
            continue
        status = "already have" if paper_id in done else ("would add" if args.dry_run else "added")
        print(f"{pdf.name} -> {paper_id} ({how}) {status}: {rows[paper_id]['title'][:70]}")
        if status != "added":
            continue
        dest = Path(f"fulltext/{paper_id}.pdf")
        shutil.copyfile(pdf, dest)
        subprocess.run(["pdftotext", "-q", str(dest), str(dest.with_suffix(".txt"))], check=False, timeout=120)
        txt = dest.with_suffix(".txt")
        row = {"id": paper_id, "source": "institutional", "url": "", "status": "ok", "bytes": dest.stat().st_size,
               "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(), "chars": txt.stat().st_size if txt.exists() else 0,
               "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        with open("fulltext_manifest.csv", "a", newline="", encoding="utf-8") as fh:
            csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n").writerow(row)
        done.add(paper_id)
    if not args.dry_run:
        Path("manual_unmatched.txt").write_text("\n".join(unmatched) + ("\n" if unmatched else ""))
    print("matched by:", counts, "| unmatched:", len(unmatched))


if __name__ == "__main__":
    main()
