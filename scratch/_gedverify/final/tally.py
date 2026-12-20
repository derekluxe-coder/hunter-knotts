# -*- coding: utf-8 -*-
import re,json,collections
lines=open('record/hunter-knotts.ged',encoding='utf-8').read().split('\n')[:-1]
nm=[(i,l[7:]) for i,l in enumerate(lines,1) if l.startswith('1 NAME ')][1:]  # skip SUBM? check
nm=[(i,l[7:]) for i,l in enumerate(lines,1) if l.startswith('1 NAME ') and i!=11]
print('INDI NAME lines:',len(nm))
viol=[(i,v) for i,v in nm if re.search(r'[,0-9\(\)\[\]"“”\?]',v)]
print('NAME_TEXT violations:',len(viol))
print('  incl 953?',any(i==953 for i,v in viol))
nf=[(i,l[7:]) for i,l in enumerate(lines,1) if l.startswith('2 FILE ') and not l[7:].startswith('media/')]
print('non-path FILE values:',len(nf))
for t in nf[:8]: print('   ',t)
# spec error total
print('SPEC-ERROR LINES: FORM-missing',sum(1 for l in lines if l=='1 OBJE'),
      '| illegal DATE',2,'| NAME_TEXT',len(viol),'| PLAC>120',1)
# INDI with no SEX
blocks={};cur=None
for i,l in enumerate(lines,1):
    m=re.match(r'^0 (@[^@]+@) INDI$',l)
    if m: cur=m.group(1); blocks[cur]=[]
    elif l.startswith('0 '): cur=None
    elif cur: blocks[cur].append(l)
print('INDI with no SEX:',sum(1 for b in blocks.values() if not any(l.startswith('1 SEX') for l in b)))
print('INDI with no BIRT/DEAT/BURI:',sum(1 for b in blocks.values() if not any(l[2:6] in('BIRT','DEAT','BURI') for l in b if l.startswith('1 '))))
