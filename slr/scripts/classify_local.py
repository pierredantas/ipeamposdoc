"""Classify records from title and abstract with a local OpenAI-compatible server (codebook_v1.md).
Usage from slr/: python3 scripts/classify_local.py <records_csv> <out_csv> <prompt_md> [model] [base_url]
Records already in <out_csv> are skipped. Invalid replies are retried at temperatures 0.3 and 0.6, then listed."""
import csv
import json
import os
import re
import sys
import time
import urllib.request

sys.path.insert(0, os.path.dirname(__file__))
from codebook_values import EXCLUSIVE, MULTI, SINGLE  # noqa: E402


FIELDS = ["id", *SINGLE.keys(), *MULTI.keys(), "evidence", "other_note", "evidence_verbatim"]


def post(url, body=None):
    req = urllib.request.Request(url, json.dumps(body).encode() if body else None, {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=900))


def norm(t):
    return re.sub(r"\s+", " ", t.lower()).strip()


def parse(reply, rec):
    reply = re.sub(r"<think>.*?</think>", "", reply, flags=re.S)
    m = re.search(r"\{.*\}", reply, flags=re.S)
    try:
        o = json.loads(m.group(0))
    except (AttributeError, json.JSONDecodeError):
        return None
    row = {"id": rec["id"], "evidence": str(o.get("evidence") or ""), "other_note": str(o.get("other_note") or "")}
    for k, allowed in SINGLE.items():
        if o.get(k) not in allowed:
            return None
        row[k] = o[k]
    for k, allowed in MULTI.items():
        v = o.get(k)
        if not isinstance(v, list) or not v or not set(v) <= set(allowed):
            return None
        if (EXCLUSIVE & set(v)) and len(set(v)) > 1:
            return None
        row[k] = "|".join(sorted(set(v), key=allowed.index))
    if row["metric_group"] in ("not_reported", "unclear") and row["evaluation_level"] != "not_reported":
        return None
    row["evidence_verbatim"] = "y" if not row["evidence"] or norm(row["evidence"]) in norm(rec["title"] + " " + rec["abstract"]) else "n"
    return row


def main():
    src, dst, prompt = sys.argv[1:4]
    base = sys.argv[5] if len(sys.argv) > 5 else "http://localhost:1234/v1"
    model = sys.argv[4] if len(sys.argv) > 4 else post(base + "/models")["data"][0]["id"]
    system = open(prompt, encoding="utf-8").read()
    recs = list(csv.DictReader(open(src, encoding="utf-8")))
    try:
        done = {r["id"] for r in csv.DictReader(open(dst, encoding="utf-8"))}
    except FileNotFoundError:
        done = set()
        csv.writer(open(dst, "w", newline="", encoding="utf-8"), lineterminator="\n").writerow(FIELDS)
    failed, t0 = [], time.time()
    for i, rec in enumerate(recs, 1):
        if rec["id"] in done:
            continue
        user = f"id: {rec['id']}\nyear: {rec['year']}\nvenue: {rec['venue']}\ntitle: {rec['title']}\nabstract: {rec['abstract']}"
        row = None
        for temp in (0, 0.3, 0.6):
            body = {"model": model, "temperature": temp, "max_tokens": 1200,
                    "messages": [{"role": "system", "content": system}, {"role": "user", "content": user}]}
            if os.environ.get("REASONING_EFFORT"):
                body["reasoning_effort"] = os.environ["REASONING_EFFORT"]
            row = parse(post(base + "/chat/completions", body)["choices"][0]["message"]["content"], rec)
            if row:
                break
        if not row:
            failed.append(rec["id"])
            continue
        with open(dst, "a", newline="", encoding="utf-8") as f:
            csv.DictWriter(f, fieldnames=FIELDS, lineterminator="\n").writerow(row)
        if i % 10 == 0:
            print(f"{i}/{len(recs)} {time.time() - t0:.0f}s", file=sys.stderr)
    print("finished", f"{time.time() - t0:.0f}s", "failed:", failed or "none")


if __name__ == "__main__":
    main()
