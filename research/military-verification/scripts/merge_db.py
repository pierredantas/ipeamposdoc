"""Add the Scopus, IEEE Xplore, and ACM exports to records.csv without changing existing IDs.

Records before 2022 are dropped and listed in exports/out_of_window.txt. A record already present gains the new source."""
import csv, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
csv.field_size_limit(10**9)
key = lambda t: re.sub(r'[^a-z0-9]', '', (t or '').lower())
clean_doi = lambda d: re.sub(r'^https?://(dx\.)?doi\.org/', '', (d or '').strip().lower())
squash = lambda s: ' '.join((s or '').split())

def scopus():
    for r in csv.DictReader(open(ROOT / 'exports/scopus_2026-12-25.csv', encoding='utf-8-sig')):
        yield 'scopus', r['Title'], r['Year'], r['DOI'], r['Link'], r['Abstract']

def ieee():
    for r in csv.DictReader(open(ROOT / 'exports/ieee_2026-12-25.csv', encoding='utf-8-sig')):
        yield 'ieee', r['Document Title'], r['Publication Year'], r['DOI'], r['PDF Link'], r['Abstract']

def acm():
    text = (ROOT / 'exports/acm_2026-12-25.bib').read_text(encoding='utf-8', errors='ignore')
    for e in re.split(r'\n(?=@\w+\{)', text.strip()):
        field = lambda n: (re.search(r'\n' + n + r'\s*=\s*\{(.*?)\},?\n(?=\w+\s*=|\})', e, re.S) or [0, ''])[1]
        yield 'acm', field('title'), field('year'), field('doi'), field('url'), field('abstract')

records = list(csv.DictReader(open(ROOT / 'records.csv', encoding='utf-8')))
by_doi = {r['doi']: r for r in records if r['doi']}
by_title = {key(r['title']): r for r in records}
before, early, counts = len(records), [], {}
for source, title, year, doi, ident, abstract in [*scopus(), *ieee(), *acm()]:
    counts[source] = counts.get(source, 0) + 1
    title, doi = squash(title), clean_doi(doi)
    if year.isdigit() and int(year) < 2022:
        early.append(f'{source}\t{year}\t{title}')
        continue
    r = by_doi.get(doi) or by_title.get(key(title))
    if not r:
        r = {'id': f'M{len(records) + 1:04d}', 'title': title, 'year': year, 'doi': doi, 'sources': '', 'ids': '',
             'abstract': ''}
        records.append(r)
    r['sources'] = '|'.join(sorted(set(filter(None, r['sources'].split('|') + [source]))))
    r['ids'] = '|'.join(filter(None, [r['ids'], ident]))
    r['abstract'] = max(r['abstract'], squash(abstract), key=len)
    r['doi'] = r['doi'] or doi
    if doi:
        by_doi[doi] = r
    by_title[key(title)] = r

with open(ROOT / 'records.csv', 'w', newline='', encoding='utf-8') as out:
    w = csv.DictWriter(out, fieldnames=['id', 'title', 'year', 'doi', 'sources', 'ids', 'abstract'])
    w.writeheader()
    w.writerows(records)
(ROOT / 'exports/out_of_window.txt').write_text('\n'.join(early) + '\n')
print(counts, 'before 2022:', len(early), 'records', before, '->', len(records), 'no abstract among new:',
      sum(not r['abstract'] for r in records[before:]))
