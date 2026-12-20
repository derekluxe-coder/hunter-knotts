import urllib.request, time, os, json

base = ('https://nafclibrary.historyit.com/search-interfaces/results/newspapers/0/2'
        '?ps=200&pg=%d&ip=1&op%%5Bq%%5D=and&ob=date&o=asc&q%%5Bsf6%%5D=Stephens')

for pg in range(0, 12):
    out = 'scratch/_s22/_adv_nafc_all_pg%02d.json' % pg
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        print('skip', pg)
        continue
    url = base % pg
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (research; manual-paced)'})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            data = r.read()
            code = r.getcode()
    except Exception as e:
        print('pg', pg, 'ERROR', e)
        continue
    open(out, 'wb').write(data)
    try:
        d = json.loads(data.decode('utf-8', 'replace'))
        n = len(d.get('results', []))
        tot = d.get('totalResults')
        start = d.get('resultsStart')
    except Exception as e:
        n = tot = start = 'PARSE_FAIL:%s' % e
    print('pg', pg, 'HTTP', code, 'bytes', len(data), 'n', n, 'total', tot, 'start', start)
    time.sleep(3)
