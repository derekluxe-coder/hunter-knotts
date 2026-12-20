import re, html, urllib.parse, urllib.request, sys

def txt(s):
    s2 = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', s)
    t = html.unescape(re.sub(r'(?is)<[^>]+>', '\n', s2))
    L = [x.strip() for x in t.split('\n') if x.strip()]
    o = []; p = None
    for x in L:
        if x != p: o.append(x)
        p = x
    return o

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 research'})
    r = urllib.request.urlopen(req, timeout=60)
    return r.status, r.read().decode('utf-8', 'replace')

def search(q, limit=None):
    base = 'https://ekuprimarysources.libraryhost.com/search?utf8=%E2%9C%93&op%5B%5D=&field%5B%5D=keyword&q%5B%5D='
    u = base + urllib.parse.quote(q)
    if limit: u += '&limit=' + limit
    st, s = get(u)
    L = txt(s)
    hdr = [x for x in L if x.startswith('Showing Results') or x.startswith('Found')]
    print('--- q=%r limit=%r HTTP %s :: %s' % (q, limit, st, hdr[:2]))
    # results start after 'Sort by:' block
    try:
        i = L.index('Identifier (descending)')
        body = L[i+1:]
    except ValueError:
        body = L
    stop = None
    for j, x in enumerate(body):
        if x.startswith('Staff Interface'): stop = j; break
    body = body[:stop]
    print('\n'.join(body[:120]))
    print()

for q in sys.argv[1:]:
    if '::' in q:
        a, b = q.split('::', 1)
        search(a, b)
    else:
        search(q)
