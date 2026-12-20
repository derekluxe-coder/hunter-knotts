import urllib.request, gzip, re, html, time, io, sys, os
BASE="https://elgin.ogs.on.ca"
targets = [l.strip() for l in open(sys.argv[1]) if l.strip()]
hdr={"User-Agent":"Mozilla/5.0 (research; single-user manual lookup)"}
def get(u):
    req=urllib.request.Request(u,headers=hdr)
    d=urllib.request.urlopen(req,timeout=90).read()
    if d[:2]==b'\x1f\x8b':
        d=gzip.decompress(d)
    return d.decode('utf-8','replace')
def visible(t):
    t=re.sub(r'<script.*?</script>','',t,flags=re.S)
    t=re.sub(r'<style.*?</style>','',t,flags=re.S)
    t=html.unescape(re.sub(r'<[^>]+>','\n',t)).replace('\xa0',' ')
    return [l.strip() for l in t.split('\n') if l.strip()]
PAT=re.compile(r'KNOTT|Knott|\bNOTT\b|Nott,')
for path in targets:
    u="https://web.archive.org/web/2025id_/"+BASE+path
    try:
        t=get(u)
    except Exception as e:
        print("FAIL",path,e); time.sleep(2); continue
    lines=visible(t)
    hits=[(i,l) for i,l in enumerate(lines) if PAT.search(l)]
    print(f"=== {path}  lines={len(lines)} hits={len(hits)}")
    for i,l in hits:
        ctx=[x for x in lines[max(0,i-16):i] if re.match(r'^[A-Z][a-z]+ \d{1,2}, 1[89]\d\d$',x) or re.match(r'^Page \d+',x)]
        print("   CTX",ctx[-2:],"|| ",l[:300])
    time.sleep(2)
