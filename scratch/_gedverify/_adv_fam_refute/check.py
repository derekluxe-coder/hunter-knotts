import json, re, collections
GED='scratch/_gedverify/_audited_59bd9eb.ged'
L=open(GED,encoding='utf-8').read().split('\n')

# --- 1. Parse records independently (no reuse of prior script) ---
recs=[]; cur=None
for i,l in enumerate(L):
    m=re.match(r'^0 (?:@(\w+)@ )?(\w+)',l)
    if m:
        cur={'id':m.group(1),'tag':m.group(2),'start':i+1,'lines':[]}
        recs.append(cur)
    elif cur is not None:
        cur['lines'].append((i+1,l))
fam=[r for r in recs if r['tag']=='FAM']
indi=[r for r in recs if r['tag']=='INDI']
print('FAM records :',len(fam))
print('INDI records:',len(indi))

# --- 2. ANY SOUR line at ANY level inside a FAM ---
sour_in_fam=[(r['id'],ln,t) for r in fam for ln,t in r['lines'] if re.match(r'^\d+ SOUR\b',t)]
print('SOUR lines (any level) inside FAM records:',len(sour_in_fam), sour_in_fam[:5])
# --- 3. any MARR / other FAM event tags ---
tags=collections.Counter(re.match(r'^(\d+) (\w+)',t).group(2) for r in fam for ln,t in r['lines'] if re.match(r'^\d+ \w+',t))
print('all tags inside FAM records:',dict(tags))
print('MARR count in WHOLE file:',sum(1 for l in L if re.match(r'^\d+ MARR\b',l)))
print('NOTE count in WHOLE file:',sum(1 for l in L if re.match(r'^\d+ NOTE\b',l)))
