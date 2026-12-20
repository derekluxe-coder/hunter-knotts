import re, urllib.request, concurrent.futures as cf, os
m=open('wpa_mets.xml',encoding='utf-8',errors='replace').read()
txts=sorted(set(h for h in re.findall(r'xlink:href="([^"]+\.txt)"', m)))
base='https://exploreuk.uky.edu/dips/xt74xg9f598g/data/'
os.makedirs('wpa',exist_ok=True)
def get(h):
    n='wpa/'+h.rsplit('/',1)[-1]
    if os.path.exists(n): return n
    try:
        r=urllib.request.Request(base+h, headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'})
        open(n,'wb').write(urllib.request.urlopen(r,timeout=90).read()); return n
    except Exception as e: return 'FAIL '+h
ok=0
with cf.ThreadPoolExecutor(8) as ex:
    for r in ex.map(get, txts):
        if not r.startswith('FAIL'): ok+=1
print('pages fetched %d of %d'%(ok,len(txts)))
# concatenate in numeric order
import glob
files=sorted(glob.glob('wpa/*.txt'), key=lambda p:int(re.sub(r'\D','',os.path.basename(p)) or 0))
out=open('wpa_all.txt','w',encoding='utf-8')
for f in files:
    out.write('\n<<<PAGE %s>>>\n'%os.path.basename(f))
    out.write(open(f,encoding='utf-8',errors='replace').read())
out.close()
print('concatenated bytes', os.path.getsize('wpa_all.txt'))
