"""Pull backward and forward citations of the four seed surveys from OpenAlex into exports/ (item 6 of the protocol).

Run from slr/: python3 scripts/cite_pull.py
Writes exports/openalex_<date>_<seed>_{backward,forward}.txt, one JSON work per line, saved as .txt, and prints counts.
OpenAlex data is CC0. No account or contact detail is sent.
"""
import json
import sys
import time
import urllib.parse
import urllib.request
from datetime import date

API = "https://api.openalex.org/works"
SELECT = "id,doi,title,publication_year,language,type,abstract_inverted_index,authorships,primary_location,referenced_works"
SEEDS = {
    "ji2023": "10.1145/3571730",
    "huang2025": "10.1145/3703155",
    "alansari2026": "10.1016/j.cosrev.2026.100970",
    "li2026": "10.1109/tcss.2026.3661295",
    "alansari_arxiv": "10.48550/arxiv.2510.06265",
    "li_arxiv": "10.48550/arxiv.2507.02870",
}
TODAY = date.today().isoformat()


def get(url):
    for attempt in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "slr-citation-search"}), timeout=60) as r:
                return json.load(r)
        except Exception as e:
            time.sleep(2 * (attempt + 1))
    raise RuntimeError(url)


def pages(filter_):
    page = 1
    while True:
        d = get(f"{API}?filter={filter_}&select={SELECT}&per-page=200&page={page}")
        yield from d["results"]
        if len(d["results"]) < 200:
            return
        page += 1
        time.sleep(0.2)


def main():
    for name, doi in SEEDS.items():
        w = get(f"{API}/doi:{doi}?select=id,title,publication_year,cited_by_count,referenced_works")
        if "id" not in w:
            print(name, "not found")
            continue
        wid = w["id"].rsplit("/", 1)[1]
        refs = [r.rsplit("/", 1)[1] for r in w.get("referenced_works", [])]
        back = []
        for k in range(0, len(refs), 50):
            back += list(pages("openalex:" + "|".join(refs[k:k + 50])))
        with open(f"exports/openalex_{TODAY}_{name}_backward.txt", "w", encoding="utf-8") as f:
            for x in back:
                f.write(json.dumps(x, ensure_ascii=False) + "\n")
        fwd = [x for y in range(2018, date.today().year + 2) for x in pages(f"cites:{wid},publication_year:{y}")]
        with open(f"exports/openalex_{TODAY}_{name}_forward.txt", "w", encoding="utf-8") as f:
            for x in fwd:
                f.write(json.dumps(x, ensure_ascii=False) + "\n")
        print(name, wid, w["title"][:50], "refs", len(refs), "backward", len(back), "forward", len(fwd), flush=True)


if __name__ == "__main__":
    main()
