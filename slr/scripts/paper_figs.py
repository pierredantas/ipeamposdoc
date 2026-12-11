"""Draw the bar figures and the task-by-family table of the manuscript from tables/*.csv.

Usage from slr/: python3 scripts/paper_figs.py
Writes floats/fig-rq1.tex, fig-rq2.tex, fig-period.tex, fig-sensitivity.tex, tab-task-family.tex.
"""
import csv

LABEL = {
    "metric": "Metric only", "mitigation": "Mitigation only", "both": "Both",
    "factuality": "Factuality", "faithfulness": "Faithfulness", "informativeness_specificity": "Informativeness, specificity",
    "uncertainty_abstention": "Uncertainty, abstention", "other": "Other", "not_reported": "Not reported",
    "claim": "Claim", "response": "Response", "token": "Token",
    "retrieval_grounding": "Retrieval and grounding", "verification_correction": "Verification and correction",
    "training_decoding": "Training and decoding", "abstention_refusal": "Abstention and refusal",
    "question_answering": "Question answering", "summarization": "Summarization", "dialogue": "Dialogue",
    "data_to_text": "Data to text", "open_generation": "Open generation",
    "gpt": "GPT", "llama": "Llama", "qwen": "Qwen", "gemini_gemma": "Gemini, Gemma", "deepseek": "DeepSeek",
    "claude": "Claude", "mistral": "Mistral", "t5_bart": "T5, BART", "other_named": "Other named",
    "text_only": "Text only", "multimodal": "Multimodal", "both_modal": "Both",
}
fmt = lambda n: f"{n:,}".replace(",", "{,}")  # noqa: E731


def field(name, variant="all"):
    rows = list(csv.DictReader(open(f"tables/field_{name}.csv")))
    return {r["value"]: int(r[variant]) for r in rows}


RESIDUAL = {"other", "other_named", "not_reported"}
AXIS_MAX = 70
SCALE = 0.036
LABEL_W = 3.7


def panel(title, items, total, y0, x0):
    n = len(items)
    pitch = 0.46
    bottom = y0 - 0.55 - pitch * n
    out = [rf"\node[anchor=west,font=\footnotesize\bfseries] at ({x0 - LABEL_W:.2f},{y0:.2f}) {{{title}}};"]
    out.append(rf"\draw[gray!60,line width=0.3pt] ({x0 + 0.1:.3f},{y0 - 0.3:.2f}) -- ({x0 + 0.1:.3f},{bottom + 0.1:.2f}) -- ({x0 + 0.1 + SCALE * AXIS_MAX:.3f},{bottom + 0.1:.2f});")
    for t in range(0, AXIS_MAX + 1, 20):
        x = x0 + 0.1 + SCALE * t
        out.append(rf"\draw[gray!60,line width=0.3pt] ({x:.3f},{bottom + 0.1:.2f}) -- ({x:.3f},{bottom + 0.03:.2f});")
        out.append(rf"\node[anchor=north,font=\scriptsize,text=gray!70!black] at ({x:.3f},{bottom + 0.03:.2f}) {{{t}\%}};")
    for i, (key, count) in enumerate(items):
        y = y0 - 0.55 - pitch * i
        fill = "gray!30" if key in RESIDUAL else "gray!75"
        out.append(rf"\node[anchor=east,font=\footnotesize] at ({x0:.2f},{y:.2f}) {{{LABEL[key]}}};")
        out.append(rf"\fill[{fill}] ({x0 + 0.1:.2f},{y - 0.13:.2f}) rectangle ({x0 + 0.1 + SCALE * 100 * count / total:.3f},{y + 0.13:.2f});")
        out.append(rf"\node[anchor=west,font=\scriptsize] at ({x0 + 0.2 + SCALE * 100 * count / total:.3f},{y:.2f}) {{{fmt(count)} ({100 * count / total:.0f}\%)}};")
    return out, bottom - 0.55


def figure(name, caption, label, columns, column_gap=8.2):
    out = [r"\begin{figure}[ht]\centering", r"\resizebox{\textwidth}{!}{%", r"\begin{tikzpicture}[x=1cm,y=1cm]"]
    for c, panels in enumerate(columns):
        y = 0.0
        for title, items, total in panels:
            lines, y = panel(title, items, total, y, c * column_gap + LABEL_W)
            out += lines
    out += [r"\end{tikzpicture}}", rf"\caption{{{caption}}}", rf"\label{{{label}}}", r"\end{figure}"]
    open(f"floats/{name}.tex", "w").write("\n".join(out) + "\n")


