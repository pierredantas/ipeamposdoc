"""Build paper/main_acm.tex (ACM Computing Surveys, acmsmall) from paper/main.tex.

Usage from slr/: python3 scripts/make_acm.py
"""
import glob
import os
import re

src = open("paper/main.tex").read()
title = re.search(r"\\title\{.*\}", src).group(0)
keywords = re.search(r"\\noindent\\textbf\{Keywords:\} (.*)\.\n", src).group(1)
abstract = re.search(r"\\begin\{abstract\}\n(.*?)\n\\end\{abstract\}", src, re.S).group(1)
abstract = re.sub(r"\\noindent\\textbf\{Keywords:\}.*", "", abstract).rstrip()
abstract = abstract.replace("\\noindent", "")
body = src[src.index("\\end{abstract}") + len("\\end{abstract}"):]
os.makedirs("paper/acm_floats", exist_ok=True)
for f in glob.glob("floats/*.tex"):
    text = open(f).read().replace("[ht]", "[!htbp]")
    if os.path.basename(f) == "fig-tree.tex":
        text = text.replace(r"\begin{tikzpicture}", r"\resizebox{\textwidth}{!}{\begin{tikzpicture}").replace(r"\end{tikzpicture}", r"\end{tikzpicture}}")
    text = text.replace("{2.05cm}", "{1.55cm}").replace("p{2.6cm}", "p{2.2cm}").replace("minimum width=2.6cm", "minimum width=2.2cm")
    open("paper/acm_floats/" + os.path.basename(f), "w").write(text)
body = body.replace("../floats/", "acm_floats/")
body = body.replace(r"\resizebox{\textwidth}{!}{\input{acm_floats/fig-flow.tex}}", r"\resizebox{!}{0.62\textheight}{\input{acm_floats/fig-flow.tex}}")
body = re.sub(r"p\{([0-9.]+)cm\}", lambda m: f"p{{{0.8 * float(m.group(1)):.2f}cm}}", body)
body = body.replace("\\bibliographystyle{unsrtnat}", "\\bibliographystyle{ACM-Reference-Format}")

head = r"""\documentclass[acmsmall]{acmart}
\usepackage{array,booktabs,tikz,colortbl,xcolor,enumitem}
\usepackage{siunitx}
\usepackage[acronym,nomain]{glossaries}
\AtBeginEnvironment{table}{\renewcommand{\small}{\footnotesize}}
\newacronym{llm}{LLM}{large language model}
\newacronym{rag}{RAG}{retrieval-augmented generation}
\newacronym{prisma}{PRISMA}{Preferred Reporting Items for Systematic Reviews and Meta-Analyses}
\newacronym{osf}{OSF}{Open Science Framework}
\newacronym{ai}{AI}{artificial intelligence}
\sisetup{group-separator={,},group-minimum-digits=4}
\usetikzlibrary{positioning,arrows.meta,calc}
\input{../flow_counts.tex}
\input{../report_macros.tex}

\acmJournal{CSUR}
\acmYear{2026}
\acmVolume{1}
\acmNumber{1}
\acmArticle{1}
\acmMonth{12}

""" + title + r"""
\author{Pierre Dantas}
\email{pierre.dantas@gmail.com}
\affiliation{%
  \institution{Instituto Militar de Engenharia (IME)}
  \department{Reliable AI group}
  \city{Rio de Janeiro}
  \country{Brazil}}
\author{Ronaldo Ribeiro Goldschmidt}
\orcid{0000-0003-1688-0586}
\affiliation{%
  \institution{Instituto Militar de Engenharia (IME)}
  \city{Rio de Janeiro}
  \country{Brazil}}

\begin{document}

\begin{abstract}
""" + abstract + r"""
\end{abstract}

\begin{CCSXML}
<ccs2012>
<concept>
<concept_id>10002944.10011122.10002945</concept_id>
<concept_desc>General and reference~Surveys and overviews</concept_desc>
<concept_significance>500</concept_significance>
</concept>
<concept>
<concept_id>10010147.10010178.10010179.10010182</concept_id>
<concept_desc>Computing methodologies~Natural language generation</concept_desc>
<concept_significance>500</concept_significance>
</concept>
</ccs2012>
\end{CCSXML}

\ccsdesc[500]{General and reference~Surveys and overviews}
\ccsdesc[500]{Computing methodologies~Natural language generation}

\keywords{""" + keywords.replace("; ", ", ") + r"""}

\maketitle
"""
open("paper/main_acm.tex", "w").write(head + body)

flat = (head + body).replace("\\input{../flow_counts.tex}", "\\input{flow_counts.tex}").replace("\\input{../report_macros.tex}", "\\input{report_macros.tex}")
flat = flat.replace("\\bibliography{../references,paper}", "\\bibliography{references}")
open("paper/overleaf/main_acm.tex", "w").write(flat)
os.makedirs("paper/overleaf/acm_floats", exist_ok=True)
for f in glob.glob("paper/acm_floats/*.tex"):
    open("paper/overleaf/acm_floats/" + os.path.basename(f), "w").write(open(f).read())
