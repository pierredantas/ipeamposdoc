"""Screen handoff batches with the Anthropic API and write handoff/in/Ab_out_NNN.csv.

Usage from slr/: python3 scripts/run_batches_claude.py <first> <last> [model]
Reads the key from ANTHROPIC_API_KEY. SLR_THINKING=on leaves the default thinking on (larger token limit). Batches whose output already validates are skipped.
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
THINKING = os.environ.get("SLR_THINKING") == "on"


def call(model, system, text, key):
    body = {
        "model": model,
        "max_tokens": 24000 if THINKING else 12000,
        "system": system,
        "messages": [{"role": "user", "content": "Screen these records. Return only the CSV rows, with the header line.\n\n" + text}],
    }
    if not THINKING:
        body["thinking"] = {"type": "between_tools"}
    headers = {"Content-Type": "application/json", "x-api-key": key, "anthropic-version": "2023-06-01"}
    req = urllib.request.Request(URL, json.dumps(body).encode(), headers)
    with urllib.request.urlopen(req, timeout=600) as r:
        reply = json.load(r)
    text = "".join(b.get("text", "") for b in reply["content"] if b.get("type") == "text")
    if not text:
        print("empty reply: stop_reason", reply.get("stop_reason"), "block types", [b.get("type") for b in reply["content"]], "usage", reply.get("usage"))
    print("  tokens in", reply["usage"]["input_tokens"], "out", reply["usage"]["output_tokens"])
    return text


def diagnose(reply, ids):
    lines = [x for x in reply.strip().splitlines() if not x.strip().startswith("```")]
    try:
        rows = list(csv.DictReader(io.StringIO("\n".join(lines))))
    except csv.Error:
        return "unreadable CSV"
    got = [r.get("id") for r in rows]
    bad = sum(1 for r in rows if not ((r.get("decision") == "include" and not r.get("reason_code")) or (r.get("decision") == "exclude" and r.get("reason_code"))))
    return f"{len(rows)} rows for {len(ids)} ids, missing {len(set(ids) - set(got))}, extra {len(set(got) - set(ids))}, duplicates {len(got) - len(set(got))}, bad decisions {bad}"


def screen(model, system, text, ids, key, n):
    for attempt in (1, 2, 3):
        try:
            reply = call(model, system, text, key)
            rows = parse(reply, ids)
            if rows:
                return rows
            keep = f"handoff/out/invalid_{n:03d}_attempt{attempt}.txt"
            open(keep, "w", encoding="utf-8").write(reply)
            print(n, "attempt", attempt, "reply failed validation;", diagnose(reply, ids), "saved to", keep)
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
