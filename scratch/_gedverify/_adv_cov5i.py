import re, collections
G=open('record/hunter-knotts.ged',encoding='utf-8-sig').read().splitlines()
cur=None; tags=collections.defaultdict(collections.Counter)
for ln in G:
    m=re.match(r'^(\d+) (?:(@[^@]+@) )?(\w+)(?: (.*))?$', ln)
    lvl,xref,tag,val=int(m.group(1)),m.group(2),m.group(3),m.group(4)
    if lvl==0: cur=tag; continue
    tags[cur][f"L{lvl} {tag}"]+=1
for r in ('INDI','FAM','SOUR'):
    print(r, dict(sorted(tags[r].items())))
print()
print("any NOTE anywhere:", sum(1 for ln in G if re.match(r'^\d+ NOTE',ln)))
print("any level-1 SOUR under INDI/FAM:", bool(re.search(r'^0 @[PF]\d+@ (?:INDI|FAM)\n(?:[^0].*\n)*?1 SOUR', '\n'.join(G)+'\n', re.M)))
# show one FAM verbatim
i=[n for n,l in enumerate(G) if l.startswith('0 @F0001@ FAM')][0]
print("\n--- F0001 verbatim (lines %d-%d) ---"%(i+1,i+7))
for n in range(i,min(i+7,len(G))):
    if n>i and G[n].startswith('0 '): break
    print(n+1, G[n])
