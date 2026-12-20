import re, html, sys, io
p = 'scratch/_s22/_adv_ekuv_resource4.html'
s = open(p, encoding='utf-8', errors='replace').read()
# strip scripts/styles
s2 = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', s)
t = re.sub(r'(?is)<[^>]+>', '\n', s2)
t = html.unescape(t)
lines = [x.strip() for x in t.split('\n')]
lines = [x for x in lines if x]
out = []
prev = None
for x in lines:
    if x != prev:
        out.append(x)
    prev = x
w = io.open('scratch/_s22/_adv_ekuv_resource4.txt', 'w', encoding='utf-8')
w.write('\n'.join(out))
w.close()
print(len(out), 'lines')
print('\n'.join(out[:200]))
