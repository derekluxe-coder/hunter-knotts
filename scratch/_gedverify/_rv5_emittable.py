import json,re,collections
G=open('scratch/_gedverify/audited.ged',encoding='utf-8').read(); L=G.split('\n')
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
src=json.load(open('record/sources.json',encoding='utf-8'))
srcby={x['id']:x for x in src}
# which underlying source ids became SOUR records (via FILE line)
sid={}
cur=None
for l in L:
    m=re.match(r'^0 (@S\d+@) SOUR$',l)
    if m: cur=m.group(1); continue
    if l.startswith('0 '): cur=None; continue
    m2=re.match(r'^[23] FILE (.+)$',l)
    if m2 and cur and cur not in sid: sid[cur]=m2.group(1)
emitted_docs=set(sid.values())
print('distinct docs emitted as SOUR:',len(emitted_docs))
rec=[(p['id'],s) for p in pj for s in (p.get('source_ids') or [])]
print('total (person,source) pairs:',len(rec),' distinct:',len(set(rec)))
docs={s for _,s in rec}
print('distinct docs referenced by persons:',len(docs))
print('  of those present in sources.json:',len([d for d in docs if d in srcby]))
print('  of those emitted as a SOUR record:',len([d for d in docs if d in emitted_docs]))
missing=[d for d in docs if d not in emitted_docs]
print('  docs a person cites but NOT emitted anywhere:',len(missing), missing[:5])
# how many dropped links could have been emitted (doc exists as SOUR)
ged_links=set()
ctx=None;ctxt=None
for l in L:
    m=re.match(r'^0 (@[A-Z]\d+@) (INDI|FAM)$',l)
    if m: ctx=m.group(1).strip('@');ctxt=m.group(2);continue
    if l.startswith('0 '): ctx=None;ctxt=None;continue
    if ctxt=='INDI' and re.match(r'^2 SOUR @',l): ged_links.add((ctx,sid[l.split(' ')[2]]))
dropped=set(rec)-ged_links
print('dropped links:',len(dropped))
print('  dropped but doc IS an emitted SOUR (emittable today):',len([1 for p,d in dropped if d in emitted_docs]))
# sample sourced=true persons with no SOUR
have={p for p,_ in ged_links}
s=[p for p in pj if p.get('sourced') and p['id'] not in have]
print('\nsample sourced=true persons with zero SOUR in ged:')
for p in s[:8]:
    ids=p.get('source_ids') or []
    print('  ',p['id'],repr(p.get('name'))[:40],'docs=',len(ids),[ (i in emitted_docs) for i in ids])
