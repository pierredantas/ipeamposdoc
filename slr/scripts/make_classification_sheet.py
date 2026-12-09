"""Build the single-file HTML sheet in which Pierre classifies a calibration sample on codebook_v1.md.

Usage from slr/: python3 scripts/make_classification_sheet.py <prefix>
Reads handoff/<prefix>_set.csv, writes handoff/classify_<prefix>.html (gitignored). The sheet saves progress in the
browser and downloads pierre_<prefix>.csv with columns id, the seven fields (multi-valued ones joined by "|"), note.
"""
import csv
import html
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from codebook_values import EXCLUSIVE, MULTI, SINGLE  # noqa: E402

prefix = sys.argv[1]
records = list(csv.DictReader(open(f"handoff/{prefix}_set.csv", encoding="utf-8")))
codebook = open("codebook_v1.md", encoding="utf-8").read()
codebook = codebook[codebook.index("## Input and general rules"):codebook.index("## Output format")]
fields = {**{k: {"multi": False, "values": v} for k, v in SINGLE.items()}, **{k: {"multi": True, "values": v} for k, v in MULTI.items()}}
payload = json.dumps({"prefix": prefix, "records": records, "fields": fields, "exclusive": sorted(EXCLUSIVE)}).replace("</", "<\\/")

PAGE = """<!DOCTYPE html><meta charset="utf-8"><title>Classification __PREFIX__</title>
<style>body{font:15px/1.5 system-ui;margin:0;display:flex;height:100vh}main{flex:1;padding:20px;overflow:auto}aside{width:480px;padding:16px;background:#f4f4f4;overflow:auto;font-size:12.5px}
button{font:inherit;padding:5px 10px;margin:2px;cursor:pointer}h2{margin:0 0 6px}.meta{color:#666}p.abs{max-width:80ch}.bar{height:6px;background:#ddd}.bar div{height:6px;background:#222}
fieldset{margin:8px 0;padding:6px 10px;border:1px solid #ccc}legend{font-weight:600}label{display:inline-block;margin:2px 12px 2px 0;white-space:nowrap}input[type=text]{width:60ch}pre{white-space:pre-wrap;font:inherit}.done legend:after{content:" \\2713"}</style>
<main><div class=bar><div id=bar></div></div><div id=pos></div><h2 id=title></h2><div class=meta id=meta></div><p class=abs id=abs></p>
<div id=form></div><div><input type=text id=note placeholder="note (optional)"></div>
<div><button id=prev>&larr; Prev</button><button id=next>Next &rarr;</button><button id=nxt>Next incomplete</button> <button id=dl>Download CSV</button> <span id=cnt></span></div></main>
<aside><b>Codebook v1</b> (fixed before classification; decide from the title and abstract only)<pre>__CODEBOOK__</pre></aside>
<script>
const D=__DATA__,KEY="classify_"+D.prefix;let S=JSON.parse(localStorage.getItem(KEY)||"{}"),i=0;
const F=Object.keys(D.fields),EX=new Set(D.exclusive);
const $=id=>document.getElementById(id);
function ans(r){return S[r.id]||(S[r.id]={note:""})}
function complete(r){const a=S[r.id];return a&&F.every(f=>D.fields[f].multi?(a[f]&&a[f].length):a[f])}
function save(){localStorage.setItem(KEY,JSON.stringify(S));count()}
function count(){const n=D.records.filter(complete).length;$("cnt").textContent=n+" of "+D.records.length+" complete";$("bar").style.width=100*n/D.records.length+"%"}
function render(){const r=D.records[i],a=ans(r);$("pos").textContent=(i+1)+" / "+D.records.length+"  "+r.id;$("title").textContent=r.title;$("meta").textContent=r.year+"  "+r.venue;$("abs").textContent=r.abstract;
 $("note").value=a.note||"";const box=$("form");box.innerHTML="";
 for(const f of F){const d=D.fields[f],fs=document.createElement("fieldset"),lg=document.createElement("legend");lg.textContent=f+(d.multi?" (one or more)":" (one)");fs.appendChild(lg);
  for(const v of d.values){const l=document.createElement("label"),inp=document.createElement("input");inp.type=d.multi?"checkbox":"radio";inp.name=f;inp.value=v;
   inp.checked=d.multi?(a[f]||[]).includes(v):a[f]===v;
   inp.onchange=()=>{if(d.multi){let cur=new Set(a[f]||[]);if(inp.checked){if(EX.has(v))cur=new Set([v]);else{for(const e of EX)cur.delete(e);cur.add(v)}}else cur.delete(v);a[f]=d.values.filter(x=>cur.has(x))}else a[f]=v;save();render()};
   l.appendChild(inp);l.append(" "+v);fs.appendChild(l)}
  box.appendChild(fs)}
 const done=complete(r);box.className=done?"done":"";count()}
$("note").oninput=e=>{ans(D.records[i]).note=e.target.value;save()};
$("prev").onclick=()=>{i=Math.max(0,i-1);render()};$("next").onclick=()=>{i=Math.min(D.records.length-1,i+1);render()};
$("nxt").onclick=()=>{for(let k=1;k<=D.records.length;k++){const j=(i+k)%D.records.length;if(!complete(D.records[j])){i=j;break}}render()};
$("dl").onclick=()=>{const q=s=>'"'+String(s).replace(/"/g,'""')+'"';const rows=[["id",...F,"note"].join(",")];
 for(const r of D.records){const a=S[r.id]||{};rows.push([q(r.id),...F.map(f=>q(D.fields[f].multi?(a[f]||[]).join("|"):(a[f]||""))),q(a.note||"")].join(","))}
 const b=new Blob([rows.join("\\n")+"\\n"],{type:"text/csv"}),u=URL.createObjectURL(b),l=document.createElement("a");l.href=u;l.download="pierre_"+D.prefix+".csv";l.click()};
render();
</script>"""
out = PAGE.replace("__PREFIX__", html.escape(prefix)).replace("__CODEBOOK__", html.escape(codebook)).replace("__DATA__", payload)
open(f"handoff/classify_{prefix}.html", "w", encoding="utf-8").write(out)
print(f"wrote handoff/classify_{prefix}.html ({len(out) // 1024} KB, {len(records)} records)")
