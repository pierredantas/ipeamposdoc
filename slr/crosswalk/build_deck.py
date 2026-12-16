import csv, collections, re, sys, unicodedata
sys.path.insert(0, ".")

DST = "../presentation_pt/cruzamento_rsl.tex"
L = list(csv.DictReader(open("crosswalk_long.csv")))
R = list(csv.DictReader(open("crosswalk_rsl.csv")))
M = list(csv.DictReader(open("crosswalk_matrix.csv")))
PROF = {r["id"]: r for r in csv.DictReader(open("group19_profile.csv"))}
CAL = list(csv.DictReader(open("calibration_sheet_filled.csv")))

SHORT = {"003": "IEEE Access 2025", "011": "Lamba 2026", "018": "Bestetti 2026", "019": "Basu 2026", "025": "Abdullahi 2026",
 "037": "Kazlaris 2025", "041": "Wagner 2025", "057": "Zhao 2026", "059": "Nithin 2026", "062": "IEEE Access 2026 (prompts)",
 "065": "Chang 2026", "071": "Ar\\'evalo-Royo 2026", "074": "Kumar 2025", "083": "Ishadya 2025", "085": "Beyond the Leaderboard 2026",
 "088": "Brown 2025", "104": "Agwan 2026", "116": "Debnath 2026", "122": "Knollmeyer 2024"}
CLS = {"hallucination_core": "n\\'ucleo", "rag_evaluation": "RAG", "adjacent": "adjacente"}
DES = {"systematic_review": "revis\\~ao sistem.", "survey": "survey", "scoping_review": "scoping review"}