def ranked(name, keep, rest=("not_reported",)):
    f = field(name)
    named = sorted(((k, f[k]) for k in keep if k not in RESIDUAL), key=lambda kv: -kv[1])
    tail = [(k, f[k]) for k in keep if k in RESIDUAL] + [(k, f[k]) for k in rest if k in f]
    return named + tail


N = field("contribution_type")
total = sum(N[k] for k in ("metric", "mitigation", "both", "unclear", "not_reported"))
NOTE = (r"A study with several values counts once in each, so the bars of a panel need not sum to 100\%. "
        r"Lighter bars are residual categories. Percentages use the \num{12262} classified studies.")
contribution = ("Contribution type", [(k, N[k]) for k in ("mitigation", "metric", "both")], total)
metric_group = ("Metric group", ranked("metric_group", ["factuality", "faithfulness", "uncertainty_abstention", "informativeness_specificity", "other"]), total)
level = ("Evaluation level", ranked("evaluation_level", ["claim", "response", "token"], ()), total)
figure("fig-rq1", r"Studies per value for the three fields of RQ1: contribution type, metric group, and evaluation level. " + NOTE
       + r" All three fields are below the agreement gate of Section~\ref{sec:reliability}.", "fig:rq1",
       [[contribution, level], [metric_group]])
figure("fig-rq2", r"Studies per value for the fields of RQ2: mitigation family, task, and model family. " + NOTE, "fig:rq2",
       [[("Mitigation family", ranked("mitigation_family", ["retrieval_grounding", "training_decoding", "verification_correction", "abstention_refusal", "other"]), total),
         ("Task", ranked("task_type", ["question_answering", "summarization", "dialogue", "data_to_text", "open_generation", "other"]), total)],
        [("Model family", ranked("model_family", ["gpt", "llama", "qwen", "gemini_gemma", "deepseek", "claude", "mistral", "t5_bart", "other_named"]), total)]])

# 4.5: family shares before and from 2023
rows = {r["value"]: (int(r["before_2023"]), int(r["from_2023"])) for r in csv.DictReader(open("tables/split_year_mitigation_family.csv"))}
nb = sum(int(r["before_2023"]) for r in csv.DictReader(open("tables/split_year_contribution_type.csv")))
na = sum(int(r["from_2023"]) for r in csv.DictReader(open("tables/split_year_contribution_type.csv")))
out = [r"\begin{figure}[ht]\centering", r"\begin{tikzpicture}[x=1cm,y=1cm]"]
order = ["retrieval_grounding", "training_decoding", "verification_correction", "abstention_refusal", "other"]
for i, k in enumerate(order):
    y = -0.75 * i
    b, a = 100 * rows[k][0] / nb, 100 * rows[k][1] / na
    out.append(rf"\node[anchor=east,font=\scriptsize] at (0,{y - 0.16:.2f}) {{{LABEL[k]}}};")
    out.append(rf"\filldraw[fill=white,draw=black,line width=0.3pt] (0.1,{y:.2f}) rectangle ({0.1 + b * 0.1:.2f},{y + 0.28:.2f});")
    out.append(rf"\node[anchor=west,font=\scriptsize] at ({0.2 + b * 0.1:.2f},{y + 0.14:.2f}) {{{b:.0f}\%}};")
    out.append(rf"\filldraw[fill=gray!60,draw=black,line width=0.3pt] (0.1,{y - 0.3:.2f}) rectangle ({0.1 + a * 0.1:.2f},{y:.2f});")
    out.append(rf"\node[anchor=west,font=\scriptsize] at ({0.2 + a * 0.1:.2f},{y - 0.15:.2f}) {{{a:.0f}\%}};")
out += [r"\filldraw[fill=white,draw=black,line width=0.3pt] (0,-4.0) rectangle ++(0.25,0.25) node[right,font=\scriptsize,text=black]{before 2023 (" + f"{nb}" + r" studies)};",
        r"\filldraw[fill=gray!60,draw=black,line width=0.3pt] (5.2,-4.0) rectangle ++(0.25,0.25) node[right,font=\scriptsize,text=black]{from 2023 (" + f"\\num{{{na}}}" + r" studies)};",
        r"\end{tikzpicture}",
        r"\caption{Share of studies naming each mitigation family, before 2023 and from 2023. A study with several families counts once in each. The earlier group is small.}",
        r"\label{fig:period}", r"\end{figure}"]
