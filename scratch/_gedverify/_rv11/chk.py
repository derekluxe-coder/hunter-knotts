import json,re,html
ged=open('record/hunter-knotts.ged',encoding='utf-8').read()
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
notes=[(p['id'],n) for p in pj for n in (p.get('notes') or [])]
live=[(p['id'],n) for p in pj if not p.get('living') for n in (p.get('notes') or [])]
print('total notes',len(notes),'non-living notes',len(live))
# is ANY note text present in the ged?
def strip(t): return re.sub(r'<[^>]+>','',t)
hit=0
for pid,n in notes:
    frag=strip(n)[:60].strip()
    if len(frag)>25 and frag in ged: hit+=1
print('notes whose first 60 chars appear verbatim in the .ged:',hit)
# are they in the HTML deliverables?
for f in ('out/index_main.html','deploy/main/index.html','out/index.html','deploy/share/index.html'):
    try: h=open(f,encoding='utf-8').read()
    except Exception as e: print(f,'MISSING'); continue
    c=sum(1 for pid,n in notes if len(strip(n))>40 and (strip(n)[:40] in h or html.escape(strip(n)[:40]) in h))
    print(f,'notes(first40) present:',c,'/',len(notes))
