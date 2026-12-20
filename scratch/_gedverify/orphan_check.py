import json
txt=open('record/hunter-knotts.ged',encoding='utf-8-sig').read().splitlines()
recs=[];cur=None
for i,l in enumerate(txt,1):
    if l.startswith('0 '):
        if cur: recs.append(cur)
        cur={'ln':i,'head':l,'lines':[]}
    elif cur: cur['lines'].append(l)
if cur: recs.append(cur)
indi=[r for r in recs if r['head'].endswith(' INDI')]
orph=[r for r in indi if not any(l.startswith(('1 FAMC','1 FAMS')) for l in r['lines'])]
print('INDI',len(indi),'orphans (no FAMC/FAMS)',len(orph))
bare=[r for r in indi if len(r['lines'])==1 and r['lines'][0].startswith('1 NAME')]
print('INDI with ONLY a NAME line:',len(bare))
for r in bare: print('   ',r['ln'],r['head'],'|',r['lines'][0])
print()
print('--- names containing an em dash or more than five words:')
for r in indi:
    n=r['lines'][0][7:] if r['lines'] and r['lines'][0].startswith('1 NAME') else ''
    plain=n.replace('/','')
    if ('—' in plain) or (len(plain.split()) > 5):
        print('   ',r['ln'],r['head'],'|',n)
