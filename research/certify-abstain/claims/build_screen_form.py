"""Build the screening form: one item per question of the restricted claim set.

Usage: python3 -I build_screen_form.py TABLEBENCH_JSONL OUT_DIR
Population: held-out questions the Qwen2.5-14B cross-check agrees with, minus claims flagged by the four
usable filters of defect_filters.py. The screener sees the question, the gold answer, the true claim, the false
claim, and the raw table, and marks KEEP or DROP with a reason. Items are in random order (seed 20261219).
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_annotation_sample as base  # pylint: disable=wrong-import-position
import defect_filters as flt  # pylint: disable=wrong-import-position

HERE = Path(__file__).resolve().parent
SEED = 20261219
REASONS = ["gold answer wrong", "question or claim ambiguous", "summary or total row counted",
           "measure not defined by the table", "answer not unique", "rounding or sign problem",
           "false claim is not false", "other"]

PAGE = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Claim screen</title>
<style>
body{margin:0;font:15px/1.4 system-ui,sans-serif;color:#1a1a1a;display:flex;height:100vh}
#side{width:200px;border-right:1px solid #ccc;overflow:auto;padding:8px;box-sizing:border-box;background:#f6f6f4}
#main{flex:1;overflow:auto;padding:16px 24px;box-sizing:border-box}
.item{padding:3px 6px;cursor:pointer;border-radius:4px;display:flex;justify-content:space-between}
.item.cur{background:#dbe7ff}.item.done{color:#176a3a}.item .tag{font-size:12px}
.box{margin:6px 0;padding:8px 10px;background:#fff7e0;border-left:4px solid #e0a800}
.tablewrap{overflow:auto;max-height:46vh;border:1px solid #ccc;margin:8px 0}
table{border-collapse:collapse;font-size:13px}th,td{border:1px solid #ddd;padding:3px 7px;white-space:nowrap}
th{background:#eee;position:sticky;top:0}
.opts label{display:inline-block;margin:8px 14px 8px 0;padding:6px 12px;border:1px solid #888;border-radius:6px;cursor:pointer}
textarea{width:100%;height:50px}.bar{margin:10px 0}button{padding:5px 12px}#prog{font-size:13px;color:#444}
</style></head><body>
<div id="side"><div id="prog"></div><label><input type="checkbox" id="onlyopen"> only undecided</label><div id="list"></div></div>
<div id="main"><details><summary>What to decide</summary>
<p>Read the question, the gold answer, and the table. Mark KEEP when the gold answer is correct, the question has one clear reading,
and both claims say what the table supports (the true claim is true, the false claim is false). Mark DROP otherwise and pick the reason.
Compute when needed; do not trust the wording. Work alone, in one pass.</p></details>
<div id="cap"></div><div class="box" id="q"></div><div class="box" id="g"></div>
<div class="box" id="ct"></div><div class="box" id="cf"></div><div class="tablewrap" id="tbl"></div>
<div class="opts" id="opts"></div>
<div>Reason (for DROP): <select id="reason"><option value="">(none)</option></select></div>
<div>Note<br><textarea id="note"></textarea></div>
<div class="bar"><button id="prev">&larr; Previous</button> <button id="next">Next &rarr;</button>
<button id="nextopen">Next undecided</button> <button id="export">Export answers_screen.csv</button></div>
<div style="font-size:12px;color:#555">Keys: 1 KEEP, 2 DROP, N or right arrow next, P or left arrow previous. Answers save in this browser;
export when you finish and send the CSV back.</div></div>
<script>
const ITEMS=__ITEMS__, REASONS=__REASONS__, DEC=["KEEP","DROP"], KEY="screen_v1";
let ans=JSON.parse(localStorage.getItem(KEY)||"{}"),i=0;const $=id=>document.getElementById(id);
const esc=t=>String(t).replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;");
REASONS.forEach(r=>{const o=document.createElement("option");o.textContent=r;$("reason").appendChild(o)});
const get=it=>ans[it.id]||{d:"",r:"",n:""};const save=()=>localStorage.setItem(KEY,JSON.stringify(ans));
function draw(){const it=ITEMS[i],a=get(it);
 $("list").innerHTML=ITEMS.map((x,k)=>({x,k})).filter(o=>!$("onlyopen").checked||!get(o.x).d||o.k===i)
  .map(o=>`<div class="item ${o.k===i?"cur":""} ${get(o.x).d?"done":""}" data-k="${o.k}"><span>${o.x.id}</span><span class="tag">${get(o.x).d}</span></div>`).join("");
 document.querySelectorAll(".item").forEach(e=>e.onclick=()=>{i=+e.dataset.k;draw()});
 $("prog").textContent=`${ITEMS.filter(x=>get(x).d).length} of ${ITEMS.length} decided`;
 $("cap").innerHTML=`<b>${it.id}</b>`;$("q").innerHTML="<b>Question:</b> "+esc(it.question);$("g").innerHTML="<b>Gold answer:</b> "+esc(it.gold);
 $("ct").innerHTML="<b>True claim:</b> "+esc(it.claim_true);$("cf").innerHTML="<b>False claim:</b> "+esc(it.claim_false||"(none for this question)");
 $("tbl").innerHTML="<table><tr>"+it.columns.map(c=>`<th>${esc(c)}</th>`).join("")+"</tr>"+it.rows.map(r=>"<tr>"+r.map(c=>`<td>${esc(c)}</td>`).join("")+"</tr>").join("")+"</table>";
 $("opts").innerHTML=DEC.map((l,k)=>`<label><input type="radio" name="d" value="${l}" ${a.d===l?"checked":""}>${k+1} ${l}</label>`).join("");
 document.querySelectorAll("input[name=d]").forEach(e=>e.onchange=()=>{ans[it.id]={...get(it),d:e.value};save();draw()});
 $("reason").value=a.r;$("note").value=a.n}
$("reason").onchange=()=>{const it=ITEMS[i];ans[it.id]={...get(it),r:$("reason").value};save()};
$("note").oninput=()=>{const it=ITEMS[i];ans[it.id]={...get(it),n:$("note").value};save()};
$("onlyopen").onchange=draw;
const go=d=>{i=Math.min(ITEMS.length-1,Math.max(0,i+d));draw()};
$("prev").onclick=()=>go(-1);$("next").onclick=()=>go(1);
$("nextopen").onclick=()=>{for(let k=1;k<=ITEMS.length;k++){const j=(i+k)%ITEMS.length;if(!get(ITEMS[j]).d){i=j;draw();return}}};
document.addEventListener("keydown",e=>{if(e.target.tagName==="TEXTAREA"||e.target.tagName==="SELECT")return;
 if("12".includes(e.key)){const it=ITEMS[i];ans[it.id]={...get(it),d:DEC[+e.key-1]};save();draw()}
 else if(e.key==="n"||e.key==="ArrowRight")go(1);else if(e.key==="p"||e.key==="ArrowLeft")go(-1)});
const q=v=>'"'+String(v).replace(/"/g,'""')+'"';
$("export").onclick=()=>{const lines=["item,decision,reason,note"].concat(ITEMS.map(it=>{const a=get(it);return [it.id,a.d,q(a.r),q(a.n)].join(",")}));
 const blob=new Blob([lines.join("\\n")+"\\n"],{type:"text/csv"});const a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download="answers_screen.csv";a.click()};
draw();
</script></body></html>
"""


