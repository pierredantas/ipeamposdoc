import sys, csv, glob, os, re, collections
sys.path.insert(0, ".")
import normalize as nz

S = "/private/tmp/claude-502/s/343556957718/scratchpad"
prof = {r["id"]: r for r in csv.DictReader(open("group19_profile.csv"))}
txt = {os.path.basename(f).split(" ")[0]: f for f in glob.glob(f"{S}/group19/*.txt")}
OWN = {"own_Ji": ("Ji 2023", "Ji2023"), "own_Huang": ("Huang 2025", "Huang2025"), "own_Tonmoy": ("Tonmoy 2024", "Tonmoy2024"),
       "own_Rawte": ("Rawte 2023", "Rawte2023"), "own_Zhang": ("Zhang 2025 (Siren)", "Zhang2025_Siren"),
       "own_Li": ("Li 2025 (Loki)", "Alansari2025"), "own_Alansari": ("Alansari and Luqman 2025", "Li2025")}
OWN_SHORT = {"Ji", "Huang", "Tonmoy", "Rawte", "Zhang", "Alansari", "Li"}

items = []
for f in sorted(glob.glob("out/*.json")):
    k = os.path.basename(f)[:-5]
    if k.startswith("own_"):
        label, tf = OWN[k]; cls = "own7"; text = open(f"{S}/own7/{tf}.txt").read()
        cites = ""; cite_n = ""
    else:
        gid = k.split("_")[0].lstrip("g"); p = prof[gid]
        label = f"{gid} {p['paper']}"; cls = p["scope_class"]; text = open(txt[gid]).read()
        cites = p["cites_of_my_7"]; cite_n = "" if cites == "none" else str(len(cites.split(";")))
        if cites == "none": cites = ""
        if gid in ("122", "018"): pass
    r = nz.load(f, text)
    items.append((k, label, cls, cites, cite_n, r))
items.sort(key=lambda x: (x[2] == "own7", x[0]))

with open("crosswalk_rsl.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["rsl", "class", "design", "n_included", "n_status", "scope", "cites_n_of_my_7", "cites_which",
                "tasks", "metric_groups", "metrics_top5", "model_families", "methods_frameworks", "failed_chunks"])
    for k, label, cls, cites, cite_n, r in items:
        grp = collections.Counter(a["group"] for a in r["metrics"])
        w.writerow([label, cls, r["design"], r["n_included"] if r["n_included"] is not None else "", r["n_status"], r["scope"],
                    cite_n, cites, "; ".join(a["value"] for a in r["tasks"]),
                    "; ".join(f"{g}:{c}" for g, c in grp.most_common()),
                    "; ".join(a["value"] for a in r["metrics"][:5]),
                    "; ".join(a["value"] for a in r["model_families"]),
                    "; ".join(a["value"] for a in r["methods_frameworks"]), r["failed_chunks"]])

with open("crosswalk_long.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["rsl", "class", "field", "value", "group", "chunks", "quote"])
    for k, label, cls, *_, r in items:
        for fld in ("tasks", "metrics", "model_families", "methods_frameworks"):
            for a in r[fld]:
                w.writerow([label, cls, fld, a["value"], a.get("group", ""), a["chunks"], a["quote"]])

tasks = sorted({a["value"] for *_, r in items for a in r["tasks"]})
groups = sorted({a["group"] for *_, r in items for a in r["metrics"]})
fams = sorted({a["value"] for *_, r in items for a in r["model_families"]})
with open("crosswalk_matrix.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["rsl", "class"] + [f"task:{t}" for t in tasks] + [f"metric:{g}" for g in groups] + [f"model:{m}" for m in fams])
    for k, label, cls, *_, r in items:
        tc = {a["value"]: a["chunks"] for a in r["tasks"]}
        gc = collections.Counter(a["group"] for a in r["metrics"])
        fc = {a["value"]: a["chunks"] for a in r["model_families"]}
        w.writerow([label, cls] + [tc.get(t, 0) for t in tasks] + [gc.get(g, 0) for g in groups] + [fc.get(m, 0) for m in fams])

def cover(cls_set, field, vals, key):
    out = {}
    sel = [r for _, _, c, *_, r in items if c in cls_set]
    for v in vals:
        out[v] = sum(any(a[key] == v for a in r[field]) for r in sel)
    return out, len(sel)

g_cls = {"hallucination_core", "rag_evaluation", "adjacent"}
lines = ["# Crosswalk summary (auto-generated)\n"]
for title, field, vals, key in [("Tasks", "tasks", tasks, "value"), ("Metric groups", "metrics", groups, "group"), ("Model families", "model_families", fams, "value")]:
    g, ng = cover(g_cls, field, vals, key); o, no = cover({"own7"}, field, vals, key)
    lines.append(f"\n## {title}: RSLs reporting each value (group of {ng}, own {no})\n")
    lines.append("| value | group 19 | own 7 |\n|---|---|---|")
    for v in sorted(vals, key=lambda v: -(g[v] + o[v])):
        lines.append(f"| {v} | {g[v]} | {o[v]} |")
lines.append("\n## Which of my 7 each group RSL cites\n\n| group RSL | cites | which |\n|---|---|---|")
for k, label, cls, cites, cite_n, r in items:
    if cls != "own7": lines.append(f"| {label} | {cite_n or 0} | {cites or '-'} |")
lines.append("\n## Cited by how many of the 19 group RSLs (title match in reference list)\n\n| my RSL | cited by |\n|---|---|")
cnt = collections.Counter(n for _, _, c, cs, *_ in items if c != "own7" for n in cs.split(";") if n)
for n_ in ["Ji", "Huang", "Tonmoy", "Rawte", "Zhang", "Alansari", "Li"]:
    lines.append(f"| {n_} | {cnt.get(n_, 0)} of 19 |")
open("crosswalk_summary.md", "w").write("\n".join(lines) + "\n")
print(len(items), "RSLs;", len(tasks), "tasks;", len(groups), "metric groups;", len(fams), "model families")
