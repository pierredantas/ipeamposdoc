"""Targeted search: language model, military, and a formal method term. Saves raw responses to exports/formal_*."""
import json, sys, time, urllib.parse
from datetime import date
from xml.etree import ElementTree as ET
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent))
import importlib.util
src = (__import__('pathlib').Path(__file__).resolve().parent / 'search.py').read_text().split('\nopenalex()')[0]
exec(src)

FORMAL = ['temporal logic', 'LTL', 'signal temporal logic', 'formal verification', 'model checking', 'model checker',
          'PDDL', 'theorem prover', 'SMT', 'formal specification', 'runtime verification', 'runtime monitoring',
          'formal methods', 'constraint solver', 'formally verified']
MIL2 = MIL + ['military', 'defense', 'defence', 'unmanned aerial', 'UAV', 'tactical', 'mission planning']

def run():
    query = ' AND '.join('(' + ' OR '.join(map(q, b)) + ')' for b in (LLM, MIL2, FORMAL))
    page, n, total = 1, 0, 1
    while n < total:
        raw = get('https://api.openalex.org/works?' + urllib.parse.urlencode({
            'filter': f'title_and_abstract.search:{query},from_publication_date:2022-01-01',
            'per-page': 200, 'page': page}))
        d = json.loads(raw); total = d['meta']['count']
        if not d['results']: break
        (OUT / f'formal_openalex_{date.today()}_p{page}.json').write_bytes(raw)
        n, page = n + len(d['results']), page + 1
    (OUT / f'formal_openalex_{date.today()}_query.txt').write_text(query + '\n')
    print('openalex', n, 'of', total)
    blocks = ['(' + ' OR '.join(f'{f}:{q(t)}' for t in b for f in ('ti', 'abs')) + ')' for b in (LLM, MIL2, FORMAL)]
    aq = ' AND '.join(blocks) + ' AND submittedDate:[202201010000 TO 202612312359]'
    start, page, total = 0, 0, 1
    while start < total:
        raw = get('http://export.arxiv.org/api/query?' + urllib.parse.urlencode(
            {'search_query': aq, 'start': start, 'max_results': 200, 'sortBy': 'submittedDate'}))
        x = ET.fromstring(raw); total = int(x.findtext('o:totalResults', namespaces=NS))
        got = len(x.findall('a:entry', NS))
        if not got: break
        (OUT / f'formal_arxiv_{date.today()}_p{page}.xml').write_bytes(raw)
        start, page = start + got, page + 1; time.sleep(3)
    (OUT / f'formal_arxiv_{date.today()}_query.txt').write_text(aq + '\n')
    print('arxiv', start, 'of', total)
run()
