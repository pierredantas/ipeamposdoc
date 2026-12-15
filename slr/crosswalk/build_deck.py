import csv, collections, re, unicodedata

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
CLS = {"hallucination_core": "n\\'ucleo", "rag_evaluation": "RAG", "adjacent": "adjacente", "own7": "suas 7"}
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

def label(r):
    if r["class"] == "own7": return esc(r["rsl"])
    return r["rsl"][:3] + " " + SHORT[r["rsl"][:3]]
GR = [r for r in R if r["class"] != "own7"]; OW = [r for r in R if r["class"] == "own7"]
GR.sort(key=lambda r: (["hallucination_core", "rag_evaluation", "adjacent"].index(r["class"]), r["rsl"]))
OW.sort(key=lambda r: r["rsl"])
NG, NO = len(GR), len(OW)

pre = open("../presentation_pt/apresentacao_light.tex").read().split("\\begin{document}")[0]
pre = re.sub(r"\\title\{.*", "", pre, flags=re.S)
pre += r"""
\title{Cruzamento de 26 revis\~oes sistem\'aticas}
\subtitle{Tarefas, m\'etricas e fam\'ilias de modelos: as 7 do grupo de leitura e as 19 do grupo de pesquisa}
\author{Pierre Dantas \\ {\scriptsize P\'os-doutorando, IME e IPEAM}}
\institute[IME e IPEAM]{Instituto Militar de Engenharia (IME) \\ Instituto de Pesquisas do Ex\'ercito na Amaz\^onia (IPEAM)}
\date{Dezembro de 2026}
\titlegraphic{\includegraphics[height=1.6cm]{logo/IME_hi.png}\hspace{1.5cm}\includegraphics[height=1.6cm]{logo/IPEAM_hi.png}}
\setbeameroption{hide notes}
\setbeamertemplate{frametitle continuation}{}
\newcommand{\heat}[1]{\ifnum#1=0\relax\else\cellcolor{barhi!\the\numexpr 12+7*\ifnum#1>10 10\else#1\fi\relax}#1\fi}
\newcommand{\cmark}{\cellcolor{barhi!45}$\bullet$}
\begin{document}
"""
pre = pre.replace("\\newcommand{\\numero}", "\\newcommand{\\numero}")  # keep

frames = []
def frame(title, body, opts=""):
    frames.append(f"\\begin{{frame}}{opts}{{{title}}}\n{body}\n\\end{{frame}}\n")

# ---- derived data
def has(rsl_class, field, key, val):
    sel = [r["rsl"] for r in R if (r["class"] in rsl_class)]
    return {rr for rr in sel if any(x["rsl"] == rr and x["field"] == field and x[key] == val for x in L)}
gset = {"hallucination_core", "rag_evaluation", "adjacent"}
tasks = [c[5:] for c in M[0] if c.startswith("task:")]
ORDER = ["factuality", "faithfulness", "lexical_overlap", "uncertainty_abstention", "llm_judge", "human_evaluation", "informativeness_specificity", "retrieval", "hallucination_rate", "discrimination_auc", "quality_fluency", "safety_robustness", "efficiency_cost", "task_success", "benchmark_dataset", "unclassified"]
groups = sorted((c[7:] for c in M[0] if c.startswith("metric:")), key=ORDER.index)
fams = [c[6:] for c in M[0] if c.startswith("model:")]
MX = {r["rsl"]: r for r in M}

def cover(prefix, vals):
    out = []
    for v in vals:
        g = sum(int(MX[r["rsl"]][f"{prefix}:{v}"]) > 0 for r in GR); o = sum(int(MX[r["rsl"]][f"{prefix}:{v}"]) > 0 for r in OW)
        out.append((v, g, o, round(100 * g / NG), round(100 * o / NO)))
    return sorted(out, key=lambda x: -(x[1] + x[2]))

