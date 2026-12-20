import json
for f in ['deploy/main/index.html','deploy/share/index.html']:
    h=open(f,encoding='utf-8').read()
    i=h.find('var P = [')
    j=h.index('[',i)
    arr,_=json.JSONDecoder().raw_decode(h[j:])
    byA={c['ahn']:c for c in arr}
    # replicate layout(): recursive from 1, only descends into existing nodes
    pos=set()
    def layout(a):
        if a not in byA: return None
        layout(a*2); layout(a*2+1)
        pos.add(a)
        return a
    import sys
    sys.setrecursionlimit(10000)
    layout(1)
    drawn=[c for c in arr if c['ahn'] in pos]
    orphans=[(c['ahn'],c['nm'],c['t']) for c in arr if c['ahn'] not in pos]
    print(f)
    print('  P len',len(arr),' positioned/drawn',len(drawn),' NOT drawn',len(orphans))
    for o in sorted(orphans): print('    ORPHAN', o)
    print('  + hardcoded SIBS cards: 2  => DOM .card total =', len(drawn)+2)
