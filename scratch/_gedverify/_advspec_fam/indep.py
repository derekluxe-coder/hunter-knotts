import json, re, collections, sys
ROOT='C:/users/derek/hunter-knotts/'
for label,ged in (('AUDITED(59bd9eb)','scratch/_gedverify/_audited_59bd9eb.ged'),
                  ('LIVE record/','record/hunter-knotts.ged')):
    L=open(ROOT+ged,encoding='utf-8').read().split('\n')
    # walk records
    fam_blocks={}; cur=None; kind=None
    for i,l in enumerate(L):
        m=re.match(r'^0 @([^@]+)@ (\w+)',l)
        if m:
            cur=m.group(1); kind=m.group(2)
            if kind=='FAM': fam_blocks[cur]=[]
        elif re.match(r'^0 ',l): cur=None;kind=None
        elif kind=='FAM' and cur: fam_blocks[cur].append((i+1,l))
    sour_in_fam=[(f,ln,t) for f,b in fam_blocks.items() for ln,t in b if re.match(r'^\d+ SOUR',t)]
    marr=[(f,ln,t) for f,b in fam_blocks.items() for ln,t in b if re.match(r'^\d+ MARR',t)]
    tags=collections.Counter(t.split()[1] for b in fam_blocks.values() for ln,t in b if len(t.split())>1)
    print(f'--- {label}: FAM records={len(fam_blocks)}  SOUR-in-FAM={len(sour_in_fam)}  MARR-in-FAM={len(marr)}')
    print('    FAM sub-tags:',dict(tags))
