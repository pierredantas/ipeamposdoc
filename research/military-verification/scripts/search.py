import json, re, sys, time, urllib.parse, urllib.request
from datetime import date
from pathlib import Path
from xml.etree import ElementTree as ET

LLM = ['language model', 'language models', 'LLM', 'LLMs', 'generative AI']
MIL = ['military', 'warfare', 'battlefield', 'wargame', 'wargaming', 'combat', 'command and control', 'armed forces']
PLAN = ['planning', 'course of action', 'courses of action', 'operation order', 'operations order',
        'operation plan', 'operational plan', 'operational plans', 'mission plan', 'mission plans', 'battle plan',
        'plan generation', 'task allocation', 'kill chain', "commander's intent", 'decision-making process']
OUT = Path(__file__).resolve().parent.parent / 'exports'
NS = {'a': 'http://www.w3.org/2005/Atom', 'o': 'http://a9.com/-/spec/opensearch/1.1/'}

def q(t):
    return f'"{t}"' if re.search(r"[ '-]", t) else t

def get(url):
    for wait in (0, 10, 30, 90):
        time.sleep(wait)
        try:
            req = urllib.request.Request(url, headers={'User-Agent': 'literature-search/1.0'})
            return urllib.request.urlopen(req, timeout=90).read()
        except OSError as e:
            err = e
    sys.exit(f'failed: {err}: {url}')

def openalex():
    query = ' AND '.join('(' + ' OR '.join(map(q, b)) + ')' for b in (LLM, MIL, PLAN))
    cursor, page, n = '*', 0, 0
    while cursor:
        url = 'https://api.openalex.org/works?' + urllib.parse.urlencode({
            'filter': f'title_and_abstract.search:{query},from_publication_date:2022-01-01',
            'per-page': 200, 'cursor': cursor})
        raw = get(url)
        d = json.loads(raw)
        if not d['results']:
            break
        (OUT / f'openalex_{date.today()}_p{page}.json').write_bytes(raw)
        n += len(d['results'])
        cursor, page = d['meta']['next_cursor'], page + 1
    (OUT / f'openalex_{date.today()}_query.txt').write_text(query + '\n')
    print('openalex', n, 'of', d['meta']['count'])

def arxiv():
    blocks = ['(' + ' OR '.join(f'{f}:{q(t)}' for t in b for f in ('ti', 'abs')) + ')' for b in (LLM, MIL, PLAN)]
    query = ' AND '.join(blocks) + ' AND submittedDate:[202201010000 TO 202612312359]'
    start, page, total = 0, 0, 1
    while start < total:
        raw = get('http://export.arxiv.org/api/query?' + urllib.parse.urlencode(
            {'search_query': query, 'start': start, 'max_results': 200, 'sortBy': 'submittedDate'}))
        x = ET.fromstring(raw)
        total = int(x.findtext('o:totalResults', namespaces=NS))
        got = len(x.findall('a:entry', NS))
        if not got:
            break
        (OUT / f'arxiv_{date.today()}_p{page}.xml').write_bytes(raw)
        start, page = start + got, page + 1
        time.sleep(3)
    (OUT / f'arxiv_{date.today()}_query.txt').write_text(query + '\n')
    print('arxiv', start, 'of', total)

openalex()
arxiv()
