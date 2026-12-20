import json, re, collections
R='record/'
def L(f): return json.load(open(R+f,encoding='utf-8'))

ged=open(R+'hunter-knotts.ged',encoding='utf-8-sig').read().splitlines()
print('GED lines',len(ged))
tagged=[(i+1,l) for i,l in enumerate(ged) if re.match(r'^\s*\d+\s+(@[^@]*@\s+)?NOTE\b',l)]
print('lines whose TAG is NOTE:',len(tagged), tagged[:5])
print('lines containing substring NOTE:',sum('NOTE' in l for l in ged))

pj=L('persons_joined.json'); pp=L('persons.json')
def notecount(persons,label):
    n=0;c=0;who=set()
    for p in persons:
        notes=p.get('notes') or []
        if isinstance(notes,str): notes=[notes]
        for t in notes:
            s=t if isinstance(t,str) else json.dumps(t)
            n+=1;c+=len(s)
        if notes: who.add(id(p))
    print(f'{label}: {n} notes / {c} chars across {len(who)} persons')
    return n,c,len(who)
notecount(pj,'persons_joined notes')
notecount(pp,'persons notes')

cf=L('conflicts.json')
cc=sum(len(x.get('text') or '') for x in cf)
st=collections.Counter(x.get('status') for x in cf)
print('conflicts',len(cf),cc,'chars; status:',dict(st))
OPEN={'open','untriaged','narrowed'}
print('conflicts open/untriaged/narrowed:',sum(1 for x in cf if (x.get('status') or '').lower() in OPEN))

ng=L('negatives.json')
print('negatives',len(ng),sum(len(x.get('text') or '') for x in ng),'chars')
for x in ng[:3]: print('   neg sample:',repr((x.get('text') or '')[:80]))

rd=L('readings.json')
print('readings',len(rd),sum(len(x.get('text_read') or '') for x in rd),'chars text_read')
idn=L('identities.json'); print('identities',len(idn))
pr=L('prose.json')
def blocks(o):
    if isinstance(o,str): return 1
    if isinstance(o,dict): return sum(blocks(v) for v in o.values())
    if isinstance(o,list): return sum(blocks(v) for v in o)
    return 0
print('prose top keys',len(pr),'leaf str blocks',blocks(pr))
