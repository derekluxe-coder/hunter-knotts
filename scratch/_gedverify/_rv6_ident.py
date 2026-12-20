import json,re
srcs=json.load(open('record/sources.json',encoding='utf-8'))
b={s['id']:s for s in srcs}
lines=open('scratch/_gedverify/_audited_59bd9eb.ged',encoding='utf-8').read().split('\n')
recs=[]
for i,L in enumerate(lines):
    if re.match(r'^0 @S\d+@ SOUR$',L): recs.append((lines[i+1][7:], lines[i+3][7:]))
trunc=[(t,f) for t,f in recs if t.endswith('…')]
def has_year(s): return bool(re.search(r'\b1[6-9]\d\d\b',s))
noyear=[(t,f) for t,f in trunc if not has_year(t)]
print('truncated:',len(trunc))
print('truncated TITL with NO 4-digit year in it:',len(noyear))
# but does the FILE path carry the year / identity?
nf=[(t,f) for t,f in noyear if not has_year(f)]
print('  ...and no year in the FILE path either:',len(nf))
for t,f in nf[:8]: print('    FILE',f,'\n      TITL',t[:110])
print()
# across ALL 299: does FILE path or TITL identify a year?
none=[(t,f) for t,f in recs if not has_year(t) and not has_year(f)]
print('of all 299 SOUR, neither TITL nor FILE carries a year:',len(none))
