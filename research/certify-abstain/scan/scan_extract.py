"""G2 scan: extract how a paper evaluates abstention or certification, with the local Gemma in LM Studio.

Usage from this folder: python3 -I scan_extract.py [--limit N] [--ids id1,id2]
Reads fulltext/<id>.txt for every id in fulltext_manifest.csv with status ok and writes out/<id>.json.
Ids with an output file are skipped, so a stopped run resumes. Every value carries a verbatim quote of at
least three words, and values whose quote is absent from the chunk are dropped.
"""
import argparse
import csv
import ctypes
import ctypes.util
import http.client
import json
import re
import time
import urllib.request
from pathlib import Path

BASE = "http://127.0.0.1:1234/v1"
MODEL = "google/gemma-4-26b-a4b-qat"
CHUNK, OVERLAP, HEAD = 8000, 600, 4000
OUT = Path("out")

FIELDS_B = """Fields (each a list of {"value","quote"}; quote is copied word for word from TEXT, at least 3 words):
- verdicts: the outcome labels the method assigns to an answer or claim about its truth status or about whether to answer (for example supported, refuted, unknown, abstain); not labels of error types or span classes
- coverage: the share of inputs for which the method gives an answer or a decision (answer rate, abstention rate, refusal rate, selective coverage); not coverage of spans, tokens, topics, or datasets
- false_acceptance: the error rate among the outputs the method accepts, answers, or certifies (selective risk, false acceptance rate, false positives among accepted outputs), or over-refusal on answerable inputs; not the general false positives or false negatives of a detector
- informativeness: the TEXT reports the loss of useful or informative content, helpfulness, or utility caused by abstaining or filtering
- cost: the resource cost of running the method (tokens, API calls, latency, runtime, GPU hours); not parameter counts
- fact_base: value in none, retrieval_corpus, knowledge_graph, database_or_table, rules_or_logic, web_search, model_internal, other
- solver: a solver or prover the method uses (SMT, SAT, Z3, Prolog, answer set programming, theorem prover, constraint solver)
- guarantee: value in none, statistical, formal, empirical; what kind of guarantee the method claims
Rules: report only what this paper's own method or experiments do, not what it says about other work. Use [] for a field with no evidence. Return one JSON object with these keys."""

SCHEMA_A = """Return one JSON object:
{"system_type": "method" | "benchmark_or_metric" | "survey" | "other",
 "abstains_or_certifies": true | false,
 "quote": "copied word for word from TEXT, at least 3 words, or empty"}
abstains_or_certifies is true when the paper's own method can decline to answer, return an unknown or undetermined verdict,
or attach a verified or certified label to an output. A paper that only mentions abstention is false."""

PRE = re.compile(r"cover|abstain|abstention|refus|answer rate|false (positive|accept)|over.?refus|latenc|token|api call|runtime|compute|cost|solver|smt|z3|prolog|conformal|guarantee|certif|knowledge graph|retriev|hallucination rate", re.I)


def keep_awake():
    """Hold a macOS no-idle-sleep assertion for the life of this process."""
    iokit = ctypes.cdll.LoadLibrary(ctypes.util.find_library("IOKit"))
    core = ctypes.cdll.LoadLibrary(ctypes.util.find_library("CoreFoundation"))
    core.CFStringCreateWithCString.restype = ctypes.c_void_p
    core.CFStringCreateWithCString.argtypes = [ctypes.c_void_p, ctypes.c_char_p, ctypes.c_uint32]
    kind = core.CFStringCreateWithCString(None, b"PreventSystemSleep", 0x08000100)
    name = core.CFStringCreateWithCString(None, b"G2 scan", 0x08000100)
    handle = ctypes.c_uint32(0)
    iokit.IOPMAssertionCreateWithName.argtypes = [ctypes.c_void_p, ctypes.c_uint32, ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint32)]
    iokit.IOPMAssertionCreateWithName(kind, 255, name, ctypes.byref(handle))


def post(body):
    req = urllib.request.Request(BASE + "/chat/completions", json.dumps(body).encode(), {"Content-Type": "application/json"})
    for attempt in range(5):
        try:
            return json.load(urllib.request.urlopen(req, timeout=900))["choices"][0]["message"]["content"]
        except (OSError, http.client.HTTPException, ValueError, KeyError):
            time.sleep(20 * (attempt + 1))
    return ""


def ask(prompt):
    for temp in (0.0, 0.3, 0.6):
        raw = post({"model": MODEL, "temperature": temp, "max_tokens": 1500, "reasoning_effort": "none",
                    "messages": [{"role": "user", "content": prompt}]})
        match = re.search(r"\{.*\}", raw, re.S)
        try:
            return json.loads(match.group(0))
        except (AttributeError, ValueError):
            continue
    return None


def norm(text):
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def strip_refs(text):
    hits = [m.start() for m in re.finditer(r"\n\s*\**\s*(references|bibliography)\s*\**\s*\n", text, re.I) if m.start() > 0.5 * len(text)]
    return text[:hits[-1]] if hits else text


def verified(items, chunk_norm):
    keep = []
    if not isinstance(items, list):
        return []
    for item in items:
        if not isinstance(item, dict):
            continue
        quote = str(item.get("quote", ""))
        if item.get("value") and len(quote.split()) >= 3 and norm(quote) in chunk_norm:
            keep.append(item)
    return keep


def scan(paper_id):
    text = re.sub(r"[ \t]+", " ", Path(f"fulltext/{paper_id}.txt").read_text(errors="ignore"))
    body = strip_refs(text)
    head = body[:HEAD]
    stage_a = ask(f"TEXT is the start of a paper.\n{SCHEMA_A}\n\nTEXT:\n{head}")
    result = {"id": paper_id, "model": MODEL, "chars": len(body), "stage_a": stage_a, "chunks": []}
    if not stage_a or not stage_a.get("abstains_or_certifies"):
        return result
    pos, idx = 0, 0
    while pos < len(body):
        chunk = body[pos:pos + CHUNK]
        rec = {"i": idx, "start": pos, "read": bool(PRE.search(chunk))}
        if rec["read"]:
            answer = ask(f"TEXT is one section of a paper.\n{FIELDS_B}\n\nTEXT:\n{chunk}")
            rec["ok"] = answer is not None
            for key in ("verdicts", "coverage", "false_acceptance", "informativeness", "cost", "fact_base", "solver", "guarantee"):
                rec[key] = verified((answer or {}).get(key), norm(chunk))
        result["chunks"].append(rec)
        pos += CHUNK - OVERLAP
        idx += 1
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--ids", default="")
    args = parser.parse_args()
    keep_awake()
    OUT.mkdir(exist_ok=True)
    ids = args.ids.split(",") if args.ids else [r["id"] for r in csv.DictReader(open("fulltext_manifest.csv", encoding="utf-8")) if r["status"] == "ok"]
    todo = [i for i in ids if not (OUT / f"{i}.json").exists() and Path(f"fulltext/{i}.txt").exists()]
    todo = todo[:args.limit] if args.limit else todo
    for n, paper_id in enumerate(todo, 1):
        start = time.time()
        result = scan(paper_id)
        (OUT / f"{paper_id}.json").write_text(json.dumps(result, ensure_ascii=False, indent=1))
        calls = sum(1 for c in result["chunks"] if c["read"])
        print(f"{n}/{len(todo)} {paper_id} relevant={bool(result['stage_a'] and result['stage_a'].get('abstains_or_certifies'))} calls={calls} {time.time() - start:.0f}s", flush=True)


if __name__ == "__main__":
    main()
