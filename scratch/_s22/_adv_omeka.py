import re, html, urllib.parse, urllib.request, sys, json

UA = {'User-Agent': 'Mozilla/5.0 research'}

def get(url):
    req = urllib.request.Request(url, headers=UA)
    r = urllib.request.urlopen(req, timeout=60)
    return r.status, r.read().decode('utf-8', 'replace')

def txt(s):
    s2 = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', s)
    t = html.unescape(re.sub(r'(?is)<[^>]+>', '\n', s2))
    L = [x.strip() for x in t.split('\n') if x.strip()]
    o = []; p = None
    for x in L:
        if x != p: o.append(x)
        p = x
    return o

def srch(q, coll='280'):
    u = ('https://digitalcollections.eku.edu/items/browse?search=&advanced%5B0%5D%5Belement_id%5D=&'
         'advanced%5B0%5D%5Btype%5D=contains&advanced%5B0%5D%5Bterms%5D=&range=&collection=' + coll +
         '&type=&user=&tags=&featured=&exhibit=&submit_search=Search+for+items&query=' +
         urllib.parse.quote(q) + '&query_type=keyword&record_types%5B%5D=Item')
    st, s = get(u)
    L = txt(s)
    tot = [x for x in L if 'items total' in x or 'No items found' in x]
    print('### q=%r coll=%s HTTP %s :: %s' % (q, coll, st, tot[:1]))
    # item links
    links = re.findall(r'href="(/items/show/\d+)"[^>]*>(.*?)</a>', s, re.S)
    seen = set()
    for href, lbl in links:
        lbl = re.sub(r'(?is)<[^>]+>', ' ', lbl)
        lbl = ' '.join(html.unescape(lbl).split())
        if href in seen: continue
        seen.add(href)
        print('   ', href, '|', lbl[:140])
    print()

for q in sys.argv[1:]:
    srch(q)
