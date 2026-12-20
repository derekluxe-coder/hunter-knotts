import io,os,re,sys
base=sys.argv[1]; pat=re.compile(sys.argv[2],re.I)
tot=0
for fn in sorted(os.listdir(base)):
    t=io.open(os.path.join(base,fn),encoding='utf-8',errors='replace').read()
    hits=list(pat.finditer(t))
    if not hits: continue
    tot+=len(hits)
    print('\n########',fn,len(hits))
    shown=set()
    for m in hits:
        s=re.sub(r'\n+',' / ',t[max(0,m.start()-330):m.start()+330])
        k=s[250:330]
        if k in shown: continue
        shown.add(k); print('  >>',s)
print('\nTOTAL',tot)
