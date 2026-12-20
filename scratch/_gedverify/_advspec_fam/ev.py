import json, collections
ROOT='C:/users/derek/hunter-knotts/record/'
E=json.load(open(ROOT+'events.json',encoding='utf-8'))
S=json.load(open(ROOT+'sources.json',encoding='utf-8'))
by={s['id'] for s in S}
print('total events:',len(E))
print('types:',dict(collections.Counter(e.get('type') for e in E)))
for t in ('parentage','marriage'):
    sub=[e for e in E if e.get('type')==t]
    docs={s for e in sub for s in (e.get('source_ids') or [])}
    inst=sum(len(e.get('source_ids') or []) for e in sub)
    print(f'{t}: events={len(sub)} distinct docs={len(docs)} cite-instances={inst} '
          f'docs-present-in-sources.json={len(docs & by)} missing={sorted(docs-by)[:5]}')
    print(f'   events with ZERO source_ids: {sum(1 for e in sub if not (e.get("source_ids") or []))}')
# do these docs appear anywhere else in the ged already?
L=open('C:/users/derek/hunter-knotts/scratch/_gedverify/_audited_59bd9eb.ged',encoding='utf-8').read().split('\n')
files=[l[7:] for l in L if l.startswith('2 FILE ')]
ptr={f'@S{i+1}@':files[i] for i in range(len(files))}
cited={ptr[l[7:]] for l in L if l.startswith('2 SOUR ') and l[7:] in ptr}
pdocs={s for e in E if e.get('type')=='parentage' for s in (e.get('source_ids') or [])}
mdocs={s for e in E if e.get('type')=='marriage' for s in (e.get('source_ids') or [])}
print()
print('parentage docs that HAVE a 0-level SOUR record in ged:',len(pdocs & set(files)),'/',len(pdocs))
print('parentage docs cited via 2 SOUR somewhere (on INDI events):',len(pdocs & cited),'/',len(pdocs))
print('marriage  docs that HAVE a 0-level SOUR record in ged:',len(mdocs & set(files)),'/',len(mdocs))
print('marriage  docs cited via 2 SOUR somewhere (on INDI events):',len(mdocs & cited),'/',len(mdocs))
print('union p|m docs with NO citation anywhere in ged:',len((pdocs|mdocs)-cited))