def cover_table(prefix, vals, name):
    rows = ["\\begin{tabular}{@{}lrrrrr@{}}\\toprule", f"{name} & 19 (n) & 19 (\\%) & 7 (n) & 7 (\\%) & dif. (pp) \\\\ \\midrule"]
    for v, g, o, pg, po in cover(prefix, vals):
        d = po - pg
        rows.append(f"{esc(v)} & {g} & {pg} & {o} & {po} & {d:+d} \\\\")
    rows.append("\\bottomrule\\end{tabular}")
    return "\n".join(rows)

# ---- calibration
cal = collections.defaultdict(lambda: [0, 0])
for r in CAL:
    a = r["correct (y/n)"]
    if a == "y": cal[r["field"]][0] += 1
    elif a == "n": cal[r["field"]][1] += 1
cy = sum(v[0] for v in cal.values()); cn = sum(v[1] for v in cal.values())

# ---- cites
cnt = collections.Counter(n for r in GR for n in r["cites_which"].split(";") if n)
own_names = [("Huang", "Huang 2025"), ("Ji", "Ji 2023"), ("Rawte", "Rawte 2023"), ("Tonmoy", "Tonmoy 2024"), ("Zhang", "Zhang 2025"), ("Alansari", "Alansari e Luqman 2025"), ("Li", "Li 2025")]
none_cite = [r for r in GR if not r["cites_which"]]

frames_head = []
frames.append("\\begin{frame}[plain]\\titlepage\\end{frame}\n")

frame("Objetivo e escopo", f"""\\begin{{columns}}[T]\\column{{0.55\\textwidth}}
\\begin{{enumerate}}\\large
\\item Cruzar as 7 revis\\~oes do grupo de leitura com as 19 do grupo de pesquisa ({NG} + {NO} = {NG+NO} RSLs)
\\item Extrair de cada uma: tarefas, m\\'etricas e fam\\'ilias de modelos
\\item Verificar se as 19 citam as 7
\\end{{enumerate}}
\\column{{0.45\\textwidth}}
\\begin{{block}}{{Escopo}}\\small
S\\'o o que cada RSL relata sobre si. Os estudos prim\\'arios que ela revisa ficam fora.
\\end{{block}}
\\begin{{block}}{{Corpus}}\\small
19 PDFs da pasta ``01. Alta Relev\\^ancia'' (10 de alucina\\c{{c}}\\~ao, 3 de avalia\\c{{c}}\\~ao de RAG, 6 adjacentes) e 7 revis\\~oes do mapeamento.
\\end{{block}}
\\end{{columns}}""")

frame("M\\'etodo: extra\\c{c}\\~ao com LLM local", """\\begin{enumerate}\\large
\\item PDF para texto, sem a lista de refer\\^encias
\\item Gemma 4 26B local (LM Studio), sem gasto de tokens de API
\\item T\\'itulo e abstract: design, n\\'umero de estudos, escopo
\\item Texto completo em blocos de 8000 caracteres: tarefas, m\\'etricas, fam\\'ilias
\\item Cada valor traz uma cita\\c{c}\\~ao literal. Um script descarta o valor se a cita\\c{c}\\~ao n\\~ao est\\'a no bloco
\\item Grupo da m\\'etrica e fam\\'ilia do modelo saem de regras, n\\~ao do modelo
\\end{enumerate}
{\\small Vocabul\\'ario alinhado ao codebook do mapeamento (task\\_type, metric\\_group, model\\_family), com o grupo extra \\texttt{retrieval}.}""")