def flagged(claim, question):
    """True when one of the four usable filters flags the claim."""
    return (flt.rounding(claim) or flt.total_and_average(claim) or flt.top_n(claim)
            or flt.derived_measure(claim, question["table"]["columns"]))


def main():
    """Write the form, the key, and the list of excluded questions."""
    source, out_dir = Path(sys.argv[1]), Path(sys.argv[2])
    out_dir.mkdir(parents=True, exist_ok=True)
    claims = base.read(HERE / "claims_v0.jsonl")
    status = {r["id"]: r["status"] for r in base.read(HERE / "crosscheck_qwen25_14b.jsonl")}
    with open(HERE / "development_ids.txt", encoding="utf-8") as src:
        dev = {line.split("\t")[0] for line in src if not line.startswith("#")}
    questions = {q["id"]: q for q in base.read(source)}
    held = [c for c in claims if c["id"] not in dev and status[c["id"]] == "agree"]
    kept = [c for c in held if not flagged(c, questions[c["id"]])]
    random.Random(SEED).shuffle(kept)
    items, key = [], []
    for n, c in enumerate(kept, 1):
        columns, data = base.raw_table(questions[c["id"]])
        item_id = f"S{n:03d}"
        items.append({"id": item_id, "question": c["question"], "gold": c["gold"], "claim_true": c["claim_true"],
                      "claim_false": c.get("claim_false", ""), "columns": [str(x) for x in columns],
                      "rows": [[str(x) for x in r] for r in data]})
        key.append({"item": item_id, "question_id": c["id"], "has_false_claim": "claim_false" in c})
    page = PAGE.replace("__ITEMS__", json.dumps(items, ensure_ascii=False).replace("</", "<\\/"))
    page = page.replace("__REASONS__", json.dumps(REASONS))
    (out_dir / "screen_form.html").write_text(page, encoding="utf-8")
    (out_dir / "screen_key.json").write_text(json.dumps(key, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"held_out_agree": len(held), "filtered_out": len(held) - len(kept), "items": len(items),
                      "with_false_claim": sum(k["has_false_claim"] for k in key), "seed": SEED}))


if __name__ == "__main__":
    main()
