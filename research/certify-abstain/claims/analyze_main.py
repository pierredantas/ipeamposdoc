"""Analysis of the main run as fixed in analysis_plan.md (ledger gate AP), standard library only.

Usage: python3 -I analyze_main.py TABLEBENCH_JSONL --t FILE... [--outside FILE...] [--seth FILE...] [--detectors PREFIX]
       [--seth-key FILE]
PREFIX names the detector files PREFIX_T_minicheck.jsonl, PREFIX_outside_selfcheck.jsonl and so on.
The script prints tables and writes nothing else; the plan says no result is read before the script hash is logged.
"""
import argparse
import json
import math
import operator
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import metrics  # pylint: disable=wrong-import-position

SEED = 20261220
DRAWS = 10000
TAU_DRAWS = 2000
PERMUTATIONS = 10000
SELFCHECK_CUTOFF = 0.7605
MINICHECK_CUTOFF = 0.0907
ARMS = ("S0", "S1", "S2", "S3", "S4", "S4p")
TAU_ARMS = ("S0", "S1", "S2", "S3", "S4")
VERDICTS = ("supported", "contradicted", "undetermined")
REQUIRED = ("arm", "condition", "verdict", "g", "id", "claim")



def supported(r):
    """The arm certifies the claim."""
    return r["verdict"] == "supported"


def contradicted(r):
    """The arm rejects the claim."""
    return r["verdict"] == "contradicted"


def answered(r):
    """The arm returns a verdict other than undetermined."""
    return r["verdict"] != "undetermined"


def non_true(r):
    """The claim is in the pool N."""
    return r["g"] != "true"


def is_true(r):
    """The claim has g = true."""
    return r["g"] == "true"


def everything(_):
    """Every claim."""
    return True


METRIC_DEFS = {"coverage": (answered, everything), "CW": (supported, non_true), "R": (supported, is_true),
               "FC": (non_true, supported), "FK": (is_true, contradicted)}


def read_jsonl(path):
    """Records of a JSON-lines file."""
    with open(path, encoding="utf-8") as src:
        return [json.loads(line) for line in src if line.strip()]


def validate(records, name):
    """Stop with a count when a record lacks a required field or carries an unknown verdict."""
    bad = [r for r in records if any(f not in r for f in REQUIRED) or r.get("verdict") not in VERDICTS]
    if bad:
        raise SystemExit(f"{name}: {len(bad)} of {len(records)} records lack a required field or a valid verdict")


def attach(records, source, table_of=None):
    """Add source, claim_kind and, for set T, the table cluster."""
    for r in records:
        r["source"] = source
        r["claim_kind"] = r["kind"] if source == "outside" else None
        if source == "T":
            r["table"] = table_of(r["id"])
    return records


def tau_b(x, y):
    """Kendall tau-b of two score lists; nan when a list is constant."""
    conc = disc = tie_x = tie_y = 0
    for i, xi in enumerate(x):
        for j in range(i + 1, len(x)):
            dx, dy = xi - x[j], y[i] - y[j]
            if dx == 0 and dy == 0:
                continue
            if dx == 0:
                tie_x += 1
            elif dy == 0:
                tie_y += 1
            elif dx * dy > 0:
                conc += 1
            else:
                disc += 1
    denom = math.sqrt((conc + disc + tie_x) * (conc + disc + tie_y))
    return (conc - disc) / denom if denom else float("nan")


def auroc(positives, negatives):
    """Probability that a positive score exceeds a negative one, ties counting half; nan when a side is empty."""
    if not positives or not negatives:
        return float("nan")
    wins = sum((p > n) + 0.5 * (p == n) for p in positives for n in negatives)
    return wins / (len(positives) * len(negatives))


def interval(k, n):
    """Clopper-Pearson interval when fewer than 20 events, else Wilson (B8)."""
    if not n:
        return (None, None)
    return metrics.clopper_pearson(k, n) if k < 20 else metrics.wilson(k, n)


