import re,io,os,sys
pat=re.compile(sys.argv[1],re.I)
for f in sys.argv[2:]:
    if not os.path.exists(f): continue
    t=io.open(f,encoding='utf-8',errors='replace').read()
    hits=list(pat.finditer(t))
    print('\n#####',f,'len',len(t),'hits',len(hits))
    seen=set()
    for m in hits[:40]:
        s=re.sub(r'\s+',' ',t[max(0,m.start()-230):m.start()+230])
        if s[:50] in seen: continue
        seen.add(s[:50]); print('   >',s)
