"""Screen handoff batches with Gemini and write handoff/out/Ab_out_NNN.csv.

Usage from slr/: python3 scripts/run_batches_gemini.py <model> <first> <last>
Reads the key from the environment variable GEMINI_API_KEY. Batches whose output already validates are skipped.
"""
import csv
import io
import json
import os
import sys
import time
import urllib.error
import urllib.request

FIELDS = ["id", "stage", "decision", "reason_code", "evidence", "near_miss", "note"]
URL = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"


def call(model, system, text, key):
    body = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": "Screen these records. Return only the CSV rows, with the header line.\n\n" + text}]}],
        "generationConfig": {"temperature": 0},
    }
    req = urllib.request.Request(URL.format(model), json.dumps(body).encode(), {"Content-Type": "application/json", "x-goog-api-key": key})
    with urllib.request.urlopen(req, timeout=300) as r:
        return json.load(r)["candidates"][0]["content"]["parts"][0]["text"]


def parse(reply, ids):
    lines = [x for x in reply.strip().splitlines() if not x.strip().startswith("```")]
    rows = list(csv.DictReader(io.StringIO("\n".join(lines))))
    got = [r["id"] for r in rows]
    ok = got == [i for i in ids if i in set(got)] and set(got) == set(ids) and len(got) == len(ids) and all(
        r["stage"] == "ta" and ((r["decision"] == "include" and not r["reason_code"]) or (r["decision"] == "exclude" and r["reason_code"]))
        for r in rows)
    return rows if ok else None


def main():
    model, first, last = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    key = os.environ["GEMINI_API_KEY"]
    system = open("handoff/screening_v6.md", encoding="utf-8").read()
    for n in range(first, last + 1):
        src, dst = f"handoff/in/Ab_batch_{n:03d}.csv", f"handoff/out/Ab_out_{n:03d}.csv"
        text = open(src, encoding="utf-8").read()
        ids = [r["id"] for r in csv.DictReader(io.StringIO(text))]
        if os.path.exists(dst) and parse(open(dst, encoding="utf-8").read(), ids):
            print(n, "already done")
            continue
        rows = None
        for attempt in (1, 2):
            try:
                rows = parse(call(model, system, text, key), ids)
            except urllib.error.HTTPError as e:
                print(n, "attempt", attempt, "HTTP", e.code, e.read().decode()[:400])
            except (urllib.error.URLError, KeyError, IndexError, csv.Error) as e:
                print(n, "attempt", attempt, "error:", type(e).__name__)
            if rows:
                break
            time.sleep(10)
        if not rows:
            print(n, "FAILED validation twice, not written")
            continue
        with open(dst, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n", extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
        print(n, "ok")
        time.sleep(4)


if __name__ == "__main__":
    main()
