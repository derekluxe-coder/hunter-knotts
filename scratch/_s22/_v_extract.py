import re, html, sys

def plain(path):
    s = open(path, encoding='utf-8', errors='replace').read()
    t = re.sub(r'<script.*?</script>', '', s, flags=re.S | re.I)
    t = re.sub(r'<style.*?</style>', '', t, flags=re.S | re.I)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = html.unescape(t)
    t = re.sub(r'[ \t]+', ' ', t)
    t = re.sub(r'\n\s*\n+', '\n', t)
    return t

for p in ['scratch/_s22/_v_stout_early.html', 'scratch/_s22/_v_gilman.html']:
    t = plain(p)
    i = t.find('Skip to search results')
    print('=' * 20, p)
    print(t[i:i + 3000] if i > 0 else t[-2500:])
    print()
