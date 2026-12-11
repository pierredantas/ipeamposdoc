"""Turn tables/*.csv into report_macros.tex and report_floats.tex: count macros, field tables, the matrix, the year table, and the timeline.

Usage from slr/: python3 scripts/report_tables.py
Macros: \\cnt{field}{value}{variant} (underscores removed from every key), \\shr{field}{value}{variant} (percent of the
studies in that variant), \\nvar{field}{variant}.
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from codebook_values import MULTI, SINGLE  # noqa: E402

FIELDS = {**SINGLE, **MULTI}
VARIANTS = ["all", "without_1480", "without_unclear", "stratum_T"]
LABEL = {"all": "All", "without_1480": "Without the 1,480", "without_unclear": "Without unclear", "stratum_T": "Stratum T"}
TITLE = {"contribution_type": "Contribution type", "metric_group": "Metric group", "evaluation_level": "Evaluation level",
         "mitigation_family": "Mitigation family", "task_type": "Task type", "model_family": "Model family", "modality": "Modality"}
NOT_VALIDATED = {"contribution_type", "metric_group", "evaluation_level"}
key = lambda *p: "".join(x.replace("_", "") for x in p)  # noqa: E731
out = [r"\newcommand{\yr}[2]{\csname yr#1#2\endcsname}", r"\newcommand{\cnt}[3]{\csname cnt#1#2#3\endcsname}", r"\newcommand{\shr}[3]{\csname shr#1#2#3\endcsname}",
       r"\newcommand{\nvar}[2]{\csname nvar#1#2\endcsname}"]
body = []
for f in FIELDS:
    rows = list(csv.reader(open(f"tables/field_{f}.csv")))[1:]
    totals = dict(zip(VARIANTS, map(int, rows[-1][1:])))
    for v in VARIANTS:
        out.append(rf"\expandafter\newcommand\csname nvar{key(f)}{key(v)}\endcsname{{{totals[v]:,}}}".replace(",", r"{,}"))
    table = []
    for row in rows[:-1]:
        if all(int(x) == 0 for x in row[1:]):
            continue
        vals = row[1:]
        for v, n in zip(VARIANTS, vals):
            out.append(rf"\expandafter\newcommand\csname cnt{key(f)}{key(row[0])}{key(v)}\endcsname{{{int(n):,}}}".replace(",", r"{,}"))
            out.append(rf"\expandafter\newcommand\csname shr{key(f)}{key(row[0])}{key(v)}\endcsname{{{100 * int(n) / totals[v]:.0f}\%}}")
        table.append(" & ".join([row[0].replace("_", r"\_")] + [f"{int(n):,}".replace(",", r"{,}") for n in vals]) + r" \\")
    star = r"$^{*}$" if f in NOT_VALIDATED else ""
    body.append("\n".join([r"\begin{table}[ht]\centering\small", rf"\caption{{{TITLE[f]}{star}: studies per value, with three sensitivity variants. A study with several values counts once in each.}}",
                           rf"\label{{tab:{f}}}", r"\begin{tabular}{lrrrr}\toprule", "Value & " + " & ".join(LABEL[v] for v in VARIANTS) + r" \\ \midrule",
                           *table, r"\midrule", "Studies in variant & " + " & ".join(f"{totals[v]:,}".replace(",", r"{,}") for v in VARIANTS) + r" \\",
                           r"\bottomrule\end{tabular}", r"\end{table}"]))
rows = list(csv.reader(open("tables/by_year.csv")))
head, data = rows[0], rows[1:]
for r in data:
    for h, n in zip(head[1:], r[1:]):
        out.append(rf"\expandafter\newcommand\csname yr{r[0]}{h}\endcsname{{{int(n):,}}}".replace(",", r"{,}"))
body.append("\n".join([r"\begin{table}[ht]\centering\small", r"\caption{Studies per publication year and source type. The year is the database year, so 2027 holds early-access records.}",
                       r"\label{tab:years}", r"\begin{tabular}{lrrrrr}\toprule", "Year & Journal & Conference & Workshop & Preprint & Total \\\\ \\midrule",
                       *[" & ".join([r[0], *[f"{int(n):,}".replace(",", r"{,}") for n in r[2:6]], r"\textbf{" + f"{int(r[1]):,}".replace(",", r"{,}") + "}"]) + r" \\" for r in data], r"\midrule",
                       " & ".join([r"\textbf{Total}", *[r"\textbf{" + f"{sum(int(r[i]) for r in data):,}".replace(",", r"{,}") + "}" for i in (2, 3, 4, 5, 1)]]) + r" \\", r"\bottomrule\end{tabular}", r"\end{table}"]))
def shade(n, mx):
    p = int(45 * n / mx)
    ink = ""
    return rf"\cellcolor{{gray!{p}}}{ink}{n:,}".replace(",", r"{,}")


def nice(v):
    return {"informativeness_specificity": "Informativeness and specificity", "uncertainty_abstention": "Uncertainty and abstention",
            "retrieval_grounding": "Retrieval and grounding", "verification_correction": "Verification and correction",
            "training_decoding": "Training and decoding", "abstention_refusal": "Abstention and refusal"}.get(v, v.replace("_", " ").capitalize())


def head(h):
    return r"\parbox[b]{2.05cm}{\raggedleft\scriptsize " + nice(h) + "}"


rows = list(csv.reader(open("tables/matrix_mitigation_by_metric.csv")))
cols = [i for i, h in enumerate(rows[0]) if h not in ("unclear",) and h != "mitigation_family"]
mx = max(int(r[i]) for r in rows[1:] if r[0] not in ("unclear",) for i in cols)
lines = []
for r in rows[1:]:
    if r[0] == "unclear":
        continue
    cells = [shade(int(r[i]), mx) for i in cols]
    lines.append(" & ".join([nice(r[0]), *cells]) + r" \\")
DIAG = (r"\providecommand{\diagcell}[2]{\begin{tikzpicture}[baseline=(n.south),inner sep=1.5pt]\node[minimum width=2.6cm,minimum height=1.35cm] (n) {};"
        r"\draw[line width=0.4pt] (n.north west) -- (n.south east);\node[anchor=north east,font=\scriptsize] at (n.north east) {#2};"
        r"\node[anchor=south west,font=\scriptsize,align=left] at (n.south west) {#1};\end{tikzpicture}}")
body.append("\n".join([r"\begin{table}[ht]\centering\footnotesize", r"\caption{Studies per mitigation family (rows) and metric group (columns). Shading scales with the count. The metric-group columns are not validated.}",
                       r"\label{tab:matrix}", DIAG, r"\setlength{\tabcolsep}{2pt}", r"\begin{tabular}{>{\raggedright\arraybackslash}p{2.6cm}" + "r" * len(cols) + r"}\toprule", r"\diagcell{Mitigation\\family}{Metric group} & " + " & ".join(head(rows[0][i]) for i in cols) + r" \\ \midrule",
                       *lines, r"\bottomrule\end{tabular}", r"\end{table}"]))
SERIES = ("black!70", "black!45", "black!20", "white")
bars = []
ymax = max(int(r[1]) for r in data if r[0] <= "2026")
x = 0.0
for r in data:
    if r[0] < "2019":
        continue
    h = 5.0 * int(r[1]) / ymax
    y = 0.0
    for n, colr in zip(r[2:6], SERIES):
        hh = 5.0 * int(n) / ymax
        bars.append(rf"\filldraw[fill={colr},draw=black,line width=0.3pt] ({x:.2f},{y:.3f}) rectangle ({x + 0.8:.2f},{y + hh:.3f});")
        y += hh
    bars.append(rf"\node[font=\scriptsize,below] at ({x + 0.4:.2f},0) {{{r[0]}}};")
    label = f"{int(r[1]):,}".replace(",", r"{,}")
    bars.append(rf"\node[font=\scriptsize,above] at ({x + 0.4:.2f},{h:.3f}) {{{label}}};")
    x += 1.0
legend = " ".join(rf"\filldraw[fill={c},draw=black,line width=0.3pt] ({0.0 + 2.2 * i:.1f},-0.9) rectangle ++(0.25,0.25) node[right,font=\scriptsize]{{{t}}};" for i, (c, t) in enumerate(zip(SERIES, ("journal", "conference", "workshop", "preprint"))))
body.append("\n".join([r"\begin{figure}[ht]\centering", r"\begin{tikzpicture}[x=1.15cm,y=0.9cm]", *bars, legend, r"\draw (0,0) -- (" + f"{x:.1f}" + r",0);", r"\end{tikzpicture}",
                       r"\caption{Studies per publication year and source type, 2019 to 2027. The 2027 bar holds early-access records.}", r"\label{fig:timeline}", r"\end{figure}"]))
out.append(r"\newcommand{\splt}[3]{\csname splt#1#2#3\endcsname}")
for name in sorted(os.listdir("tables")):
    if name.startswith("split_"):
        rows = list(csv.reader(open(f"tables/{name}")))
        for r in rows[1:]:
            for h, n in zip(rows[0][1:], r[1:]):
                out.append(rf"\expandafter\newcommand\csname splt{key(name[6:-4])}{key(r[0])}{key(h)}\endcsname{{{int(n):,}}}".replace(",", r"{,}"))
rows = list(csv.reader(open("tables/split_task_mitigation_family.csv")))
keep = [i for i, h in enumerate(rows[0]) if h not in ("value", "unclear")]
mx2 = max(int(r[i]) for r in rows[1:] if r[0] != "unclear" for i in keep)
lines2 = [" & ".join([nice(r[0]), *[shade(int(r[i]), mx2) for i in keep]]) + r" \\" for r in rows[1:] if r[0] != "unclear"]
body.append("\n".join([r"\begin{table}[ht]\centering\footnotesize", r"\caption{Studies per mitigation family (rows) and task type (columns). Shading scales with the count.}", r"\label{tab:task}",
                       DIAG, r"\setlength{\tabcolsep}{2pt}", r"\begin{tabular}{>{\raggedright\arraybackslash}p{2.6cm}" + "r" * len(keep) + r"}\toprule", r"\diagcell{Mitigation\\family}{Task type} & " + " & ".join(head(rows[0][i]) for i in keep) + r" \\ \midrule",
                       *lines2, r"\bottomrule\end{tabular}", r"\end{table}"]))
open("report_macros.tex", "w", encoding="utf-8").write("\n".join(out) + "\n")
open("report_floats.tex", "w", encoding="utf-8").write("\n\n".join(body) + "\n")
import re  # noqa: E402
os.makedirs("floats", exist_ok=True)
for block in body:
    label = re.search(r"\\label\{([^}]+)\}", block).group(1)
    open(f"floats/{label.replace(':', '-')}.tex", "w", encoding="utf-8").write(block + "\n")
print(len(out), "macros,", len(body), "floats")
