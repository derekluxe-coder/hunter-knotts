import json,re,collections
P=json.load(open('record/persons_joined.json',encoding='utf-8'))
byid={p['id']:p for p in P}
G=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
recs=[];cur=None
for i,l in enumerate(G):
    m=re.match(r'^0 (?:@([^@]+)@ )?(\w+)$',l)
    if m: cur={'x':m.group(1),'t':m.group(2),'ln':i+1,'L':[]}; recs.append(cur)
    elif cur is not None: cur['L'].append((i+1,l))
F={r['x']:{'h':[re.match(r'1 HUSB @([^@]+)@',l).group(1) for _,l in r['L'] if l.startswith('1 HUSB')],
           'w':[re.match(r'1 WIFE @([^@]+)@',l).group(1) for _,l in r['L'] if l.startswith('1 WIFE')],
           'c':[re.match(r'1 CHIL @([^@]+)@',l).group(1) for _,l in r['L'] if l.startswith('1 CHIL')],
           'ln':r['ln']} for r in recs if r['t']=='FAM'}
def yr(p,k):
    f=p.get(k)
    if not f or not f.get('date'): return None
    m=re.match(r'(\d{4})',f['date']); return int(m.group(1)) if m else None
bad=[]
for x,f in F.items():
    for par in f['h']+f['w']:
        pb=yr(byid[par],'birth'); pd=yr(byid[par],'death')
        for c in f['c']:
            cb=yr(byid[c],'birth')
            if pb and cb:
                if pb>=cb: bad.append(('parent born >= child',x,f['ln'],par,byid[par]['name'],pb,c,byid[c]['name'],cb))
                elif cb-pb<14: bad.append(('parent under 14 at birth',x,f['ln'],par,byid[par]['name'],pb,c,byid[c]['name'],cb))
                elif cb-pb>60: bad.append(('parent over 60 at birth',x,f['ln'],par,byid[par]['name'],pb,c,byid[c]['name'],cb))
            if pd and cb and cb>pd+1 and par in f['h']:
                bad.append(('father died >1y before child born',x,f['ln'],par,byid[par]['name'],pd,c,byid[c]['name'],cb))
            if pd and cb and cb>pd and par in f['w']:
                bad.append(('mother died before child born',x,f['ln'],par,byid[par]['name'],pd,c,byid[c]['name'],cb))
for b in bad: print(b)
print('generation anomalies:',len(bad))
print('\npersons with a BIRT year in ged:',sum(1 for p in P if yr(p,'birth')))
print('families where both parents and >=1 child have a birth year:',
      sum(1 for x,f in F.items() if (f['h'] or f['w']) and any(yr(byid[c],'birth') for c in f['c']) and any(yr(byid[q],'birth') for q in f['h']+f['w'])))
# ahn generation depth vs birth year monotonic
import math
print('\n== ahn generation vs birth year ==')
rows=[(p['ahn'][0],len(bin(p['ahn'][0]))-2,yr(p,'birth'),p['id'],p['name']) for p in P if p['ahn'] and yr(p,'birth')]
bygen=collections.defaultdict(list)
for a,g,y,i,n in rows: bygen[g].append((y,i,n))
for g in sorted(bygen): print(' gen',g,'n',len(bygen[g]),'years',min(x[0] for x in bygen[g]),'-',max(x[0] for x in bygen[g]))