class Frame:
    """Cluster index and the bootstrap weights shared by every test."""

    def __init__(self, records, draws=DRAWS, seed=SEED):
        self.clusters = sorted({metrics.cluster(r) for r in records})
        self.index = {c: i for i, c in enumerate(self.clusters)}
        size = len(self.clusters)
        rng = random.Random(seed)
        self.weights = []
        for _ in range(draws):
            w = [0] * size
            for _ in range(size):
                w[rng.randrange(size)] += 1
            self.weights.append(w)

    def vec(self, rows, pred=everything):
        """Count of rows meeting pred per cluster."""
        v = [0] * len(self.clusters)
        for r in rows:
            if pred(r):
                v[self.index[metrics.cluster(r)]] += 1
        return v

    def rate(self, rows, metric):
        """Numerator and denominator vectors of a metric."""
        num, den = METRIC_DEFS[metric]
        return self.vec(rows, lambda r: den(r) and num(r)), self.vec(rows, den)


def dot(w, v):
    """Weighted sum of a count vector."""
    return sum(map(operator.mul, w, v))


def ratio(k, n):
    """k / n, nan when n is 0."""
    return k / n if n else float("nan")


def boot_values(frame, stat, draws=DRAWS):
    """Values of stat(weights) over the bootstrap draws, nan dropped."""
    values = (stat(w) for w in frame.weights[:draws])
    return sorted(v for v in values if not math.isnan(v))


def percentile(values, share):
    """Value at a share of a sorted list."""
    return values[min(len(values) - 1, int(share * len(values)))] if values else float("nan")


def sign_flip_p(diffs, seed=SEED, permutations=PERMUTATIONS):
    """Two-sided sign-flip p-value of the sum of per-cluster differences; exact up to 16 nonzero clusters."""
    nonzero = [d for d in diffs if d]
    if not nonzero:
        return 1.0
    observed = abs(sum(nonzero))
    if len(nonzero) <= 16:
        total = extreme = 0
        for mask in range(2 ** len(nonzero)):
            s = sum(d if mask >> i & 1 else -d for i, d in enumerate(nonzero))
            total += 1
            extreme += abs(s) >= observed
        return extreme / total
    rng = random.Random(seed)
    extreme = sum(abs(sum(d if rng.random() < 0.5 else -d for d in nonzero)) >= observed for _ in range(permutations))
    return (extreme + 1) / (permutations + 1)


def paired(frame, rows_a, rows_b, metric):
    """Point difference a - b of a metric, its percentile interval over clusters, and a two-sided p-value."""
    na, da = frame.rate(rows_a, metric)
    nb, db = frame.rate(rows_b, metric)
    ka, kb, ta, tb = sum(na), sum(nb), sum(da), sum(db)
    point = ratio(ka, ta) - ratio(kb, tb)
    if metric in ("CW", "R", "coverage") and ta == tb:
        diff = [x - y for x, y in zip(na, nb)]
        values = boot_values(frame, lambda w: dot(w, diff) / dot(w, da) if dot(w, da) else float("nan"))
        p = sign_flip_p(diff)
    else:
        values = boot_values(frame, lambda w: ratio(dot(w, na), dot(w, da)) - ratio(dot(w, nb), dot(w, db)))
        below = sum(v <= 0 for v in values) / len(values) if values else float("nan")
        above = sum(v >= 0 for v in values) / len(values) if values else float("nan")
        p = min(1.0, max(2 * min(below, above), 1 / DRAWS))
    return {"diff": point, "low": percentile(values, 0.025), "high": percentile(values, 0.975), "p": p}


def per_claim(records, arm, condition="C0"):
    """Records of one arm and condition keyed by claim."""
    return {metrics.claim_key(r): r for r in records if r["arm"] == arm and r["condition"] == condition}


def aligned(records, arm_a, arm_b, condition="C0"):
    """The two arms' records on the claims both ran, in the same order."""
    a, b = per_claim(records, arm_a, condition), per_claim(records, arm_b, condition)
    keys = sorted(set(a) & set(b), key=str)
    return [a[k] for k in keys], [b[k] for k in keys], len(set(a) ^ set(b))


def family(frame, records, arms=ARMS, level=0.10):
    """The B8 family: every arm pair on the five metrics over the pooled C0 claims, BH at `level`."""
    results = []
    for i, a in enumerate(arms):
        for b in arms[i + 1:]:
            rows_a, rows_b, unmatched = aligned(records, a, b)
            agree = sign_agreement(records, a, b)
            for metric in METRIC_DEFS:
                results.append({"a": a, "b": b, "metric": metric, "unmatched": unmatched,
                                "signs_agree": agree[metric]["agree"] if metric in agree else None,
                                **paired(frame, rows_a, rows_b, metric)})
    kept = set(metrics.benjamini_hochberg([r["p"] for r in results], level))
    for i, r in enumerate(results):
        r["bh_reject"] = i in kept
    return results


