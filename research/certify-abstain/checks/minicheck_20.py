"""Score 20 hand-labeled claims against one table with two serializations of MiniCheck."""
import json
import sys
import time

import torch
import transformers
from minicheck.minicheck import MiniCheck

with open(sys.argv[1], encoding="utf-8") as src:
    DATA = json.load(src)
TABLE = DATA["table"]
COLS = TABLE["columns"]
ROW_TEXT = " ".join(
    f"{r[0]}: " + ", ".join(f"{c} {v}" for c, v in zip(COLS[1:], r[1:])) + "."
    for r in TABLE["rows"])
SENTENCES = "The table has columns " + ", ".join(COLS) + ". " + ROW_TEXT
MARKDOWN = "\n".join(
    ["| " + " | ".join(COLS) + " |", "|" + "---|" * len(COLS)]
    + ["| " + " | ".join(str(v) for v in r) + " |" for r in TABLE["rows"]])
DOCS = {"sentences": SENTENCES, "markdown": MARKDOWN}
SCORER = MiniCheck(model_name="flan-t5-large", cache_dir=sys.argv[3])
CLAIMS = [c["claim"] for c in DATA["claims"]]
OUT = {"versions": {"torch": torch.__version__, "transformers": transformers.__version__},
       "docs": DOCS, "runs": {}}
for name, doc in DOCS.items():
    t0 = time.time()
    _, probs, _, _ = SCORER.score(docs=[doc] * len(CLAIMS), claims=CLAIMS)
    OUT["runs"][name] = {"seconds": round(time.time() - t0, 1),
                         "scores": [round(float(p), 4) for p in probs]}
with open(sys.argv[2], "w", encoding="utf-8") as dst:
    json.dump(OUT, dst, indent=1)
