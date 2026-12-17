"""Build the G2 calibration form: 20 random papers plus 10 that report coverage and false acceptance.

Usage from this folder: python3 -I build_calibration.py
Writes calibration/sample.json (ids, seed) and calibration/form.html. The form saves marks in the browser and
exports calibration/marks.json through its Download button.
"""
import csv
import glob
import html
import json
import random
import re
from pathlib import Path

SEED = 20261217
FIELDS = ["coverage", "false_acceptance", "informativeness", "cost", "fact_base", "solver", "guarantee", "verdicts"]
HELP = {
    "coverage": "share of inputs the method answers or decides on (answer, abstention, or refusal rate)",
    "false_acceptance": "error among accepted or answered outputs, or over-refusal",
    "informativeness": "loss of useful content caused by abstaining or filtering",
    "cost": "tokens, calls, latency, or GPU time of the method",
    "fact_base": "what the method checks claims against",
    "solver": "an SMT, SAT, prover, or constraint solver the method runs",
    "guarantee": "kind of guarantee the paper claims",
    "verdicts": "labels about truth status or whether to answer",
}


def titles():
    out = {}
    for row in csv.DictReader(open("../../../slr/records.csv", encoding="utf-8")):
        out.setdefault(row["id"], row)
    return out


def context(text, quote, width=220):
    flat = re.sub(r"\s+", " ", text)
    norm = lambda s: re.sub(r"[^a-z0-9]+", " ", s.lower()).strip()
    words = quote.split()
    for n in (len(words), 6, 4, 3):
        probe = " ".join(words[:n])
        pos = flat.lower().find(probe.lower())
        if pos >= 0:
            return flat[max(0, pos - width): pos + len(quote) + width]
    return quote


def load():
    rows = []
    for path in sorted(glob.glob("out/*.json")):
        res = json.load(open(path))
        rows.append(res)
    return rows


def pick(rows):
    rng = random.Random(SEED)
    rand = rng.sample(rows, 20)
    chosen = {r["id"] for r in rand}
    has = lambda r, k: any(c.get(k) for c in r["chunks"])
    pool = [r for r in rows if r["id"] not in chosen and (r["stage_a"] or {}).get("system_type") == "method"
            and (r["stage_a"] or {}).get("abstains_or_certifies") and has(r, "coverage") and has(r, "false_acceptance")]
    return [(r, "random") for r in rand] + [(r, "targeted") for r in rng.sample(pool, 10)]


def items(res, text):
    seen, out = set(), {}
    for chunk in res["chunks"]:
        for key in FIELDS:
            for item in chunk.get(key, []):
                sig = (key, str(item["value"]).lower())
                if sig in seen or len(out.setdefault(key, [])) >= 3:
                    continue
                seen.add(sig)
                out[key].append((item["value"], context(text, item["quote"])))
    return out


def card(n, res, kind, rec):
    text = Path(f"fulltext/{res['id']}.txt").read_text(errors="ignore")
    a = res["stage_a"] or {}
    head = html.escape(re.sub(r"\s+", " ", text[:700]))
    parts = [f'<section data-id="{res["id"]}"><h3>{n}. {res["id"]} <small>({kind}, {rec.get("year", "?")})</small></h3>',
             f'<p><b>{html.escape(rec.get("title", ""))}</b></p><details><summary>start of the paper</summary><p>{head}</p></details>',
             f'<div class="f" data-field="stage_a"><b>Stage A:</b> type={html.escape(str(a.get("system_type")))}, '
             f'abstains or certifies = <b>{a.get("abstains_or_certifies")}</b><br><i>{html.escape(str(a.get("quote", "")))}</i>{radios("stage_a", False)}</div>']
    if a.get("abstains_or_certifies"):
        found = items(res, text)
        for key in FIELDS:
            if key not in found:
                continue
            lines = "".join(f'<li><b>{html.escape(str(v))}</b><br><small>{html.escape(c)}</small></li>' for v, c in found[key])
            parts.append(f'<div class="f" data-field="{key}"><b>{key}</b> <small>{HELP[key]}</small><ul>{lines}</ul>{radios(key, True)}</div>')
    parts.append('<label>Note <input class="note" size="70"></label></section>')
    return "\n".join(parts)


def radios(key, extracted):
    opts = [("ok", "correct"), ("wrong", "wrong"), ("partial", "some right, some wrong")] if extracted else [("ok", "correct"), ("wrong", "wrong")]
    return "<div class='r'>" + "".join(f'<label><input type="radio" name="{{ID}}-{key}" value="{v}"> {t}</label> ' for v, t in opts) + "</div>"


def main():
    rows, recs = load(), titles()
    sample = pick(rows)
    Path("calibration/sample.json").write_text(json.dumps({"seed": SEED, "random": [r["id"] for r, k in sample if k == "random"],
                                                           "targeted": [r["id"] for r, k in sample if k == "targeted"]}, indent=1))
    cards = []
    for n, (res, kind) in enumerate(sample, 1):
        cards.append(card(n, res, kind, recs.get(res["id"], {})).replace("{ID}", res["id"]))
    page = f"""<!doctype html><meta charset="utf-8"><title>G2 calibration</title>
<style>body{{font:14px system-ui;margin:2em auto;max-width:980px}}section{{border:1px solid #bbb;padding:1em;margin:1.5em 0}}
.f{{margin:.8em 0;padding:.5em;background:#f6f6f6}}small{{color:#555}}.r label{{margin-right:1em}}li{{margin:.4em 0}}</style>
<h2>G2 calibration: 30 papers</h2>
<p>For each field, mark <b>correct</b> when the quote shows the paper's <i>own method</i> reporting it. Mark <b>wrong</b> when the quote is about something else
(other work, a different metric, span coverage, detector false positives). For stage A, mark whether "abstains or certifies" is right for the paper.
Marks save in this browser. <span id="n"></span> <button id="dl">Download marks.json</button></p>
{chr(10).join(cards)}
<script>
const KEY='g2_calibration';const state=JSON.parse(localStorage.getItem(KEY)||'{{}}');
document.querySelectorAll('section').forEach(s=>{{const id=s.dataset.id;state[id]=state[id]||{{}};
 s.querySelectorAll('input[type=radio]').forEach(r=>{{const f=r.name.slice(id.length+1);if(state[id][f]===r.value)r.checked=true;
  r.onchange=()=>{{state[id][f]=r.value;save()}}}});
 const nt=s.querySelector('.note');nt.value=state[id].note||'';nt.oninput=()=>{{state[id].note=nt.value;save()}}}});
function count(){{let d=0;document.querySelectorAll('section').forEach(s=>{{const fs=[...s.querySelectorAll('.f')];if(fs.every(f=>f.querySelector('input:checked')))d++}});return d}}
function save(){{localStorage.setItem(KEY,JSON.stringify(state));document.getElementById('n').textContent=count()+' of 30 papers fully marked'}}
document.getElementById('dl').onclick=()=>{{const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([JSON.stringify(state,null,1)],{{type:'application/json'}}));a.download='marks.json';a.click()}};save();
</script>"""
    Path("calibration/form.html").write_text(page, encoding="utf-8")
    print(len(sample), "papers;", sum(1 for _, k in sample if k == "targeted"), "targeted")


if __name__ == "__main__":
    main()
