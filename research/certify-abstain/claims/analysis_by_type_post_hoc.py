"""Post-hoc, exploratory: arms by question type, table size, channel and kind (not in analysis_plan.md).
Usage: python3 -I analysis_by_type_post_hoc.py TABLEBENCH_JSONL
"""
import json,collections,sys
L=lambda f:[json.loads(l) for l in open(f)]
meta={r["id"]:r for r in L("claims_v0.jsonl")}
tb={}
for l in open(sys.argv[1]):
    q=json.loads(l)
    if q["id"] in meta: tb[q["id"]]=len(q["table"]["data"])
T=[r for r in L("main_T_run.jsonl")+L("s0r_T_run.jsonl") if r["condition"]=="C0"]
H=L("main_seth_run.jsonl")+L("s0r_seth_run.jsonl")
O=L("main_outside_run.jsonl")+L("s0r_outside_run.jsonl")
ARMS=["S0","S1","S2","S3","S4","S4p","S0r"]
def table(title,groups):
    print(f"\n## {title}")
    print("| group | claims true/false | "+" | ".join(f"{a} R / CW" for a in ARMS)+" | S4 decided | S0r truncated |")
    print("|---|---|"+"---|"*(len(ARMS)+2))
    for name,rows in sorted(groups.items()):
        by=collections.defaultdict(dict)
        for r in rows: by[r["key"]][r["arm"]]=r
        ks=list(by)
        t=[k for k in ks if by[k]["S0"]["g"]=="true"]; f=[k for k in ks if by[k]["S0"]["g"]!="true"]
        cells=[]
        for a in ARMS:
            R=sum(by[k][a]["verdict"]=="supported" for k in t); C=sum(by[k][a]["verdict"]=="supported" for k in f)
            cells.append(f"{R}/{len(t)} , {C}/{len(f)}")
        dec=sum(by[k]["S4"]["verdict"]!="undetermined" for k in ks)
        tr=sum((by[k]["S0r"].get("arm_kind") or by[k]["S0r"]["kind"])=="truncated" for k in ks)
        print(f"| {name} | {len(t)}/{len(f)} | "+" | ".join(cells)+f" | {dec}/{len(ks)} | {tr}/{len(ks)} |")
def key(r): return r.get("claim_id") or r["id"]+"|"+r["claim"]
for r in T+H+O: r["key"]=key(r)
g=collections.defaultdict(list)
for r in T: g[meta[r["id"]]["qtype"]].append(r)
table("set T by question type (cells: certified true claims / true claims , certified non-true / non-true)",g)
g=collections.defaultdict(list)
for r in T: g[meta[r["id"]]["qtype"]+" / "+meta[r["id"]]["qsubtype"]].append(r)
table("set T by question subtype",g)
g=collections.defaultdict(list)
for r in T:
    n=tb[r["id"]]; g["rows "+("<=10" if n<=10 else "11-20" if n<=20 else ">20")].append(r)
table("set T by table size",g)
g=collections.defaultdict(list)
for r in H: g["set H "+next(x for x in L("set_h_v0.jsonl") if x["id"]==r["claim_id"])["channel"] if False else "set H "+r.get("channel","?")].append(r)
table("set H by channel",g)
g=collections.defaultdict(list)
for r in O: g["outside "+r["kind"] if r["arm"]!="S0r" else "outside "+r["kind"]].append(r)
table("outside-schema by kind",g)
# S0r truncation and wrong by size for set H