rows = "".join(f"{esc(f)} & {cal[f][0]} & {cal[f][1]} & {round(100*cal[f][0]/(cal[f][0]+cal[f][1]))}\\% \\\\\n" for f in ["design", "n_included", "scope", "tasks", "metrics", "model_families"])
frame("Calibra\\c{c}\\~ao: 3 artigos conferidos item a item", f"""\\begin{{columns}}[T]\\column{{0.46\\textwidth}}\\scriptsize\\setlength{{\\tabcolsep}}{{3pt}}
\\begin{{tabular}}{{@{{}}lrrr@{{}}}}\\toprule campo & certos & errados & precis\\~ao \\\\ \\midrule
{rows}\\midrule total & {cy} & {cn} & {round(100*cy/(cy+cn))}\\% \\\\ \\bottomrule\\end{{tabular}}
\\column{{0.54\\textwidth}}\\scriptsize
Artigos: Knollmeyer 2024, Bestetti 2026 (grupo) e Tonmoy 2024 (suas 7).

\\medskip Erros: 5 m\\'etricas que eram frameworks ou m\\'etodos (RAGAS, ARES, ``LLM as a judge''), 1 escopo, 1 n\\'umero de estudos (``32 t\\'ecnicas'', n\\~ao estudos), 1 tarefa exclu\\'ida do escopo (tradu\\c{{c}}\\~ao).

\\medskip Regra adicionada depois: frameworks e m\\'etodos saem das m\\'etricas. Ela nasceu dos 5 erros, ent\\~ao o acerto nos 3 artigos n\\~ao estima a precis\\~ao nos outros 23.
\\end{{columns}}""")

# corpus tables
def n_cell(r):
    n = r["n_included"]
    if not n: return "n/i"
    return n + ("" if r["n_status"] == "in_text" else "*")
rows = ""
for r in GR:
    gid = r["rsl"][:3]
    rows += f"{gid} {SHORT[gid]} & {CLS[r['class']]} & {DES.get(r['design'], r['design'])} & {n_cell(r)} & {esc(PROF[gid]['n_included'].replace('_', ' '))} \\\\\n"
frame("As 19 RSLs do grupo", f"""\\tiny\\setlength{{\\tabcolsep}}{{3pt}}\\renewcommand{{\\arraystretch}}{{0.95}}
\\begin{{tabular}}{{@{{}}llllL{{2.3cm}}@{{}}}}\\toprule RSL & classe & design (extra\\'ido) & n extra\\'ido & n lido no abstract \\\\ \\midrule
{rows}\\bottomrule\\end{{tabular}}

\\vspace{{2pt}}* n n\\~ao confirmado no abstract (unidade pode ser t\\'ecnica ou registro). n/i: n\\~ao informado ou n\\~ao extra\\'ido.""")

rows = ""
for r in OW:
    rows += f"{esc(r['rsl'])} & {DES.get(r['design'], r['design'])} & {n_cell(r)} & {len(r['tasks'].split('; ')) if r['tasks'] else 0} & {sum(int(x.split(':')[1]) for x in r['metric_groups'].split('; ') if x)} & {len(r['model_families'].split('; ')) if r['model_families'] else 0} \\\\\n"
frame("As 7 RSLs do grupo de leitura", f"""\\scriptsize\\begin{{tabular}}{{@{{}}lllrrr@{{}}}}\\toprule RSL & design & n & tarefas & m\\'etricas & fam\\'ilias \\\\ \\midrule
{rows}\\bottomrule\\end{{tabular}}

\\medskip\\small Todas s\\~ao surveys, sem contagem de estudos inclu\\'idos (Tonmoy: ``mais de 32 t\\'ecnicas'').""")

# citation
bars = " ".join(f"({cnt.get(k, 0)},{esc(lbl)})" for k, lbl in own_names)
symb = ",".join(esc(lbl) for k, lbl in own_names)
frame("As 19 cont\\^em as 7? Citam 5 delas", f"""\\begin{{columns}}[T]\\column{{0.55\\textwidth}}
\\hbarchart{{{symb}}}{{19}}{{5.2cm}}{{{bars}}}
{{\\scriptsize N\\'umero de RSLs do grupo (de 19) que citam a RSL, por t\\'itulo na lista de refer\\^encias.}}
\\column{{0.45\\textwidth}}\\small
\\begin{{block}}{{Sem nenhuma das 7}}\\small {len(none_cite)} de 19: {', '.join(SHORT[r['rsl'][:3]] for r in none_cite)}.\\end{{block}}
\\begin{{block}}{{Alcance}}\\small Cita\\c{{c}}\\~ao n\\~ao prova inclus\\~ao como estudo revisado. Busca por t\\'itulo pode perder refer\\^encias com formata\\c{{c}}\\~ao diferente.\\end{{block}}
\\end{{columns}}""")

