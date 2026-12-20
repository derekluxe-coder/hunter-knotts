import json,re,collections
P=json.load(open('record/persons_joined.json',encoding='utf-8'))
idmap=json.load(open('record/idmap.json',encoding='utf-8'))
byid={p['id']:p for p in P}
G=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')
if G[-1]=='': G=G[:-1]
recs=[];cur=None
for i,l in enumerate(G):
    m=re.match(r'^0 (?:@([^@]+)@ )?(\w+)$',l)
    if m: cur={'xref':m.group(1),'tag':m.group(2),'start':i+1,'lines':[]}; recs.append(cur)
    elif cur is not None: cur['lines'].append((i+1,l))
indi={r['xref']:r for r in recs if r['tag']=='INDI'}
famr={r['xref']:r for r in recs if r['tag']=='FAM'}
def s1(r,tag): return [re.match(r'1 '+tag+r' @([^@]+)@',l).group(1) for ln,l in r['lines'] if re.match(r'1 '+tag+r' @',l)]
F={x:{'husb':s1(r,'HUSB'),'wife':s1(r,'WIFE'),'chil':s1(r,'CHIL')} for x,r in famr.items()}
gfather={};gmother={}
for x,f in F.items():
    for c in f['chil']:
        if f['husb']: gfather[c]=f['husb'][0]
        if f['wife']: gmother[c]=f['wife'][0]

by_ahn={}
for p in P:
    for a in (p['ahn'] or []): by_ahn.setdefault(a,[]).append(p['id'])
print('ahn slots filled:',len(by_ahn),'max ahn',max(by_ahn))
dup=[(a,v) for a,v in by_ahn.items() if len(v)>1]
print('ahn numbers held by >1 person:',dup)
mult=[(p['id'],p['ahn']) for p in P if len(p['ahn'] or [])>1]
print('persons holding >1 ahn:',mult)
noahn=[p['id'] for p in P if not p['ahn']]
print('persons with NO ahn (collaterals):',len(noahn))

print('\n== ahn -> FAM representation ==')
missF=[];missM=[];wrongF=[];wrongM=[];extraF=[];extraM=[]
for a in sorted(by_ahn):
    pid=by_ahn[a][0]
    for mult_,d,label in ((2*a,gfather,'father'),(2*a+1,gmother,'mother')):
        want=by_ahn.get(mult_)
        got=d.get(pid)
        if want and got is None:
            (missF if label=='father' else missM).append((a,pid,byid[pid]['name'],mult_,want[0],byid[want[0]]['name']))
        elif want and got!=want[0]:
            (wrongF if label=='father' else wrongM).append((a,pid,mult_,want[0],got))
        elif not want and got is not None:
            (extraF if label=='father' else extraM).append((a,pid,byid[pid]['name'],label,got,byid[got]['name'],byid[got]['ahn']))
print(' ahn father exists in DB but NOT linked in FAM:',len(missF))
for x in missF: print('   ',x)
print(' ahn mother exists in DB but NOT linked in FAM:',len(missM))
for x in missM: print('   ',x)
print(' FAM father contradicts ahn 2N:',len(wrongF),wrongF)
print(' FAM mother contradicts ahn 2N+1:',len(wrongM),wrongM)
print(' FAM father for person whose ahn 2N is EMPTY:',len(extraF))
for x in extraF: print('   ',x)
print(' FAM mother for person whose ahn 2N+1 is EMPTY:',len(extraM))
for x in extraM: print('   ',x)

print('\n== isolated individuals ==')
inF=set()
for x,f in F.items(): inF|=set(f['husb']+f['wife']+f['chil'])
iso=[p for p in indi if p not in inF]
print(' INDI in no FAM at all:',len(iso))
for p in iso: print('   ',p,byid[p]['name'],'ahn',byid[p]['ahn'],'| role',byid[p].get('role'))
