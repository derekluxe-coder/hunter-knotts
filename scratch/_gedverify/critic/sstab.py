import subprocess,re
cs=subprocess.run(['git','log','--format=%H','--','record/hunter-knotts.ged'],capture_output=True,text=True,encoding='utf-8').stdout.split()
def parse(txt):
    d={};cur=None
    for l in txt.split('\n'):
        m=re.match(r'^0 @(S\d+)@ SOUR$',l)
        if m: cur=m.group(1);continue
        if l.startswith('0 '): cur=None;continue
        if cur and l.startswith('2 FILE '): d[cur]=l[7:]
    return d
snaps=[]
for c in cs:
    t=subprocess.run(['git','show',f'{c}:record/hunter-knotts.ged'],capture_output=True,text=True,encoding='utf-8').stdout
    if t: snaps.append((c,parse(t)))
snaps.reverse()
print('snapshots:',len(snaps))
seen={};changed=[]
for c,m in snaps:
    for s,f in m.items():
        if s in seen and seen[s]!=f: changed.append((s,seen[s],f,c[:8]))
        seen[s]=f
print('\n*** SOUR XREF MEANING CHANGES ACROSS PUBLISHED BUILDS ***')
for ch in changed: print('  @%s@ : %s\n            -> %s   (commit %s)'%ch)
print('total S-xref reassignments:',len(changed))
byc={}
for s,a,b,c in changed: byc.setdefault(c,[]).append(s)
print('\nby commit:')
for c,v in byc.items(): print('   %s : %d xrefs changed meaning'%(c,len(v)))
