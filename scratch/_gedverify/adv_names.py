import json, io, re
g = io.open('record/hunter-knotts.ged', encoding='utf-8').read().split('\n')
P = json.load(io.open('record/persons_joined.json', encoding='utf-8'))
d = {r['id']: r for r in P}

SUFFIX = {'jr','jr.','sr','sr.','ii','iii','iv','v','vi','2nd','3rd'}
cur=None; rows=[]
for i,l in enumerate(g,1):
    m=re.match(r'^0 @(P\d+)@ INDI$', l)
    if m: cur=m.group(1); continue
    if cur and l.startswith('1 NAME '):
        val=l[7:]
        sm=re.search(r'/([^/]*)/', val)
        surn=sm.group(1) if sm else None
        rows.append((cur,i,val,surn)); cur=None

print('NAME lines parsed:', len(rows))
bad=[r for r in rows if r[3] and r[3].strip().lower() in SUFFIX]
print('--- surname slot is a generational suffix ---')
for pid,i,val,surn in bad:
    print(f'  L{i} {pid} ged={val!r} surname={surn!r} json={d[pid]["name"]!r}')
print('count =', len(bad))

# round-trip fidelity: does "given /surn/" reconstruct the JSON name?
print('--- round-trip mismatches (whole file) ---')
mism=0
for pid,i,val,surn in rows:
    if d[pid].get('living'): continue
    recon = val.replace('/','')
    recon = ' '.join(recon.split())
    if recon != ' '.join(d[pid]['name'].split()):
        print(f'  L{i} {pid} recon={recon!r} json={d[pid]["name"]!r}'); mism+=1
print('round-trip mismatches =', mism)
