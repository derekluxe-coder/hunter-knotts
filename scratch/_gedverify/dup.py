import json,re,collections
P=json.load(open('record/persons_joined.json',encoding='utf-8'))
byid={p['id']:p for p in P}
G=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
recs=[];cur=None
for i,l in enumerate(G):
    m=re.match(r'^0 (?:@([^@]+)@ )?(\w+)$',l)
    if m: cur={'x':m.group(1),'t':m.group(2),'ln':i+1,'L':[]}; recs.append(cur)
    elif cur is not None: cur['L'].append((i+1,l))
ged_name={}
for r in recs:
    if r['t']=='INDI':
        for ln,l in r['L']:
            if l.startswith('1 NAME'): ged_name[r['x']]=(ln,l)
            break
F={r['x']:{'h':[re.match(r'1 HUSB @([^@]+)@',l).group(1) for _,l in r['L'] if l.startswith('1 HUSB')],
           'w':[re.match(r'1 WIFE @([^@]+)@',l).group(1) for _,l in r['L'] if l.startswith('1 WIFE')],
           'c':[re.match(r'1 CHIL @([^@]+)@',l).group(1) for _,l in r['L'] if l.startswith('1 CHIL')],
           'ln':r['ln']} for r in recs if r['t']=='FAM'}
inF=set()
for x,f in F.items(): inF|=set(f['h']+f['w']+f['c'])
print('== duplicate INDI names in the ged ==')
n=collections.defaultdict(list)
for p in P: n[p['name']].append(p['id'])
for k,v in n.items():
    if len(v)>1:
        print(' ',repr(k))
        for i in v: print('    ',i,'ahn',byid[i]['ahn'],'in-graph' if i in inF else 'ISOLATED','| NAME line',ged_name.get(i))
print('\n== near-duplicate (same surname+given, differing tail) ==')
def key(s): return re.sub(r'[^a-z]','',s.lower())[:18]
k2=collections.defaultdict(list)
for p in P: k2[key(p['name'])].append(p['id'])
for k,v in k2.items():
    if len(v)>1 and len({byid[i]['name'] for i in v})>1:
        print(' ',[ (i,byid[i]['name'],byid[i]['ahn'],'IN' if i in inF else 'ISO') for i in v])
print('\n== P0041 / P0160 / P0155 detail ==')
for i in ('P0041','P0155','P0160','P0161','P0151','P0131'):
    p=byid.get(i)
    if p: print(' ',i,repr(p['name']),'ahn',p['ahn'],'f',p['father_id'],'m',p['mother_id'],'role',p.get('role'),'IN' if i in inF else 'ISO')
