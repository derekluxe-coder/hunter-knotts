import json,re,collections
G='record/hunter-knotts.ged'
ged=open(G,encoding='utf-8').read(); lines=ged.split('\n')
s=json.load(open('record/sources.json',encoding='utf-8'))
print('== sources.json fields ==')
for k in ('citation','repository','transcription'):
    print(' %-14s non-empty: %d/%d'%(k,sum(1 for r in s if (r.get(k) or '').strip()),len(s)))
print('== tags in the .ged (level,TAG) ==')
t=collections.Counter()
for l in lines:
    m=re.match(r'^(\d+) (?:@[^@]+@ )?([A-Z0-9_]+)',l)
    if m: t[(int(m.group(1)),m.group(2))]+=1
for tag in ('AUTH','PUBL','REPO','TEXT','ABBR','NOTE','PAGE','QUAY','DATA','TITL','SOUR'):
    print(' %-5s total any level: %d'%(tag,sum(v for (lv,tg),v in t.items() if tg==tag)))
print(' 2 SOUR (citation pointers):',t[(2,'SOUR')])
print('== does the bibliographic text reach the .ged? (first 60 chars substring test) ==')
for k in ('citation','repository','transcription'):
    rs=[r for r in s if (r.get(k) or '').strip()]
    print('  %-14s %d/%d present in .ged'%(k,sum(1 for r in rs if r[k].strip()[:60] in ged),len(rs)))
print('== what TITL actually carries ==')
idx=[i for i,l in enumerate(lines) if re.match(r'^0 @S\d+@ SOUR$',l)]
titls=[lines[i+1][7:] for i in idx]
p=collections.Counter('CAPTURED' if x.startswith('CAPTURED') else 'READ' if x.startswith('READ') else
                      'AUDITED' if x.startswith('AUDITED') else 'other-prose' for x in titls)
print('  TITL lead-in:',dict(p))
print('  TITLs truncated at 200 chars (end with U+2026):',sum(1 for x in titls if x.endswith('…')))
print('  max TITL value length:',max(len(x) for x in titls),'(5.5.1 limit 248)')
i=lines.index('0 @S299@ SOUR')
print('  line %d: %s'%(i+1,lines[i]))
print('  line %d: %s'%(i+2,lines[i+1]))
print('== build.py: where citation/repository/transcription go ==')
b=open('build.py',encoding='utf-8').read().split('\n')
for n,l in enumerate(b,1):
    if re.search(r'citation|repository|transcription',l): print('  build.py:%d %s'%(n,l.strip()[:110]))
