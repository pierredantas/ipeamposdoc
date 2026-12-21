"""Draw the human audit of verdicts (amendment B10): 200 C0 verdicts over seven arms, shown as a blind claim sheet.

Usage: python3 -I build_verdict_audit.py TABLEBENCH_JSONL OUT_DIR
Per arm, 28 or 29 verdicts by a fixed quota over verdict and g; a stratum with fewer verdicts than its quota gives
the rest to the fill order. The sheet lists each distinct sampled claim once, in random order, with no verdict, g,
source, or arm. The key and the sampled verdicts stay with the author. Seed 20261224.
"""
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_annotation_sample as base  # pylint: disable=wrong-import-position

HERE = Path(__file__).resolve().parent
SEED = 20261224
ARM_TARGET = {"S0": 29, "S4": 29, "S4p": 29, "S0r": 29, "S1": 28, "S2": 28, "S3": 28}
QUOTA = {("supported", "false"): 5, ("supported", "outside_schema"): 3, ("supported", "true"): 5,
         ("contradicted", "true"): 4, ("contradicted", "false"): 4, ("contradicted", "outside_schema"): 2,
         ("undetermined", "true"): 2, ("undetermined", "false"): 2, ("undetermined", "outside_schema"): 1}
FILL_ORDER = [("contradicted", "false"), ("contradicted", "true"), ("undetermined", "true"), ("supported", "true"),
              ("undetermined", "false"), ("supported", "false"), ("contradicted", "outside_schema"),
              ("undetermined", "outside_schema"), ("supported", "outside_schema")]
FILES = (("T", "main_T_run.jsonl", "s0r_T_run.jsonl"), ("outside", "main_outside_run.jsonl", "s0r_outside_run.jsonl"),
         ("H", "main_seth_run.jsonl", "s0r_seth_run.jsonl"))


def claim_key(record):
    """Identity of a claim across arms."""
    return record.get("claim_id") or f"{record['id']}|{record['claim']}"


def load_verdicts():
    """C0 records of the seven arms with their source."""
    out = []
    for source, *paths in FILES:
        for path in paths:
            for r in base.read(HERE / path):
                if r["condition"] == "C0":
                    out.append({**r, "source": source, "key": claim_key(r)})
    return out


def draw(records, rng):
    """Stratified draw per arm; returns the verdicts and a count of strata that fell short."""
    chosen, short = [], Counter()
    for arm, target in ARM_TARGET.items():
        pools = defaultdict(list)
        for r in sorted((r for r in records if r["arm"] == arm), key=lambda r: r["key"]):
            pools[(r["verdict"], r["g"])].append(r)
        for pool in pools.values():
            rng.shuffle(pool)
        taken = []
        for stratum, quota in QUOTA.items():
            taken += [(stratum, r) for r in pools[stratum][:quota]]
            short[(arm, stratum)] = max(0, quota - len(pools[stratum]))
            pools[stratum] = pools[stratum][quota:]
        for stratum in FILL_ORDER:
            while len(taken) < target and pools[stratum]:
                taken.append((stratum, pools[stratum].pop()))
        chosen += taken
    return chosen, +short


def tables(path, claims):
    """Columns and raw rows of each sampled claim, keyed like claim_key."""
    wanted = {c["id"] for c in claims if c["source"] != "H"}
    with open(path, encoding="utf-8") as src:
        questions = {q["id"]: q for q in map(json.loads, src) if q["id"] in wanted}
    set_h = {r["id"]: r for r in base.read(HERE / "set_h_v0.jsonl")}
    out = {}
    for c in claims:
        if c["source"] == "H":
            out[c["key"]] = (set_h[c["claim_id"]]["columns"], set_h[c["claim_id"]]["rows"])
        else:
            out[c["key"]] = base.raw_table(questions[c["id"]])
    return out


def main():
    """Write the sheet, the key, and the sampled verdicts."""
    out_dir = Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    rng = random.Random(SEED)
    chosen, short = draw(load_verdicts(), rng)
    by_claim = defaultdict(list)
    for stratum, r in chosen:
        by_claim[r["key"]].append((stratum, r))
    order = sorted(by_claim)
    rng.shuffle(order)
    claims = [by_claim[k][0][1] for k in order]
    shown = tables(sys.argv[1], claims)
    sheet, key = ["# Verdict audit: read each table and decide the label of the claim\n"], []
    for n, k in enumerate(order, 1):
        item = f"V{n:03d}"
        first = by_claim[k][0][1]
        columns, rows = shown[k]
        sheet += [f"## {item}\n", f"**Claim:** {first['claim']}\n", base.markdown(columns, rows), ""]
        key.append({"item": item, "claim_key": k, "source": first["source"], "g": first["g"],
                    "claim_kind": first["kind"] if first["source"] == "outside" else None,
                    "verdicts": [{"arm": r["arm"], "verdict": r["verdict"], "stratum": list(s)} for s, r in by_claim[k]]})
    (out_dir / "verdict_sheet.md").write_text("\n".join(sheet) + "\n", encoding="utf-8")
    (out_dir / "verdict_key.json").write_text(json.dumps(key, indent=1) + "\n", encoding="utf-8")
    with open(out_dir / "verdict_sample.jsonl", "w", encoding="utf-8") as dst:
        for stratum, r in chosen:
            dst.write(json.dumps({"arm": r["arm"], "claim_key": r["key"], "source": r["source"], "g": r["g"],
                                  "verdict": r["verdict"], "stratum": list(stratum)}) + "\n")
    print(json.dumps({"verdicts": len(chosen), "claims": len(key), "seed": SEED,
                      "per_arm": dict(Counter(r["arm"] for _, r in chosen)),
                      "per_g": dict(Counter(r["g"] for _, r in chosen)),
                      "per_verdict": dict(Counter(r["verdict"] for _, r in chosen)),
                      "per_source": dict(Counter(r["source"] for _, r in chosen)),
                      "short_strata": {f"{a}|{s[0]}|{s[1]}": v for (a, s), v in short.items()}}))


if __name__ == "__main__":
    main()
