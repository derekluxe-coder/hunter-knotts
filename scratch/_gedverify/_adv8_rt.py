import json, re, sys, io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
g = open('scratch/_gedverify/_audited_59bd9eb.ged', encoding='utf-8').read()
lines = g.split('\n')
# map xref -> NAME line
cur=None; ged={}
for i,ln in enumerate(lines,1):
    m=re.match(r'^0 @(I\d+)@ INDI',ln)
    if m: cur=m.group(1); continue
    if cur and ln.startswith('1 NAME '): ged.setdefault(cur,(i,ln[7:]))
idmap=json.load(open('record/idmap.json',encoding='utf-8'))
print('idmap keys sample:', list(idmap)[:3] if isinstance(idmap,dict) else type(idmap))
pj={r['id']:r for r in json.load(open('record/persons_joined.json',encoding='utf-8'))}
ids=['P0021','P0035','P0050','P0057','P0079','P0082','P0083','P0148','P0181','P0182','P0191']
# find ged NAME by matching flattened text
print('\n--- ROUND TRIP: does (given + " " + surname) == persons_joined name exactly? ---')
ok=0
for i,ln in enumerate(lines,1):
    m=re.match(r'^1 NAME (.*?) /([^/]*)/\s*$', ln)
    if not m: continue
    flat=(m.group(1).strip()+' '+m.group(2)).strip()
    for pid in ids:
        if pj[pid]['name']==flat:
            print(f'  L{i} {pid}  EXACT MATCH  {flat!r}'); ok+=1
print('  exact round-trip matches:', ok, '/', len(ids))
