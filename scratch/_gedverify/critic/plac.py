import json,re
lines=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
pjm={p['id']:p for p in pj}

# parse INDI -> fact -> place from ged
cur=None;tag=None;got={}
for i,l in enumerate(lines,1):
    m=re.match(r'^0 @(P\d+)@ INDI$',l)
    if m: cur=m.group(1);tag=None;continue
    if l.startswith('0 '): cur=None;tag=None;continue
    if cur and re.match(r'^1 (BIRT|DEAT|BURI)$',l): tag=l[2:];continue
    if cur and l.startswith('1 '): tag=None;continue
    if cur and tag and l.startswith('2 PLAC '):
        got[(cur,tag)]=(i,l[7:])

print('PLAC lines parsed from ged:',len(got))
mis=[];missing=[];extra=[]
for p in pj:
    for tg,key in (('BIRT','birth'),('DEAT','death'),('BURI','burial')):
        f=p.get(key)
        rp=(f or {}).get('place') if isinstance(f,dict) else None
        g=got.get((p['id'],tg))
        if rp and g is None and not p.get('living'):
            missing.append((p['id'],tg,rp))
        if rp and g and g[1]!=rp:
            mis.append((p['id'],tg,g[0],g[1],rp))
        if (not rp) and g:
            extra.append((p['id'],tg,g))
print('\nPLAC value mismatches (ged vs record):',len(mis))
for m in mis[:20]: print('   ',m)
print('\nrecord has place but ged emits none:',len(missing))
for m in missing[:20]: print('   ',m[0],m[1],repr(m[2][:70]))
print('\nged has PLAC but record has none:',len(extra))
for m in extra[:10]: print('   ',m)

# non-ascii in record places that are emitted?
na=[(p['id'],k,(p.get(k) or {}).get('place')) for p in pj for k in ('birth','death','burial')
    if isinstance(p.get(k),dict) and (p[k].get('place') or '') and any(ord(c)>127 for c in p[k]['place'])]
print('\nrecord birth/death/burial places containing non-ASCII:',len(na))
for x in na[:10]: print('   ',x)