GREEK = {"α": "alpha", "β": "beta", "κ": "kappa", "≥": ">=", "≤": "<=", "→": "->", "×": "x", "’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "-"}
def clean(s):
    for k, v in GREEK.items(): s = s.replace(k, v)
    s = unicodedata.normalize("NFKD", s)
    return "".join(c for c in s if ord(c) < 128 and not unicodedata.combining(c))
def esc(s):
    s = clean(str(s))
    for a, b in [("\\", "/"), ("&", "\\&"), ("%", "\\%"), ("$", "\\$"), ("#", "\\#"), ("_", "\\_"), ("{", "\\{"), ("}", "\\}"), ("~", "\\textasciitilde{}"), ("^", "\\textasciicircum{}"), ("<", "$<$"), (">", "$>$")]:
        s = s.replace(a, b)
    return s

def label(r): return r["rsl"][:3] + " " + SHORT[r["rsl"][:3]]
GR = sorted(R, key=lambda r: (["hallucination_core", "rag_evaluation", "adjacent"].index(r["class"]), r["rsl"]))
NG = len(GR)
MX = {r["rsl"]: r for r in M}

pre = open("../presentation_pt/apresentacao_light.tex").read().split("\\begin{document}")[0]
pre = re.sub(r"\\title\{.*", "", pre, flags=re.S)
pre += r"""
\title{Tarefas, m\'etricas e fam\'ilias de modelos em 19 revis\~oes sistem\'aticas}
\subtitle{Extra\c{c}\~ao com LLM local nas RSLs do grupo de pesquisa}
\author{Pierre Dantas \\ {\scriptsize P\'os-doutorando, IME e IPEAM}}
\institute[IME e IPEAM]{Instituto Militar de Engenharia (IME) \\ Instituto de Pesquisas do Ex\'ercito na Amaz\^onia (IPEAM)}
\date{Dezembro de 2026}
\titlegraphic{\includegraphics[height=1.6cm]{logo/IME_hi.png}\hspace{1.5cm}\includegraphics[height=1.6cm]{logo/IPEAM_hi.png}}
\setbeameroption{hide notes}
\setbeamertemplate{frametitle continuation}{}
\newcommand{\bandA}{\cellcolor{barhi!85}}
\newcommand{\bandM}{\cellcolor{barhi!55}}
\newcommand{\bandB}{\cellcolor{barhi!28}}
\newcommand{\chip}[1]{\colorbox{barhi!#1}{\phantom{xx}}}
\begin{document}
"""

frames = []
def frame(title, body, opts=""):
    frames.append(f"\\begin{{frame}}{opts}{{{title}}}\n{body}\n\\end{{frame}}\n")

tasks = [c[5:] for c in M[0] if c.startswith("task:")]
ORDER = ["factuality", "faithfulness", "lexical_overlap", "uncertainty_abstention", "llm_judge", "human_evaluation", "informativeness_specificity", "retrieval", "hallucination_rate", "discrimination_auc", "quality_fluency", "safety_robustness", "efficiency_cost", "task_success", "benchmark_dataset", "unclassified"]
groups = sorted((c[7:] for c in M[0] if c.startswith("metric:")), key=ORDER.index)
fams = [c[6:] for c in M[0] if c.startswith("model:")]

def cover(prefix, vals):
    out = [(v, sum(int(MX[r["rsl"]][f"{prefix}:{v}"]) > 0 for r in GR)) for v in vals]
    return sorted(out, key=lambda x: -x[1])

def cover_table(prefix, vals, name):
    rows = ["\\begin{tabular}{@{}lrr@{}}\\toprule", f"{name} & RSLs (de {NG}) & \\% \\\\ \\midrule"]
    for v, n in cover(prefix, vals): rows.append(f"{esc(v)} & {n} & {round(100 * n / NG)} \\\\")
    rows.append("\\bottomrule\\end{tabular}")
    return "\n".join(rows)

cal = collections.defaultdict(lambda: [0, 0])
for r in CAL:
    a = r["correct (y/n)"]
    if a == "y": cal[r["field"]][0] += 1
    elif a == "n": cal[r["field"]][1] += 1
cy = sum(v[0] for v in cal.values()); cn = sum(v[1] for v in cal.values())

frames.append("\\begin{frame}[plain]\\titlepage\\end{frame}\n")

import tree_data as td
def mindmap_slide():
    step, gap = 0.3, 0.45
    blocks = [("M", -1, "M\\'etricas", "red!22", "red!60!black", td.metrics()),
              ("F", 1, "Modelos", "orange!25", "orange!70!black", td.models()),
              ("T", 1, "Tarefas", "cyan!22", "cyan!60!black", td.tasks())]
    height = {sd: sum(len(b[5]) * step for b in blocks if b[1] == sd) + gap * (sum(1 for b in blocks if b[1] == sd) - 1) for sd in (-1, 1)}
    top = {sd: height[sd] / 2 for sd in (-1, 1)}
    out = ["\\begin{tikzpicture}[x=1cm,y=1cm,font=\\tiny,n/.style={rounded corners=3pt,inner sep=2pt,minimum height=0.25cm,align=center,draw=none}]",
           "\\node[circle,fill=blue!80!black,text=white,inner sep=4pt,font=\\scriptsize\\bfseries] (root) at (0,0) {LLM};"]
    for tag, sd, title, fill, line, items in blocks:
        n = len(items)
        y0 = top[sd]
        mid = y0 - (n * step) / 2 + step / 2
        top[sd] = y0 - n * step - gap
        e, w = ("east", "west") if sd > 0 else ("west", "east")
        o, i = (0, 180) if sd > 0 else (180, 0)
        out.append(f"\\node[n,fill={fill},font=\\scriptsize\\bfseries] ({tag}) at ({sd * 2.6},{mid:.2f}) {{{title}}};")
        out.append(f"\\draw[line width=3.4pt,{line}] (root.{e}) to[out={o},in={i}] ({tag}.{w});")
        for k, (_, name) in enumerate(items):
            y = y0 - k * step - step / 2
            out.append(f"\\node[n,fill={fill}] ({tag}{k}) at ({sd * 5.6},{y:.2f}) {{{esc(name.replace('_', ' '))}}};")
            out.append(f"\\draw[line width=1.2pt,{line}] ({tag}.{e}) to[out={o},in={i}] ({tag}{k}.{w});")
    out.append("\\end{tikzpicture}")
    return "\\resizebox{!}{5.6cm}{" + "\n".join(out) + "}"

frame("Resultados: LLM, m\\'etricas, modelos e tarefas", mindmap_slide() + f"""

\\vspace{{2pt}}{{\\tiny Valores que a Gemma extraiu de ao menos uma das {td.N_RSL} RSLs, com cita\\c{{c}}\\~ao literal conferida. Todos os grupos de m\\'etrica, fam\\'ilias de modelo e tarefas encontrados; ficam de fora o grupo \\texttt{{unclassified}} e a fam\\'ilia \\texttt{{unspecified}}. Mede o que a RSL menciona, n\\~ao o que ela avalia.}}""")

frame("Objetivo e escopo", r"""\begin{block}{Objetivo}\large
Extrair tarefas, m\'etricas e fam\'ilias de modelos das 19 RSLs da pasta ``01. Alta Relev\^ancia'' do grupo (10 de alucina\c{c}\~ao, 3 de avalia\c{c}\~ao de RAG, 6 adjacentes).
\end{block}
\vspace{6pt}
\begin{block}{Escopo}\large
S\'o o que cada RSL relata sobre si. Os estudos prim\'arios que ela revisa ficam fora.
\end{block}""")

frame("M\\'etodo: extra\\c{c}\\~ao com LLM local", r"""\begin{enumerate}\large
\item PDF para texto, sem a lista de refer\^encias
\item Gemma 4 26B local (LM Studio), sem gasto de tokens de API
\item T\'itulo e abstract: design, n\'umero de estudos, escopo
\item Texto completo em blocos de 8000 caracteres: tarefas, m\'etricas, fam\'ilias
\item Cada valor traz uma cita\c{c}\~ao literal. Um script descarta o valor se a cita\c{c}\~ao n\~ao est\'a no bloco
\item Grupo da m\'etrica e fam\'ilia do modelo saem de regras, n\~ao do modelo
\end{enumerate}
{\small Vocabul\'ario alinhado ao codebook do mapeamento (task\_type, metric\_group, model\_family), com grupos novos.}""")

rows = "".join(f"{esc(f)} & {cal[f][0]} & {cal[f][1]} & {round(100*cal[f][0]/(cal[f][0]+cal[f][1]))}\\% \\\\\n" for f in ["design", "n_included", "scope", "tasks", "metrics", "model_families"])
frame("Calibra\\c{c}\\~ao: 3 artigos conferidos item a item", f"""\\begin{{columns}}[T]\\column{{0.46\\textwidth}}\\scriptsize\\setlength{{\\tabcolsep}}{{3pt}}
\\begin{{tabular}}{{@{{}}lrrr@{{}}}}\\toprule campo & certos & errados & precis\\~ao \\\\ \\midrule
{rows}\\midrule total & {cy} & {cn} & {round(100*cy/(cy+cn))}\\% \\\\ \\bottomrule\\end{{tabular}}
\\column{{0.54\\textwidth}}\\scriptsize
Artigos: Knollmeyer 2024 e Bestetti 2026 (das 19) e Tonmoy 2024 (fora das 19, usado s\\'o na calibra\\c{{c}}\\~ao).

\\medskip Erros: 5 m\\'etricas que eram frameworks ou m\\'etodos (RAGAS, ARES, ``LLM as a judge''), 1 escopo, 1 n\\'umero de estudos (``32 t\\'ecnicas'', n\\~ao estudos), 1 tarefa exclu\\'ida do escopo (tradu\\c{{c}}\\~ao).

\\medskip Regra adicionada depois: frameworks e m\\'etodos saem das m\\'etricas. Ela nasceu dos 5 erros, ent\\~ao o acerto nos 3 artigos n\\~ao estima a precis\\~ao nos outros 17 das 19.
\\end{{columns}}""")

def n_read(v):
    m = re.match(r">?\d+", v)
    return m.group(0).replace(">", "$>$") if m else "n/i"
def n_cell(r):
    n = r["n_included"]
    if not n: return "n/i"
    return n + ("" if r["n_status"] == "in_text" else "*")
rows = ""
for r in GR:
    gid = r["rsl"][:3]
    rows += f"{gid} {SHORT[gid]} & {CLS[r['class']]} & {DES.get(r['design'], r['design'])} & {n_read(PROF[gid]['n_included'])} \\\\\n"
frame("As 19 RSLs do grupo", f"""\\footnotesize\\setlength{{\\tabcolsep}}{{4pt}}\\renewcommand{{\\arraystretch}}{{0.95}}
\\begin{{tabular}}{{@{{}}llll@{{}}}}\\toprule RSL & classe & design & n \\\\ \\midrule
{rows}\\bottomrule\\end{{tabular}}

\\vspace{{2pt}}\\scriptsize n = estudos que a RSL inclui na s\\'intese final, lido no abstract. n/i: n\\~ao informado.""")

COVNOTE = "\n\n\\vspace{3pt}{\\scriptsize \\textbf{RSLs (de 19)}: em quantas das 19 RSLs a Gemma extraiu o valor ao menos uma vez, com cita\\c{c}\\~ao literal conferida. Cada RSL conta uma vez, mesmo que cite o valor em v\\'arios trechos. \\%: RSLs dividido por 19. A presen\\c{c}a indica que a RSL menciona o valor, n\\~ao que o avalia.}"
NOTE = "\n\n\\vspace{2pt}{\\tiny Linha: uma RSL. Coluna: um valor. A cor mostra em que parte dos blocos de texto da RSL (8000 caracteres cada) a Gemma extraiu o valor: \\chip{85} alta (40\\% ou mais), \\chip{55} m\\'edia (15 a 39\\%), \\chip{28} baixa (1 a 14\\%), sem cor: inexistente. Mede onde o tema aparece, n\\~ao se a RSL o avalia. As RSLs t\\^em de 4 a 41 blocos.}"
def matrix(prefix, vals, title):
    hdr = "".join(f"& \\rotatebox{{90}}{{\\tiny {esc(v)}}}" for v in vals)
    def band(r, prefix, v):
        p = 100 * int(MX[r["rsl"]][prefix + ":" + v]) / int(r["blocks"])
        return "" if p == 0 else "\\bandA" if p >= 40 else "\\bandM" if p >= 15 else "\\bandB"
    body = "".join(f"{label(r)} & " + " & ".join(band(r, prefix, v) for v in vals) + " \\\\\n" for r in GR)
    frame(title, f"\\tiny\\setlength{{\\tabcolsep}}{{2pt}}\\renewcommand{{\\arraystretch}}{{0.95}}\n\\begin{{tabular}}{{@{{}}l{'c'*len(vals)}@{{}}}}\\toprule RSL {hdr} \\\\ \\midrule\n{body}\\bottomrule\\end{{tabular}}\n{NOTE}")

top = cover("task", tasks)
frame("Tarefas: cobertura nas 19", f"""\\scriptsize{cover_table('task', tasks, 'tarefa')}

\\vspace{{4pt}}\\small {esc(top[0][0])} ({top[0][1]} de {NG}) e {esc(top[1][0])} ({top[1][1]}) lideram. {esc(top[-1][0])} \\'e a menos frequente ({top[-1][1]}).{COVNOTE}""")
matrix("task", tasks, "Tarefas por RSL")

GDEF = {"factuality": "FactScore, TruthfulQA, FEVER, HaluEval", "faithfulness": "NLI, FactCC, SummaC, QAFactEval, cita\\c{c}\\~ao",
 "lexical_overlap": "BLEU, ROUGE, BERTScore, F1, acur\\'acia", "uncertainty_abstention": "entropia, ECE, verossimilhan\\c{c}a, Brier",
 "retrieval": "Recall@k, MRR, MAP, relev\\^ancia de contexto", "llm_judge": "LLM como juiz, G-Eval, Elo", "human_evaluation": "humana, kappa, Likert",
 "informativeness_specificity": "relev\\^ancia da resposta, cobertura", "hallucination_rate": "taxa de alucina\\c{c}\\~ao, CHAIR, FCH",
 "discrimination_auc": "AUROC, AUC, precis\\~ao m\\'edia", "safety_robustness": "ataque, jailbreak, toxicidade, vi\\'es",
 "efficiency_cost": "lat\\^encia, custo, energia, tokens/s", "task_success": "pass@k, taxa de sucesso",
 "quality_fluency": "coer\\^encia, flu\\^encia, perplexidade, COMET", "benchmark_dataset": "MMLU, GSM8K, MT-Bench, POPE, nomes de benchmarks",
 "unclassified": "nenhuma regra reconheceu"}
rows = "".join(f"\\texttt{{{esc(g)}}} & {GDEF[g]} \\\\\n" for g in groups)
frame("Grupos de m\\'etrica: como a regra classifica", f"\\tiny\\setlength{{\\tabcolsep}}{{3pt}}\\renewcommand{{\\arraystretch}}{{0.95}}\\begin{{tabular}}{{@{{}}L{{4.3cm}}L{{5.4cm}}@{{}}}}\\toprule grupo & nomes que a regra reconhece \\\\ \\midrule\n{rows}\\bottomrule\\end{{tabular}}\n\n\\vspace{{3pt}}A regra \\'e por express\\~ao regular sobre o nome; a primeira que casa define o grupo. Os 7 primeiros grupos v\\^em do codebook do mapeamento. Os 8 seguintes s\\~ao novos e dividem o que antes ficava em \\texttt{{other}}; \\texttt{{unclassified}} \\'e o resto.")

frame("M\\'etricas: cobertura por grupo", f"""\\tiny\\setlength{{\\tabcolsep}}{{3pt}}\\renewcommand{{\\arraystretch}}{{0.93}}{cover_table('metric', groups, 'grupo')}

\\vspace{{3pt}}\\scriptsize O grupo \\texttt{{unclassified}} reune os nomes que nenhuma regra reconheceu.{COVNOTE}""")
matrix("metric", groups, "Grupos de m\\'etrica por RSL")

mm = [r for r in L if r["field"] == "metrics"]
bygrp = collections.defaultdict(lambda: collections.defaultdict(set))
for r in mm: bygrp[r["group"]][r["value"].lower()].add(r["rsl"])
def top_names(g, n=10):
    items = sorted(bygrp[g].items(), key=lambda x: (-len(x[1]), x[0]))[:n]
    return ", ".join(f"{esc(v)} ({len(s)})" for v, s in items)
named = [g for g in groups if g != "unclassified"]
for title, gs in [("1 de 2", named[:8]), ("2 de 2", named[8:])]:
    body = "\\tiny\\begin{description}\\setlength\\itemsep{2pt}\n"
    for g in gs: body += f"\\item[{esc(g)} ({len(bygrp[g])} nomes)] {top_names(g, 8)}\n"
    body += f"\\end{{description}}\n{{\\tiny Entre par\\^enteses: n\\'umero de RSLs que reportam o nome (de {NG}). O nome \\'e agrupado em min\\'usculas, sem unir apelidos.}}"
    frame(f"M\\'etricas nomeadas mais frequentes ({title})", body)
nun = len(bygrp["unclassified"]); ntot = len({r["value"].lower() for r in mm})
oth = ", ".join(f"{esc(v)} ({len(s)})" for v, s in sorted(bygrp["unclassified"].items(), key=lambda x: (-len(x[1]), x[0]))[:30])
frame(f"Sem classe: {nun} nomes de {ntot}", f"\\scriptsize Os mais frequentes: {oth}.\n\n\\medskip\\small S\\~ao m\\'etricas de um paper s\\'o, varia\\c{{c}}\\~oes de nome e itens que ainda pedem confer\\^encia manual.")

FAMT = cover_table("model", fams, "fam\\'ilia")
frame("Fam\\'ilias de modelos: cobertura", f"""\\scriptsize{FAMT}

\\vspace{{4pt}}\\small A fam\\'ilia sai de regex sobre o nome; se o nome \\'e gen\\'erico (``other''), a regex roda sobre a cita\\c{{c}}\\~ao (ChatGPT, T5, PaLM). \\texttt{{unspecified}}: nenhum modelo identificado. Menc\\~ao de fundo conta como uso, o que infla GPT e BERT.{COVNOTE}""")
matrix("model", fams, "Fam\\'ilias de modelos por RSL")

def share(prefix, vals, thr):
    return [f"{esc(v)} ({n})" for v, n in cover(prefix, vals) if n / NG >= thr]
frame("Resumo", f"""\\small\\begin{{description}}\\setlength\\itemsep{{4pt}}
\\item[Tarefas em 75\\% das RSLs ou mais] {', '.join(share('task', tasks, 0.75)) or 'nenhuma'}
\\item[Grupos de m\\'etrica em 50\\% ou mais] {', '.join(share('metric', groups, 0.5)) or 'nenhum'}
\\item[Fam\\'ilias de modelo em 50\\% ou mais] {', '.join(share('model', fams, 0.5)) or 'nenhuma'}
\\end{{description}}
{{\\scriptsize Entre par\\^enteses: n\\'umero de RSLs (de {NG}).}}""")

frame("Limites", r"""\begin{itemize}\large
\item Precis\~ao medida em 3 artigos (63 itens), 2 deles das 19
\item Uma LLM local l\^e s\'o o texto; erra unidade de n e escopo exclu\'ido
\item Revoca\c{c}\~ao n\~ao medida: o que o modelo deixou de achar n\~ao entra
\item Os grupos \texttt{benchmark\_dataset} e \texttt{unclassified} misturam benchmarks, varia\c{c}\~oes de nome e ru\'ido
\item Men\c{c}\~ao de fundo a modelos conta como uso
\end{itemize}""")

frame("Pr\\'oximos passos", r"""\begin{enumerate}\large
\item Amostra de 60 itens dos 17 artigos sem calibra\c{c}\~ao, para estimar a precis\~ao nas 19
\item Conferir \texttt{n\_included} das revis\~oes sistem\'aticas sem n confirmado (071, 116, 041, 083)
\item Confirmar com o grupo a string de busca executada
\item Decis\~ao do grupo: adicionar \texttt{retrieval} e os novos grupos ao codebook
\end{enumerate}
{\small Os CSV completos seguem anexos: por RSL, matriz, e todos os itens com cita\c{c}\~ao literal.}""")

frames.append("\\appendix\n")

# --- formal definitions (appendix) ---
SK = r"\footnotesize\setlength{\abovedisplayskip}{2pt}\setlength{\belowdisplayskip}{2pt}\setlength{\abovedisplayshortskip}{0pt}\setlength{\belowdisplayshortskip}{0pt}" + "\n"
from examples import EXAMPLES, READING
def tex_example(t):
    t = re.sub(r'"([^"]*)"', "``\\1''", t)
    for a, b in [("\\", "/"), ("&", "\\&"), ("%", "\\%"), ("#", "\\#"), ("{", "\\{"), ("}", "\\}")]: t = t.replace(a, b)
    t = re.sub(r"\b([A-Za-z])_(\w+)", r"$\1_{\2}$", t)
    t = t.replace("^(1/3)", "$^{1/3}$")
    for a, b in [("×", "$\\times$"), ("−", "$-$"), ("≈", "$\\approx$"), ("→", "$\\to$"), ("κ", "$\\kappa$"), ("Δ", "$\\Delta$"), (" > ", " $>$ "), ("≤", "$\\le$"), ("≥", "$\\ge$"), ("|G|", "$|G|$")]: t = t.replace(a, b)
    return t
def item(name, text, *formulas):
    key = re.search(r"\(([^()]+)\)$", name.replace("\\", "\\")).group(1)
    ex = f"\\par\\smallskip\\textit{{Exemplo.}} {tex_example(EXAMPLES[key])}\n" if key in EXAMPLES else ""
    rd = f"\\par\\smallskip\\textit{{Como ler.}} {tex_example(READING[key])}\n" if key in READING else ""
    return f"\\textbf{{{name}.}} {text}\n" + "".join(f"\\[{f}\\]\n" for f in formulas) + ex + rd + "\n"

FORMAL = [
("Defini\\c{c}\\~oes formais: m\\'etricas (1/7)", SK + r"""\begin{block}{Nota\c{c}\~ao}\scriptsize
$N$ exemplos; $x$ entrada; $\hat y$ sa\'ida do modelo; $y$ refer\^encia; $d$ texto de origem; $A(\hat y)=\{a_1,\dots,a_n\}$ afirma\c{c}\~oes at\^omicas de $\hat y$. Uma m\'etrica \'e uma fun\c{c}\~ao $m(x,\hat y,e)\in\mathbb{R}$, com $e$ a evid\^encia usada na compara\c{c}\~ao; o valor do corpus \'e a m\'edia sobre os $N$ exemplos.
\end{block}
""" + item("Factualidade (Factuality)", r"fra\c{c}\~ao das afirma\c{c}\~oes sustentadas por uma base de conhecimento $K$.", r"\mathrm{Fact}(\hat y)=\frac1n\sum_{i=1}^{n}\mathbf{1}[a_i\ \text{\'e sustentada por}\ K]")
 + item("Fidelidade \\`a fonte (Faithfulness)", r"mesma forma, com $K$ trocada pelo texto de origem $d$.", r"\mathrm{Faith}(\hat y,d)=\frac1n\sum_{i=1}^{n}\mathbf{1}[d\models a_i]")),

("Defini\\c{c}\\~oes formais: m\\'etricas (2/7)", SK
 + item("Sobreposi\\c{c}\\~ao lexical (Lexical overlap)", r"$p_n$ \'e a precis\~ao modificada de $n$-gramas, $w_n$ o peso de cada ordem $n\le n_{\max}$ (em geral $1/n_{\max}$), BP penaliza sa\'idas curtas e $c_t(g)$ conta o $n$-grama $g$ no texto $t$.",
        r"\mathrm{BLEU}=\mathrm{BP}\cdot\exp\Big(\sum_{n=1}^{n_{\max}}w_n\log p_n\Big),\qquad \mathrm{BP}=\min\big(1,e^{1-|y|/|\hat y|}\big)",
        r"\mathrm{ROUGE\text{-}N}=\frac{\sum_g\min(c_{\hat y}(g),c_y(g))}{\sum_g c_y(g)}")
 + item("Incerteza e absten\\c{c}\\~ao (Uncertainty and abstention)", r"o ECE soma, ponderada, a diferen\c{c}a entre acerto e confian\c{c}a nas $M$ faixas de confian\c{c}a $B_m$.",
        r"\mathrm{ECE}=\sum_{m=1}^{M}\frac{|B_m|}{N}\,\big|\mathrm{acc}(B_m)-\mathrm{conf}(B_m)\big|")),

("Defini\\c{c}\\~oes formais: m\\'etricas (3/7)", SK
 + item("LLM como avaliador (LLM-as-a-judge)", r"um LLM $J$, guiado por um prompt de avalia\c{c}\~ao, atribui a cada sa\'ida uma nota em uma escala discreta $S$ (por exemplo, 1 a 5).",
        r"s_i=J(x_i,\hat y_i)\in S,\qquad \mathrm{Nota}=\frac1N\sum_{i=1}^{N}s_i")
 + item("Avalia\\c{c}\\~ao humana (Human evaluation)", r"m\'edia das notas $h_k$ de $K$ avaliadores; a concord\^ancia entre dois avaliadores usa o $\kappa$ de Cohen, com $p_o$ a concord\^ancia observada e $p_e$ a esperada ao acaso.",
        r"s_i=\frac1K\sum_{k=1}^{K}h_k(x_i,\hat y_i),\qquad \kappa=\frac{p_o-p_e}{1-p_e}")
 + item("Informatividade e especificidade (Informativeness and specificity)", r"n\~ao h\'a f\'ormula \'unica: \'e uma nota $s(x,\hat y)\in[0,1]$, ou ordinal, atribu\'ida por avaliadores humanos ou por um LLM ao grau de informa\c{c}\~ao espec\'ifica, e n\~ao gen\'erica, da resposta.")),

("Defini\\c{c}\\~oes formais: m\\'etricas (4/7)", SK
 + item("Recupera\\c{c}\\~ao (Retrieval)", r"$R_k$ s\~ao os $k$ documentos mais bem ranqueados, $G$ os relevantes, $\mathrm{rank}_i$ a posi\c{c}\~ao do primeiro relevante na consulta $i$, $Q$ o conjunto de consultas e $\mathrm{rel}_i$ a relev\^ancia na posi\c{c}\~ao $i$.",
        r"\mathrm{Recall@}k=\frac{|R_k\cap G|}{|G|},\qquad \mathrm{MRR}=\frac1{|Q|}\sum_{i=1}^{|Q|}\frac1{\mathrm{rank}_i}",
        r"\mathrm{nDCG@}k=\frac{\mathrm{DCG@}k}{\mathrm{IDCG@}k},\qquad \mathrm{DCG@}k=\sum_{i=1}^{k}\frac{\mathrm{rel}_i}{\log_2(i+1)}")),

("Defini\\c{c}\\~oes formais: m\\'etricas (5/7)", SK
 + item("Taxa de alucina\\c{c}\\~ao (Hallucination rate)", r"medida por sa\'ida ou por afirma\c{c}\~ao.",
        r"\text{Por sa\'ida}=\frac{|\{i:\hat y_i\ \text{tem ao menos uma afirma\c{c}\~ao n\~ao sustentada}\}|}{N}",
        r"\text{Por afirma\c{c}\~ao}=\frac{\text{afirma\c{c}\~oes n\~ao sustentadas}}{\text{afirma\c{c}\~oes totais}}")
 + item("Discrimina\\c{c}\\~ao (Discrimination, AUC)", r"um detector $d(x,\hat y)$ atribui uma pontua\c{c}\~ao de alucina\c{c}\~ao; a AUROC \'e a probabilidade de uma sa\'ida alucinada ($h^{+}$) receber pontua\c{c}\~ao maior que uma correta ($h^{-}$), com empate valendo meio.",
        r"\mathrm{AUROC}=P\big(d(h^{+})>d(h^{-})\big)+\tfrac12 P\big(d(h^{+})=d(h^{-})\big)")
 + item("Qualidade e flu\\^encia (Quality and fluency)", r"a perplexidade mede o quanto o modelo de linguagem estranha o texto $\hat y$ de $T$ tokens; valores menores indicam texto mais previs\'ivel.",
        r"\mathrm{PPL}(\hat y)=\exp\Big(-\frac1T\sum_{t=1}^{T}\log p(y_t\mid y_{<t})\Big)")),

("Defini\\c{c}\\~oes formais: m\\'etricas (6/7)", SK
 + item("Seguran\\c{c}a e robustez (Safety and robustness)", r"a taxa de sucesso de ataque conta os ataques que produzem a sa\'ida indesejada; a robustez \'e a queda de desempenho quando a entrada $x$ sofre uma perturba\c{c}\~ao $x'$.",
        r"\mathrm{ASR}=\frac{|\{\text{ataques bem-sucedidos}\}|}{|\{\text{ataques}\}|},\qquad \Delta=m(x,\hat y)-m(x',\hat y')")
 + item("Efici\\^encia e custo (Efficiency and cost)", r"n\~ao h\'a f\'ormula \'unica: \'e uma contagem de recurso, como tokens consumidos, chamadas ao LLM ou lat\^encia $t_{\mathrm{fim}}-t_{\mathrm{in\'icio}}$.")
 + item("Sucesso na tarefa (Task success)", r"TP, FP e FN s\~ao verdadeiros positivos, falsos positivos e falsos negativos.",
        r"\mathrm{Acur\'acia}=\frac1N\sum_{i=1}^{N}\mathbf{1}[\hat y_i=y_i],\qquad F_1=\frac{2PR}{P+R}",
        r"P=\frac{TP}{TP+FP},\qquad R=\frac{TP}{TP+FN}")),

("Defini\\c{c}\\~oes formais: m\\'etricas (7/7)", SK
 + item("Conjunto de dados de avalia\\c{c}\\~ao (Benchmark dataset)", r"n\~ao \'e uma m\'etrica: \'e uma cole\c{c}\~ao $D=\{(x_i,y_i)\}_{i=1}^{N}$ com um protocolo de avalia\c{c}\~ao; os valores de m\'etrica citados para um benchmark v\^em do protocolo dele.")
 + item("N\\~ao classificado (Unclassified)", r"nomes que a regra de classifica\c{c}\~ao n\~ao soube encaixar; n\~ao tem defini\c{c}\~ao.")),

("Defini\\c{c}\\~oes formais: tarefas (1/2)", r"""\footnotesize Cada tarefa \'e uma fun\c{c}\~ao $f$ que leva uma entrada a uma sa\'ida.
\medskip

""" + item("Perguntas e respostas (Question answering)", r"$f:(q,D)\mapsto a$, com $q$ a pergunta, $D$ um contexto opcional (documento ou base de conhecimento) e $a$ a resposta em linguagem natural.")
 + item("Racioc\\'inio (Reasoning)", r"$f:x\mapsto(r_1,\dots,r_k,a)$, com $r_1,\dots,r_k$ etapas intermedi\'arias de infer\^encia e $a$ a resposta final; a sa\'ida \'e correta quando $a=y$.")
 + item("Sumariza\\c{c}\\~ao (Summarization)", r"$f:d\mapsto s$, com $s$ preservando a informa\c{c}\~ao principal de $d$ e $|s|<|d|$.")
 + item("Di\\'alogo (Dialogue)", r"$f:(u_1,a_1,\dots,u_t)\mapsto a_t$, com $u_i$ as falas do usu\'ario, $a_i$ as respostas anteriores e $a_t$ a resposta, que depende de todo o hist\'orico.")
 + item("Verifica\\c{c}\\~ao de fatos (Fact checking)", r"$f:(c,E)\mapsto\{\text{sustentada},\text{refutada},\text{informa\c{c}\~ao insuficiente}\}$, com $c$ a afirma\c{c}\~ao e $E$ a evid\^encia recuperada.")),

("Defini\\c{c}\\~oes formais: tarefas (2/2)", r"""\footnotesize
""" + item("Tradu\\c{c}\\~ao autom\\'atica (Machine translation)", r"$f:s\mapsto t$, com $s$ um texto na l\'ingua de origem e $t$ um texto na l\'ingua de destino com o mesmo significado.")
 + item("Gera\\c{c}\\~ao aberta (Open-ended generation)", r"$f:p\mapsto y$, com $p$ um prompt e $y$ um texto livre; n\~ao h\'a uma resposta de refer\^encia \'unica.")
 + item("Gera\\c{c}\\~ao de c\\'odigo (Code generation)", r"$f:d\mapsto c$, com $d$ a descri\c{c}\~ao e $c$ um programa; a sa\'ida \'e correta quando $c$ passa em um conjunto de testes $T$.", r"\forall\,(i,o)\in T:\ \mathrm{exec}(c,i)=o")
 + item("Legenda de imagem e VQA (Image captioning and VQA)", r"$f:I\mapsto t$ na legenda e $f:(I,q)\mapsto a$ no VQA, com $I$ a imagem, $q$ a pergunta e $t$ ou $a$ o texto produzido.")
 + item("Dados para texto (Data-to-text)", r"$f:S\mapsto t$, com $S$ dados estruturados (tabela ou grafo) e $t$ um texto que expressa o conte\'udo de $S$ sem acrescentar fatos.")),
]

def _items(frames_):
    return [p for _t, _b in frames_ for p in re.split(r"(?=\\textbf\{)", _b) if p.startswith("\\textbf{")]
_notation = re.split(r"(?=\\textbf\{)", FORMAL[0][1][len(SK):])[0]
_met, _tsk = _items(FORMAL[:7]), _items(FORMAL[7:])
assert (len(_met), len(_tsk)) == (16, 10), (len(_met), len(_tsk))
BODY = SK.replace("\\footnotesize", "\\small")
frame("Defini\\c{c}\\~oes formais: nota\\c{c}\\~ao", BODY + _notation + r"""
\begin{block}{Tarefas}\scriptsize
Cada tarefa \'e uma fun\c{c}\~ao $f$ que leva uma entrada a uma sa\'ida.
\end{block}
""", "[t]")
for _kind, _list in (("M\\'etrica", _met), ("Tarefa", _tsk)):
    for _c in _list:
        _name = re.match(r"\\textbf\{(.*?) \(", _c).group(1)
        frame(f"{_kind}: {_name}", BODY + _c, "[t]")
frame("Como ler o ap\\^endice", r"""\scriptsize Cada p\'agina do ap\^endice \'e uma RSL, no formato abaixo.
\vspace{3pt}
\begin{block}{Linha de cabe\c{c}alho}\scriptsize design, n de estudos inclu\'idos, escopo, lidos do abstract. Um asterisco no n indica n\~ao confirmado no abstract: a unidade pode ser t\'ecnica ou registro.\end{block}
\begin{block}{Tarefas e fam\'ilias}\scriptsize Valores do vocabul\'ario do codebook, na ordem do n\'umero de blocos de texto que os sustentam. Fam\'ilia \texttt{unspecified}: nenhum modelo identificado.\end{block}
\begin{block}{M\'etricas (N)}\scriptsize N = nomes distintos ap\'os juntar duplicatas. Em cada grupo, entre par\^enteses, o n\'umero de nomes dele; os nomes seguem do mais ao menos sustentado. Frameworks e m\'etodos ficam numa linha \`a parte. O nome vem do paper, sem tradu\c{c}\~ao.\end{block}
""")
for r in GR:
    items = [x for x in L if x["rsl"] == r["rsl"]]
    def names(f): return ", ".join(esc(x["value"]) for x in items if x["field"] == f) or "nenhum"
    bg = collections.OrderedDict()
    for x in items:
        if x["field"] == "metrics": bg.setdefault(x["group"], []).append(esc(x["value"]))
    nm = sum(len(v) for v in bg.values())
    mt = "".join(f"\\textbf{{{esc(g)}}} ({len(v)}): {', '.join(v)}.\\ " for g, v in sorted(bg.items(), key=lambda kv: (kv[0] == 'unclassified', -len(kv[1]))))
    head = f"{DES.get(r['design'], r['design'])}, n = {n_cell(r)}, escopo: {esc(r['scope'])}"
    extra = f"\\textbf{{M\\'etodos e frameworks}}: {names('methods_frameworks')}.\n\n" if r["methods_frameworks"] else ""
    frame(f"Ap\\^endice: {label(r)}", f"\\scriptsize {head}.\n\n\\textbf{{Tarefas}}: {names('tasks')}.\n\n\\textbf{{Fam\\'ilias}}: {names('model_families')}.\n\n{extra}\\textbf{{M\\'etricas ({nm})}}: {mt or 'nenhuma'}", "[allowframebreaks,t]")

open(DST, "w", encoding="utf-8").write(pre + "\n".join(frames) + "\n\\end{document}\n")
print("frames", len(frames))

i_app = frames.index("\\appendix\n")
i_how = next(i for i, f in enumerate(frames) if "Como ler o ap" in f)
PARTS = {
    "estudo_rsl19": (frames[:i_app], "Tarefas, m\\'etricas e fam\\'ilias de modelos em 19 revis\\~oes sistem\\'aticas", "Extra\\c{c}\\~ao com LLM local nas RSLs do grupo de pesquisa"),
    "glossario_rsl19": ([frames[0]] + frames[i_app + 1:i_how], "Gloss\\'ario de m\\'etricas, tarefas e modelos", "Defini\\c{c}\\~oes formais, exemplos e leitura de cada valor"),
    "apendice_rsl19": ([frames[0]] + frames[i_how:], "Ap\\^endice: o que a extra\\c{c}\\~ao encontrou em cada RSL", "Tarefas, fam\\'ilias de modelos e m\\'etricas das 19 RSLs do grupo"),
}
for name, (fr, title, sub) in PARTS.items():
    p = re.sub(r"\\title\{.*?\}\n", lambda m: "\\title{" + title + "}\n", pre, count=1)
    p = re.sub(r"\\subtitle\{.*?\}\n", lambda m: "\\subtitle{" + sub + "}\n", p, count=1)
    open(f"../presentation_pt/{name}.tex", "w", encoding="utf-8").write(p + "\n".join(fr) + "\n\\end{document}\n")
    print(name, len(fr))

