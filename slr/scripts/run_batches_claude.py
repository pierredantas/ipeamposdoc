"""Screen handoff batches with the Anthropic API and write handoff/in/Ab_out_NNN.csv.

Usage from slr/: python3 scripts/run_batches_claude.py <first> <last> [model]
Reads the key from the environment variable ANTHROPIC_API_KEY. Batches whose output already validates are skipped.
Import afterwards with: python3 scripts/import_screening.py screening_v6 handoff/in Ab <first> <last> 3
"""
import csv
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request

from run_batches_gemini import FIELDS, parse

URL = "https://api.anthropic.com/v1/messages"
RETRY_CODES = {429, 500, 502, 503, 529}


def call(model, system, text, key):
    body = {
        "model": model,
        "max_tokens": 12000,
        "temperature": 0,
        "system": system,
        "messages": [{"role": "user", "content": "Screen these records. Return only the CSV rows, with the header line.\n\n" + text}],
    }
    headers = {"Content-Type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01"}
    req = urllib.request.Request(URL, json.dumps(body).encode(), headers)
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.load(r)["content"][0]["text"]


def screen(model, system, text, ids, key, n):
    for attempt in (1, 2, 3):
        try:
            rows = parse(call(model, system, text, key), ids)
            if rows:
                return rows
            print(n, "attempt", attempt, "reply failed validation")
        except urllib.error.HTTPError as e:
            print(n, "attempt", attempt, "HTTP", e.code, e.read().decode()[:300])
            if e.code not in RETRY_CODES:
                return None
            time.sleep(30)
        except (urllib.error.URLError, KeyError, IndexError, csv.Error, TimeoutError) as e:
            print(n, "attempt", attempt, "error:", type(e).__name__)
            time.sleep(10)
    return None


def main():
    first, last = int(sys.argv[1]), int(sys.argv[2])
    model = sys.argv[3] if len(sys.argv) > 3 else "claude-sonnet-5-5"
    key = os.environ["ANTHROPIC_API_KEY"]
    system = open("handoff/screening_v6.md", encoding="utf-8").read()
    for n in range(first, last + 1):
        src, dst = f"handoff/in/Ab_batch_{n:03d}.csv", f"handoff/in/Ab_out_{n:03d}.csv"
        text = open(src, encoding="utf-8").read()
        ids = [r["id"] for r in csv.DictReader(io.StringIO(text))]
        if os.path.exists(dst) and parse(open(dst, encoding="utf-8").read(), ids):
            print(n, "already done")
            continue
        rows = screen(model, system, text, ids, key, n)
        if not rows:
            print(n, "FAILED, not written")
            continue
        with open(dst, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n", extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
        print(n, "ok")


if __name__ == "__main__":
    main()