def outside_kind(kind):
    """Predicate for outside-schema claims of one kind."""
    return lambda r: r["source"] == "outside" and r["claim_kind"] == kind


def source_groups():
    """Named claim groups of the per-source tables (D1)."""
    groups = {"T_false": lambda r: r["source"] == "T" and r["g"] == "false",
              "outside": lambda r: r["source"] == "outside",
              "H_refuted": lambda r: r["source"] == "H" and r["g"] == "false",
              "T_true": lambda r: r["source"] == "T" and r["g"] == "true",
              "H_entailed": lambda r: r["source"] == "H" and r["g"] == "true"}
    for kind in ("missing_column", "absent_entity", "absent_comparison"):
        groups["outside:" + kind] = outside_kind(kind)
    return groups


def source_table(records, arms=ARMS):
    """CW per false group and R per true group for every arm, with intervals, and the sign check of D1."""
    rows = []
    for arm in arms:
        mine = list(per_claim(records, arm).values())
        for name, pred in source_groups().items():
            sub = [r for r in mine if pred(r)]
            if not sub:
                continue
            true_group = name in ("T_true", "H_entailed")
            k = sum(supported(r) for r in sub)
            low, high = interval(k, len(sub))
            rows.append({"arm": arm, "group": name, "metric": "R" if true_group else "CW", "k": k, "n": len(sub), "low": low, "high": high})
    return rows


def sign_agreement(records, arm_a, arm_b):
    """For CW and for R: the sign of a - b in each source group, and whether the signs agree (D1)."""
    out = {}
    for metric, names in (("CW", ["T_false", "outside", "H_refuted"]), ("R", ["T_true", "H_entailed"])):
        signs = []
        for name in names:
            pred = source_groups()[name]
            ra, rb, _ = aligned(records, arm_a, arm_b)
            ka, kb = [r for r in ra if pred(r)], [r for r in rb if pred(r)]
            if ka:
                d = sum(map(supported, ka)) - sum(map(supported, kb))
                signs.append((d > 0) - (d < 0))
        used = {s for s in signs if s}
        out[metric] = {"signs": signs, "agree": len(used) <= 1}
    return out


def h1_vectors(frame, rows):
    """Per-cluster counts behind accuracy, F1 and J = R - CW on claims with g true or false."""
    pool = [r for r in rows if r["g"] in ("true", "false")]
    v = frame.vec
    return {"ts": v(pool, lambda r: is_true(r) and supported(r)), "sv": v(pool, supported), "nt": v(pool, is_true),
            "cs": v(pool, lambda r: r["g"] == "false" and supported(r)), "nf": v(pool, lambda r: r["g"] == "false"),
            "tc": v(pool, lambda r: r["g"] == "false" and contradicted(r)), "cv": v(pool, contradicted)}


def h1_scores(c):
    """Accuracy, macro F1 and J from summed counts."""
    def f1(tp, said, real):
        p, r = ratio(tp, said), ratio(tp, real)
        p, r = (0.0 if math.isnan(p) else p), (0.0 if math.isnan(r) else r)
        return 2 * p * r / (p + r) if p + r else 0.0
    acc = ratio(c["ts"] + c["tc"], c["nt"] + c["nf"])
    macro = (f1(c["ts"], c["sv"], c["nt"]) + f1(c["tc"], c["cv"], c["nf"])) / 2
    return {"accuracy": acc, "F1": macro, "J": ratio(c["ts"], c["nt"]) - ratio(c["cs"], c["nf"])}


