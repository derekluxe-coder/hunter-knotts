import json,urllib.request,urllib.parse,time
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/126 Safari/537.36','Accept':'application/json'}
def q(table,query,rows=60,offset=0):
    u='https://infodb.oxfordcounty.ca/tables/%s?offset=%d&rows=%d&query=%s'%(table,offset,rows,urllib.parse.quote(query))
    return json.loads(urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=90).read().decode('utf-8','replace'))
for tbl in ['Tribune','VitalStatisticsDeaths','VitalStatisticsMarriages','VitalStatisticsBirths']:
    try:
        d=q(tbl,'Knott'); res=d.get('result',[])
        print('\n===',tbl,'n=',len(res))
        for r in res:
            keep={k:v for k,v in r.items() if v not in (None,'') and k not in ('Text of Notice',)}
            txt=(r.get('Text of Notice') or '')[:300]
            print('  ',json.dumps(keep,ensure_ascii=False)[:420], '|| ',txt)
    except Exception as e: print('FAIL',tbl,e)
    time.sleep(1.2)
