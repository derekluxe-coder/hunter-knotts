import re, html, subprocess, sys

UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'

def get(url, out):
    subprocess.run(['curl', '-s', '-A', UA, '-L', url, '-o', out], check=True)
    return open(out, encoding='utf-8', errors='replace').read()

def offices(t):
    # entries look like  Name (dates) followed by "Be notified"/"View Covers"
    t2 = re.sub('<[^>]+>', '|', t)
    t2 = html.unescape(t2)
    t2 = re.sub(r'\|+', '|', t2)
    i = t2.find('County|')
    j = t2.find('Previous 25', i)
    seg = t2[i:j if j > i else i + 4000]
    return re.findall(r'\|([A-Z][^|()]{1,40}\([^)]*\))\s*\|', seg)

base = 'https://www.postalhistory.com/postoffices.asp?task=display&state=IN&county=Delaware&searchtext=&pagenum='
allo = []
for p in [1, 2, 3]:
    t = get(base + str(p), 'scratch/_s22/_adv_po_p%d.html' % p)
    o = offices(t)
    print('--- page', p, 'count', len(o))
    for x in o:
        print('   ', x.strip())
    allo += o

print()
print('TOTAL', len(allo))
print('Any STOUT in Delaware Co IN?', [x for x in allo if 'tout' in x.lower()])
print('Any GILMAN in Delaware Co IN?', [x for x in allo if 'ilman' in x.lower()])
