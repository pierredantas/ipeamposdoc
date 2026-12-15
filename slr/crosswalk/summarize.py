import json,collections,sys
d=json.load(open(sys.argv[1]))
print('body chars',d['chars_body'],'| chunks',len(d['chunks']),'| failed',sum(not c['ok'] for c in d['chunks']))
a=d['stage_a']; print('Stage A:',json.dumps({k:a.get(k) for k in ('design','n_included','scope')}) if a else None)
for k in ('tasks','metrics','model_families'):
    cnt=collections.Counter(); q={}; g={}; dropped=0; kept=0
    for c in d['chunks']:
        dropped+=c.get(k+'_dropped',0)
        for it in c.get(k,[]):
            v=it['value']; cnt[v]+=1; kept+=1; q.setdefault(v,it['quote']); g.setdefault(v,it.get('group',''))
    print(f'\n## {k} kept {kept} dropped {dropped}')
    for v,n in cnt.most_common(30): print(f'  {n:2d} {v} {("["+g[v]+"]") if g[v] else ""} | {q[v][:80]}')
ns=[c.get('n_included') for c in d['chunks'] if c.get('n_included')]
print('\nn_included by chunk:',ns)
