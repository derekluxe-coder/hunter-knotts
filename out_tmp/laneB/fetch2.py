import urllib.request, os, concurrent.futures as cf
ids="""kentuckyhistoryo00batt cu31924052729112 kentuckyhistoryo00perr
biographicalcycl00chic biographicalcycl00gres cu31924028804122
collinshistorica01coll collinshistorica02coll collinshistoricav01coll collinshistoricav02coll
glimpsesofhistor00dorr parkofkentucky1700gumn filsonclubpubli00clubgoog filsonclubpubli01clubgoog
historicalsketch00colluoft historicalsketch01coll 1870federalcensu0000bill
kentuckyrecordse0001arde""".split()
os.makedirs('corpus',exist_ok=True)
def get(i):
    p='corpus/%s.txt'%i
    if os.path.exists(p) and os.path.getsize(p)>500: return (i,'cached',os.path.getsize(p))
    try:
        r=urllib.request.Request('https://archive.org/download/%s/%s_djvu.txt'%(i,i), headers={'User-Agent':'Mozilla/5.0'})
        b=urllib.request.urlopen(r,timeout=120).read()
        if len(b)<500: return (i,'tiny',len(b))
        open(p,'wb').write(b); return (i,'ok',len(b))
    except Exception as e: return (i,'FAIL '+type(e).__name__,0)
with cf.ThreadPoolExecutor(6) as ex:
    for i,s,n in ex.map(get, ids): print('%-34s %-14s %d'%(i,s,n))
