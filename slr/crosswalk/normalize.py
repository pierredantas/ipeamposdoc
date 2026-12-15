"""Merge duplicate names and assign the metric group and model family by rule (not by the model).
Usage: normalize.py <out_json> -> prints a table; imported by the sheet and crosswalk builders."""
import re, json, sys, collections

METRIC_RULES = [
 ("retrieval", r"recall@|mrr|mean reciprocal|reciprocal rank|rank fusion|\bmap\b|map@|ndcg|hit rate|hit@|context (relevance|precision|recall)|retriev"),
 ("llm_judge", r"llm[- ]as[- ]a[- ]judge|llm judge|gpt-?4 (as )?(a )?judge|judge model|llm-based judg|llm[- ]as[- ]judge|multi-llm consensus|promptfoo|deepeval|reeval|lynx|elo|ragas|ares\b|g-?eval"),
 ("human_evaluation", r"human|likert|pdqi|expert|\birr\b|annotat|krippendorff|cohen|inter-?rater"),
 ("uncertainty_abstention", r"entropy|likelihood|uncertaint|calibrat|\bece\b|abstain|abstention|refus|confidence|logit|token probab|brier|conformal|log[- ]probab|\bnll\b|p\(true\)|\bpmi\b|pointwise mutual|probability of|eigenscore|lookback|intrinsic dim|attention-variance"),
 ("faithfulness", r"faithful|\bnli\b|entailment|factcc|summac|qafacteval|feqa|attribut|citation|grounded|supported|alignscore|claim support|qags|questeval|\bparent|entailr|factacc|factvc|faith-score|fact match|fact contradicting|evidence verification"),
 ("factuality", r"factscore|truthfulqa|fever|factual|fact-?check|correctness|freshqa|felm|factool|selfcheckgpt|halueval|shroom|triviaqa|natural questions|hotpotqa"),
 ("informativeness_specificity", r"informative|specific|answer relevance|completeness|coverage"),
 ("lexical_overlap", r"bleu|rouge|meteor|exact match|\bem\b|\bf1\b|k-precision|\bprecision\b|\brecall\b|accuracy|bertscore|semantic similarity|lexical|cosine|n-gram"),
 ("hallucination_rate", r"halluc\w* (rate|ratio|severity|level)|\bfch\b|\bchair\b|\bhri\b|\banh\b|natural hallucination|acc-(mit|rec)|hallucination$"),
 ("discrimination_auc", r"auroc|au-roc|\bauc|\broc\b|area under|\bap\b|average precision"),
 ("safety_robustness", r"attack|\basr\b|jailbreak|toxic|\bbias|fairness|robust|safety|malicious|compliance|adversarial|harm"),
 ("efficiency_cost", r"latency|\bcost|energy|efficien|response time|time-to-first|tokens per|ease of implementation|throughput|compute|beam width"),
 ("task_success", r"pass@|pass rate|success rate|task performance|effectiveness|hit success"),
 ("quality_fluency", r"coheren|fluen|consisten|relevance|adequacy|appropriat|perplexity|comet|chrf|cider|spice|\bclip\b|labse|laser|similarity|kl[- ]div|cloze|disagree|agree"),
 ("benchmark_dataset", r"bench|mmlu|gsm|hellaswag|\bhelm\b|med-halt|ragtruth|simpleqa|strategyqa|\barc\b|\barc-|big-?bench|boolq|glue|gpqa|folio|\bdrop\b|flores|\bbbq\b|egoschema|arena|counterfact|\bcrag\b|\bpope\b|alpacaeval|hotpot|squad|hades|halogen|halucheck|\bfewl\b|\bfactor\b|\bfava|\bfrank\b|faithdial|topicalchat|cmu-?dog|diahalu|hallulens|api-bank|aqua|ar-lsat|bamboogle|\bbbeh\b|babyblue|\bhill\b|\bdae\b|\bdefan|\bbegin\b|\bmfact|\bflex\b|\bever\b|\bhata\b|aloha|corpus|dataset|benchmarks|medqa|pubmedqa|mathqa|logiqa|\bmbpp\b|\bmmmu\b|\bmme\b|mintaka|metaqa|\bmath\b|proofnet|minif2f|qmsum|personachat|reclor|complexwebquestions|evaluation harness|openai evals|mol-hallu|mm-sap|lvlm|lmvlm|hal-eval|hallucinot|\bmvp\b|brick world|rambla|\bneer\b|r2ata|\bmad\b|recaption|ontofact|medihall|\bhallu|rejection rate"),
]
NOT_A_METRIC = (r"framework|ragas|ares\b|llm[- ]as[- ]a[- ]judge|llm judge|technique|approach|method|knowledge graph|fact-checking with|pipeline"
                r"|chain[- ]of|graph of thoughts|\bcot\b|\bcove\b|^gpt-?\d|^chatgpt$|^bert$|architecture|^bm25$|^llava|text-embedding|tree of thoughts|sparsegpt|^svd$|^pca$|^replug$|^satlm$|tuned lens|debate|reward model|^rag$|raptor|promptfoo|harness|pagerank|grad-cam|greedy coordinate|conformal prediction")
