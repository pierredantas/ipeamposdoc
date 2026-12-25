"""Merge every file in exports/ and the map's military reports into records.csv, one row per distinct title."""
import csv, json, re
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
A = '{http://www.w3.org/2005/Atom}'
csv.field_size_limit(10**9)

def rows():
    for f in sorted((ROOT / 'exports').glob('arxiv_*.xml')):
        for e in ET.parse(f).getroot().findall(A + 'entry'):
            yield ('arxiv', e.findtext(A + 'title'), e.findtext(A + 'published')[:4],
                   e.findtext('{http://arxiv.org/schemas/atom}doi') or '', e.findtext(A + 'id'), e.findtext(A + 'summary'))
    for f in sorted((ROOT / 'exports').glob('openalex_*.json')):
        for w in json.loads(f.read_text())['results']:
            words = sorted((i, t) for t, at in (w.get('abstract_inverted_index') or {}).items() for i in at)
            yield ('openalex', w.get('title'), str(w.get('publication_year') or ''), w.get('doi') or '', w['id'],
                   ' '.join(t for _, t in words))
    military = {r['id'] for r in csv.DictReader(open(ROOT / 'first_pass.csv'))}
    for r in csv.DictReader(open(ROOT.parent.parent / 'slr' / 'records.csv', encoding='utf-8')):
        if r['id'] in military:
            yield ('map', r['title'], r.get('year', ''), r.get('doi', ''), r['id'], '')

def key(text):
    return re.sub(r'[^a-z0-9]', '', (text or '').lower())

found, by_doi, by_title, counts = [], {}, {}, {}
for source, title, year, doi, ident, abstract in rows():
    counts[source] = counts.get(source, 0) + 1
    doi = re.sub(r'^https?://(dx\.)?doi\.org/', '', doi.strip().lower())
    title = ' '.join((title or '').split())
    r = by_doi.get(doi) or by_title.get(key(title))
    if not r:
        r = {'id': f'M{len(found) + 1:04d}', 'title': title, 'year': year, 'doi': doi, 'sources': [], 'ids': [],
             'abstract': ''}
        found.append(r)
    r['sources'].append(source)
    r['ids'].append(ident)
    r['abstract'] = max(r['abstract'], ' '.join((abstract or '').split()), key=len)
    r['doi'] = r['doi'] or doi
    if doi:
        by_doi[doi] = r
    by_title[key(title)] = r

with open(ROOT / 'records.csv', 'w', newline='', encoding='utf-8') as out:
    w = csv.DictWriter(out, fieldnames=list(found[0]))
    w.writeheader()
    for r in found:
        w.writerow(r | {'sources': '|'.join(sorted(set(r['sources']))), 'ids': '|'.join(r['ids'])})
print(counts, 'distinct', len(found), 'no abstract', sum(not r['abstract'] for r in found))