open("floats/fig-period.tex", "w").write("\n".join(out) + "\n")

# 4.6: contribution type shares across variants
variants = [("all", "All studies"), ("without_1480", "Without the 1,480"), ("stratum_T", "Stratum T")]
out = [r"\begin{figure}[ht]\centering", r"\begin{tikzpicture}[x=1cm,y=1cm]"]
colors = {"mitigation": "black!70", "both": "gray!35", "metric": "white"}
for i, (v, name) in enumerate(variants):
    f = field("contribution_type", v)
    tot = sum(f[k] for k in ("metric", "mitigation", "both", "unclear", "not_reported"))
    y = -0.7 * i
    out.append(rf"\node[anchor=east,font=\scriptsize] at (0,{y:.2f}) {{{name}}};")
    x = 0.1
    for k in ("mitigation", "both", "metric"):
        w = 8.0 * f[k] / tot
        out.append(rf"\filldraw[fill={colors[k]},draw=black,line width=0.3pt] ({x:.3f},{y - 0.25:.2f}) rectangle ({x + w:.3f},{y + 0.25:.2f});")
        ink = "white" if k == "mitigation" else "black"
        out.append(rf"\node[font=\scriptsize,text={ink}] at ({x + w / 2:.3f},{y:.2f}) {{{100 * f[k] / tot:.0f}\%}};")
        x += w
    out.append(rf"\node[anchor=west,font=\scriptsize] at (8.3,{y:.2f}) {{$n=\num{{{tot}}}$}};")
out += [r"\filldraw[fill=black!70,draw=black,line width=0.3pt] (0.1,-2.3) rectangle ++(0.25,0.25) node[right,font=\scriptsize,text=black]{mitigation only};",
        r"\filldraw[fill=gray!35,draw=black,line width=0.3pt] (2.6,-2.3) rectangle ++(0.25,0.25) node[right,font=\scriptsize,text=black]{both};",
        r"\filldraw[fill=white,draw=black,line width=0.3pt] (4.2,-2.3) rectangle ++(0.25,0.25) node[right,font=\scriptsize,text=black]{metric only};",
        r"\end{tikzpicture}",
        r"\caption{Contribution type under three variants of the map. Shares use the studies in each variant; the remainder is unclear or not reported.}",
        r"\label{fig:sensitivity}", r"\end{figure}"]
open("floats/fig-sensitivity.tex", "w").write("\n".join(out) + "\n")

# Discussion: mitigation family by task, share of the studies that name the task
fam = {r["value"]: r for r in csv.DictReader(open("tables/split_task_mitigation_family.csv"))}
con = {r["value"]: r for r in csv.DictReader(open("tables/split_task_contribution_type.csv"))}
tasks = ["question_answering", "summarization", "dialogue", "data_to_text", "open_generation"]
fams = ["retrieval_grounding", "verification_correction", "training_decoding", "abstention_refusal"]
lines = [r"\begin{table}[ht]\centering\small", r"\setlength{\tabcolsep}{4pt}",
         r"\caption{Mitigation families by task, as a percentage of the studies that name the task. A study with several families counts once in each, so a row can exceed 100\%. Shading scales with the percentage. The last column gives the share of metric-only studies.}",
         r"\label{tab:task-family}", r"\begin{tabular}{lrrrrrr}\toprule",
         "Task & Studies & " + " & ".join(["Retrieval", "Verification", "Training", "Abstention"]) + r" & Metric only \\ \midrule"]
for t in tasks:
    n = sum(int(con[v][t]) for v in ("metric", "mitigation", "both", "unclear", "not_reported"))
    cells = []
    for f in fams:
        p = 100 * int(fam[f][t]) / n
        cells.append(rf"\cellcolor{{gray!{int(p * 0.45)}}}{p:.0f}")
    lines.append(" & ".join([LABEL[t], fmt(n), *cells, f"{100 * int(con['metric'][t]) / n:.0f}"]) + r" \\")
lines += [r"\bottomrule\end{tabular}", r"\end{table}"]
open("floats/tab-task-family.tex", "w").write("\n".join(lines) + "\n")
print("ok", nb, na, total)
