import json, os, sys
BS = chr(92)
def cards(f):
    h = open(f, encoding='utf-8', errors='replace').read()
    i = h.find('var P = [')
    if i < 0:
        return None
    a = h.index('[', i); d = 0; ins = False; esc = False
    for k in range(a, len(h)):
        c = h[k]
        if esc:
            esc = False; continue
        if c == BS:
            esc = True; continue
        if c == '"':
            ins = not ins; continue
        if ins:
            continue
        if c == '[':
            d += 1
        elif c == ']':
            d -= 1
            if d == 0:
                b = k + 1; break
    return json.loads(h[a:b])

sys.setrecursionlimit(20000)
for f in ['snap/main/index.html', 'snap/share/index.html', 'deploy/main/index.html',
          'deploy/share/index.html', 'out/index_main.html', 'out/index.html']:
    if not os.path.exists(f):
        print(f, 'MISSING'); continue
    P = cards(f)
    if P is None:
        print(f, 'no var P'); continue
    byA = set(x['ahn'] for x in P)
    drawn = set()
    def lay(a):
        if a not in byA:
            return False
        lay(a * 2); lay(a * 2 + 1); drawn.add(a); return True
    lay(1)
    orphan = sorted(byA - drawn)
    ts = {}
    for x in P:
        ts[x['t']] = ts.get(x['t'], 0) + 1
    print('%-26s emitted=%d distinct_ahn=%d drawn=%d NOT_DRAWN=%d %s' %
          (f, len(P), len(byA), len(drawn), len(orphan), orphan[:12]))
    print('      maxahn=%d  331in=%s 331drawn=%s  tiers=%s' %
          (max(byA), 331 in byA, 331 in drawn, ts))
