"""Build a self-contained HTML form from the two annotation sheets (no key, no study labels).

Usage: python3 -I build_annotation_form.py ANNOTATION_DIR OUT_HTML [recheck|audit|outside|seth|verdicts] [STORAGE_SUFFIX]
The form keeps answers in the browser (localStorage) and exports one answer CSV per sheet. With "recheck" it
holds only the 40 fresh true claims (R001 to R040) and its own storage key.
"""
import json
import re
import sys
from pathlib import Path

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Label check</title>
<style>
body{margin:0;font:15px/1.4 system-ui,sans-serif;color:#1a1a1a;display:flex;height:100vh}
#side{width:230px;border-right:1px solid #ccc;overflow:auto;padding:8px;box-sizing:border-box;background:#f6f6f4}
#main{flex:1;overflow:auto;padding:16px 24px;box-sizing:border-box}
.tabs button{margin-right:4px}
.item{padding:3px 6px;cursor:pointer;border-radius:4px;display:flex;justify-content:space-between}
.item.cur{background:#dbe7ff}.item.done{color:#176a3a}.item .tag{font-size:12px}
.claim{font-size:18px;margin:8px 0 12px;padding:10px;background:#fff7e0;border-left:4px solid #e0a800}
.tablewrap{overflow:auto;max-height:52vh;border:1px solid #ccc}
table{border-collapse:collapse;font-size:13px}th,td{border:1px solid #ddd;padding:3px 7px;white-space:nowrap}
th{background:#eee;position:sticky;top:0}
.opts label{display:inline-block;margin:8px 14px 8px 0;padding:6px 12px;border:1px solid #888;border-radius:6px;cursor:pointer}
.opts input{margin-right:6px}
textarea{width:100%;height:60px}
.bar{margin:10px 0}
button{padding:5px 12px}
details{margin-bottom:8px}
#prog{font-size:13px;color:#444}
</style></head><body>
<div id="side"><div class="tabs"><button id="t0"></button><button id="t1"></button></div>
<div id="prog"></div><label><input type="checkbox" id="onlyopen"> only unlabeled</label><div id="list"></div></div>
<div id="main"><details><summary>Instructions</summary><div id="instr"></div></details>
<div id="cap"></div><div class="claim" id="claim"></div><div class="tablewrap" id="tbl"></div>
<div class="opts" id="opts"></div>
<div>Does the table look like a complete list of its main entities?
<select id="cl"><option value="">(not answered)</option><option>yes</option><option>no</option><option>unsure</option></select></div>
<div>Note<br><textarea id="note"></textarea></div>
<div class="bar"><button id="prev">&larr; Previous</button> <button id="next">Next &rarr;</button>
<button id="nextopen">Next unlabeled</button>
<button id="export0"></button> <button id="export1"></button></div>
<div style="font-size:12px;color:#555">Keys: 1 TRUE, 2 FALSE, 3 NOT_IN_TABLE, 4 UNCLEAR, N or right arrow next, P or left arrow previous.
Answers are saved in this browser automatically; export both CSVs when you finish and send them back.</div>
</div>
<script>
const SETS=__SETS__, LABELS=["TRUE","FALSE","NOT_IN_TABLE","UNCLEAR"], INSTR=__INSTR__;
const KEY="__KEY__";let ans=JSON.parse(localStorage.getItem(KEY)||"{}");let s=0,i=0;
const $=id=>document.getElementById(id);
const esc=t=>String(t).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
$("instr").innerHTML=INSTR;
if(!SETS[1]){$("t1").style.display="none";$("export1").style.display="none"}
SETS.forEach((x,k)=>{$("t"+k).textContent=x.name;$("t"+k).onclick=()=>{s=k;i=0;draw()};$("export"+k).textContent="Export "+x.csv;$("export"+k).onclick=()=>exp(k)});
function get(it){return ans[it.id]||{label:"",cl:"",note:""}}
function save(){localStorage.setItem(KEY,JSON.stringify(ans))}
function draw(){const set=SETS[s],it=set.items[i],a=get(it);
 $("list").innerHTML=set.items.map((x,k)=>({x,k})).filter(o=>!$("onlyopen").checked||!get(o.x).label||o.k===i)
  .map(o=>`<div class="item ${o.k===i?"cur":""} ${get(o.x).label?"done":""}" data-k="${o.k}"><span>${o.x.id}</span><span class="tag">${get(o.x).label||""}</span></div>`).join("");
 document.querySelectorAll(".item").forEach(e=>e.onclick=()=>{i=+e.dataset.k;draw()});
 const done=set.items.filter(x=>get(x).label).length;$("prog").textContent=`${set.name}: ${done} of ${set.items.length} labeled`;
 $("cap").innerHTML=`<b>${it.id}</b>`+(it.caption?` &nbsp; caption: ${esc(it.caption)}`:"");
 $("claim").textContent=it.claim;
 $("tbl").innerHTML="<table><tr>"+it.columns.map(c=>`<th>${esc(c)}</th>`).join("")+"</tr>"+it.rows.map(r=>"<tr>"+r.map(c=>`<td>${esc(c)}</td>`).join("")+"</tr>").join("")+"</table>";
 $("opts").innerHTML=LABELS.map((l,k)=>`<label><input type="radio" name="lab" value="${l}" ${a.label===l?"checked":""}>${k+1} ${l}</label>`).join("");
 document.querySelectorAll("input[name=lab]").forEach(e=>e.onchange=()=>{ans[it.id]={...get(it),label:e.value};save();draw()});
 $("cl").value=a.cl;$("note").value=a.note;$("t0").style.fontWeight=s===0?"bold":"normal";$("t1").style.fontWeight=s===1?"bold":"normal";}
$("cl").onchange=()=>{const it=SETS[s].items[i];ans[it.id]={...get(it),cl:$("cl").value};save()};
$("note").oninput=()=>{const it=SETS[s].items[i];ans[it.id]={...get(it),note:$("note").value};save()};
$("onlyopen").onchange=draw;
const go=d=>{const n=SETS[s].items.length;i=Math.min(n-1,Math.max(0,i+d));draw()};
$("prev").onclick=()=>go(-1);$("next").onclick=()=>go(1);
$("nextopen").onclick=()=>{const items=SETS[s].items;for(let k=1;k<=items.length;k++){const j=(i+k)%items.length;if(!get(items[j]).label){i=j;draw();return}}};
document.addEventListener("keydown",e=>{if(e.target.tagName==="TEXTAREA"||e.target.tagName==="SELECT")return;
 if("1234".includes(e.key)){const it=SETS[s].items[i];ans[it.id]={...get(it),label:LABELS[+e.key-1]};save();draw()}
 else if(e.key==="n"||e.key==="ArrowRight")go(1);else if(e.key==="p"||e.key==="ArrowLeft")go(-1)});
function q(v){return '"'+String(v).replace(/"/g,'""')+'"'}
function exp(k){const set=SETS[k];const lines=["item,label,complete_list,note"].concat(set.items.map(it=>{const a=get(it);return [it.id,a.label,a.cl,q(a.note)].join(",")}));
 const blob=new Blob([lines.join("\\n")+"\\n"],{type:"text/csv"});const a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download=set.csv;a.click()}
draw();
</script></body></html>
"""


def join_wrapped(lines):
    """Rejoin table rows whose cells contain line breaks (the row ends only at a closing pipe)."""
    joined, pending = [], ""
    for line in lines:
        if pending:
            pending += " " + line
            if line.rstrip().endswith(" |"):
                joined.append(pending)
                pending = ""
        elif line.startswith("| ") and not line.rstrip().endswith(" |"):
            pending = line
        else:
            joined.append(line)
    return joined + ([pending] if pending else [])


def parse(text, prefix):
    """Items of one sheet: id, claim, caption, columns, rows."""
    items = []
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        lines = join_wrapped(block.splitlines())
        item = {"id": lines[0].strip(), "caption": "", "claim": "", "columns": [], "rows": []}
        for line in lines[1:]:
            if line.startswith("**Claim:**"):
                item["claim"] = line[len("**Claim:**"):].strip()
            elif line.startswith("**Table caption:**"):
                item["caption"] = line[len("**Table caption:**"):].strip()
            elif line.startswith("|---"):
                continue
            elif line.startswith("| "):
                cells = line[2:-2].split(" | ")
                if not item["columns"]:
                    item["columns"] = cells
                else:
                    item["rows"].append(cells)
        assert item["id"].startswith(prefix) and item["claim"] and item["columns"], item["id"]
        items.append(item)
    return items


def main():
    """Write the form."""
    folder, out = Path(sys.argv[1]), Path(sys.argv[2])
    if len(sys.argv) > 3 and sys.argv[3] == "audit":
        sets = [{"name": "Audit sample", "csv": "answers_audit.csv",
                 "items": parse((folder / "audit" / "audit_sheet.md").read_text(encoding="utf-8"), "B")}]
        key = "labelcheck_audit_v1"
    elif len(sys.argv) > 3 and sys.argv[3] == "outside":
        sets = [{"name": "Outside-schema sample", "csv": "answers_outside.csv",
                 "items": parse((folder / "outside" / "outside_sheet.md").read_text(encoding="utf-8"), "O")}]
        key = "labelcheck_outside_v1"
    elif len(sys.argv) > 3 and sys.argv[3] == "verdicts":
        suffix = f"_{sys.argv[4]}" if len(sys.argv) > 4 else ""
        sets = [{"name": "Verdict audit", "csv": f"answers_verdicts{suffix}.csv",
                 "items": parse((folder / "verdicts" / "verdict_sheet.md").read_text(encoding="utf-8"), "V")}]
        key = "labelcheck_verdicts_v1"
        instructions_path = folder / "verdicts" / "INSTRUCTIONS.md"
    elif len(sys.argv) > 3 and sys.argv[3] == "seth":
        sets = [{"name": "Set H sample", "csv": "answers_seth.csv",
                 "items": parse((folder / "seth" / "seth_sheet.md").read_text(encoding="utf-8"), "H")}]
        key = "labelcheck_seth_v1"
    elif len(sys.argv) > 3 and sys.argv[3] == "recheck":
        sets = [{"name": "Fresh true claims", "csv": "answers_recheck.csv",
                 "items": parse((folder / "recheck_true" / "recheck_sheet.md").read_text(encoding="utf-8"), "R")}]
        key = "labelcheck_recheck_v1"
    else:
        sets = [{"name": "TableBench sheet", "csv": "answers_tablebench.csv",
                 "items": parse((folder / "annotation_sheet.md").read_text(encoding="utf-8"), "A")},
                {"name": "TabFact sheet", "csv": "answers_tabfact.csv",
                 "items": parse((folder / "tabfact_sheet.md").read_text(encoding="utf-8"), "T")}]
        key = "labelcheck_v1"
    instructions = (locals().get("instructions_path") or folder / "INSTRUCTIONS.md").read_text(encoding="utf-8")
    body = "".join(f"<p>{line}</p>" if not line.startswith("|") else "" for line in
                   (re.sub(r"[`*]", "", ln) for ln in instructions.splitlines()[1:]) if line.strip())
    page = PAGE.replace("__SETS__", json.dumps(sets, ensure_ascii=False).replace("</", "<\\/"))
    key += f"_{sys.argv[4]}" if len(sys.argv) > 4 else ""
    page = page.replace("__KEY__", key).replace("__INSTR__", json.dumps(body, ensure_ascii=False))
    out.write_text(page, encoding="utf-8")
    print(json.dumps({"sets": {s["name"]: len(s["items"]) for s in sets}, "bytes": len(page)}))


if __name__ == "__main__":
    main()
