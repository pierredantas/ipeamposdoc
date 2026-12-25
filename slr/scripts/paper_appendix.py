"""Print the search strings of searches.csv as floats/app-search.tex.

Usage from slr/: python3 scripts/paper_appendix.py
"""
import csv

ESCAPE = {"\\": r"\textbackslash{}", "%": r"\%", "&": r"\&", "_": r"\_", "#": r"\#", "{": r"\{", "}": r"\}",
          "$": r"\$", "^": r"\textasciicircum{}", "~": r"\textasciitilde{}", '"': r"\textquotedbl{}"}
tex = lambda text: "".join(ESCAPE.get(c, c) for c in text)  # noqa: E731

rows = list(csv.DictReader(open("searches.csv", encoding="utf-8")))
superseded = {r["rerun_of"] for r in rows if r["rerun_of"]}
out = ["The database strings appear as run. Each entry gives the query identifier in \\texttt{searches.csv}, the run date, and the hits that the database reported; Figure~\\ref{fig:flow} counts the records loaded."]
for r in rows:
    if r["stream"] == "db" and r["query_id"] not in superseded:
        out.append(f"\\paragraph{{{r['query_id']}, {tex(r['source'])}, {r['run_date']}, {int(r['hits']):,} hits.}} "
                   f"Limits: {tex(r['limits'])}. Filters: {tex(r['filters'])}.\n\n{{\\raggedright\\sloppy\\ttfamily\\footnotesize {tex(r['string'])}\\par}}")
for q in sorted(superseded):
    r = next(r for r in rows if r["query_id"] == q)
    out.append(f"\\noindent Query {q} ({tex(r['source'])}, {int(r['hits']):,} hits) used a wildcard that the interface did not match; "
               "a later query replaced it and none of its records were loaded.")
out.append("\\paragraph{Citation searching on OpenAlex.}")
out.append("\\begin{itemize}")
out += [f"\\item {r['query_id']}: {tex(r['platform'].split(', ', 1)[1])}; {int(r['hits']):,} hits, {int(r['n_added']):,} loaded."
        for r in rows if r["stream"] == "other"]
out.append("\\end{itemize}")
open("floats/app-search.tex", "w", encoding="utf-8").write("\n\n".join(out) + "\n")
