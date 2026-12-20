"""Detector scores for the outside-schema claims and set H (the sources of run_items.py).

Usage: python3 -I detect_items.py DETECTOR KIND TABLEBENCH_JSONL OUT_JSONL [--limit N] [--samples 20]
DETECTOR is `minicheck` (run with the MiniCheck environment, MC_CACHE set) or `selfcheck` (run with the
SelfCheckGPT environment and the model served by LM Studio). Same documents, prompts and settings as
minicheck_score.py and selfcheck_score.py; no cutoff is applied.
"""
import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_claims as bc  # pylint: disable=wrong-import-position
import minicheck_score  # pylint: disable=wrong-import-position
import run_items  # pylint: disable=wrong-import-position
import selfcheck_score  # pylint: disable=wrong-import-position
import smoke_arms  # pylint: disable=wrong-import-position


def main():
    """Score every item and write one record per claim."""
    parser = argparse.ArgumentParser()
    for name in ("detector", "kind", "source", "out"):
        parser.add_argument(name)
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--samples", type=int, default=20)
    args = parser.parse_args()
    items = list(run_items.outside_items(args.source) if args.kind == "outside" else run_items.seth_items())
    if args.limit:
        items = items[:args.limit]
    keep = ("claim_id", "id", "table", "g", "claim")
    if args.detector == "minicheck":
        scorer = minicheck_score.load_scorer(os.environ["MC_CACHE"])
        scores = minicheck_score.score_items(scorer, [(i["columns"], i["rows"], i["claim"]) for i in items])
        records = [{**{k: i[k] for k in keep}, "minicheck": s} for i, s in zip(items, scores)]
        with open(args.out, "w", encoding="utf-8") as out:
            out.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in records)
        return
    from selfcheckgpt.modeling_selfcheck import SelfCheckNLI  # pylint: disable=import-outside-toplevel
    scorer = SelfCheckNLI(device="cpu")
    bc.keep_awake()
    with open(args.out, "a", encoding="utf-8") as out:
        for item in items:
            table = bc.markdown(item["columns"], item["rows"])
            if len(table) > smoke_arms.MAX_CHARS:
                continue
            samples = selfcheck_score.sample_sentences(table, item["claim"], args.samples)
            score = float(scorer.predict(sentences=[item["claim"]], sampled_passages=samples)[0])
            out.write(json.dumps({**{k: item[k] for k in keep}, "selfcheck": round(score, 4), "samples": samples},
                                 ensure_ascii=False) + "\n")
            out.flush()


if __name__ == "__main__":
    main()