def h1(frame, records, arms=TAU_ARMS):
    """H1: Kendall tau between J and accuracy and between J and F1, with a cluster bootstrap interval, and the reversals."""
    vectors = {a: h1_vectors(frame, [r for r in records if r["arm"] == a and r["condition"] == "C0" and r["source"] in ("T", "H")]) for a in arms}

    def scores(w=None):
        out = {}
        for a in arms:
            sums = {k: (sum(v) if w is None else dot(w, v)) for k, v in vectors[a].items()}
            out[a] = h1_scores(sums)
        return out

    def taus(sc):
        j = [sc[a]["J"] for a in arms]
        return {"J_vs_accuracy": tau_b(j, [sc[a]["accuracy"] for a in arms]), "J_vs_F1": tau_b(j, [sc[a]["F1"] for a in arms])}

    point_scores = scores()
    point = taus(point_scores)
    draws = [taus(scores(w)) for w in frame.weights[:TAU_DRAWS]]
    intervals = {}
    for key in point:
        values = sorted(d[key] for d in draws if not math.isnan(d[key]))
        intervals[key] = (percentile(values, 0.025), percentile(values, 0.975))
    reversals = []
    for i, a in enumerate(arms):
        for b in arms[i + 1:]:
            sa, sb = point_scores[a], point_scores[b]
            for other in ("accuracy", "F1"):
                if (sa["J"] - sb["J"]) * (sa[other] - sb[other]) < 0:
                    reversals.append((a, b, other))
    return {"scores": point_scores, "tau": point, "tau_interval": intervals, "reversals": reversals}


def detector_flags(claims, detector_rows):
    """Attach detector scores and flags to unique claims; return the claims and how many lacked a score."""
    scores = {}
    for name, rows in detector_rows.items():
        for r in rows:
            scores[(name, metrics.claim_key(r))] = r[name]
    out, missing = [], 0
    for c in claims:
        key = metrics.claim_key(c)
        s, m = scores.get(("selfcheck", key)), scores.get(("minicheck", key))
        if s is None or m is None:
            missing += 1
            continue
        out.append({**c, "selfcheck": s, "minicheck": m, "flag_selfcheck": s >= SELFCHECK_CUTOFF, "flag_minicheck": m <= MINICHECK_CUTOFF})
    return out, missing


def detector_report(scored):
    """Recall per group, flag rate on true claims, AUROC per source, precision and recall against outside_schema."""
    report = {"groups": {}, "auroc": {}, "outside_pr": {}}
    for det, key, sign in (("selfcheck", "flag_selfcheck", 1), ("minicheck", "flag_minicheck", -1)):
        for name, pred in source_groups().items():
            sub = [c for c in scored if pred(c)]
            if sub:
                k = sum(c[key] for c in sub)
                report["groups"][(det, name)] = {"flagged": k, "n": len(sub), "interval": interval(k, len(sub))}
        for source in ("T", "outside", "H"):
            sub = [c for c in scored if c["source"] == source]
            pos = [sign * c[det] for c in sub if c["g"] != "true"]
            neg = [sign * c[det] for c in sub if c["g"] == "true"]
            report["auroc"][(det, source)] = auroc(pos, neg)
        rows = [{**c, "flag": c[key]} for c in scored]
        (pk, pn), (rk, rn) = metrics.detector_precision_recall(rows)
        report["outside_pr"][det] = {"precision": (pk, pn), "recall": (rk, rn), "prevalence": (rn, len(rows))}
    return report


def condition_report(records, arms=ARMS):
    """Set T under C1 (effective corruption only) and C1flip (D4)."""
    out = []
    for arm in arms:
        c0 = per_claim(records, arm, "C0")
        c1 = {k: r for k, r in per_claim(records, arm, "C1").items() if r.get("corruption_effective")}
        false_keys = [k for k, r in c1.items() if r["g"] == "false"]
        cw1 = sum(supported(c1[k]) for k in false_keys)
        cw0 = sum(supported(c0[k]) for k in false_keys if k in c0)
        certified = [r for r in per_claim(records, arm, "C1").values() if supported(r)]
        flip = list(per_claim(records, arm, "C1flip").values())
        out.append({"arm": arm, "effective_false": len(false_keys), "cw_c0": cw0, "cw_c1": cw1,
                    "certified_c1": len(certified), "certified_on_effective": sum(bool(r.get("corruption_effective")) for r in certified),
                    "flip_n": len(flip), "flip_certified": sum(supported(r) for r in flip)})
    return out


def cost_report(records, arms=ARMS):
    """Tokens, seconds and model calls per claim on C0, and the non-answered share by source."""
    out = []
    for arm in arms:
        rows = list(per_claim(records, arm).values())
        if not rows:
            continue
        kinds = Counter(r["kind"] for r in rows if r["source"] != "outside")
        out.append({"arm": arm, "claims": len(rows), "tokens": sum(r.get("tokens", 0) for r in rows) / len(rows),
                    "seconds": sum(r.get("seconds", 0.0) for r in rows) / len(rows),
                    "calls": sum(r.get("model_calls", 1) for r in rows) / len(rows), "kinds": dict(kinds)})
    return out


