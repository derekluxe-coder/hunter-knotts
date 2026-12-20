import re, sys, io, hashlib

def textify(path):
    raw = open(path, 'rb').read()
    h = hashlib.sha256(raw).hexdigest()[:16]
    html = raw.decode('utf-8', 'replace')
    # strip script/style
    html = re.sub(r'(?is)<script.*?</script>', ' ', html)
    html = re.sub(r'(?is)<style.*?</style>', ' ', html)
    # mark links so we can see hyperlink targets inline
    def linkmark(m):
        href = m.group(1)
        return ' [[LINK->%s]] ' % href
    html = re.sub(r'(?is)<a\b[^>]*href="([^"]*)"[^>]*>', linkmark, html)
    html = re.sub(r'(?is)<br\s*/?>', '\n', html)
    html = re.sub(r'(?is)</(p|div|li|h1|h2|h3|h4|tr|td)>', '\n', html)
    txt = re.sub(r'(?s)<[^>]+>', ' ', html)
    txt = txt.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&#8217;', "'")
    txt = txt.replace('&rsquo;', "'").replace('&quot;', '"').replace('&#39;', "'")
    txt = re.sub(r'[ \t]+', ' ', txt)
    txt = re.sub(r'\n\s*\n+', '\n', txt)
    return h, len(raw), txt

for p in sys.argv[1:]:
    try:
        h, n, txt = textify(p)
    except Exception as e:
        print('FAIL', p, e); continue
    print('='*70)
    print('FILE:', p, 'bytes=', n, 'sha256_16=', h)
    print('='*70)
    lines = [l.strip() for l in txt.split('\n') if l.strip()]
    for l in lines:
        print(l)
