"""Screen records one per call with a local OpenAI-compatible server (LM Studio) and write a decisions CSV.

Usage from slr/: python3 scripts/run_local.py <batch_csv> <out_csv> [model] [base_url]
Set SCREEN_PROMPT to another prompt file (default prompts/screening_v7.md). Set REASONING_EFFORT=none to switch off thinking on models that support it. Defaults: the first model the server lists, http://localhost:1234/v1. Records already in <out_csv> are skipped, so a
stopped run resumes. Replies that fail validation are retried at temperatures 0.3 and 0.6, then left out and listed at the end.
"""
import csv
import io
import json
import os
import re
import sys
import time
import urllib.request

FIELDS = ["id", "stage", "decision", "reason_code", "evidence", "near_miss", "note"]
CODES = {f"R{n}" for n in range(1, 8)}


def post(url, body=None):
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request(url, data, {"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=600) as r:
        return json.load(r)


def parse_row(reply, rid):
    reply = re.sub(r"<think>.*?</think>", "", reply, flags=re.S)
    m = re.search(r"\{.*\}", reply, flags=re.S)
    try:
        obj = json.loads(m.group(0)) if m else None
    except json.JSONDecodeError:
        return None
    if not isinstance(obj, dict):
        return None
    decision = str(obj.get("decision", "")).strip().lower()
    code = str(obj.get("reason_code") or "").strip().upper()
    if not ((decision == "include" and not code) or (decision == "exclude" and code in CODES)):
        return None
    return {"id": rid, "stage": "ta", "decision": decision, "reason_code": code, "evidence": str(obj.get("evidence") or ""),
            "near_miss": str(obj.get("near_miss") or ""), "note": str(obj.get("note") or "")}


def main():
    src, dst = sys.argv[1], sys.argv[2]
    base = sys.argv[4] if len(sys.argv) > 4 else "http://localhost:1234/v1"
    model = sys.argv[3] if len(sys.argv) > 3 else post(base + "/models")["data"][0]["id"]
    print("model:", model)
    system = open(os.environ.get("SCREEN_PROMPT", "prompts/screening_v7.md"), encoding="utf-8").read() + (
        "\n\nOUTPUT FORMAT FOR THIS RUN. You receive ONE record. Ignore the CSV instructions above. Reply with a single JSON"
        ' object and nothing else: {"decision": "include" or "exclude", "reason_code": "" for include or one of R1 to R7 for'
        ' exclude, "evidence": "", "near_miss": "", "note": ""}. Leave note empty unless a rule above asks for one.'
        " The publication date is checked by a script before you see the record, and every record you receive is inside the window"
        " and in English. Never use reason code R6 or R7.")
    records = list(csv.DictReader(open(src, encoding="utf-8")))
    try:
        done = {r["id"] for r in csv.DictReader(open(dst, encoding="utf-8"))}
    except FileNotFoundError:
        done = set()
        with open(dst, "w", newline="", encoding="utf-8") as f:
            csv.writer(f, lineterminator="\n").writerow(FIELDS)
    failed = []
    start = time.time()
    for i, rec in enumerate(records, 1):
        if rec["id"] in done:
            continue
        user = f"id: {rec['id']}\nyear: {rec['year']}\nvenue: {rec['venue']}\ntitle: {rec['title']}\nabstract: {rec['abstract']}"
        row = None
        for temp in (0, 0.3, 0.6):
            body = {"model": model, "temperature": temp, "max_tokens": 3000,
                    "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
            if os.environ.get("REASONING_EFFORT"):
                body["reasoning_effort"] = os.environ["REASONING_EFFORT"]
            row = parse_row(post(base + "/chat/completions", body)["choices"][0]["message"]["content"], rec["id"])
            if row:
                break
        if not row:
            failed.append(rec["id"])
            continue
        with open(dst, "a", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n").writerow(row)
        if i % 10 == 0:
            print(f"{i}/{len(records)} done, {time.time() - start:.0f}s")
    print("finished; failed ids:", failed or "none")


if __name__ == "__main__":
    main()
