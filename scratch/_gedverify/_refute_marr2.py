import json,re
R='record/'
pj=json.load(open(R+'persons_joined.json',encoding='utf-8'))
txt=open(R+'hunter-knotts.ged',encoding='utf-8').read().split('\n')
spouse=set()
cur=None
for ln in txt:
    pp=ln.split(' ')
    if pp and pp[0]=='0': cur=pp[2] if len(pp)>2 else (pp[1] if len(pp)>1 else None); continue
    if cur=='FAM' and len(pp)>2 and pp[1] in ('HUSB','WIFE'): spouse.add(pp[2].strip('@'))
withm=[p for p in pj if p.get('marriage')]
placeable=[p for p in withm if p['id'] in spouse]
print('persons with marriage fact:',len(withm))
print('  of those appearing as HUSB/WIFE in some FAM (fact has a home):',len(placeable))
print('  with NO FAM to hold it (childless/unlinked couple):',len(withm)-len(placeable))
for p in placeable[:6]:
    m=p['marriage']; print('   ',p['id'],p['name'],'|',m['date'],'|',(m.get('place') or '')[:40],'|',m['confidence'],'|',m['sources'])
# is any marriage info recoverable from the ged at all?
joined='\n'.join(txt)
print('lines matching ^[0-9]+ (MARR|EVEN|_MAR):',len(re.findall(r'^\d+ (?:MARR|EVEN|_MAR)\b',joined,re.M)))