MODEL_RULES = [
 ("biomedical", r"biobert|pubmedbert|biogpt|med-?palm|medllama|biomistral|clinicalbert|bloomberggpt|fingpt"),
 ("embedding_retriever", r"sentence-?bert|mpnet|contriever|text-embedding|\bdpr\b|colbert|\bbge\b|\be5\b|codebert"),
 ("vision_language", r"llava|gpt-?4v|\bclip\b|blip|minigpt|vision transformer|\bvit\b"),
 ("t5_bart", r"\bbart\b|\bt5\b|\bt5-|flan|codet5"),
 ("bert", r"(?<![a-z-])(bert|roberta|deberta|albert)(?![a-z])"),
 ("gpt", r"(?<![a-z])(chat)?gpt(?!-?j|-?neo)|(?<![a-z0-9])o[134](-mini)?\b|text-davinci"),
 ("claude", r"claude|anthropic"),
 ("gemini_gemma", r"gemini|gemma"),
 ("palm_lamda_bard", r"(?<!med)(?<!med-)palm|lamda|\bbard\b"),
 ("llama", r"(?<!med)llama"),
 ("mistral", r"mistral|mixtral"),
 ("qwen", r"qwen"),
 ("deepseek", r"deepseek"),
 ("open_other", r"falcon|\bbloom(?!berg)|\bopt\b|vicuna|alpaca|pythia|gpt-?j|gpt-?neo|olmo|\bphi-?\d|baichuan|chatglm|wizardlm|openchat"),
]

def model_families(value, quote=""):
    def hits(s):
        s = s.lower()
        return [g for g, p in MODEL_RULES if re.search(p, s)]
    return hits(value) or hits(value + " " + quote) or ["unspecified"]

def metric_group(v):
    s = v.lower()
    for g, p in METRIC_RULES:
        if re.search(p, s): return g
    return "unclassified"

def key(v):
    s = re.sub(r"\([^)]*\)", "", v.lower())
    s = re.sub(r"[^a-z0-9@ ]+", " ", s)
    s = re.sub(r"\b(score|coefficient|metric|metrics)\b", "", s)
    return re.sub(r"\s+", " ", s).strip()

def n_status(n, design, text):
    if n is None or design not in ("systematic_review", "scoping_review", "mapping_study") or not text: return "check"
    head = text[:4000]
    return "in_text" if re.search(rf"\b{n}\b[^.]{{0,40}}(studies|papers|articles|publications)", head, re.I) else "check"

def load(path, text=None):
    d = json.load(open(path))
    out = {"design": (d["stage_a"] or {}).get("design"), "scope": (d["stage_a"] or {}).get("scope"),
           "n_included": (d["stage_a"] or {}).get("n_included"),
           "n_status": n_status((d["stage_a"] or {}).get("n_included"), (d["stage_a"] or {}).get("design"), text),
           "n_blocks": len(d["chunks"]), "failed_chunks": sum(not c["ok"] for c in d["chunks"]), "split_chunks": sum(c.get("split", False) for c in d["chunks"])}
    for k in ("tasks", "metrics", "model_families"):
        agg = collections.OrderedDict()
        for ci, c in enumerate(d["chunks"]):
            for it in c.get(k, []):
                if len(str(it.get("quote", "")).split()) < 3: continue
                if k == "tasks" and it["value"] in ("other", "hallucination", "rag_evaluation"): continue
                names = model_families(it["value"], it["quote"]) if k == "model_families" else [it["value"]]
                for nm in names:
                    kk = nm if k == "model_families" else (key(nm) or nm.lower())
                    a = agg.setdefault(kk, {"value": nm, "chunks": 0, "quote": it["quote"], "blocks": set()})
                    a["blocks"].add(ci); a["chunks"] = len(a["blocks"])
        if k == "metrics":
            for a in agg.values(): a["group"] = metric_group(a["value"])
            out["methods_frameworks"] = sorted((a for a in agg.values() if re.search(NOT_A_METRIC, a["value"], re.I)), key=lambda a: -a["chunks"])
            agg = collections.OrderedDict((n, a) for n, a in agg.items() if not re.search(NOT_A_METRIC, a["value"], re.I))
        out[k] = sorted(agg.values(), key=lambda a: -a["chunks"])
    return out

if __name__ == "__main__":
    r = load(sys.argv[1]); print(json.dumps({k: r[k] for k in ("design", "scope", "n_included", "failed_chunks", "split_chunks")}))
    for k in ("tasks", "metrics", "model_families"):
        print("\n##", k, len(r[k]))
        for a in r[k]: print(f"  {a['chunks']:2d} {a['value']} {('['+a['group']+']') if 'group' in a else ''} | {a['quote'][:70]}")
