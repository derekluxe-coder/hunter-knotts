import json,re,collections
P=json.load(open('record/persons_joined.json',encoding='utf-8'))
E=json.load(open('record/events.json',encoding='utf-8'))
def parentage_sex(p):
    for _e in E:
        if _e.get('type')!='parentage': continue
        _pr=_e.get('parents') or []
        if len(_pr)==2:
            if _pr[0]==p['name']: return 'M',_e.get('event_id')
            if _pr[1]==p['name']: return 'F',_e.get('event_id')
    return None,None
def register_sex(p):
    _given=p['name'].split(',')[0].split()[-1] if p['name'] else ''
    for _e in E:
        _q=_e.get('quote') or ''
        if _given and _given not in _q: continue
        _seg=_q[max(0,_q.find(_given)-70): _q.find(_given)+40]
        if re.search(r"\bfilius\b|\bAdolescens\b|\bviduus\b|\bhonestus\b",_seg,re.I): return 'M',_e.get('event_id')
        if re.search(r"\bfilia\b|\bVirgo\b|\bvidua\b|\bpudica\b",_seg,re.I) or re.search(_given+r"in\b",_q): return 'F',_e.get('event_id')
    return None,None
agree=disagree=nocorrob=0; dis=[]
bysrc=collections.Counter()
for p in P:
    if p.get('living'): continue
    if not (p['ahn'] and (p['ahn'][0]>1 or p['ahn']==[1])): continue
    par='M' if (p['ahn'][0]>1 and p['ahn'][0]%2==0) or p['ahn']==[1] else 'F'
    a,aid=parentage_sex(p); b,bid=register_sex(p)
    ev=[x for x in ((a,'parentage',aid),(b,'register',bid)) if x[0]]
    if not ev: nocorrob+=1; continue
    if all(x[0]==par for x in ev): agree+=1; bysrc[ev[0][1]]+=1
    else: disagree+=1; dis.append((p['id'],p['name'],p['ahn'],par,ev))
print('parity people:',agree+disagree+nocorrob)
print('  corroborated by a document-derived rule AND agreeing:',agree,dict(bysrc))
print('  contradicted by a document-derived rule          :',disagree)
for d in dis: print('    DISAGREE',d)
print('  no independent document-derived rule fires       :',nocorrob)
# does the chart placement itself rest on documents? count parity people with >=1 source id
nosrc=[p['id'] for p in P if p.get('ahn') and not p.get('source_ids')]
print('parity/chart people with ZERO source_ids:',len(nosrc), nosrc[:12])
