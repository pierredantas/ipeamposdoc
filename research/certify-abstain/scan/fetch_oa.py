"""Download open-access PDFs found through OpenAlex for the candidates that fetch_fulltext.py cannot reach.

Usage from this folder: python3 -I fetch_oa.py
Reads openalex_oa.json (id -> pdf url), writes fulltext/<id>.pdf and .txt, and appends rows to fulltext_manifest.csv.
"""
import csv
import hashlib
import json
import os
import subprocess
import time
import urllib.error
import urllib.request

UA = "slr-oa-fetcher/1.0"
FIELDS = ["id", "source", "url", "status", "bytes", "sha256", "chars", "fetched_at"]


def main():
    oa = json.load(open("openalex_oa.json"))
    done = {r["id"] for r in csv.DictReader(open("fulltext_manifest.csv", encoding="utf-8")) if r["status"] == "ok"}
    os.makedirs("fulltext", exist_ok=True)
    for paper_id, info in oa.items():
        if paper_id in done or not info.get("pdf"):
            continue
        row = {"id": paper_id, "source": "OpenAlex-OA", "url": info["pdf"], "status": "failed", "bytes": 0, "sha256": "", "chars": 0,
               "fetched_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
        try:
            req = urllib.request.Request(info["pdf"], headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=60) as resp:
                body = resp.read()
            if body.startswith(b"%PDF"):
                pdf = f"fulltext/{paper_id}.pdf"
                open(pdf, "wb").write(body)
                subprocess.run(["pdftotext", "-q", pdf, f"fulltext/{paper_id}.txt"], check=False, timeout=120)
                txt = f"fulltext/{paper_id}.txt"
                row.update(status="ok", bytes=len(body), sha256=hashlib.sha256(body).hexdigest(), chars=os.path.getsize(txt) if os.path.exists(txt) else 0)
            else:
                row["status"] = "not_pdf"
        except (urllib.error.URLError, TimeoutError, OSError) as err:
            row["status"] = type(err).__name__
        with open("fulltext_manifest.csv", "a", newline="", encoding="utf-8") as fh:
            csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n").writerow(row)
        print(paper_id, row["status"], row["chars"], flush=True)
        time.sleep(1.5)


if __name__ == "__main__":
    main()
