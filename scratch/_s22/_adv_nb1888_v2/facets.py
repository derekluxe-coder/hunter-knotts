import json

d = json.load(open('scratch/_s22/_adv_nb1888_v2/A_all_stephens_persons.json', encoding='utf-8'))
f = d.get('facets')
print('facets type', type(f))
if isinstance(f, dict):
    for k in f:
        print('FACET GROUP', k, type(f[k]), (len(f[k]) if hasattr(f[k], '__len__') else ''))
print('facetCounts', json.dumps(d.get('facetCounts'))[:600])
print('facetPages', json.dumps(d.get('facetPages'))[:600])
s = json.dumps(f)
print('facet json len', len(s))
print(s[:1500])
