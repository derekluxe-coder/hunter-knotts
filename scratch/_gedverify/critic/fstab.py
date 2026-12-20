import subprocess,re
cs=subprocess.run(['git','log','--format=%H','--','record/hunter-knotts.ged'],capture_output=True,text=True,encoding='utf-8').stdout.split()
def parse(txt):
    names={};fam={};cur=None;ct=None
    for l in txt.split('\n'):
        m=re.match(r'^0 @(P\d+)@ INDI$',l)
        if m: cur=m.group(1);ct='I';continue
        m=re.match(r'^0 @(F\d+)@ FAM$',l)
        if m: cur=m.group(1);ct='F';fam[cur]={'HUSB':None,'WIFE':None,'CHIL':[]};continue
        if l.startswith('0 '): cur=None;ct=None;continue
        if ct=='I' and l.startswith('1 NAME ') and cur not in names: names[cur]=l[7:]
        if ct=='F':
            m=re.match(r'^1 (HUSB|WIFE|CHIL) @(P\d+)@$',l)
            if m:
                if m.group(1)=='CHIL': fam[cur]['CHIL'].append(m.group(2))
                else: fam[cur][m.group(1)]=m.group(2)
    # resolve fam to NAMES so we compare humans, not ids
    out={}
    for f,d in fam.items():
        out[f]=(names.get(d['HUSB']),names.get(d['WIFE']),tuple(sorted(names.get(c) for c in d['CHIL'])))
    return out
snaps=[]
for c in cs:
    t=subprocess.run(['git','show',f'{c}:record/hunter-knotts.ged'],capture_output=True,text=True,encoding='utf-8').stdout
    if t: snaps.append((c,parse(t)))
snaps.reverse()
print('snapshots:',len(snaps))
seen={};changed=[]
for c,m in snaps:
    for f,v in m.items():
        if f in seen and seen[f]!=v: changed.append((f,seen[f],v,c[:8]))
        seen[f]=v
print('\n*** FAM XREF MEANING CHANGES (spouse/child membership by NAME) ***')
for f,a,b,c in changed:
    print('  @%s@ commit %s'%(f,c))
    print('      was: HUSB=%r WIFE=%r CHIL=%s'%a)
    print('      now: HUSB=%r WIFE=%r CHIL=%s'%b)
print('total FAM reassignments:',len(changed))
