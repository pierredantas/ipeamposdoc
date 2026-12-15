"""Extract tasks, metrics, and model families from one RSL text with the local Gemma.

Usage: extract_rsl.py <text_file> <out_json> [model]
Stage A reads title and abstract. Stage B reads the body in chunks, references removed.
Every extracted value carries a verbatim quote; values whose quote is not in the chunk are dropped."""
import json, re, sys, time, urllib.request

BASE = "http://127.0.0.1:1234/v1"
MODEL = sys.argv[3] if len(sys.argv) > 3 else "google/gemma-4-26b-a4b-qat"
CHUNK, OVERLAP = 8000, 600

SCHEMA = """Fields and allowed values:
- design: one of systematic_review, scoping_review, survey, other
- n_included: number of studies the review includes in its final synthesis (integer or null); not techniques, not records retrieved or screened
- scope: one of hallucination, rag_evaluation, other
- tasks: list of {"value","quote"}; value in summarization, question_answering, open_generation, dialogue, data_to_text, machine_translation, fact_checking, code_generation, image_captioning_vqa, reasoning, other
- metrics: list of {"value","quote"}; value is the metric, evaluator, or benchmark name as written
- model_families: list of {"value","quote"}; value in gpt, claude, gemini_gemma, llama, mistral, qwen, deepseek, t5_bart, bert, other_named
Rules: list a task, metric, or model family only if the TEXT says the reviewed literature (or the paper's own experiments) uses or covers it; skip anything that the paper lists as excluded or out of scope (exclusion criteria, "we do not cover X"); skip names that appear only in a definition, a title of a cited work, or an unrelated example. Each quote must be copied exactly from the TEXT, at most 25 words. Return JSON only, with empty lists when nothing qualifies."""


def post(body):
    req = urllib.request.Request(BASE + "/chat/completions", json.dumps(body).encode(),
                                 {"Content-Type": "application/json"})
    return json.load(urllib.request.urlopen(req, timeout=600))["choices"][0]["message"]["content"]


def ask(text, stage):
    head = ("TEXT is the title and abstract of a literature review." if stage == "A"
            else "TEXT is one section of the body of a literature review.")
    msg = f"{head}\nExtract data as JSON.\n{SCHEMA}\n\nTEXT:\n{text}"
    for temp in (0.0, 0.3, 0.6):
        raw = post({"model": MODEL, "temperature": temp, "max_tokens": 1500, "reasoning_effort": "none",
                    "messages": [{"role": "user", "content": msg}]})
        m = re.search(r"\{.*\}", raw, re.S)
        try:
            return json.loads(m.group(0))
        except Exception:
            continue
    return None


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()


def strip_refs(t):
    hits = [m.start() for m in re.finditer(r"\n\s*\**\s*(references|bibliography)\s*\**\s*\n", t, re.I)]
    hits = [h for h in hits if h > 0.5 * len(t)]
    return t[:hits[-1]] if hits else t


def verified(items, chunk_n):
    out = []
    for it in items or []:
        if isinstance(it, dict) and it.get("value") and len(str(it.get("quote", "")).split()) >= 3 and norm(str(it["quote"])) in chunk_n:
            out.append(it)
    return out


def main():
    src, dst = sys.argv[1], sys.argv[2]
    text = re.sub(r"[ \t]+", " ", open(src, errors="ignore").read())
    body = strip_refs(text)
    result = {"file": src, "model": MODEL, "chars_total": len(text), "chars_body": len(body), "stage_a": None, "chunks": []}
    t0 = time.time()
    a = ask(body[:4000], "A")
    if a:
        a_n = norm(body[:4000])
        for k in ("tasks", "metrics", "model_families"):
            a[k] = verified(a.get(k), a_n)
    result["stage_a"] = a
    pos, i = 0, 0
    while pos < len(body):
        chunk = body[pos:pos + CHUNK]
        parts = [chunk]
        r = ask(chunk, "B")
        if r is None:
            h = len(chunk) // 2
            parts = [chunk[:h + 300], chunk[h - 300:]]
            rs = [ask(x, "B") for x in parts]
            r = None if all(x is None for x in rs) else rs
        cn = norm(chunk)
        rec = {"i": i, "start": pos, "ok": r is not None, "split": len(parts) > 1}
        if r:
            rl = r if isinstance(r, list) else [r]
            for k in ("tasks", "metrics", "model_families"):
                raw_items = [it for x in rl if x for it in (x.get(k) or [])]
                rec[k] = verified(raw_items, cn)
                rec[k + "_dropped"] = len(raw_items) - len(rec[k])
            rec["n_included"] = next((x.get("n_included") for x in rl if x and x.get("n_included")), None)
        result["chunks"].append(rec)
        print(f"chunk {i} @ {pos} {time.time() - t0:.0f}s", file=sys.stderr, flush=True)
        pos += CHUNK - OVERLAP
        i += 1
    json.dump(result, open(dst, "w"), ensure_ascii=False, indent=1)


main()