hdr = "".join(f"& \\rotatebox{{90}}{{\\tiny {esc(l)}}}" for k, l in own_names)
rows = ""
for r in GR:
    c = r["cites_which"].split(";") if r["cites_which"] else []
    rows += f"{label(r)} & " + " & ".join("\\cmark" if k in c else "" for k, _ in own_names) + " \\\\\n"
frame("Quem cita quem", f"""\\tiny\\setlength{{\\tabcolsep}}{{2.5pt}}\\renewcommand{{\\arraystretch}}{{0.92}}
\\begin{{tabular}}{{@{{}}l{"c"*7}@{{}}}}\\toprule RSL do grupo {hdr} \\\\ \\midrule
{rows}\\bottomrule\\end{{tabular}}""")

# task coverage
frame("Tarefas: cobertura nas 19 e nas 7", f"""\\scriptsize{cover_table('task', tasks, 'tarefa')}

\\vspace{{4pt}}\\small Pergunta e resposta, racioc\\'inio e resumo aparecem em quase todas. Tradu\\c{{c}}\\~ao, legenda de imagem e data-to-text aparecem mais nas suas 7 que nas 19.""")

def matrix(rows_r, prefix, vals, title, extra=""):
    hdr = "".join(f"& \\rotatebox{{90}}{{\\tiny {esc(v)}}}" for v in vals)
    body = ""
    for r in rows_r:
        body += f"{label(r)} & " + " & ".join(f"\\heat{{{int(MX[r['rsl']][prefix + ':' + v])}}}" for v in vals) + " \\\\\n"
    frame(title, f"\\tiny\\setlength{{\\tabcolsep}}{{2pt}}\\renewcommand{{\\arraystretch}}{{0.95}}\n\\begin{{tabular}}{{@{{}}l{'c'*len(vals)}@{{}}}}\\toprule RSL {hdr} \\\\ \\midrule\n{body}\\bottomrule\\end{{tabular}}\n{extra}")

NOTE = "\n\n\\vspace{3pt}{\\tiny N\\'umero = blocos de texto que sustentam o valor (m\\'aximo de cor em 10)}"
matrix(GR, "task", tasks, "Tarefas por RSL: as 19 do grupo", NOTE)
matrix(OW, "task", tasks, "Tarefas por RSL: as 7 do grupo de leitura", NOTE)

# metric groups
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

big = [(v, pg, po) for v, g, o, pg, po in cover("metric", groups) if abs(po - pg) >= 30]
txt = "; ".join(f"{esc(v)} ({pg}\\% das 19, {po}\\% das 7)" for v, pg, po in big) or "nenhum grupo difere 30 pp ou mais entre as 19 e as 7"
frame("M\\'etricas: cobertura por grupo", f"""\\tiny\\setlength{{\\tabcolsep}}{{3pt}}\\renewcommand{{\\arraystretch}}{{0.93}}{cover_table('metric', groups, 'grupo')}

\\vspace{{3pt}}\\scriptsize Diferen\\c{{c}}as de 30 pp ou mais: {txt}. O grupo \\texttt{{unclassified}} reune os nomes que nenhuma regra reconheceu.""")
matrix(GR, "metric", groups, "Grupos de m\\'etrica por RSL: as 19 do grupo", NOTE)
matrix(OW, "metric", groups, "Grupos de m\\'etrica por RSL: as 7 do grupo de leitura", NOTE)

mm = [r for r in L if r["field"] == "metrics"]
bygrp = collections.defaultdict(lambda: collections.defaultdict(set))
for r in mm: bygrp[r["group"]][r["value"].lower()].add(r["rsl"])
def top(g, n=10):
    d = bygrp[g]; items = sorted(d.items(), key=lambda x: (-len(x[1]), x[0]))[:n]
    return ", ".join(f"{esc(v)} ({len(s)})" for v, s in items)
