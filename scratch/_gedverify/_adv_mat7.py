import json,re,collections,io
ged=open('record/hunter-knotts.ged',encoding='utf-8-sig').read().splitlines()
src=json.load(open('record/sources.json',encoding='utf-8'))
def nz(r,k):
    v=r.get(k)
    return isinstance(v,str) and v.strip()!=''
for k in ('citation','repository','transcription','caption'):
    print(f'{sum(1 for r in src if nz(r,k))}/{len(src)} sources carry a non-empty "{k}"')
print()
tags=collections.Counter()
for ln in ged:
    p=ln.split(' ',2)
    if len(p)>=2:
        lvl=p[0]
        t=p[1]
        if t.startswith('@'):
            t=p[2].split(' ')[0] if len(p)>2 else t
        tags[(lvl,t)]+=1
for t in ['AUTH','PUBL','REPO','TEXT','ABBR','NOTE','PAGE','QUAY','DATA','TITL','OBJE','FILE','FORM','SOUR']:
    for lvl in '0123':
        c=tags.get((lvl,t),0)
        if c: print(f'"{lvl} {t}" lines in the .ged: {c}')
    tot=sum(v for (l,tt),v in tags.items() if tt==t)
    print(f'   total {t} = {tot}')