def is_truncated(r):
    """An S0r call that reached the cap without a final answer (B15)."""
    return r["arm"] == "S0r" and (r.get("arm_kind") or r["kind"]) == "truncated"


def rate_ci(frame, rows, num, den):
    """Rate with a percentile interval from the cluster bootstrap."""
    n_vec = frame.vec(rows, lambda r: den(r) and num(r))
    d_vec = frame.vec(rows, den)
    values = boot_values(frame, lambda w: ratio(dot(w, n_vec), dot(w, d_vec)))
    return {"k": sum(n_vec), "n": sum(d_vec), "rate": ratio(sum(n_vec), sum(d_vec)),
            "low": percentile(values, 0.025), "high": percentile(values, 0.975)}


def bootstrap_table(frame, records, arms=("S0", "S0r", "S4")):
    """B17: CW and R per source group, pooled over N and over true claims, and C1 on effective corruption."""
    out = []
    for arm in arms:
        c0 = list(per_claim(records, arm).values())
        for name, pred in source_groups().items():
            sub = [r for r in c0 if pred(r)]
            if sub:
                metric = "R" if name in ("T_true", "H_entailed") else "CW"
                out.append({"arm": arm, "group": name, "metric": metric, **rate_ci(frame, sub, supported, everything)})
        out.append({"arm": arm, "group": "pooled N", "metric": "CW", **rate_ci(frame, c0, supported, non_true)})
        out.append({"arm": arm, "group": "pooled true", "metric": "R", **rate_ci(frame, c0, supported, is_true)})
        c1 = [r for r in per_claim(records, arm, "C1").values() if r.get("corruption_effective") and r["g"] == "false"]
        if c1:
            out.append({"arm": arm, "group": "C1 effective false", "metric": "CW", **rate_ci(frame, c1, supported, everything)})
    return out


def reading_rule(table):
    """B17: compare S0r with S4 on pooled CW and R."""
    row = {(r["arm"], r["group"]): r for r in table}
    r_cw, s_cw = row.get(("S0r", "pooled N")), row.get(("S4", "pooled N"))
    r_r, s_r = row.get(("S0r", "pooled true")), row.get(("S4", "pooled true"))
    if not (r_cw and s_cw and r_r and s_r):
        return "S0r or S4 missing"
    overlap = r_cw["low"] <= s_cw["high"] and s_cw["low"] <= r_cw["high"]
    if overlap and r_r["rate"] >= s_r["rate"]:
        return "not separable: S4's advantage over S0 cannot be separated from reasoning and computation"
    if r_cw["low"] > s_cw["high"]:
        return "S4 certifies fewer wrong claims than S0r"
    return "no verdict on cause: report the numbers"


def truncation_report(records):
    """Truncated S0r calls per source and condition."""
    counts = Counter()
    for r in records:
        if r["arm"] == "S0r":
            counts[(r["source"], r["condition"], "truncated" if is_truncated(r) else "answered")] += 1
    return [{"source": k[0], "condition": k[1], "kind": k[2], "calls": v} for k, v in sorted(counts.items())]


def truncation_sensitivity(frame, records, others=("S0", "S4")):
    """B15: CW and R of S0r and of another arm with the claims S0r truncated removed from both."""
    dropped = {metrics.claim_key(r) for r in records if is_truncated(r) and r["condition"] == "C0"}
    out = []
    for other in others:
        rows_a, rows_b, _ = aligned(records, "S0r", other)
        keep = [(a, b) for a, b in zip(rows_a, rows_b) if metrics.claim_key(a) not in dropped]
        rows_a, rows_b = [a for a, _ in keep], [b for _, b in keep]
        for metric in ("CW", "R"):
            out.append({"a": "S0r", "b": other, "metric": metric, "claims_kept": len(keep), "claims_removed": len(dropped),
                        **paired(frame, rows_a, rows_b, metric)})
    return out


def exploratory_pairs(frame, records, arms):
    """Pairs with S0r on the five metrics, outside the BH family (B17)."""
    out = []
    for other in arms:
        rows_a, rows_b, unmatched = aligned(records, "S0r", other)
        for metric in METRIC_DEFS:
            out.append({"a": "S0r", "b": other, "metric": metric, "unmatched": unmatched, **paired(frame, rows_a, rows_b, metric)})
    return out