named = [g for g in groups if g != "unclassified"]
for part, (title, gs) in enumerate([("1 de 2", named[:8]), ("2 de 2", named[8:])]):
    body = "\\tiny\\begin{description}\\setlength\\itemsep{2pt}\n"
    for g in gs:
        body += f"\\item[{esc(g)} ({len(bygrp[g])} nomes)] {top(g, 8)}\n"
    body += "\\end{description}\n{\\tiny Entre par\\^enteses: n\\'umero de RSLs que reportam o nome (de 26). O nome \\'e agrupado em min\\'usculas, sem unir apelidos.}"
    frame(f"M\\'etricas nomeadas mais frequentes ({title})", body)
nun = len(bygrp["unclassified"]); ntot = len({r["value"].lower() for r in mm})
oth = ", ".join(f"{esc(v)} ({len(s)})" for v, s in sorted(bygrp["unclassified"].items(), key=lambda x: (-len(x[1]), x[0]))[:30])
frame(f"Sem classe: {nun} nomes de {ntot}", f"\\scriptsize Os mais frequentes: {oth}.\n\n\\medskip\\small S\\~ao m\\'etricas de um paper s\\'o, varia\\c{{c}}\\~oes de nome e itens que ainda pedem conferência manual.".replace("conferência", "confer\\^encia"))

# models
FAMT = cover_table('model', fams, "fam\\'ilia")
frame("Fam\\'ilias de modelos: cobertura", f"""\\scriptsize{FAMT}

\\vspace{{4pt}}\\small A fam\\'ilia sai de regex sobre o nome; se o nome \\'e gen\\'erico (``other''), a regex roda sobre a cita\\c{{c}}\\~ao (ChatGPT, T5, PaLM). \\texttt{{unspecified}}: nenhum modelo identificado. Menc\\~ao de fundo conta como uso, o que infla GPT e BERT.""")
matrix(GR, "model", fams, "Fam\\'ilias de modelos por RSL: as 19 do grupo", NOTE)
matrix(OW, "model", fams, "Fam\\'ilias de modelos por RSL: as 7 do grupo de leitura", NOTE)

# gaps
def gaps(prefix, vals, k=3):
    c = [(v, pg, po) for v, g, o, pg, po in cover(prefix, vals)]
    pos = [x for x in sorted(c, key=lambda x: x[1] - x[2], reverse=True)[:k] if x[1] - x[2] >= 30]; neg = [x for x in sorted(c, key=lambda x: x[1] - x[2])[:k] if x[2] - x[1] >= 30]
    return pos, neg
def line(lst): return "nenhuma" if not lst else ", ".join(f"{esc(v)} ({pg}\\% vs {po}\\%)" for v, pg, po in lst)
body = "\\small\\begin{description}\\setlength\\itemsep{4pt}\n"
for name, prefix, vals in [("Tarefas", "task", tasks), ("Grupos de m\\'etrica", "metric", groups), ("Fam\\'ilias", "model", fams)]:
    pos, neg = gaps(prefix, vals)
    body += f"\\item[{name}] mais nas 19 que nas 7: {line(pos)}. Mais nas 7 que nas 19: {line(neg)}.\n"
body += "\\end{description}\n{\\scriptsize Formato: percentual das 19 vs percentual das 7. Lista s\\'o diferen\\c{c}as de 30 pp ou mais; 1 RSL nas 7 vale 14 pp.}"
frame("Onde as 19 e as 7 diferem", body)

frame("Limites", """\\begin{itemize}\\large
\\item Precis\\~ao medida em 3 de 26 artigos (63 itens)
\\item Uma LLM local l\\^e s\\'o o texto; erra unidade de n e escopo exclu\\'ido
\\item Cita\\c{c}\\~ao n\\~ao \\'e inclus\\~ao como estudo revisado
\\item Revocação n\\~ao medida: o que o modelo deixou de achar n\\~ao entra
\\item O grupo \\texttt{unclassified} \\'e s\\'o parte revisada: nomes sem regra ficam sem classe
\\end{itemize}""".replace("Revocação", "Revoca\\c{c}\\~ao"))

