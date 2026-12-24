"""Label the pairs with the plain question; every pair gets a session of its own.

Usage: python3 label.py <opus|sonnet|gemma> [workers]
"""
import json
import re
import subprocess
import sys
import tempfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).parent
MODELS = {"opus": "claude-opus-5-6", "sonnet": "claude-sonnet-5-6", "gemma": "google/gemma-4-26b-a4b-qat"}
LABELS = ("fact", "uncertain", "missing")
ATTEMPTS = 3
MIN_QUOTE = 12
LEFT_OUT = {"C9-30"}
SYSTEM = "You label text passages. Follow the user's instructions exactly."


def plain(text):
    """Text without markdown marks, quote styles, dash styles, or spacing, to compare quotes."""
    text = re.sub(r"[*_`\\|#>]", " ", text)
    text = re.sub(r"[\u2018\u2019\u201c\u201d\"']", "'", text)
    return re.sub(r"\s+", "", re.sub(r"[\u2010-\u2015]", "-", text)).lower()


def parse(reply, brief):
    """(label, quote, problem); problem is None for a usable answer."""
    found = re.search(r"\{.*\}", reply, re.S)
    try:
        answer = json.loads(found[0], strict=False) if found else None
    except json.JSONDecodeError:
        answer = None
    if not isinstance(answer, dict) or answer.get("label") not in LABELS:
        return None, "", "The reply is not a JSON object with one of the three labels."
    label, quote = answer["label"], str(answer.get("quote") or "")
    short = plain(quote)
    if label != "missing" and (len(short) < MIN_QUOTE or short not in plain(brief)):
        return label, quote, ("The quote is not one continuous verbatim passage of the brief. Keep the label you find "
                              "right, and copy only the passage that contains the statement, without its heading.")
    return label, quote, None


def ask_claude(model, prompt):
    command = ["claude", "-p", "--model", model, "--system-prompt", SYSTEM, "--tools", "", "--setting-sources", "",
               "--strict-mcp-config", "--disable-slash-commands", "--no-session-persistence", "--output-format", "json"]
    with tempfile.TemporaryDirectory() as empty:
        done = subprocess.run(command, input=prompt, capture_output=True, text=True, cwd=empty, timeout=600, check=False)
    data = json.loads(done.stdout)
    if done.returncode or data.get("is_error"):
        raise RuntimeError(str(data.get("result"))[:300])
    return data["result"], sorted(data.get("modelUsage", {}))


def ask_local(model, prompt):
    body = json.dumps({"model": model, "temperature": 0, "reasoning_effort": "none", "max_tokens": 400, "messages": [
        {"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]}).encode()
    request = urllib.request.Request("http://127.0.0.1:1234/v1/chat/completions", body,
                                     {"Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=600) as response:
        data = json.load(response)
    return data["choices"][0]["message"]["content"], [data["model"]]


def label_pair(name, pair, statement, brief):
    ask = ask_local if name == "gemma" else ask_claude
    template = (HERE / "plain_question.md").read_text(encoding="utf-8")
    prompt = template.format(statement=statement["statement"], quote=statement["quote"], cue=statement["cue"], brief=brief)
    note, attempts = "", []
    for _ in range(ATTEMPTS):
        reply, served = ask(MODELS[name], prompt + note)
        if served != [MODELS[name]]:
            raise RuntimeError(f"served by {served}")
        label, quote, problem = parse(reply, brief)
        attempts.append({"reply": reply, "problem": problem})
        if problem is None:
            break
        note = f"\n\nAn earlier reply was rejected: {problem} Answer again in the required form."
    return {"pair_id": pair["pair_id"], "labeler": name, "served": served, "label": None if problem else label,
            "quote": quote, "attempts": attempts}


def read(name):
    with open(HERE / name, encoding="utf-8") as handle:
        return [json.loads(line) for line in handle]


def main():
    name = sys.argv[1]
    workers = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    out = HERE / f"labels_plain_{name}.jsonl"
    done = {r["pair_id"] for r in read(out.name)} if out.exists() else set()
    statements = {s["statement_id"]: s for s in read("statements_valid.jsonl")}
    briefs = {b["brief_id"]: b["text"] for b in read("data/briefs.jsonl")}
    todo = [p for p in read("pairs.jsonl") if p["pair_id"] not in done and p["statement_id"] not in LEFT_OUT]
    failures = 0
    with ThreadPoolExecutor(workers) as pool, open(out, "a", encoding="utf-8") as handle:
        jobs = [pool.submit(label_pair, name, p, statements[p["statement_id"]], briefs[p["brief_id"]]) for p in todo]
        for pair, job in zip(todo, jobs):
            try:
                row = job.result()
            except (RuntimeError, OSError, ValueError, TypeError, KeyError, subprocess.TimeoutExpired) as error:
                failures += 1
                print(pair["pair_id"], "failed:", str(error)[:200], flush=True)
                if failures == 5:
                    pool.shutdown(wait=False, cancel_futures=True)
                    sys.exit("five failures; run again to resume")
                continue
            handle.write(json.dumps(row, ensure_ascii=False) + "\n")
            handle.flush()
    print(name, "finished with", failures, "failures")


if __name__ == "__main__":
    main()
