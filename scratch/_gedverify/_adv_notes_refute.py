import json,re
R='record/'
PAT=re.compile(r'^\d+ (@[^@]+@ )?NOTE\b')
for name,path in [('CURRENT record/hunter-knotts.ged','record/hunter-knotts.ged'),
                  ('AUDITED snapshot md5 59bd9ebf','scratch/_gedverify/audited_59bd9ebf.ged')]:
    g=open(path,encoding='utf-8-sig').read().splitlines()
    tags=len([l for l in g if PAT.match(l)]); sub=sum('NOTE' in l for l in g)
    print('%-34s %4d lines | NOTE-TAG lines = %d | lines containing "NOTE" = %d' % (name,len(g),tags,sub))
pj=json.load(open(R+'persons_joined.json',encoding='utf-8'))
n=sum(len(p.get('notes') or []) for p in pj); c=sum(len(x) for p in pj for x in (p.get('notes') or []))
print('persons_joined: %d notes / %d chars / %d persons' % (n,c,sum(1 for p in pj if p.get('notes'))))
cf=json.load(open(R+'conflicts.json',encoding='utf-8')); ng=json.load(open(R+'negatives.json',encoding='utf-8'))
op=lambda s:any(k in (s or '').upper() for k in ('OPEN','UNTRIAGED','NARROWED'))
print('conflicts %d / %d chars; open naive=%d, strict(excl REOPENED+RE-RESOLVED)=%d' % (
  len(cf),sum(len(x.get('text') or '') for x in cf),
  sum(op(x.get('status')) for x in cf),
  sum(op(x.get('status')) and 'RE-RESOLVED' not in (x.get('status') or '').upper() for x in cf)))
print('negatives %d / %d chars' % (len(ng),sum(len(x.get('text') or '') for x in ng)))
print('P0196 name_status = %d chars' % len([p for p in pj if p['id']=='P0196'][0]['name_status']))
print('ged line 961 = %r' % open(R+'hunter-knotts.ged',encoding='utf-8-sig').read().splitlines()[960])