frame("Pr\\'oximos passos", """\\begin{enumerate}\\large
\\item Amostra de 60 itens dos 23 artigos novos, para estimar a precis\\~ao nos 26
\\item Conferir \\texttt{n\\_included} das revis\\~oes sistem\\'aticas sem n confirmado (071, 116, 041, 083)
\\item Verificar nos resultados das 19 se alguma das 7 entra como estudo revisado
\\item Decis\\~ao do grupo: adicionar \\texttt{retrieval} ao codebook e ampliar as tarefas
\\end{enumerate}
{\\small Os CSV completos seguem anexos: por RSL, matriz, e todos os itens com cita\\c{c}\\~ao literal.}""")

# appendix
frames.append("\\appendix\n")
ex = next(r for r in GR if r["rsl"].startswith("003"))
frame("Como ler o ap\\^endice", r"""\scriptsize Cada p\'agina do ap\^endice \'e uma RSL, no formato abaixo (exemplo: IEEE Access 2025).
\vspace{3pt}
\begin{block}{Linha de cabe\c{c}alho}\scriptsize design, n de estudos inclu\'idos, escopo, lidos do abstract. Um asterisco no n indica n\~ao confirmado no abstract: a unidade pode ser t\'ecnica ou registro.\end{block}
\begin{block}{Tarefas e fam\'ilias}\scriptsize Valores do vocabul\'ario do codebook, na ordem do n\'umero de blocos de texto que os sustentam. Fam\'ilia \texttt{unspecified}: nenhum modelo identificado.\end{block}
\begin{block}{Cita das suas 7}\scriptsize Quais das 7 RSLs do grupo de leitura aparecem na lista de refer\^encias (por t\'itulo). A linha s\'o existe nas p\'aginas das 19.\end{block}
\begin{block}{M\'etricas (N)}\scriptsize N = nomes distintos ap\'os juntar duplicatas. Em cada grupo, entre par\^enteses, o n\'umero de nomes dele; os nomes seguem do mais ao menos sustentado. Frameworks e m\'etodos ficam numa linha \`a parte. O nome vem do paper, sem tradu\c{c}\~ao.\end{block}
""")
for r in GR + OW:
    items = [x for x in L if x["rsl"] == r["rsl"]]
    def names(f): return ", ".join(esc(x["value"]) for x in items if x["field"] == f) or "nenhum"
    bg = collections.OrderedDict()
    for x in items:
        if x["field"] == "metrics": bg.setdefault(x["group"], []).append(esc(x["value"]))
    nm = sum(len(v) for v in bg.values())
    mt = "".join(f"\\textbf{{{esc(g)}}} ({len(v)}): {', '.join(v)}.\\ " for g, v in sorted(bg.items(), key=lambda kv: (kv[0] == 'unclassified', -len(kv[1]))))
    cites = r["cites_which"].replace(";", ", ") or "nenhuma"
    head = f"{DES.get(r['design'], r['design'])}, n = {n_cell(r)}, escopo: {esc(r['scope'])}"
    extra = f"\\textbf{{M\\'etodos e frameworks}}: {names('methods_frameworks')}.\n\n" if r["methods_frameworks"] else ""
    cite_line = "" if r["class"] == "own7" else f"\\textbf{{Cita das suas 7}}: {esc(cites)}.\n\n"
    frame(f"Ap\\^endice: {label(r)}", f"\\scriptsize {head}.\n\n\\textbf{{Tarefas}}: {names('tasks')}.\n\n\\textbf{{Fam\\'ilias}}: {names('model_families')}.\n\n{extra}{cite_line}\\textbf{{M\\'etricas ({nm})}}: {mt or 'nenhuma'}", "[allowframebreaks,t]")

open(DST, "w", encoding="utf-8").write(pre + "\n".join(frames) + "\n\\end{document}\n")
print("frames", len(frames))
