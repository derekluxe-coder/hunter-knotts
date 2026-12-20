import json,re
src=json.load(open('record/sources.json',encoding='utf-8'))
ged=open('record/hunter-knotts.ged',encoding='utf-8-sig').read().splitlines()
# map S-number -> titl  (order of sources list)
titl={}
cur=None
for i,l in enumerate(ged):
    if re.match(r'^0 @S\d+@ SOUR$',l): cur=l.split()[1].strip('@')
    elif l.startswith('1 TITL ') and cur: titl[cur]=(i+1,l[7:]); cur=None
ids=[s['id'] for s in src]
smap={f'S{i+1}':s for i,s in enumerate(src)}
# how much caption text is dropped by truncation
drop=[]
for k,(ln,t) in titl.items():
    cap=re.sub(r'[\r\n\t]+',' ',(smap[k].get('caption') or smap[k]['id'])).strip()
    if t.endswith('…'): drop.append(len(cap)-200)
print('captions truncated:',len(drop),' chars dropped total:',sum(drop),' median dropped:',sorted(drop)[len(drop)//2],' max:',max(drop))
print('total caption chars:',sum(len(re.sub(r"[\r\n\t]+"," ",(s.get("caption") or s["id"])).strip()) for s in src))
print()
# citation length stats
cl=[len(s['citation'].strip()) for s in src if (s.get('citation') or '').strip()]
print('citation len min/med/max',min(cl),sorted(cl)[len(cl)//2],max(cl))
print('citations that would fit in 200 chars:',sum(1 for x in cl if x<=200),'/',len(cl))
print()
# does the emitted TITL contain the repository locator tokens from citation?
def toks(s):
    return set(re.findall(r'\d{3,}|[A-Z][a-z]{4,}',s or ''))
both=0; cover=[]
for k,(ln,t) in titl.items():
    s=smap[k]
    c=(s.get('citation') or '').strip()
    if not c: continue
    both+=1
    ct=toks(c)
    if not ct: continue
    cover.append(len(ct & toks(t))/len(ct))
cover.sort()
print('sources with a citation and a TITL:',both)
print('fraction of citation key-tokens present in the emitted TITL: median %.2f  mean %.2f  <25%% coverage: %d'%(cover[len(cover)//2],sum(cover)/len(cover),sum(1 for x in cover if x<0.25)))
