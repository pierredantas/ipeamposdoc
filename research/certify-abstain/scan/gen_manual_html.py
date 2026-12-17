"""Rebuild manual_ieee_acm.html from manual_ieee_acm.csv, marking records that already have full text.

Usage from this folder: python3 -I gen_manual_html.py
Pending papers come first; papers with status ok in fulltext_manifest.csv are listed at the end as saved.
"""
import csv
import html
import urllib.parse


def link(row):
    if row["doi"]:
        return f"https://doi.org/{row['doi']}"
    query = urllib.parse.quote(row["title"])
    if row["source"] == "IEEE Xplore":
        return f"https://ieeexplore.ieee.org/search/searchresult.jsp?queryText={query}"
    return f"https://dl.acm.org/action/doSearch?AllField={query}"


def table(rows, saved):
    out = []
    for row in rows:
        note = "" if row["doi"] else " (no DOI: search link)"
        mark = " checked disabled" if saved else ""
        out.append(f'<tr><td><input type="checkbox" data-id="{row["id"]}"{mark}></td><td>{row["id"]}</td><td>{row["year"]}</td>'
                   f'<td>{html.escape(row["source"])}</td><td><a href="{html.escape(link(row))}" target="_blank">'
                   f'{html.escape(row["title"])}</a>{note}</td></tr>')
    return "\n".join(out)


def main():
    rows = list(csv.DictReader(open("manual_ieee_acm.csv", encoding="utf-8")))
    have = {r["id"] for r in csv.DictReader(open("fulltext_manifest.csv", encoding="utf-8")) if r["status"] == "ok"}
    key = lambda r: (r["source"], r["id"])
    pending = sorted((r for r in rows if r["id"] not in have), key=key)
    saved = sorted((r for r in rows if r["id"] in have), key=key)
    page = f"""<!doctype html><meta charset="utf-8"><title>IEEE and ACM downloads</title>
<style>body{{font:14px system-ui;margin:2em;max-width:1100px}}td{{padding:3px 8px;border-bottom:1px solid #ddd}}h3{{margin-top:2em}}</style>
<h2>IEEE Xplore and ACM Digital Library: {len(pending)} of {len(rows)} PDFs still to save</h2>
<p>Open each link on the institution's network and save the PDF into <code>research/certify-abstain/scan/manual/</code>.
File names do not matter; <code>ingest_manual.py</code> matches each PDF by DOI or title. Then run <code>gen_manual_html.py</code> to refresh this page.
<span id="n"></span></p>
<table>{table(pending, False)}</table>
<h3>Already saved and ingested ({len(saved)})</h3>
<table>{table(saved, True)}</table>
<script>
const boxes=[...document.querySelectorAll('input:not([disabled])')];
const key='ieee_acm_done';const done=new Set(JSON.parse(localStorage.getItem(key)||'[]'));
function upd(){{document.getElementById('n').textContent=done.size+' of '+boxes.length+' pending marked saved this session'}}
boxes.forEach(b=>{{b.checked=done.has(b.dataset.id);b.onchange=()=>{{b.checked?done.add(b.dataset.id):done.delete(b.dataset.id);localStorage.setItem(key,JSON.stringify([...done]));upd()}}}});upd();
</script>"""
    open("manual_ieee_acm.html", "w", encoding="utf-8").write(page)
    print(f"{len(pending)} pending, {len(saved)} saved of {len(rows)}")


if __name__ == "__main__":
    main()
