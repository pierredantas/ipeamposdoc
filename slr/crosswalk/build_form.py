import csv, json, sys

SRC = sys.argv[1] if len(sys.argv) > 1 else "calibration_sheet.csv"
DST = sys.argv[2] if len(sys.argv) > 2 else "calibration_form.html"

rows = list(csv.DictReader(open(SRC, encoding="utf-8")))
data = json.dumps(rows, ensure_ascii=False).replace("</", "<\\/")

TEMPLATE = r"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<title>Conferência de calibração</title>
<style>
body{font:15px/1.45 system-ui,sans-serif;margin:0;background:#f4f5f7;color:#1c1e21}
header{position:sticky;top:0;background:#fff;border-bottom:1px solid #d5d8dc;padding:10px 20px;z-index:5}
header .bar{display:flex;gap:14px;align-items:center;flex-wrap:wrap}
progress{width:220px;height:14px}
button,select{font:inherit;padding:5px 12px;border:1px solid #aab;border-radius:5px;background:#fff;cursor:pointer}
button.primary{background:#1d4ed8;color:#fff;border-color:#1d4ed8}
main{max-width:960px;margin:0 auto;padding:16px 20px 80px}
h2{margin:28px 0 6px;font-size:18px}
.stats{font-size:13px;color:#555;margin:0 0 8px}
.card{background:#fff;border:1px solid #d5d8dc;border-left:6px solid #c4c7cc;border-radius:6px;padding:10px 14px;margin:8px 0}
.card.y{border-left-color:#16a34a}.card.n{border-left-color:#dc2626}.card.q{border-left-color:#d97706}
.card.focus{outline:2px solid #1d4ed8}
.top{display:flex;gap:10px;align-items:baseline;flex-wrap:wrap}
.field{font-size:12px;text-transform:uppercase;letter-spacing:.04em;color:#555;background:#eceef1;border-radius:4px;padding:1px 7px}
.value{font-weight:600;font-size:16px}
.meta{font-size:13px;color:#555}
.quote{margin:6px 0;padding:6px 10px;background:#f7f8fa;border-left:3px solid #c4c7cc;font-size:13.5px;color:#333}
.none{font-style:italic;color:#777}
.act{display:flex;gap:8px;align-items:center;margin-top:6px}
.act button.on-y{background:#16a34a;color:#fff;border-color:#16a34a}
.act button.on-n{background:#dc2626;color:#fff;border-color:#dc2626}
.act button.on-q{background:#d97706;color:#fff;border-color:#d97706}
.act input{flex:1;font:inherit;padding:4px 8px;border:1px solid #c4c7cc;border-radius:5px}
.sum{background:#fff;border:1px solid #d5d8dc;border-radius:6px;padding:10px 14px;margin-top:20px}
table{border-collapse:collapse}td,th{padding:3px 12px;text-align:left;border-bottom:1px solid #eee}
kbd{background:#eceef1;border:1px solid #c4c7cc;border-radius:3px;padding:0 5px;font-size:12px}
</style></head><body>
<header><div class="bar">
<strong>Conferência de calibração</strong>
<progress id="prog" max="1" value="0"></progress><span id="count"></span>
<label>Campo <select id="ffield"><option value="">todos</option></select></label>
<label>Mostrar <select id="fstate"><option value="">todas</option><option value="open">sem resposta</option><option value="n">incorretas</option><option value="q">dúvidas</option></select></label>
<button class="primary" id="export">Baixar CSV</button>
<button id="reset">Limpar</button>
</div>
<div class="meta" style="margin-top:4px">Teclas na linha em foco: <kbd>y</kbd> correto, <kbd>n</kbd> incorreto, <kbd>?</kbd> dúvida, <kbd>↑</kbd><kbd>↓</kbd> navega, <kbd>0</kbd> limpa. Salva sozinho no navegador.</div>
</header>
<main id="main"></main>
<script>
const ROWS = __DATA__;
const KEY = "calib_v1";
let st = JSON.parse(localStorage.getItem(KEY) || "{}");
ROWS.forEach((r,i)=>{ if(!(i in st) && (r["correct (y/n)"]||"").trim()) st[i]={a:r["correct (y/n)"].trim(),note:""}; });
let focus = 0;
const save = ()=>localStorage.setItem(KEY, JSON.stringify(st));
const ans = i => (st[i]||{}).a || "";
const el = (t,c,x)=>{const e=document.createElement(t); if(c)e.className=c; if(x!==undefined)e.textContent=x; return e;};

const fields=[...new Set(ROWS.map(r=>r.field))];
const ff=document.getElementById("ffield");
fields.forEach(f=>{const o=document.createElement("option");o.value=f;o.textContent=f;ff.appendChild(o);});

function visible(i){
  const r=ROWS[i], fs=document.getElementById("fstate").value, f=ff.value;
  if(f && r.field!==f) return false;
  if(fs==="open") return !ans(i);
  if(fs==="n") return ans(i)==="n";
  if(fs==="q") return ans(i)==="?";
  return true;
}
function set(i,a){ st[i]=Object.assign(st[i]||{note:""},{a}); if(!a) delete st[i].a; save(); render(); }
function render(){
  const main=document.getElementById("main"); main.textContent="";
  let last=null, done=0;
  ROWS.forEach((r,i)=>{ if(ans(i)) done++; });
  document.getElementById("prog").value=done/ROWS.length;
  document.getElementById("count").textContent=done+" de "+ROWS.length;
  ROWS.forEach((r,i)=>{
    if(!visible(i)) return;
    if(r.paper!==last){ last=r.paper; main.appendChild(el("h2",null,r.paper));
      const rs=ROWS.map((x,j)=>[x,j]).filter(([x])=>x.paper===r.paper);
      main.appendChild(el("div","stats",rs.filter(([,j])=>ans(j)).length+" de "+rs.length+" respondidas")); }
    const a=ans(i), c=el("div","card "+(a==="y"?"y":a==="n"?"n":a==="?"?"q":"")+(i===focus?" focus":""));
    c.id="c"+i; c.onclick=()=>{focus=i;render();};
    const top=el("div","top"); top.append(el("span","field",r.field), el("span","value",r.value));
    const meta=[r.group&&"grupo: "+r.group, r.chunks&&"blocos: "+r.chunks].filter(Boolean).join("  |  ");
    if(meta) top.append(el("span","meta",meta));
    c.appendChild(top);
    c.appendChild(r.quote? el("div","quote","“"+r.quote+"”") : el("div","quote none","sem citação (campo do resumo ou do abstract)"));
    const act=el("div","act");
    [["y","Correto","on-y"],["n","Incorreto","on-n"],["?","Dúvida","on-q"]].forEach(([k,t,cl])=>{
      const b=el("button",a===k?cl:"",t); b.onclick=e=>{e.stopPropagation();set(i,a===k?"":k);}; act.appendChild(b);});
    const inp=el("input"); inp.placeholder="nota (opcional, por exemplo o valor certo)"; inp.value=(st[i]||{}).note||"";
    inp.onclick=e=>e.stopPropagation(); inp.onkeydown=e=>e.stopPropagation();
    inp.onchange=()=>{st[i]=Object.assign(st[i]||{},{note:inp.value});save();};
    act.appendChild(inp); c.appendChild(act); main.appendChild(c);
  });
  main.appendChild(summary());
}
function summary(){
  const box=el("div","sum"); box.appendChild(el("strong",null,"Precisão por campo (só linhas respondidas, dúvidas fora)"));
  const t=document.createElement("table"); t.innerHTML="<tr><th>campo</th><th>corretas</th><th>incorretas</th><th>precisão</th></tr>";
  fields.forEach(f=>{
    let y=0,n=0; ROWS.forEach((r,i)=>{ if(r.field!==f) return; if(ans(i)==="y")y++; if(ans(i)==="n")n++; });
    const p=y+n? Math.round(100*y/(y+n))+"%":"-";
    const tr=document.createElement("tr"); tr.innerHTML="<td>"+f+"</td><td>"+y+"</td><td>"+n+"</td><td>"+p+"</td>"; t.appendChild(tr);
  });
  box.appendChild(t); return box;
}
function csvCell(s){ s=String(s==null?"":s); return /[",\n]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s; }
document.getElementById("export").onclick=()=>{
  const cols=["paper","field","value","chunks","group","quote","correct (y/n)","note"];
  const out=[cols.join(",")];
  ROWS.forEach((r,i)=>{ const a=ans(i); out.push(cols.map(c=>c==="correct (y/n)"?a:c==="note"?((st[i]||{}).note||""):r[c]).map(csvCell).join(",")); });
  const b=new Blob([out.join("\n")+"\n"],{type:"text/csv"}), u=URL.createObjectURL(b), a=document.createElement("a");
  a.href=u; a.download="calibration_sheet_filled.csv"; a.click(); URL.revokeObjectURL(u);
};
document.getElementById("reset").onclick=()=>{ if(confirm("Apagar todas as respostas salvas neste navegador?")){st={};save();render();} };
["ffield","fstate"].forEach(id=>document.getElementById(id).onchange=render);
document.addEventListener("keydown",e=>{
  if(e.target.tagName==="INPUT"||e.target.tagName==="SELECT") return;
  const vis=ROWS.map((_,i)=>i).filter(visible); let p=vis.indexOf(focus); if(p<0)p=0;
  const go=d=>{focus=vis[Math.max(0,Math.min(vis.length-1,p+d))];render();document.getElementById("c"+focus)?.scrollIntoView({block:"center"});};
  if(e.key==="y"||e.key==="n"||e.key==="?"){set(focus,e.key);go(1);}
  else if(e.key==="0"){set(focus,"");}
  else if(e.key==="ArrowDown"){e.preventDefault();go(1);}
  else if(e.key==="ArrowUp"){e.preventDefault();go(-1);}
});
render();
</script></body></html>
"""
open(DST, "w", encoding="utf-8").write(TEMPLATE.replace("__DATA__", data))
print(DST, len(rows), "rows")