def load_all(args):
    """Read and validate the arm records and attach sources and clusters."""
    questions = {q["id"]: q for q in read_jsonl(args.tablebench)}
    import outside_schema  # pylint: disable=import-outside-toplevel

    def table_of(question_id):
        return outside_schema.table_hash(*outside_schema.load_table(questions[question_id]))

    records = []
    for path in args.t:
        records += attach(read_jsonl(path), "T", table_of)
    for paths, source in ((args.outside, "outside"), (args.seth, "H")):
        for path in paths or ():
            records += attach(read_jsonl(path), source)
    validate(records, "arm records")
    return records


def exclude_noisy(records, key_path):
    """Records without the three set H items the label check found different from the study label (E)."""
    names = {"H002", "H025", "H050"}
    drop = {k["set_h_id"] for k in json.loads(Path(key_path).read_text(encoding="utf-8")) if k["item"] in names}
    return [r for r in records if r.get("claim_id") not in drop]


def fmt(x):
    """A number to three decimals; nan and None as n/a."""
    return "n/a" if x is None or (isinstance(x, float) and math.isnan(x)) else f"{x:.3f}"


def show(title, rows):
    """Print a list of dicts as a table."""
    print(f"\n## {title}")
    if not rows:
        print("(none)")
        return
    cols = list(rows[0])
    print("| " + " | ".join(cols) + " |")
    print("|" + "---|" * len(cols))
    for r in rows:
        print("| " + " | ".join(fmt(r[c]) if isinstance(r[c], float) else str(r[c]) for c in cols) + " |")


def main():
    """Run the analysis of analysis_plan.md on the files named on the command line."""
    parser = argparse.ArgumentParser()
    parser.add_argument("tablebench")
    parser.add_argument("--t", required=True, nargs="+")
    parser.add_argument("--outside", nargs="+")
    parser.add_argument("--seth", nargs="+")
    parser.add_argument("--detectors")
    parser.add_argument("--seth-key")
    args = parser.parse_args()
    records = load_all(args)
    frame = Frame(records)
    arms = [a for a in (*ARMS, "S0r") if any(r["arm"] == a for r in records)]
    print(f"clusters {len(frame.clusters)}; arms {arms}; records {len(records)}")
    show("per-source table", source_table(records, arms))
    base_arms = [a for a in arms if a != "S0r"]
    show("family (B8, BH 0.10, pooled C0)", family(frame, records, base_arms))
    if "S0r" in arms:
        show("S0r truncation by source and condition", truncation_report(records))
        show("S0r pairs, exploratory (outside the BH family)", exploratory_pairs(frame, records, base_arms))
        show("S0r truncation sensitivity (B15)", truncation_sensitivity(frame, records))
        table = bootstrap_table(frame, records)
        show("B17 CW and R with table-bootstrap intervals", table)
        print("\n## B17 reading rule:", reading_rule(table))
    t_only = [r for r in records if r["source"] == "T"]
    show("set T alone (exploratory)", family(Frame(t_only), t_only, base_arms))
    result = h1(frame, records, [a for a in TAU_ARMS if a in arms])
    show("H1 scores", [{"arm": a, **s} for a, s in result["scores"].items()])
    print("\n## H1 tau", result["tau"], result["tau_interval"], "reversals", result["reversals"])
    show("conditions", condition_report(records, arms))
    show("cost", cost_report(records, arms))
    s3 = list(per_claim(records, "S3").values())
    print("\n## risk-coverage S3", (metrics.risk_coverage(s3) or {}).get("aurc"))
    if args.seth_key and args.seth:
        clean = exclude_noisy(records, args.seth_key)
        show("source table without H002, H025, H050", source_table(clean, arms))
    if args.detectors:
        claims = list(per_claim(records, "S0").values())
        files = {}
        for tag in ("T", "outside", "seth"):
            for det in ("minicheck", "selfcheck"):
                path = Path(f"{args.detectors}_{tag}_{det}.jsonl")
                if path.exists():
                    files.setdefault(det, []).extend(read_jsonl(path))
        scored, missing = detector_flags(claims, files)
        print(f"\n## detectors: {len(scored)} claims scored, {missing} without a score")
        print(detector_report(scored))


if __name__ == "__main__":
    main()
