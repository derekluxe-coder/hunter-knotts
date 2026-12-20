import re
L=open(r'C:\users\derek\hunter-knotts\record\hunter-knotts.ged',encoding='utf-8').read().split('\n')
flagged=[(i,l[7:]) for i,l in enumerate(L,1) if l.startswith('1 NAME ') and re.search(r'[,0-9\[\]()"]',l[7:])]
explicit=[(i,v) for i,v in flagged if re.search(r'[,0-9]',v)]
vague=[(i,v) for i,v in flagged if not re.search(r'[,0-9]',v)]
print('flagged total        :',len(flagged))
print('  comma/digit (spec EXPLICITLY excludes):',len(explicit))
print('  only parens/brackets/quotes ("special characters", vague):',len(vague))
for i,v in vague: print('     ',i,repr(v))
print()
# Which produce a WRONG surname (surname field not a plausible surname)?
print('=== surname each importer will store (from the slashes) ===')
for i,v in flagged:
    m=re.search(r'/([^/]*)/',v)
    sur=m.group(1) if m else '??'
    ok = bool(re.fullmatch(r"[A-Za-zÀ-ÿ'\- ]+", sur))
    print(f'  {i:5d} surname={sur!r:28} {"ok" if ok else "<-- BAD"}')
