"""Download open full texts for records pending retrieval and extract their text.

Usage from slr/: python3 scripts/fetch_fulltext.py <records_csv> [--per-source N] [--sources arXiv,ACL Anthology]
<records_csv> needs the records.csv columns id, title, doi, source, export_file. Supported: arXiv (PDF link from the
export XML, one request per 3 s as the arXiv API terms ask) and ACL Anthology (url field of the export bib).
Writes fulltext/<id>.pdf and fulltext/<id>.txt (gitignored) and appends one row per attempt to fulltext_manifest.csv.
Ids already in the manifest with status ok are skipped, so a stopped run resumes. It writes no screening decision;
retrieval and not_retrieved rows are a separate, approved step.
"""
import argparse
import csv
import hashlib
import html
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

UA = "slr-fulltext-fetcher/1.0"
DELAY = {"arXiv": 3.0, "ACL Anthology": 1.0}
MANIFEST = "fulltext_manifest.csv"
FIELDS = ["id", "source", "url", "status", "bytes", "sha256", "chars", "fetched_at"]
ATOM = {"a": "http://www.w3.org/2005/Atom"}


def norm(title):
    return re.sub(r"[^a-z0-9]", "", html.unescape(title).replace("\\", "").lower())


def arxiv_urls(export_file):
    urls = {}
    for entry in ET.parse(f"exports/{export_file}").getroot().findall("a:entry", ATOM):
        link = entry.find("a:link[@title='pdf']", ATOM)
        if link is not None:
            urls[norm(entry.find("a:title", ATOM).text)] = link.get("href")
    return urls


def acl_urls():
    urls = {}
    for block in re.split(r"\n@", open("exports/acl_anthology_2026-12-03.bib", encoding="utf-8").read()):
        title = re.search(r'\btitle\s*=\s*"(.*?)",?\n', block, flags=re.S)
        url = re.search(r'\burl\s*=\s*"(https://aclanthology\.org/[^"]+?)/?"', block)
        if title and url:
            urls[norm(title.group(1))] = url.group(1) + ".pdf"
    return urls


def download(url):
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503):
                return e.code, b""
        except (urllib.error.URLError, TimeoutError):
            pass
        time.sleep(10 * (attempt + 1))
    return 0, b""


def extract(pdf_path, txt_path):
    subprocess.run(["pdftotext", "-q", pdf_path, txt_path], check=False, timeout=120)
    return os.path.getsize(txt_path) if os.path.exists(txt_path) else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("records_csv")
    ap.add_argument("--per-source", type=int, default=0, help="stop after N attempts per source (0 = all)")
    ap.add_argument("--sources", default="arXiv,ACL Anthology")
    args = ap.parse_args()
    sources = args.sources.split(",")
    os.makedirs("fulltext", exist_ok=True)
    try:
        done = {r["id"] for r in csv.DictReader(open(MANIFEST, encoding="utf-8")) if r["status"] == "ok"}
    except FileNotFoundError:
        done = set()
        csv.writer(open(MANIFEST, "w", newline="", encoding="utf-8"), lineterminator="\n").writerow(FIELDS)
    records = [r for r in csv.DictReader(open(args.records_csv, encoding="utf-8")) if r["source"] in sources and r["id"] not in done]
    arxiv, acl = {}, acl_urls() if "ACL Anthology" in sources else {}
    for f in {r["export_file"] for r in records if r["source"] == "arXiv"}:
        arxiv.update(arxiv_urls(f))
    attempts = {s: 0 for s in sources}
    for rec in records:
        src = rec["source"]
        if args.per_source and attempts[src] >= args.per_source:
            continue
        attempts[src] += 1
        url = (arxiv if src == "arXiv" else acl).get(norm(rec["title"]), "")
        row = {"id": rec["id"], "source": src, "url": url, "status": "no_url", "bytes": 0, "sha256": "", "chars": 0,
               "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        if url:
            code, body = download(url)
            time.sleep(DELAY[src])
            if code == 200 and body.startswith(b"%PDF"):
                pdf = f"fulltext/{rec['id']}.pdf"
                open(pdf, "wb").write(body)
                row.update(status="ok", bytes=len(body), sha256=hashlib.sha256(body).hexdigest(), chars=extract(pdf, f"fulltext/{rec['id']}.txt"))
            else:
                row["status"] = f"http_{code}" if code != 200 else "not_pdf"
        with open(MANIFEST, "a", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n").writerow(row)
        print(rec["id"], row["status"], row["chars"], file=sys.stderr)


if __name__ == "__main__":
    main()
