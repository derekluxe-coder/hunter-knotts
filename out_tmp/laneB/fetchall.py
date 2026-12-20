import json, os, urllib.request, concurrent.futures as cf, re
c=json.load(open('cand.json'))
kw=re.compile(r'kentucky|jessamine|madison|renfro|rentfro|hunter|boones|nicholasville|hickman|will|marriag|court|pioneer|settler|abstract|record|archives|genealog', re.I)
bad=re.compile(r'soil survey|census of agriculture|ghost-hunter|ghost hunter', re.I)
sel=[k for k,v in c.items() if kw.search(v[0]) and not bad.search(v[0]) and not k.startswith('gov.uscourts')]
os.makedirs('corpus',exist_ok=True)
def get(i):
    p='corpus/%s.txt'%i
    if os.path.exists(p) and os.path.getsize(p)>500: return (i,'cached',os.path.getsize(p))
    u='https://archive.org/download/%s/%s_djvu.txt'%(i,i)
    try:
        r=urllib.request.Request(u, headers={'User-Agent':'Mozilla/5.0'})
        b=urllib.request.urlopen(r,timeout=90).read()
        if len(b)<500: return (i,'tiny',len(b))
        open(p,'wb').write(b); return (i,'ok',len(b))
    except Exception as e:
        return (i,'fail:'+type(e).__name__,0)
ok=fail=0; tot=0
with cf.ThreadPoolExecutor(10) as ex:
    for i,s,n in ex.map(get, sel):
        if s in('ok','cached'): ok+=1; tot+=n
        else: fail+=1
print('selected %d  downloaded %d  failed %d  bytes %.1f MB'%(len(sel),ok,fail,tot/1e6))
