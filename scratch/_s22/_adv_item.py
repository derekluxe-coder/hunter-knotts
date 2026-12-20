import re, html, urllib.request, sys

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

for iid in sys.argv[1:]:
    url = 'https://digitalcollections.eku.edu/items/show/' + iid
    st, s = get(url)
    open('scratch/_s22/_adv_omeka_item_%s.html' % iid, 'w', encoding='utf-8').write(s)
    L = txt(s)
    try:
        a = L.index('Dublin Core')
    except ValueError:
        a = 0
    seg = L[a:a+90]
    # trim footer
    for j, x in enumerate(seg):
        if x.startswith('Output Formats') or x.startswith('Social Bookmarking'):
            seg = seg[:j]; break
    print('===== item %s  HTTP %s  %s' % (iid, st, url))
    print('\n'.join(seg))
    imgs = set(re.findall(r'(https://digitalcollections\.eku\.edu/files/[^"\')\s]+)', s))
    for im in sorted(imgs)[:8]:
        print('   IMG:', im)
    print()
