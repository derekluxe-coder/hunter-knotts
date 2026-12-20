import re, html, urllib.request, sys

BASE = ('https://newspapers.library.in.gov/?a=q&hs=1&r=1&results=1&txq=%s'
        '&txf=txIN&ssnip=txt&e=-------en-20--1--txt-txIN----------')


def fetch(q):
    url = BASE % q
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    return urllib.request.urlopen(req, timeout=60).read().decode('utf-8', 'replace')


for q in ['%22Enos+Hutson%22', '%22Melvina+Hutson%22', '%22Malvina+Hutson%22',
          'Hutson+Gilman', '%22Warren+Wolcott%22+Hutson']:
    try:
        h = fetch(q)
    except Exception as e:
        print('==', q, 'ERR', e)
        continue
    t = re.sub(r'<[^>]+>', ' ', h)
    t = html.unescape(t)
    t = re.sub(r'\s+', ' ', t)
    print('==', q)
    m = re.search(r'No results for', t)
    if m:
        print('   NO RESULTS')
        continue
    # result rows carry a=d&d=PAPERID links
    ids = re.findall(r'a=d&amp;d=([A-Za-z0-9.]+)', h)
    seen = []
    for i in ids:
        if i not in seen:
            seen.append(i)
    print('   hits(first 15):', seen[:15])
    for kw in ['Enos', 'Hutson', 'Melvina', 'Malvina', 'Gilman']:
        print('      ', kw, t.count(kw))
