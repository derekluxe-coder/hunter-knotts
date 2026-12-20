import json,re,unicodedata
def norm(s):
    s=unicodedata.normalize('NFKD',s)
    s=''.join(c for c in s if not unicodedata.combining(c))
    s=s.replace('’',"'").replace('“','"').replace('”','"')
    return s.lower()
def tokens(s):
    s=norm(s)
    s=re.sub(r'\(([^)]*)\)',r' \1 ',s)          # unwrap married-name parens -> keep as token
    s=re.sub(r'\bnee\b|\blater\b|\bin religion\b|\bsister\b|\bthe younger\b|\bsr\.?\b|\bjr\.?\b',' ',s)
    s=re.sub(r'[^a-z ]',' ',s)
    return {t for t in s.split() if len(t)>2}
ged={}
for i,l in enumerate(open('record/hunter-knotts.ged',encoding='utf-8'),1):
    if l.startswith('1 NAME '):
        ged[i]=l[7:].strip()
gtok={i:tokens(n) for i,n in ged.items()}
pj=json.load(open('record/persons_joined.json',encoding='utf-8'))
rows=[(p['id'],r) for p in pj if p.get('kin_raw') for r in p['kin_raw'] if isinstance(r,list) and r]
names=sorted({r[0] for _,r in rows})
absent=[];present=[]
for n in names:
    t=tokens(n)
    hit=[(i,ged[i]) for i in ged if len(t & gtok[i])>=2]
    (present if hit else absent).append((n,hit[:2]))
print('distinct kin_raw names:',len(names))
print('PRESENT under >=2 shared name tokens:',len(present))
for n,h in present: print('  ',n,'->',h[0][1],'(line %d)'%h[0][0])
print()
print('ABSENT:',len(absent))
for n,_ in absent: print('  ',n)
