import json,urllib.request,sys,time
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126 Safari/537.36','Accept':'application/json'}
def q(table,query,rows=100,offset=0):
    u='https://infodb.oxfordcounty.ca/tables/%s?offset=%d&rows=%d&query=%s'%(table,offset,rows,urllib.parse.quote(query))
    r=urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90)
    return json.loads(r.read().decode('utf-8','replace'))
import urllib.parse
for tbl in ['Chronicle']:
    try:
        d=q(tbl,'Knott')
        print('===',tbl,'->',type(d), list(d.keys()) if isinstance(d,dict) else len(d))
        res=d.get('result',d) if isinstance(d,dict) else d
        print('n=',len(res))
        for r in res: print('  ',json.dumps(r,ensure_ascii=False))
    except Exception as e:
        print('FAIL',tbl,e)
    time.sleep(1)
