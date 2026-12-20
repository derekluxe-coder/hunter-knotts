# -*- coding: utf-8 -*-
import re,json,collections,os
lines=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')[:-1]
pl=[(i,l[7:]) for i,l in enumerate(lines,1) if l.startswith('2 PLAC ')]
print('PLAC lines:',len(pl),'over120:',[(i,len(v),v) for i,v in pl if len(v)>120])
print('PLAC with parenthetical/bracket commentary:',[(i,v) for i,v in pl if re.search(r'[\(\[]',v)])
# living
liv=[(i,l) for i,l in enumerate(lines,1) if l=='1 NAME Living /Living/']
print('Living stubs:',liv)
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
print('living=true in record:',[(p['id'],p['name'],p.get('life_string')) for p in pj if p.get('living')])
# phantom persons still present?
for pid in ('P0127','P0166','P0167','P0168','P0170','P0096'):
    p=[x for x in pj if x['id']==pid]
    if p: print(pid,'name=',repr(p[0]['name']),'ahn=',p[0].get('ahn'),'events=',len(p[0].get('events') or []))
# HEAD block
print('--- HEAD/SUBM ---')
for n in range(1,12): print(n,'|',lines[n-1])
# unescaped @
bad=[(i,l) for i,l in enumerate(lines,1) if re.search(r'(?<!@)@(?!@)',(l.split(' ',2)[2] if l.count(' ')>=2 else '')) and not re.fullmatch(r'@[^@]+@',(l.split(' ',2)[2] if l.count(' ')>=2 else ''))]
print('lines with a suspicious @ in value:',len(bad),bad[:5])
# control chars
print('control chars:',sum(1 for l in lines if re.search(r'[\x00-\x1f\x7f]',l)))
